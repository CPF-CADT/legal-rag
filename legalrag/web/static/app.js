(() => {
  const $ = (selector) => document.querySelector(selector);
  const node = (tag, className, content) => {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (content != null) el.textContent = content;
    return el;
  };
  const sourceUrl = (item) => {
    try {
      const url = new URL(item.pdf_url || item.source_url);
      return ['http:', 'https:'].includes(url.protocol) ? url.href : null;
    } catch { return null; }
  };
  const articleUrl = (item) => `/articles/${encodeURIComponent(item.document_id)}/${encodeURIComponent(item.article_number)}`;
  const link = (label, href, external = false) => {
    const el = node('a', '', label);
    el.href = href;
    if (external) { el.target = '_blank'; el.rel = 'noopener noreferrer'; }
    return el;
  };
  const sourceCard = (item, showFullArticle = false) => {
    const card = node('article', 'source-card');
    card.append(node('span', 'eyebrow', 'ប្រភពយោង'), node('h3', '', `${item.title}${item.article_number ? ` · មាត្រា ${item.article_number}` : ''}`));
    const actions = node('div', 'source-actions');
    if (item.document_id && item.article_number) actions.append(link('អានមាត្រា →', articleUrl(item)));
    const url = sourceUrl(item);
    if (url) actions.append(link('↗ បើកប្រភពដើម', url, true));
    card.append(actions);
    if (showFullArticle) {
      card.append(node('p', 'legal-text', item.article_text?.trim() || 'មិនមានអត្ថបទមាត្រាពេញសម្រាប់លទ្ធផលនេះទេ។'));
    } else if (item.matched_chunks?.[0]?.text || item.article_text) {
      card.append(node('p', 'legal-text excerpt', item.matched_chunks?.[0]?.text || item.article_text));
    }
    return card;
  };
  async function post(path, body) {
    const response = await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    if (!response.ok) {
      const data = await response.json().catch(() => null);
      const error = new Error(data?.error?.message || `HTTP ${response.status}`);
      error.code = data?.error?.code;
      throw error;
    }
    return response.json();
  }
  const queryLimitMessage = (form) => `សំណួរវែងពេក។ សូមកាត់ឱ្យនៅត្រឹម ${form.dataset.queryTokenLimit} ថូខិន ឬតិចជាងនេះ។`;

  function initSearch() {
    const form = $('#search-form'), query = $('#query'), status = $('#search-status'), list = $('#results-list');
    const params = new URLSearchParams(location.search);
    for (const key of ['q', 'title', 'chapter', 'article']) {
      const input = key === 'q' ? query : $(`#${key}`);
      input.value = params.get(key) || '';
    }
    fetch('/web/filters').then((r) => r.ok ? r.json() : null).then((options) => {
      if (!options) return;
      for (const [key, values] of [['title', options.titles], ['chapter', options.chapters], ['article', options.articles]]) {
        const datalist = $(`#${key}-options`);
        values.forEach((value) => { const option = node('option'); option.value = value; datalist.append(option); });
      }
    }).catch(() => {});
    let loading = false;
    async function run() {
      if (loading || !query.value.trim()) return;
      loading = true;
      $('#search-button').disabled = true;
      const q = query.value.trim();
      const filters = { title: $('#title').value.trim() || null, chapter_number: $('#chapter').value.trim() || null, article_number: $('#article').value.trim() || null };
      $('#results-title').textContent = q;
      status.hidden = false;
      status.textContent = 'កំពុងស្វែងរក…';
      list.replaceChildren();
      $('#result-count').textContent = '';
      try {
        const data = await post('/web/search', { query: q, top_k: 20, filters });
        const url = new URL(location.href);
        for (const [key, value] of Object.entries({ q, title: filters.title, chapter: filters.chapter_number, article: filters.article_number })) {
          if (value) url.searchParams.set(key, value); else url.searchParams.delete(key);
        }
        history.replaceState(null, '', url);
        status.hidden = data.items.length > 0;
        if (!data.items.length) status.textContent = 'រកមិនឃើញលទ្ធផល។ សូមសាកល្បងពាក្យគន្លឹះ ឬតម្រងផ្សេងទៀត។';
        $('#result-count').textContent = `${data.count} លទ្ធផល (ច្រើនបំផុត ២០)`;
        data.items.forEach((item) => list.append(sourceCard(item, true)));
      } catch (error) {
        status.hidden = false;
        status.textContent = error.code === 'QUERY_TOO_LONG'
          ? queryLimitMessage(form) : 'មិនអាចស្វែងរកបានទេ។ សូមព្យាយាមម្តងទៀត។';
      }
      finally { loading = false; $('#search-button').disabled = false; }
    }
    form.addEventListener('submit', (event) => { event.preventDefault(); void run(); });
    if (query.value.trim()) void run();
  }

  function initChat() {
    const key = 'legalrag_chat_sessions_v1';
    const fresh = () => ({ id: crypto.randomUUID(), title: 'កិច្ចសន្ទនាថ្មី', messages: [], createdAt: Date.now(), updatedAt: Date.now() });
    let sessions;
    try { sessions = JSON.parse(localStorage.getItem(key)); } catch { sessions = null; }
    if (!Array.isArray(sessions) || !sessions.length) sessions = [fresh()];
    let activeId = sessions[0].id, loading = false;
    const input = $('#question'), form = $('#chat-form'), status = $('#chat-status');
    const current = () => sessions.find((s) => s.id === activeId);
    const save = () => { try { localStorage.setItem(key, JSON.stringify(sessions)); } catch { /* storage may be disabled */ } };
    const scroll = () => { $('#chat-scroll').scrollTop = $('#chat-scroll').scrollHeight; };
    function render() {
      const sidebar = $('#sessions'), messages = $('#messages');
      sidebar.replaceChildren(); messages.replaceChildren();
      sessions.forEach((session) => {
        const row = node('div', `session-row${session.id === activeId ? ' active' : ''}`);
        const choose = node('button', 'session-select', session.title);
        choose.type = 'button';
        choose.addEventListener('click', () => { activeId = session.id; status.replaceChildren(); $('#sidebar').classList.remove('open'); render(); });
        const remove = node('button', 'icon-button', '×'); remove.type = 'button'; remove.setAttribute('aria-label', 'លុបកិច្ចសន្ទនា');
        remove.addEventListener('click', () => { sessions = sessions.filter((s) => s.id !== session.id); if (!sessions.length) sessions = [fresh()]; if (activeId === session.id) activeId = sessions[0].id; save(); render(); });
        row.append(choose, remove); sidebar.append(row);
      });
      const session = current();
      $('#chat-empty').hidden = session.messages.length > 0;
      session.messages.forEach((message) => {
        const wrap = node('div', `message ${message.role}`);
        if (message.role === 'assistant') wrap.append(node('div', 'avatar', '⚖'));
        const body = node('div', 'message-body');
        if (message.role === 'assistant') body.append(node('strong', 'message-author', 'ធីតា · ជំនួយការច្បាប់'));
        body.append(node('div', 'legal-text message-text', message.content));
        if (message.role === 'assistant' && message.sources?.length) {
          const details = node('details', 'citations'); details.open = true;
          details.append(node('summary', '', `ប្រភពយោង (${message.sources.length})`));
          message.sources.forEach((source) => details.append(sourceCard(source)));
          body.append(details);
        }
        if (message.role === 'assistant') {
          const copy = node('button', 'text-button', 'ចម្លង'); copy.type = 'button';
          copy.addEventListener('click', async () => { try { await navigator.clipboard.writeText(message.content); copy.textContent = 'បានចម្លង'; } catch {} });
          body.append(copy);
        }
        wrap.append(body); messages.append(wrap);
      });
      scroll();
    }
    async function send(question, message = null) {
      if (loading || !question.trim()) return;
      question = question.trim();
      const session = current(), sessionId = session.id;
      if (!message) {
        message = { id: crypto.randomUUID(), role: 'user', content: question, createdAt: Date.now() };
        session.messages.push(message);
        if (session.messages.length === 1) session.title = question.slice(0, 36) + (question.length > 36 ? '…' : '');
        session.updatedAt = Date.now(); save(); input.value = ''; render();
      }
      loading = true; $('#send-chat').disabled = true;
      status.replaceChildren(node('p', 'loading', 'ធីតាកំពុងស្វែងរក និងវិភាគច្បាប់…')); scroll();
      try {
        const result = await post('/web/summarize', { query: question, top_k: 5 });
        const target = sessions.find((s) => s.id === sessionId);
        if (target) {
          target.messages.push({ id: crypto.randomUUID(), role: 'assistant', content: result.summary || 'មិនមានប្រភពច្បាប់គ្រប់គ្រាន់សម្រាប់សំណួរនេះទេ។ សូមសាកល្បងប្រើពាក្យគន្លឹះផ្សេងទៀត។', sources: result.sources, hasSufficientEvidence: result.has_sufficient_evidence, createdAt: Date.now() });
          target.updatedAt = Date.now(); save();
        }
        status.replaceChildren(); render();
      } catch (error) {
        if (error.code === 'QUERY_TOO_LONG') {
          if (session.messages.includes(message)) {
            session.messages = session.messages.filter((entry) => entry !== message);
            if (!session.messages.length) session.title = 'កិច្ចសន្ទនាថ្មី';
            save(); render();
          }
          if (activeId === sessionId) {
            if (!input.value) input.value = question;
            status.replaceChildren(node('p', 'error', queryLimitMessage(form)));
          }
          return;
        }
        status.replaceChildren(node('p', 'error', 'ការតភ្ជាប់ទៅកាន់ម៉ាស៊ីនបម្រើបរាជ័យ។'));
        const retryButton = node('button', 'secondary-button', 'ព្យាយាមម្តងទៀត'); retryButton.type = 'button';
        retryButton.addEventListener('click', () => void send(question, message)); status.append(retryButton);
      } finally { loading = false; $('#send-chat').disabled = false; scroll(); }
    }
    form.addEventListener('submit', (event) => { event.preventDefault(); void send(input.value); });
    input.addEventListener('keydown', (event) => { if (event.key === 'Enter' && !event.shiftKey) { event.preventDefault(); form.requestSubmit(); } });
    $('#new-chat').addEventListener('click', () => { sessions.unshift(fresh()); activeId = sessions[0].id; status.replaceChildren(); save(); render(); input.focus(); });
    $('#clear-chat').addEventListener('click', () => { current().messages = []; current().title = 'កិច្ចសន្ទនាថ្មី'; status.replaceChildren(); save(); render(); });
    $('#toggle-sidebar').addEventListener('click', () => $('#sidebar').classList.toggle('open'));
    $('#close-sidebar').addEventListener('click', () => $('#sidebar').classList.remove('open'));
    document.addEventListener('keydown', (event) => { if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') { event.preventDefault(); $('#new-chat').click(); } });
    render();
    const url = new URL(location.href), q = url.searchParams.get('q');
    if (q) { url.searchParams.delete('q'); history.replaceState(null, '', url); void send(q); }
  }

  if (document.body.dataset.page === 'search') initSearch();
  if (document.body.dataset.page === 'chat') initChat();
})();
