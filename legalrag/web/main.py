"""FastAPI application factory, lifespan, routes, and stable errors."""

from __future__ import annotations

import asyncio
import json
import logging
from contextlib import asynccontextmanager, closing
from dataclasses import dataclass, field
from collections import defaultdict, deque
from functools import cache
import time
import threading
from uuid import uuid4
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .services import SearchService, SummarizeService
from .config import Settings
from .adapters import build_runtime
from .schemas import FilterOptionsResponse, HealthResponse, QueryRequest, ReadyResponse, SearchResponse, SummarizeResponse
from legalrag.web.contracts import AnswerPort, LLMUnavailableError, RetrievalUnavailableError, RetrieverPort

logger = logging.getLogger(__name__)
timing_logger = logging.getLogger("uvicorn.error")
MAX_QUERY_TOKENS = 1024


@cache
def _query_tokenizer():
    from transformers import AutoTokenizer

    return AutoTokenizer.from_pretrained("BAAI/bge-m3")


@dataclass
class AppState:
    settings: Settings
    retriever: RetrieverPort | None = None
    answer_service: AnswerPort | None = None
    startup_error: Exception | None = None
    filter_options: FilterOptionsResponse | None = None
    filter_options_expires_at: float = 0.0
    filter_options_lock: threading.Lock = field(default_factory=threading.Lock)


class RateLimiter:
    def __init__(self, limit_per_minute: int) -> None:
        self.limit = limit_per_minute
        self._requests: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, key: str) -> bool:
        if self.limit <= 0:
            return True
        now = time.monotonic()
        requests = self._requests[key]
        while requests and now - requests[0] >= 60:
            requests.popleft()
        if len(requests) >= self.limit:
            return False
        requests.append(now)
        return True


def _error_response(request: Request, code: str, message: str, status_code: int) -> JSONResponse:
    request_id = getattr(request.state, "request_id", str(uuid4()))
    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": code, "message": message, "request_id": request_id}},
        headers={"X-Request-ID": request_id},
    )


def _query_limit_error(request: Request, query: str) -> JSONResponse | None:
    # One extra token is enough to detect overflow without changing the query.
    tokens = _query_tokenizer().encode(
        query, add_special_tokens=False, truncation=True, max_length=MAX_QUERY_TOKENS + 1,
    )
    if len(tokens) > MAX_QUERY_TOKENS:
        return _error_response(
            request, "QUERY_TOO_LONG", f"Query must be {MAX_QUERY_TOKENS:,} tokens or fewer.", 422,
        )
    return None


