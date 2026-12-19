# Ground Truth Studio

Run these commands from the **repository root** (`legal-rag`), not from this
directory. The server locates its data and static files relative to `server.py`,
so the checkout can be anywhere on either OS.

## macOS / Linux

```sh
./.venv/bin/python -m apps.ground_truth_studio.server
```

## Windows (PowerShell)

```powershell
.\.venv\Scripts\python.exe -m apps.ground_truth_studio.server
```

Open <http://127.0.0.1:8088/> after starting the server. If you have not
created `.venv`, create it first with `python -m venv .venv` (or `py -m venv
.venv` on Windows).

The default corpus is `data/dense_retrieval/articles.jsonl`. Saved annotations
go to `data/judgement/appendix.json`. Set `LEGALRAG_ARTICLES_PATH` or
`LEGALRAG_APPENDIX_PATH` to override either path. Relative overrides are
resolved from the repository root; absolute overrides use the path syntax of
the operating system running the server.
