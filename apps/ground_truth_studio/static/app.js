(() => {
  "use strict";

  const state = {
    books: [],
    booksById: new Map(),
    categories: [],
    bookScope: "all",
    bookQuery: "",
    bookCategory: "",

    view: "books", // 'books' | 'articles' | 'search'
    activeBook: null,
    activeArticles: [],
    articleFilter: "",
    articleChapter: "",
    selectedOnly: false,
    articlePage: 1,
    articleTotalPages: 1,
    articleTotal: 0,

    globalQuery: "",
    searchResults: [],
    searchPage: 1,
    searchTotalPages: 1,
    searchTotal: 0,

    // Right sidebar Ground Truth draft
    sidebarOpen: false,
    queryId: "",
    editingSavedId: null,
    selectedArticles: [], // [{ article_id, relevance, book_title, article_number, document_id }]
    savedRecords: [],
    appendixPath: "data/judgement/appendix.json",
  };

  // DOM refs
  const els = {
    brandHomeBtn: document.getElementById("brand-home-btn"),
    corpusStats: document.getElementById("corpus-stats"),
    globalSearchForm: document.getElementById("global-search-form"),
    globalSearchInput: document.getElementById("global-search-input"),
    workspace: document.getElementById("workspace"),
    sidebarBackdrop: document.getElementById("sidebar-backdrop"),
    toggleGtSidebarBtn: document.getElementById("toggle-gt-sidebar-btn"),
    toggleGtBadge: document.getElementById("toggle-gt-badge"),
    closeGtSidebarBtn: document.getElementById("close-gt-sidebar-btn"),
    gtSidebar: document.getElementById("gt-sidebar"),
    mainPane: document.getElementById("main-pane"),

    booksView: document.getElementById("books-view"),
    bookFilterInput: document.getElementById("book-filter-input"),
    bookScopeTabs: document.getElementById("book-scope-tabs"),
    bookCategorySelect: document.getElementById("book-category-select"),
    booksGrid: document.getElementById("books-grid"),

    articlesView: document.getElementById("articles-view"),
    backToBooksBtn: document.getElementById("back-to-books-btn"),
    activeBookBadges: document.getElementById("active-book-badges"),
    activeBookTitle: document.getElementById("active-book-title"),
    activeBookDescription: document.getElementById("active-book-description"),
    articleFilterInput: document.getElementById("article-filter-input"),
    chapterSelect: document.getElementById("chapter-select"),
    selectedOnlyToggle: document.getElementById("selected-only-toggle"),
    articlesCountLabel: document.getElementById("articles-count-label"),
    articlesPaginationTop: document.getElementById("articles-pagination-top"),
    articlesPaginationBottom: document.getElementById("articles-pagination-bottom"),
    articlesList: document.getElementById("articles-list"),

    searchView: document.getElementById("search-view"),
    searchBackBtn: document.getElementById("search-back-btn"),
    searchCountLabel: document.getElementById("search-count-label"),
    searchQueryLabel: document.getElementById("search-query-label"),
    searchPaginationTop: document.getElementById("search-pagination-top"),
    searchPaginationBottom: document.getElementById("search-pagination-bottom"),
    searchResultsList: document.getElementById("search-results-list"),

    tabEditorBtn: document.getElementById("tab-editor-btn"),
    tabSavedBtn: document.getElementById("tab-saved-btn"),
    editorTab: document.getElementById("editor-tab"),
    savedTab: document.getElementById("saved-tab"),
    savedCountBadge: document.getElementById("saved-count-badge"),

    editModeBanner: document.getElementById("edit-mode-banner"),
    editingIdLabel: document.getElementById("editing-id-label"),
    cancelEditBtn: document.getElementById("cancel-edit-btn"),
    queryIdInput: document.getElementById("query-id-input"),
    generateIdBtn: document.getElementById("generate-id-btn"),
    queryInput: document.getElementById("query-input"),
    selectedCountBadge: document.getElementById("selected-count-badge"),
    sortSelectedBtn: document.getElementById("sort-selected-btn"),
    clearSelectedBtn: document.getElementById("clear-selected-btn"),
    selectedList: document.getElementById("selected-list"),
    jsonPreviewCode: document.getElementById("json-preview-code"),
    saveGtBtn: document.getElementById("save-gt-btn"),
    newGtBtn: document.getElementById("new-gt-btn"),
    appendixPathHint: document.getElementById("appendix-path-hint"),

    savedSubtitle: document.getElementById("saved-subtitle"),
    savedList: document.getElementById("saved-list"),

    articleModal: document.getElementById("article-modal"),
    modalArticleId: document.getElementById("modal-article-id"),
    modalArticleTitle: document.getElementById("modal-article-title"),
    modalArticleMeta: document.getElementById("modal-article-meta"),
    modalArticleText: document.getElementById("modal-article-text"),
    modalCloseBtn: document.getElementById("modal-close-btn"),

    toast: document.getElementById("toast"),
  };

  let toastTimer = null;
  let articleSearchTimer = null;

  function generateQueryId() {
    // 19-digit numeric ID matching the sample format e.g. "7572833218043399442"
    const nowPart = String(Date.now()); // 13 digits
    const randPart = String(Math.floor(100000 + Math.random() * 900000)); // 6 digits
    return nowPart + randPart;
  }

  function cssEscape(value) {
    if (window.CSS && typeof window.CSS.escape === "function") {
      return window.CSS.escape(value);
    }
    return String(value).replace(/([^\w-])/g, "\\$1");
  }

  function escapeHtml(value) {
    return String(value ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");
  }

  function highlightText(text, query) {
    const safe = escapeHtml(text);
    const q = (query || "").trim();
    if (!q || q.length < 2) return safe;
    const escaped = q.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    try {
      const re = new RegExp(`(${escaped})`, "gi");
      return safe.replace(re, "<mark>$1</mark>");
    } catch {
      return safe;
    }
  }

  function showToast(message, type = "default") {
    els.toast.textContent = message;
    els.toast.className = "toast" + (type !== "default" ? ` toast-${type}` : "");
    els.toast.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      els.toast.hidden = true;
    }, 3000);
  }

  function getSelectedMap() {
    const map = new Map();
    for (const item of state.selectedArticles) {
      map.set(item.article_id, item);
    }
    return map;
  }

  function countSelectedForBook(documentId) {
    let count = 0;
    for (const item of state.selectedArticles) {
      if (item.document_id === documentId) count++;
    }
    return count;
  }

  function scoreClass(score) {
    const n = Number(score);
    if (n >= 3) return "score-3";
    if (n === 2) return "score-2";
    if (n === 1) return "score-1";
    return "score-0";
  }

  function scoreLabel(score) {
    const n = Number(score);
    if (n >= 3) return "Highly relevant";
    if (n === 2) return "Relevant";
    if (n === 1) return "Partial";
    return "Not relevant";
  }

  function buildCurrentRecord() {
    return {
      query_id: (els.queryIdInput.value || "").trim(),
      query: (els.queryInput.value || "").trim(),
      judgments: state.selectedArticles.map((item) => ({
        article_id: item.article_id,
        relevance: Math.max(0, parseInt(item.relevance, 10) || 0),
      })),
    };
  }

  function updateJsonPreview() {
    const record = buildCurrentRecord();
    els.jsonPreviewCode.textContent = JSON.stringify(record);
  }

  // ==================== API CALLS ====================
  async function apiGet(url) {
    const res = await fetch(url);
    if (!res.ok) {
      let detail = res.statusText;
      try {
        const err = await res.json();
        detail = err.detail || detail;
      } catch {
        // ignore
      }
      throw new Error(detail);
    }
    return res.json();
  }

  async function loadBooks() {
    try {
      const data = await apiGet("/api/books");
      state.books = data.books || [];
      state.booksById = new Map(state.books.map((b) => [b.document_id, b]));
      state.categories = data.categories || [];
      if (data.appendix_path) {
        state.appendixPath = data.appendix_path;
        els.appendixPathHint.innerHTML = `Target: <code>${escapeHtml(data.appendix_path)}</code>`;
      }
      els.corpusStats.textContent = `${data.total_books} Books · ${data.total_articles.toLocaleString()} Articles`;
      populateCategoryDropdown();
      renderBooks();
    } catch (err) {
      els.booksGrid.innerHTML = `<div class="empty-state">Failed to load books: ${escapeHtml(err.message)}</div>`;
    }
  }

  async function loadSavedGroundTruth() {
    try {
      const data = await apiGet("/api/ground-truth");
      state.savedRecords = data.records || [];
      els.savedCountBadge.textContent = String(state.savedRecords.length);
      els.savedSubtitle.textContent = `${state.savedRecords.length} saved record${state.savedRecords.length === 1 ? "" : "s"}`;
      renderSavedList();
    } catch (err) {
      showToast(`Failed to load saved ground truth: ${err.message}`, "error");
    }
  }

  async function openBook(documentId) {
    const book = state.booksById.get(documentId);
    if (!book) return;
    state.activeBook = book;
    state.articleFilter = "";
    state.articleChapter = "";
    state.selectedOnly = false;
    state.articlePage = 1;

    els.articleFilterInput.value = "";
    els.selectedOnlyToggle.checked = false;

    // Populate book banner
    els.activeBookTitle.textContent = book.title;
    els.activeBookDescription.textContent = book.description;
    els.activeBookBadges.innerHTML = `
      <span class="badge ${book.is_core ? "badge-core" : "badge-law"}">
        ${book.is_core ? "Core Legal Code" : escapeHtml(book.category_kh || book.document_type || "Law")}
      </span>
      <span class="badge badge-neutral">${book.article_count.toLocaleString()} មាត្រា</span>
      <span class="mono-badge">ID: ${escapeHtml(book.document_id)}</span>
    `;

    // Populate chapters dropdown
    if (book.chapters && book.chapters.length > 0) {
      els.chapterSelect.hidden = false;
      els.chapterSelect.innerHTML =
        `<option value="">All Chapters (${book.chapters.length})</option>` +
        book.chapters
          .map((ch) => `<option value="${escapeHtml(ch)}">${escapeHtml(ch)}</option>`)
          .join("");
    } else {
      els.chapterSelect.hidden = true;
      els.chapterSelect.innerHTML = `<option value="">All Chapters</option>`;
    }

    switchView("articles");
    await fetchBookArticles();
  }

  async function fetchBookArticles() {
    if (!state.activeBook) return;
    els.articlesList.innerHTML = `<div class="empty-state">Loading articles…</div>`;

    const params = new URLSearchParams({
      page: String(state.articlePage),
      page_size: "50",
    });
    if (state.articleFilter.trim()) params.set("q", state.articleFilter.trim());
    if (state.articleChapter) params.set("chapter", state.articleChapter);

    try {
      const encodedId = encodeURIComponent(state.activeBook.document_id);
      const data = await apiGet(`/api/books/${encodedId}/articles?${params.toString()}`);
      state.activeArticles = data.articles || [];
      state.articleTotal = data.total || 0;
      state.articlePage = data.page || 1;
      state.articleTotalPages = data.total_pages || 1;
      renderArticlesList();
    } catch (err) {
      els.articlesList.innerHTML = `<div class="empty-state">Error loading articles: ${escapeHtml(err.message)}</div>`;
    }
  }

  async function runGlobalSearch(page = 1) {
    const q = state.globalQuery.trim();
    if (!q) {
      switchView("books");
      return;
    }
    state.searchPage = page;
    els.searchQueryLabel.textContent = `"${q}"`;
    els.searchResultsList.innerHTML = `<div class="empty-state">Searching across all 5,111 articles…</div>`;
    switchView("search");

    const params = new URLSearchParams({ q, page: String(page), page_size: "40" });
    try {
      const data = await apiGet(`/api/articles/search?${params.toString()}`);
      state.searchResults = data.articles || [];
      state.searchTotal = data.total || 0;
      state.searchPage = data.page || 1;
      state.searchTotalPages = data.total_pages || 1;
      els.searchCountLabel.textContent = `${state.searchTotal.toLocaleString()} matches`;
      renderSearchResults();
    } catch (err) {
      els.searchResultsList.innerHTML = `<div class="empty-state">Search error: ${escapeHtml(err.message)}</div>`;
    }
  }

  // ==================== VIEW RENDERING ====================
  function switchView(viewName) {
    state.view = viewName;
    els.booksView.hidden = viewName !== "books";
    els.articlesView.hidden = viewName !== "articles";
    els.searchView.hidden = viewName !== "search";
    els.mainPane.scrollTop = 0;
    if (viewName === "books") {
      renderBooks();
    }
  }

  function populateCategoryDropdown() {
    els.bookCategorySelect.innerHTML =
      `<option value="">All Categories</option>` +
      state.categories
        .map((c) => `<option value="${escapeHtml(c.id)}">${escapeHtml(c.label_kh || c.label)}</option>`)
        .join("");
  }

  function renderBooks() {
    const q = state.bookQuery.trim().toLowerCase();
    const filtered = state.books.filter((book) => {
      if (state.bookScope === "core" && !book.is_core) return false;
      if (state.bookScope === "ncdd" && book.is_core) return false;
      if (state.bookCategory && book.category !== state.bookCategory) return false;
      if (!q) return true;
      return (
        book.title.toLowerCase().includes(q) ||
        book.description.toLowerCase().includes(q) ||
        book.document_id.toLowerCase().includes(q) ||
        (book.category_kh || "").toLowerCase().includes(q) ||
        (book.category || "").toLowerCase().includes(q)
      );
    });

    if (filtered.length === 0) {
      els.booksGrid.innerHTML = `<div class="empty-state">No books match your filter.</div>`;
      return;
    }

    els.booksGrid.innerHTML = filtered
      .map((book) => {
        const selectedCount = countSelectedForBook(book.document_id);
        return `
          <button type="button" class="book-card ${book.is_core ? "is-core" : ""}" data-doc-id="${escapeHtml(book.document_id)}">
            <div class="book-card-top">
              <span class="badge ${book.is_core ? "badge-core" : "badge-law"}">
                ${book.is_core ? "ក្រមគោល · Core" : escapeHtml(book.category_kh || "ច្បាប់")}
              </span>
              ${
                selectedCount > 0
                  ? `<span class="badge badge-selected">✓ ${selectedCount} selected</span>`
                  : `<span class="mono-badge">${escapeHtml(book.document_id)}</span>`
              }
            </div>
            <h2 class="book-card-title">${escapeHtml(book.title)}</h2>
            <p class="book-card-desc">${escapeHtml(book.description)}</p>
            <div class="book-card-footer">
              <span>${book.article_count.toLocaleString()} មាត្រា${book.publication_date ? ` · ${escapeHtml(book.publication_date)}` : ""}</span>
              <span class="book-card-cta">Open Book →</span>
            </div>
          </button>
        `;
      })
      .join("");
  }

  function renderArticleCardHtml(article, highlightQuery, showBookLink = false) {
    const selectedMap = getSelectedMap();
    const sel = selectedMap.get(article.article_id);
    const isSelected = Boolean(sel);
    const currentScore = sel ? sel.relevance : 3;

    const chapterLine = [article.chapter_title, article.section_title].filter(Boolean).join(" › ");

    return `
      <article class="article-card ${isSelected ? "is-selected" : ""}" data-article-id="${escapeHtml(article.article_id)}">
        <div class="article-card-header">
          <div class="article-meta">
            <div class="article-meta-top">
              <span class="article-number-title">មាត្រា ${escapeHtml(article.article_number || "—")}</span>
              <span class="mono-badge">${escapeHtml(article.article_id)}</span>
              ${
                showBookLink
                  ? `<button type="button" class="badge badge-law open-book-inline-btn" data-doc-id="${escapeHtml(article.document_id)}">${escapeHtml(article.title)}</button>`
                  : ""
              }
            </div>
            ${chapterLine ? `<div class="article-chapter">${escapeHtml(chapterLine)}</div>` : ""}
          </div>
          <div class="article-actions">
            ${
              isSelected
                ? `
                  <div class="quick-scores" title="Quick relevance score">
                    ${[3, 2, 1]
                      .map(
                        (s) =>
                          `<button type="button" class="quick-score-btn ${Number(currentScore) === s ? "active" : ""}" data-action="quick-score" data-article-id="${escapeHtml(article.article_id)}" data-score="${s}">${s}</button>`
                      )
                      .join("")}
                  </div>
                `
                : ""
            }
            <button
              type="button"
              class="btn btn-sm ${isSelected ? "btn-success" : "btn-primary"} toggle-article-btn"
              data-action="toggle-article"
              data-article-id="${escapeHtml(article.article_id)}"
              data-doc-id="${escapeHtml(article.document_id)}"
              data-book-title="${escapeHtml(article.title)}"
              data-article-number="${escapeHtml(article.article_number || "")}"
            >
              ${isSelected ? `✓ Selected (${currentScore})` : "+ Add to Ground Truth"}
            </button>
          </div>
        </div>
        <p class="legal-text">${highlightText(article.text, highlightQuery)}</p>
      </article>
    `;
  }

  function renderPaginationHtml(page, totalPages, prefix) {
    if (totalPages <= 1) return "";
    return `
      <button type="button" class="btn btn-outline btn-sm" data-page-nav="${prefix}" data-page="${page - 1}" ${page <= 1 ? "disabled" : ""}>← Prev</button>
      <span class="muted-text">Page <strong>${page}</strong> / ${totalPages}</span>
      <button type="button" class="btn btn-outline btn-sm" data-page-nav="${prefix}" data-page="${page + 1}" ${page >= totalPages ? "disabled" : ""}>Next →</button>
    `;
  }

  function renderArticlesList() {
    const selectedMap = getSelectedMap();
    let list = state.activeArticles;
    if (state.selectedOnly) {
      list = list.filter((a) => selectedMap.has(a.article_id));
    }

    els.articlesCountLabel.textContent = state.selectedOnly
      ? `Showing ${list.length} selected article(s) on this page`
      : `Showing ${list.length} of ${state.articleTotal.toLocaleString()} article(s)`;

    const pagHtml = renderPaginationHtml(state.articlePage, state.articleTotalPages, "book");
    els.articlesPaginationTop.innerHTML = pagHtml;
    els.articlesPaginationBottom.innerHTML = pagHtml;

    if (list.length === 0) {
      els.articlesList.innerHTML = `<div class="empty-state">No articles found matching the current filter.</div>`;
      return;
    }

    els.articlesList.innerHTML = list
      .map((a) => renderArticleCardHtml(a, state.articleFilter, false))
      .join("");
  }

  function renderSearchResults() {
    const pagHtml = renderPaginationHtml(state.searchPage, state.searchTotalPages, "search");
    els.searchPaginationTop.innerHTML = pagHtml;
    els.searchPaginationBottom.innerHTML = pagHtml;

    if (state.searchResults.length === 0) {
      els.searchResultsList.innerHTML = `<div class="empty-state">No matching articles found across the corpus.</div>`;
      return;
    }

    els.searchResultsList.innerHTML = state.searchResults
      .map((a) => renderArticleCardHtml(a, state.globalQuery, true))
      .join("");
  }

  // ==================== RIGHT SIDEBAR SELECTION & EDITOR ====================
  function toggleArticleSelection(meta) {
    const idx = state.selectedArticles.findIndex((x) => x.article_id === meta.article_id);
    if (idx >= 0) {
      state.selectedArticles.splice(idx, 1);
      showToast(`Removed ${meta.article_id}`);
    } else {
      state.selectedArticles.push({
        article_id: meta.article_id,
        relevance: 3,
        document_id: meta.document_id || "",
        book_title: meta.book_title || "",
        article_number: meta.article_number || "",
      });
      showToast(`Added ${meta.article_id} (score 3)`, "success");
    }
    syncSelectionUI();
  }

  function setArticleScore(articleId, rawScore) {
    const item = state.selectedArticles.find((x) => x.article_id === articleId);
    if (!item) return;
    const parsed = parseInt(rawScore, 10);
    item.relevance = Number.isNaN(parsed) ? 0 : Math.max(0, parsed);
    updateJsonPreview();
    // Update visible score badge in sidebar & article list without losing input focus
    const card = els.selectedList.querySelector(`[data-selected-id="${cssEscape(articleId)}"]`);
    if (card) {
      const tag = card.querySelector(".score-tag");
      if (tag) {
        tag.className = `score-tag ${scoreClass(item.relevance)}`;
        tag.textContent = scoreLabel(item.relevance);
      }
    }
    refreshVisibleArticleCard(articleId);
  }

  function refreshVisibleArticleCard(articleId) {
    const container = state.view === "articles" ? els.articlesList : state.view === "search" ? els.searchResultsList : null;
    if (!container) return;
    const item = state.selectedArticles.find((x) => x.article_id === articleId);
    const card = container.querySelector(`.article-card[data-article-id="${cssEscape(articleId)}"]`);
    if (!card) return;
    const btn = card.querySelector(".toggle-article-btn");
    if (item) {
      card.classList.add("is-selected");
      if (btn) {
        btn.className = "btn btn-sm btn-success toggle-article-btn";
        btn.textContent = `✓ Selected (${item.relevance})`;
      }
      card.querySelectorAll(".quick-score-btn").forEach((qbtn) => {
        qbtn.classList.toggle("active", Number(qbtn.dataset.score) === Number(item.relevance));
      });
    } else {
      card.classList.remove("is-selected");
      if (btn) {
        btn.className = "btn btn-sm btn-primary toggle-article-btn";
        btn.textContent = "+ Add to Ground Truth";
      }
      const qs = card.querySelector(".quick-scores");
      if (qs) qs.remove();
    }
  }

  function syncSelectionUI() {
    renderSelectedSidebar();
    updateJsonPreview();
    if (state.view === "articles") renderArticlesList();
    if (state.view === "search") renderSearchResults();
    if (state.view === "books") renderBooks();
  }

  function renderSelectedSidebar() {
    const count = state.selectedArticles.length;
    els.selectedCountBadge.textContent = String(count);
    els.toggleGtBadge.textContent = String(count);
    els.toggleGtBadge.hidden = count === 0;

    if (state.selectedArticles.length === 0) {
      els.selectedList.innerHTML = `
        <div class="selected-empty">
          No articles selected yet.<br>
          Open any book on the left and click <strong>+ Add</strong> on relevant articles.
        </div>
      `;
      return;
    }

    els.selectedList.innerHTML = state.selectedArticles
      .map((item) => {
        const subtitle = [item.book_title, item.article_number ? `មាត្រា ${item.article_number}` : ""]
          .filter(Boolean)
          .join(" · ");
        return `
          <div class="selected-item" data-selected-id="${escapeHtml(item.article_id)}">
            <div class="selected-item-top">
              <button type="button" class="selected-id-btn" data-action="preview-article" data-article-id="${escapeHtml(item.article_id)}" title="Click to preview full article">
                ${escapeHtml(item.article_id)}
              </button>
              <button type="button" class="icon-btn" data-action="remove-selected" data-article-id="${escapeHtml(item.article_id)}" title="Remove article">✕</button>
            </div>
            ${subtitle ? `<div class="selected-book-line">${escapeHtml(subtitle)}</div>` : ""}
            <div class="selected-item-controls">
              <label class="score-field">
                <span>Score:</span>
                <input
                  type="number"
                  class="score-input"
                  min="0"
                  max="10"
                  step="1"
                  value="${escapeHtml(item.relevance)}"
                  data-action="score-input"
                  data-article-id="${escapeHtml(item.article_id)}"
                  aria-label="Relevance score for ${escapeHtml(item.article_id)}"
                >
              </label>
              <span class="score-tag ${scoreClass(item.relevance)}">${scoreLabel(item.relevance)}</span>
            </div>
          </div>
        `;
      })
      .join("");
  }

  function renderSavedList() {
    if (state.savedRecords.length === 0) {
      els.savedList.innerHTML = `
        <div class="selected-empty">
          No saved records in <code>appendix.json</code> yet.<br>
          Create a question + select articles on the Editor tab and click <strong>Save</strong>.
        </div>
      `;
      return;
    }

    // Show newest saved entries first
    const ordered = [...state.savedRecords].reverse();
    els.savedList.innerHTML = ordered
      .map((rec) => {
        const judgments = Array.isArray(rec.judgments) ? rec.judgments : [];
        return `
          <div class="saved-card">
            <div class="saved-card-top">
              <span class="mono-badge">${escapeHtml(rec.query_id)}</span>
              <div class="mini-actions">
                <button type="button" class="btn-link" data-action="edit-saved" data-query-id="${escapeHtml(rec.query_id)}">Edit</button>
                <button type="button" class="btn-link danger-link" data-action="delete-saved" data-query-id="${escapeHtml(rec.query_id)}">Delete</button>
              </div>
            </div>
            <p class="saved-card-query">${escapeHtml(rec.query)}</p>
            <div class="saved-chips">
              ${judgments
                .map(
                  (j) =>
                    `<span class="saved-chip">${escapeHtml(j.article_id)} <strong>:${escapeHtml(j.relevance)}</strong></span>`
                )
                .join("")}
            </div>
          </div>
        `;
      })
      .join("");
  }

  function setSidebarOpen(isOpen) {
    state.sidebarOpen = Boolean(isOpen);
    els.gtSidebar.hidden = !state.sidebarOpen;
    if (els.sidebarBackdrop) {
      els.sidebarBackdrop.hidden = !state.sidebarOpen;
    }
    els.workspace.classList.toggle("sidebar-closed", !state.sidebarOpen);
    els.toggleGtSidebarBtn.setAttribute("aria-expanded", String(state.sidebarOpen));
    els.toggleGtSidebarBtn.classList.toggle("btn-primary", !state.sidebarOpen);
    els.toggleGtSidebarBtn.classList.toggle("btn-outline", state.sidebarOpen);
    const labelSpan = els.toggleGtSidebarBtn.querySelector("span:first-child");
    if (labelSpan) {
      labelSpan.textContent = state.sidebarOpen ? "Hide Ground Truth" : "+ Ground Truth";
    }
  }

  function switchSidebarTab(tabName) {
    const isEditor = tabName === "editor";
    els.tabEditorBtn.classList.toggle("active", isEditor);
    els.tabSavedBtn.classList.toggle("active", !isEditor);
    els.editorTab.hidden = !isEditor;
    els.savedTab.hidden = isEditor;
  }

  function resetDraft() {
    state.editingSavedId = null;
    state.queryId = generateQueryId();
    els.queryIdInput.value = state.queryId;
    els.queryInput.value = "";
    state.selectedArticles = [];
    els.editModeBanner.hidden = true;
    els.saveGtBtn.textContent = "Save Ground Truth to appendix.json";
    syncSelectionUI();
  }

  async function saveGroundTruth() {
    const record = buildCurrentRecord();
    if (!record.query_id) {
      record.query_id = generateQueryId();
      els.queryIdInput.value = record.query_id;
    }
    if (!record.query) {
      showToast("Please enter a legal question before saving.", "error");
      els.queryInput.focus();
      return;
    }
    if (record.judgments.length === 0) {
      showToast("Please select at least one law article.", "error");
      return;
    }

    els.saveGtBtn.disabled = true;
    try {
      const res = await fetch("/api/ground-truth", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(record),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || res.statusText);
      }
      const result = await res.json();
      await loadSavedGroundTruth();
      const verb = result.status === "updated" ? "Updated" : "Saved";
      showToast(`${verb} in appendix.json (${result.total} total)`, "success");

      // Prepare cleanly for next annotation if this was a newly created entry
      if (result.status === "created") {
        resetDraft();
      } else {
        state.editingSavedId = null;
        els.editModeBanner.hidden = true;
        els.saveGtBtn.textContent = "Save Ground Truth to appendix.json";
      }
    } catch (err) {
      showToast(`Save failed: ${err.message}`, "error");
    } finally {
      els.saveGtBtn.disabled = false;
    }
  }

  async function loadRecordIntoEditor(queryId) {
    const rec = state.savedRecords.find((r) => String(r.query_id) === String(queryId));
    if (!rec) return;
    state.editingSavedId = rec.query_id;
    els.queryIdInput.value = rec.query_id;
    els.queryInput.value = rec.query;
    els.editingIdLabel.textContent = rec.query_id;
    els.editModeBanner.hidden = false;
    els.saveGtBtn.textContent = "Update Entry in appendix.json";

    state.selectedArticles = (rec.judgments || []).map((j) => {
      // Infer document_id prefix if possible
      let inferredDoc = "";
      let inferredNum = "";
      const aid = j.article_id;
      if (aid.startsWith("core-")) {
        const lastDash = aid.lastIndexOf("-");
        if (lastDash > 0) {
          inferredDoc = aid.slice(0, lastDash);
          inferredNum = aid.slice(lastDash + 1);
        }
      } else if (aid.includes("-article-")) {
        const [did, num] = aid.split("-article-");
        inferredDoc = did;
        inferredNum = num;
      }
      const book = state.booksById.get(inferredDoc);
      return {
        article_id: aid,
        relevance: j.relevance,
        document_id: inferredDoc,
        book_title: book ? book.title : "",
        article_number: inferredNum,
      };
    });

    switchSidebarTab("editor");
    syncSelectionUI();
    showToast(`Loaded ${rec.query_id} for editing`);
  }

  async function deleteSavedRecord(queryId) {
    if (!confirm(`Delete ground truth entry ${queryId} from appendix.json?`)) return;
    try {
      const res = await fetch(`/api/ground-truth/${encodeURIComponent(queryId)}`, {
        method: "DELETE",
      });
      if (!res.ok) throw new Error(res.statusText);
      if (state.editingSavedId === queryId) {
        resetDraft();
      }
      await loadSavedGroundTruth();
      showToast(`Deleted ${queryId}`);
    } catch (err) {
      showToast(`Delete failed: ${err.message}`, "error");
    }
  }

  async function openArticlePreviewModal(articleId) {
    try {
      const article = await apiGet(`/api/articles/${encodeURIComponent(articleId)}`);
      els.modalArticleId.textContent = article.article_id;
      els.modalArticleTitle.textContent = `${article.title} — មាត្រា ${article.article_number || ""}`;
      els.modalArticleMeta.textContent = [article.chapter_title, article.section_title].filter(Boolean).join(" › ");
      els.modalArticleText.textContent = article.text;
      els.articleModal.hidden = false;
    } catch (err) {
      showToast(`Could not load article ${articleId}: ${err.message}`, "error");
    }
  }

  // ==================== EVENT LISTENERS ====================
  els.brandHomeBtn.addEventListener("click", () => {
    switchView("books");
  });

  els.backToBooksBtn.addEventListener("click", () => {
    switchView("books");
  });

  els.searchBackBtn.addEventListener("click", () => {
    switchView("books");
  });

  els.globalSearchForm.addEventListener("submit", (e) => {
    e.preventDefault();
    state.globalQuery = els.globalSearchInput.value;
    runGlobalSearch(1);
  });

  els.bookFilterInput.addEventListener("input", (e) => {
    state.bookQuery = e.target.value;
    renderBooks();
  });

  els.bookCategorySelect.addEventListener("change", (e) => {
    state.bookCategory = e.target.value;
    renderBooks();
  });

  els.bookScopeTabs.addEventListener("click", (e) => {
    const btn = e.target.closest(".seg-btn");
    if (!btn) return;
    state.bookScope = btn.dataset.scope;
    els.bookScopeTabs.querySelectorAll(".seg-btn").forEach((b) => b.classList.toggle("active", b === btn));
    renderBooks();
  });

  els.booksGrid.addEventListener("click", (e) => {
    const card = e.target.closest(".book-card");
    if (!card) return;
    openBook(card.dataset.docId);
  });

  els.articleFilterInput.addEventListener("input", (e) => {
    state.articleFilter = e.target.value;
    state.articlePage = 1;
    clearTimeout(articleSearchTimer);
    articleSearchTimer = setTimeout(() => fetchBookArticles(), 180);
  });

  els.chapterSelect.addEventListener("change", (e) => {
    state.articleChapter = e.target.value;
    state.articlePage = 1;
    fetchBookArticles();
  });

  els.selectedOnlyToggle.addEventListener("change", (e) => {
    state.selectedOnly = e.target.checked;
    renderArticlesList();
  });

  // Delegated clicks inside main pane (article buttons, pagination, inline book links)
  els.mainPane.addEventListener("click", (e) => {
    const toggleBtn = e.target.closest('[data-action="toggle-article"]');
    if (toggleBtn) {
      toggleArticleSelection({
        article_id: toggleBtn.dataset.articleId,
        document_id: toggleBtn.dataset.docId,
        book_title: toggleBtn.dataset.bookTitle,
        article_number: toggleBtn.dataset.articleNumber,
      });
      return;
    }

    const qScoreBtn = e.target.closest('[data-action="quick-score"]');
    if (qScoreBtn) {
      setArticleScore(qScoreBtn.dataset.articleId, qScoreBtn.dataset.score);
      // Sync numeric input in sidebar too
      const input = els.selectedList.querySelector(
        `input[data-article-id="${cssEscape(qScoreBtn.dataset.articleId)}"]`
      );
      if (input) input.value = qScoreBtn.dataset.score;
      return;
    }

    const inlineBook = e.target.closest(".open-book-inline-btn");
    if (inlineBook) {
      openBook(inlineBook.dataset.docId);
      return;
    }

    const pageBtn = e.target.closest("[data-page-nav]");
    if (pageBtn && !pageBtn.disabled) {
      const nextPage = parseInt(pageBtn.dataset.page, 10);
      if (pageBtn.dataset.pageNav === "book") {
        state.articlePage = nextPage;
        fetchBookArticles();
        els.mainPane.scrollTop = 0;
      } else if (pageBtn.dataset.pageNav === "search") {
        runGlobalSearch(nextPage);
      }
    }
  });

  // Sidebar toggle & tabs
  els.toggleGtSidebarBtn.addEventListener("click", () => setSidebarOpen(!state.sidebarOpen));
  els.closeGtSidebarBtn.addEventListener("click", () => setSidebarOpen(false));
  if (els.sidebarBackdrop) {
    els.sidebarBackdrop.addEventListener("click", () => setSidebarOpen(false));
  }
  els.tabEditorBtn.addEventListener("click", () => switchSidebarTab("editor"));
  els.tabSavedBtn.addEventListener("click", () => switchSidebarTab("saved"));

  // Editor inputs
  els.queryIdInput.addEventListener("input", updateJsonPreview);
  els.queryInput.addEventListener("input", updateJsonPreview);

  els.generateIdBtn.addEventListener("click", () => {
    els.queryIdInput.value = generateQueryId();
    updateJsonPreview();
  });

  els.sortSelectedBtn.addEventListener("click", () => {
    state.selectedArticles.sort((a, b) => Number(b.relevance) - Number(a.relevance));
    syncSelectionUI();
  });

  els.clearSelectedBtn.addEventListener("click", () => {
    if (state.selectedArticles.length === 0) return;
    state.selectedArticles = [];
    syncSelectionUI();
    showToast("Cleared selected articles");
  });

  els.selectedList.addEventListener("input", (e) => {
    const scoreInput = e.target.closest('[data-action="score-input"]');
    if (scoreInput) {
      setArticleScore(scoreInput.dataset.articleId, scoreInput.value);
    }
  });

  els.selectedList.addEventListener("click", (e) => {
    const removeBtn = e.target.closest('[data-action="remove-selected"]');
    if (removeBtn) {
      const aid = removeBtn.dataset.articleId;
      state.selectedArticles = state.selectedArticles.filter((x) => x.article_id !== aid);
      syncSelectionUI();
      return;
    }
    const previewBtn = e.target.closest('[data-action="preview-article"]');
    if (previewBtn) {
      openArticlePreviewModal(previewBtn.dataset.articleId);
    }
  });

  els.savedList.addEventListener("click", (e) => {
    const editBtn = e.target.closest('[data-action="edit-saved"]');
    if (editBtn) {
      loadRecordIntoEditor(editBtn.dataset.queryId);
      return;
    }
    const delBtn = e.target.closest('[data-action="delete-saved"]');
    if (delBtn) {
      deleteSavedRecord(delBtn.dataset.queryId);
    }
  });

  els.saveGtBtn.addEventListener("click", saveGroundTruth);
  els.newGtBtn.addEventListener("click", () => {
    resetDraft();
    showToast("Started a new ground truth entry");
  });
  els.cancelEditBtn.addEventListener("click", () => {
    resetDraft();
    showToast("Cancelled editing");
  });

  // Modal close
  els.modalCloseBtn.addEventListener("click", () => {
    els.articleModal.hidden = true;
  });
  els.articleModal.addEventListener("click", (e) => {
    if (e.target === els.articleModal) {
      els.articleModal.hidden = true;
    }
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      if (!els.articleModal.hidden) {
        els.articleModal.hidden = true;
      } else if (state.sidebarOpen && window.innerWidth <= 900) {
        setSidebarOpen(false);
      }
      return;
    }
    // Cross-OS shortcuts: Cmd on macOS, Ctrl on Windows/Linux
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      els.globalSearchInput.focus();
      els.globalSearchInput.select();
    } else if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "s" && state.sidebarOpen) {
      e.preventDefault();
      saveGroundTruth();
    }
  });

  // ==================== INIT ====================
  setSidebarOpen(false);
  resetDraft();
  loadBooks();
  loadSavedGroundTruth();
})();
