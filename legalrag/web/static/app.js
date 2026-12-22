(() => {
  const $ = (selector) => document.querySelector(selector);
  const sessionsKey = 'legalrag_chat_sessions_v1';
  const activeSessionKey = 'legalrag_active_chat';
  const stored = (key) => {
    try { return localStorage.getItem(key); } catch { return null; }
  };
  const readSessions = () => {
    try {
      const sessions = JSON.parse(stored(sessionsKey));
      return Array.isArray(sessions) ? sessions : [];
    } catch { return []; }
  };
  const activeSession = (sessions) => {
    const requested = new URLSearchParams(location.search).get('session');
    const remembered = stored(activeSessionKey);
    return sessions.find((session) => session.id === requested)
      || sessions.find((session) => session.id === remembered) || sessions[0];
  };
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
  function withSession(href, sessionId) {
    const url = new URL(href, location.href);
    url.searchParams.set('session', sessionId);
    return url.pathname + url.search;
  }
  const sourceCard = (item, showFullArticle = false, sessionId = null) => {
    const card = node('article', 'source-card');
    card.append(node('span', 'eyebrow', 'ប្រភពយោង'), node('h3', '', `${item.title}${item.article_number ? ` · មាត្រា ${item.article_number}` : ''}`));
    const actions = node('div', 'source-actions');
    if (item.document_id && item.article_number) {
      const href = articleUrl(item);
      actions.append(link('អានមាត្រា →', sessionId ? withSession(href, sessionId) : href));
    }
    const url = sourceUrl(item);
    if (url) actions.append(link('↗ បើកប្រភពដើម', url, true));
    card.append(actions);
    if (showFullArticle) {
      if (item.article_id) card.append(node('code', 'hint', item.article_id));
      card.append(node('p', 'legal-text', item.article_text?.trim() || 'មិនមានអត្ថបទមាត្រាពេញសម្រាប់លទ្ធផលនេះទេ។'));
    } else if (item.matched_chunks?.[0]?.text || item.article_text) {
      card.append(node('p', 'legal-text excerpt', item.matched_chunks?.[0]?.text || item.article_text));
    }
    return card;
  };
  async function postResponse(path, body) {
    const response = await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    if (!response.ok) {
      const data = await response.json().catch(() => null);
      const error = new Error(data?.error?.message || `HTTP ${response.status}`);
      error.code = data?.error?.code;
      throw error;
    }
    return response;
  }
  async function post(path, body) { return (await postResponse(path, body)).json(); }

  async function streamSummary(question, onClaim) {
    const response = await postResponse('/web/summarize/stream', { query: question, top_k: 5 });
    const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
    let buffer = '';
    try {
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        const lines = (buffer + value).split('\n');
        buffer = lines.pop();
        for (const line of lines) {
          if (!line) continue;
          const event = JSON.parse(line);
          if (event.type === 'claim') onClaim(event.text);
          if (event.type === 'done') return event.result;
          if (event.type === 'error') {
            const error = new Error(event.code);
            error.code = event.code;
            throw error;
          }
        }
      }
      throw new Error('Summary stream ended before completion');
    } finally {
      await reader.cancel().catch(() => {});
    }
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
    const fresh = () => ({ id: crypto.randomUUID(), title: 'កិច្ចសន្ទនាថ្មី', messages: [], createdAt: Date.now(), updatedAt: Date.now() });
    let sessions = readSessions();
    const url = new URL(location.href), q = url.searchParams.get('q');
    const createNew = url.searchParams.get('new') === '1';
    if (!sessions.length || createNew) sessions.unshift(fresh());
    let activeId = createNew ? sessions[0].id : activeSession(sessions).id;
    let pending = null;
    const input = $('#question'), form = $('#chat-form'), status = $('#chat-status'), preview = $('#chat-preview');
    const current = () => sessions.find((s) => s.id === activeId);
    const save = () => { try { localStorage.setItem(sessionsKey, JSON.stringify(sessions)); } catch { /* storage may be disabled */ } };
    const scroll = () => { $('#chat-scroll').scrollTop = $('#chat-scroll').scrollHeight; };
    const seconds = (ms, completed = false) => `${completed ? (ms / 1000).toFixed(1) : Math.floor(ms / 1000)} វិនាទី`;
    const isVisible = () => pending?.sessionId === activeId && current().messages.includes(pending.message);

    function updatePreview() {
      const text = isVisible() ? pending.text : '';
      preview.hidden = !text;
      preview.querySelector('.message-text').textContent = text;
    }

    preview.className = 'message assistant';
    const previewBody = node('div', 'message-body');
    previewBody.append(node('strong', 'message-author', 'ធីតា · ជំនួយការច្បាប់'), node('div', 'legal-text message-text'));
    preview.append(node('div', 'avatar', '⚖'), previewBody);

    function showPending() {
      updatePreview();
      if (!isVisible()) return;
      const label = node('p', 'loading', 'ធីតាកំពុងស្វែងរក និងវិភាគច្បាប់… ');
      const timer = node('span', 'response-timer', seconds(performance.now() - pending.startedAt));
      timer.setAttribute('aria-hidden', 'true');
      label.append(timer);
      status.replaceChildren(label);
    }
    function render() {
      const sidebar = $('#sessions'), messages = $('#messages');
      try { localStorage.setItem(activeSessionKey, activeId); } catch { /* storage may be disabled */ }
      sidebar.replaceChildren(); messages.replaceChildren();
      sessions.forEach((session) => {
        const row = node('div', `session-row${session.id === activeId ? ' active' : ''}`);
        const choose = node('button', 'session-select', session.title);
        choose.type = 'button';
        choose.addEventListener('click', () => { activeId = session.id; status.replaceChildren(); $('#sidebar').classList.remove('open'); render(); });
        const remove = node('button', 'icon-button', '×'); remove.type = 'button'; remove.setAttribute('aria-label', 'លុបកិច្ចសន្ទនា');
        remove.addEventListener('click', () => {
          sessions = sessions.filter((s) => s.id !== session.id);
          if (!sessions.length) sessions = [fresh()];
          if (activeId === session.id) { activeId = sessions[0].id; status.replaceChildren(); }
          save(); render();
        });
        row.append(choose, remove); sidebar.append(row);
      });
      const session = current();
      $('#chat-empty').hidden = session.messages.length > 0;
      session.messages.forEach((message) => {
        const wrap = node('div', `message ${message.role}`);
        if (message.role === 'assistant') wrap.append(node('div', 'avatar', '⚖'));
        const body = node('div', 'message-body');
        if (message.role === 'assistant') body.append(node('strong', 'message-author', 'ធីតា · ជំនួយការច្បាប់'));
        if (message.role === 'assistant' && Number.isFinite(message.responseMs)) {
          body.append(node('span', 'response-timer response-duration', `ឆ្លើយតបក្នុង ${seconds(message.responseMs, true)}`));
        }
        body.append(node('div', 'legal-text message-text', message.content));
        if (message.role === 'assistant' && message.sources?.length) {
          const details = node('details', 'citations');
          details.append(node('summary', '', `ប្រភពយោង (${message.sources.length})`));
          message.sources.forEach((source) => details.append(sourceCard(source, false, session.id)));
          body.append(details);
        }
        if (message.role === 'assistant') {
          const copy = node('button', 'text-button', 'ចម្លង'); copy.type = 'button';
          copy.addEventListener('click', async () => { try { await navigator.clipboard.writeText(message.content); copy.textContent = 'បានចម្លង'; } catch {} });
          body.append(copy);
        }
        wrap.append(body); messages.append(wrap);
      });
      showPending(); scroll();
    }
    async function send(question, message = null) {
      if (pending || !question.trim()) return;
      question = question.trim();
      const session = current(), sessionId = session.id;
      if (!message) {
        message = { id: crypto.randomUUID(), role: 'user', content: question, createdAt: Date.now() };
        session.messages.push(message);
        if (session.messages.length === 1) session.title = question.slice(0, 36) + (question.length > 36 ? '…' : '');
        session.updatedAt = Date.now(); save(); input.value = ''; render();
      }
      const startedAt = performance.now();
      pending = { sessionId, message, startedAt, text: '' };
      $('#send-chat').disabled = true;
      showPending(); scroll();
      const interval = setInterval(() => {
        const timer = status.querySelector('.response-timer');
        if (timer) timer.textContent = seconds(performance.now() - startedAt);
      }, 250);
      try {
        const result = await streamSummary(question, (claim) => {
          pending.text = [pending.text, claim].filter(Boolean).join(' ');
          if (isVisible()) { updatePreview(); scroll(); }
        });
        pending = null;
        const target = sessions.find((s) => s.id === sessionId);
        if (target?.messages.includes(message)) {
          target.messages.push({
            id: crypto.randomUUID(), role: 'assistant',
            content: result.summary || 'មិនមានប្រភពច្បាប់គ្រប់គ្រាន់សម្រាប់សំណួរនេះទេ។ សូមសាកល្បងប្រើពាក្យគន្លឹះផ្សេងទៀត។',
            sources: result.sources, hasSufficientEvidence: result.has_sufficient_evidence,
            responseMs: performance.now() - startedAt, createdAt: Date.now(),
          });
          target.updatedAt = Date.now(); save();
          if (activeId === sessionId) { status.replaceChildren(); render(); }
        }
      } catch (error) {
        pending = null;
        if (!sessions.includes(session) || !session.messages.includes(message)) return;
        if (error.code === 'QUERY_TOO_LONG') {
          session.messages = session.messages.filter((entry) => entry !== message);
          if (!session.messages.length) session.title = 'កិច្ចសន្ទនាថ្មី';
          save(); render();
          if (activeId === sessionId) {
            if (!input.value) input.value = question;
            status.replaceChildren(node('p', 'error', queryLimitMessage(form)));
          }
          return;
        }
        if (activeId !== sessionId) return;
        const errorMessage = error.code === 'LLM_UNAVAILABLE'
          ? 'មិនអាចបង្កើតចម្លើយបានទេ។ សូមពិនិត្យមើល Ollama។'
          : 'ការតភ្ជាប់ទៅកាន់ម៉ាស៊ីនបម្រើបរាជ័យ។';
        status.replaceChildren(node('p', 'error', errorMessage));
        const retryButton = node('button', 'secondary-button', 'ព្យាយាមម្តងទៀត'); retryButton.type = 'button';
        retryButton.addEventListener('click', () => void send(question, message)); status.append(retryButton);
      } finally { clearInterval(interval); updatePreview(); $('#send-chat').disabled = false; scroll(); }
    }
    form.addEventListener('submit', (event) => { event.preventDefault(); void send(input.value); });
    input.addEventListener('keydown', (event) => { if (event.key === 'Enter' && !event.shiftKey) { event.preventDefault(); form.requestSubmit(); } });
    $('#new-chat').addEventListener('click', () => { sessions.unshift(fresh()); activeId = sessions[0].id; status.replaceChildren(); save(); render(); input.focus(); });
    $('#clear-chat').addEventListener('click', () => { current().messages = []; current().title = 'កិច្ចសន្ទនាថ្មី'; status.replaceChildren(); save(); render(); });
    document.addEventListener('keydown', (event) => { if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') { event.preventDefault(); $('#new-chat').click(); } });
    if (createNew) save();
    render();
    for (const name of ['new', 'session', 'q']) url.searchParams.delete(name);
    if (url.href !== location.href) history.replaceState(null, '', url);
    if (q) void send(q);
  }

  function initArticle() {
    const sessions = readSessions();
    const active = activeSession(sessions);
    for (const session of sessions) {
      const row = node('div', `session-row${session === active ? ' active' : ''}`);
      const item = link(session.title, withSession('/chat', session.id));
      item.className = 'session-select';
      row.append(item); $('#sessions').append(row);
    }
    if (active) {
      document.querySelectorAll('[data-keep-session]').forEach((item) => {
        item.href = withSession(item.href, active.id);
      });
    }
  }

  if ($('#sidebar')) {
    $('#toggle-sidebar').addEventListener('click', () => $('#sidebar').classList.toggle('open'));
    $('#close-sidebar').addEventListener('click', () => $('#sidebar').classList.remove('open'));
  }
  if (document.body.dataset.page === 'search') initSearch();
  if (document.body.dataset.page === 'chat') initChat();
  if (document.body.dataset.page === 'article') initArticle();
})();