def create_app(
    settings: Settings | None = None,
    *,
    retriever: RetrieverPort | None = None,
    answer_service: AnswerPort | None = None,
) -> FastAPI:
    app_settings = settings or Settings.from_environment()
    state = AppState(app_settings, retriever, answer_service)
    rate_limiter = RateLimiter(app_settings.rate_limit_per_minute)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        if state.retriever is None or state.answer_service is None:
            try:
                state.retriever, state.answer_service = build_runtime(app_settings)
            except Exception as exc:
                state.startup_error = exc
                logger.exception("legalrag_startup_failed")
        yield

    app = FastAPI(
        title="LegalRAG API",
        version="1.0.0",
        description="Semantic search and grounded Khmer legal summaries.",
        lifespan=lifespan,
    )
    ui_dir = Path(__file__).resolve().parent
    templates = Jinja2Templates(directory=str(ui_dir / "templates"))
    templates.env.globals["query_token_limit"] = f"{MAX_QUERY_TOKENS:,}"
    app.mount("/static", StaticFiles(directory=str(ui_dir / "static")), name="static")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(app_settings.cors_origins),
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type", "X-API-Key", "X-Request-ID"],
    )
    app.state.runtime = state

    @app.middleware("http")
    async def request_id_middleware(request: Request, call_next):
        request.state.request_id = request.headers.get("X-Request-ID", str(uuid4()))
        response = await call_next(request)
        response.headers["X-Request-ID"] = request.state.request_id
        return response

    @app.middleware("http")
    async def access_control_middleware(request: Request, call_next):
        if request.url.path.startswith(("/api/", "/web/")):
            if request.url.path.startswith("/api/") and app_settings.api_key:
                supplied_key = request.headers.get("X-API-Key", "")
                if supplied_key != app_settings.api_key:
                    return _error_response(request, "UNAUTHORIZED", "invalid API key", 401)
            client_key = request.client.host if request.client else "unknown"
            if not rate_limiter.allow(client_key):
                return _error_response(request, "RATE_LIMITED", "request limit exceeded", 429)
        return await call_next(request)

    def same_origin(request: Request) -> bool:
        origin = request.headers.get("origin")
        if not origin:
            return True
        parsed = urlsplit(origin)
        return parsed.scheme == request.url.scheme and parsed.netloc == request.headers.get("host")

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, _exc: RequestValidationError):
        return _error_response(request, "VALIDATION_ERROR", "invalid request data", 422)

    @app.exception_handler(Exception)
    async def unexpected_exception_handler(request: Request, _exc: Exception):
        logger.exception("legalrag_unhandled_error")
        return _error_response(request, "INTERNAL_ERROR", "an unexpected error occurred", 500)

    @app.get("/health", response_model=HealthResponse, tags=["operations"])
    def health() -> HealthResponse:
        return HealthResponse(status="ok")

    @app.get("/ready", response_model=ReadyResponse, tags=["operations"])
    def ready(request: Request) -> ReadyResponse:
        runtime: AppState = request.app.state.runtime
        if runtime.startup_error or runtime.retriever is None or runtime.answer_service is None:
            return _error_response(
                request,
                "RETRIEVAL_UNAVAILABLE",
                "application dependencies are not ready",
                503,
            )
        return ReadyResponse(status="ready")

    @app.post("/api/search", response_model=SearchResponse, tags=["legal"])
    def search(payload: QueryRequest, request: Request) -> SearchResponse | JSONResponse:
        runtime: AppState = request.app.state.runtime
        if (error := _query_limit_error(request, payload.query)) is not None:
            return error
        if runtime.retriever is None:
            return _error_response(request, "RETRIEVAL_UNAVAILABLE", "retrieval is unavailable", 503)
        started = time.perf_counter()
        try:
            response = SearchService(runtime.retriever, runtime.settings).search(
                payload.query, payload.top_k, payload.filters
            )
            timing_logger.info(
                "search_handler_timing request_id=%s total_ms=%.1f results=%d filtered=%s",
                request.state.request_id,
                (time.perf_counter() - started) * 1000,
                response.count,
                bool(payload.filters),
            )
            return response
        except Exception:
            logger.exception("legalrag_search_failed elapsed_ms=%.1f", (time.perf_counter() - started) * 1000)
            return _error_response(request, "RETRIEVAL_UNAVAILABLE", "retrieval is unavailable", 503)

    @app.get("/api/filters", response_model=FilterOptionsResponse, tags=["legal"])
    def filters(request: Request) -> FilterOptionsResponse | JSONResponse:
        runtime: AppState = request.app.state.runtime
        if runtime.retriever is None:
            return _error_response(request, "RETRIEVAL_UNAVAILABLE", "retrieval is unavailable", 503)
        now = time.monotonic()
        if runtime.filter_options is not None and now < runtime.filter_options_expires_at:
            return runtime.filter_options
        try:
            with runtime.filter_options_lock:
                now = time.monotonic()
                if runtime.filter_options is None or now >= runtime.filter_options_expires_at:
                    values = runtime.retriever.filter_options()
                    runtime.filter_options = FilterOptionsResponse(**values)
                    runtime.filter_options_expires_at = now + runtime.settings.filter_cache_ttl_seconds
            return runtime.filter_options
        except Exception:
            logger.exception("legalrag_filter_options_failed")
            return _error_response(request, "RETRIEVAL_UNAVAILABLE", "filter options unavailable", 503)

    @app.post("/api/summarize", response_model=SummarizeResponse, tags=["legal"])
    def summarize(payload: QueryRequest, request: Request) -> SummarizeResponse | JSONResponse:
        runtime: AppState = request.app.state.runtime
        if (error := _query_limit_error(request, payload.query)) is not None:
            return error
        if runtime.answer_service is None:
            return _error_response(request, "LLM_UNAVAILABLE", "summary generation is unavailable", 502)
        try:
            return SummarizeService(runtime.answer_service).summarize(payload.query, payload.top_k)
        except RetrievalUnavailableError:
            logger.exception("legalrag_summary_retrieval_failed")
            return _error_response(request, "RETRIEVAL_UNAVAILABLE", "retrieval is unavailable", 503)
        except LLMUnavailableError:
            logger.exception("legalrag_summary_llm_failed")
            return _error_response(request, "LLM_UNAVAILABLE", "summary generation is unavailable", 502)
        except Exception:
            logger.exception("legalrag_summary_failed")
            return _error_response(request, "LLM_UNAVAILABLE", "summary generation is unavailable", 502)

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    @app.get("/chat", response_class=HTMLResponse, include_in_schema=False)
    def chat_page(request: Request):
        return templates.TemplateResponse(request, "chat.html")

    @app.get("/search", response_class=HTMLResponse, include_in_schema=False)
    def search_page(request: Request):
        return templates.TemplateResponse(request, "search.html")

    @app.get("/judgements", response_class=HTMLResponse, include_in_schema=False)
    @app.get("/data/judement/", response_class=HTMLResponse, include_in_schema=False)
    def judgements_page():
        return FileResponse(app_settings.project_root / "data" / "judement" / "index.html", media_type="text/html")

    @app.get("/data/judgements.jsonl", include_in_schema=False)
    def judgements_data():
        path = app_settings.project_root / "data" / "judgements.jsonl"
        if not path.is_file():
            raise HTTPException(status_code=404, detail="judgements.jsonl not found")
        return FileResponse(path, media_type="text/plain; charset=utf-8")

    @app.get("/articles/{document_id}/{article_number}", response_class=HTMLResponse, include_in_schema=False)
    def article_page(request: Request, document_id: str, article_number: str):
        runtime: AppState = request.app.state.runtime
        if runtime.retriever is None:
            return templates.TemplateResponse(request, "article.html", {"error": "ប្រព័ន្ធស្វែងរកមិនទាន់ដំណើរការ។"}, status_code=503)
        try:
            result = runtime.retriever.get_article(document_id, article_number)
        except Exception:
            logger.exception("legalrag_article_lookup_failed")
            return templates.TemplateResponse(request, "article.html", {"error": "មិនអាចទាញយកអត្ថបទបានទេ។"}, status_code=503)
        if result is None:
            return templates.TemplateResponse(request, "article.html", {"error": "រកមិនឃើញមាត្រានេះ។"}, status_code=404)
        article, previous, following = result
        source = article.get("pdf_url") or article.get("source_url") or ""
        if urlsplit(str(source)).scheme not in ("http", "https"):
            source = ""
        return templates.TemplateResponse(request, "article.html", {
            "article": article, "previous": previous, "following": following, "source": source,
        })

    @app.post("/web/search", response_model=SearchResponse, include_in_schema=False)
    def web_search(payload: QueryRequest, request: Request):
        if not same_origin(request):
            return _error_response(request, "FORBIDDEN", "cross-origin request", 403)
        return search(payload, request)

    @app.get("/web/filters", response_model=FilterOptionsResponse, include_in_schema=False)
    def web_filters(request: Request):
        return filters(request)

    @app.post("/web/summarize", response_model=SummarizeResponse, include_in_schema=False)
    def web_summarize(payload: QueryRequest, request: Request):
        if not same_origin(request):
            return _error_response(request, "FORBIDDEN", "cross-origin request", 403)
        return summarize(payload, request)

    @app.post("/web/summarize/stream", response_model=None, include_in_schema=False)
    def web_summary_stream(payload: QueryRequest, request: Request) -> StreamingResponse | JSONResponse:
        if not same_origin(request):
            return _error_response(request, "FORBIDDEN", "cross-origin request", 403)
        if (error := _query_limit_error(request, payload.query)) is not None:
            return error
        answer_service = request.app.state.runtime.answer_service
        if answer_service is None:
            return _error_response(request, "LLM_UNAVAILABLE", "summary generation is unavailable", 502)

        async def events():
            loop = asyncio.get_running_loop()
            queue: asyncio.Queue[str | None] = asyncio.Queue()
            disconnected = threading.Event()

            def publish(event: str | None) -> None:
                if not disconnected.is_set():
                    loop.call_soon_threadsafe(queue.put_nowait, event)

            def produce() -> None:
                # Keep blocking retrieval and Ollama reads on one worker while the response streams.
                try:
                    with closing(SummarizeService(answer_service).stream(payload.query, payload.top_k)) as summaries:
                        for item in summaries:
                            if disconnected.is_set():
                                return
                            event = {"type": "claim", "text": item} if isinstance(item, str) else {
                                "type": "done", "result": item.model_dump(),
                            }
                            publish(json.dumps(event, ensure_ascii=False) + "\n")
                except Exception as exc:
                    logger.exception("legalrag_summary_stream_failed")
                    code = "RETRIEVAL_UNAVAILABLE" if isinstance(exc, RetrievalUnavailableError) else "LLM_UNAVAILABLE"
                    publish(json.dumps({"type": "error", "code": code}) + "\n")
                finally:
                    publish(None)

            worker = loop.run_in_executor(None, produce)
            try:
                while (event := await queue.get()) is not None:
                    yield event
            finally:
                disconnected.set()
                worker.cancel()

        return StreamingResponse(
            events(),
            media_type="application/x-ndjson",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    return app


app = create_app()
