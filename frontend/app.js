// ====== State & Config ======
const DEFAULT_API = 'http://127.0.0.1:8000';
const state = {
  mode: localStorage.getItem('rag_mode') || 'mock',
  apiUrl: localStorage.getItem('rag_api') || DEFAULT_API,
  convos: JSON.parse(localStorage.getItem('rag_convos') || '[]'),
  active: 0
};

// ====== DOM Elements ======
const messagesEl = document.getElementById('messages');
const inputEl = document.getElementById('input');
const sendBtn = document.getElementById('sendBtn');
const fileUpload = document.getElementById('fileUpload');
const sourcesPanel = document.getElementById('sourcesPanel');

const clearBtn = document.getElementById('clearAll');
const settingsBtn = document.getElementById('settingsBtn');
const newConvBtn = document.getElementById('newConv');
const mockToggleBtn = document.getElementById('mockToggle');
const downloadBtn = document.getElementById('downloadBtn');
const loadSampleBtn = document.getElementById('loadSample');
const settingsModal = document.getElementById('settings');
const saveSettingsBtn = document.getElementById('saveSettings');
const cancelSettingsBtn = document.getElementById('cancelSettings');
const apiUrlInput = document.getElementById('apiUrl');
const maxChunksInput = document.getElementById('maxChunks');

// ====== Helpers ======
function saveState() {
  localStorage.setItem('rag_mode', state.mode);
  localStorage.setItem('rag_api', state.apiUrl);
  localStorage.setItem('rag_convos', JSON.stringify(state.convos));
}

function escapeHtml(str) {
  if (!str) return '';
  return str.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/'/g,'&#39;').replace(/"/g,'&quot;');
}

function logError(err) {
  console.error('[RAG Chatbot] Error:', err);
}

// ====== Messaging ======
async function sendMessage() {
  const text = inputEl.value.trim();
  if (!text && !fileUpload.files.length) return;

  const conv = state.convos[state.active] || (state.convos.push({id:Date.now(), messages:[]}), state.convos[state.active]);
  if(text) conv.messages.push({role:'user', text, ts:Date.now()});
  inputEl.value = '';

  const placeholder = {role:'bot', text:'…thinking', ts:Date.now(), sources:[]};
  conv.messages.push(placeholder);
  renderMessages();

  try {
    let result;

    if(fileUpload.files.length) {
      const form = new FormData();
      form.append('file', fileUpload.files[0]);

      console.log('[RAG Chatbot] Uploading file...');
      const uploadRes = await fetch(`${state.apiUrl}/upload`, { method:'POST', body: form });

      if(!uploadRes.ok){
        const errText = await uploadRes.text();
        throw new Error(`Upload failed: ${errText}`);
      }

      console.log('[RAG Chatbot] File uploaded successfully.');
      if(text){
        result = await fetchAnswer(text);
      } else {
        result = {answer:'File uploaded successfully', sources:[]};
      }
    } else {
      result = await fetchAnswer(text);
    }

    conv.messages = conv.messages.filter(m => m !== placeholder);
    conv.messages.push({
      role:'bot',
      text: result.answer || 'No answer',
      ts:Date.now(),
      sources: result.sources || []
    });

  } catch(err) {
    logError(err);
    conv.messages = conv.messages.filter(m => m !== placeholder);

    let fallback = state.mode === 'mock' ? 'This is a mock response. Backend might be down.' : 'Error: ' + err.message;

    conv.messages.push({
      role: 'bot',
      text: fallback,
      ts: Date.now(),
      sources: []
    });
  }

  renderMessages();
  saveState();
  fileUpload.value = '';
}

async function fetchAnswer(query) {
  if(state.mode === 'mock') {
    console.log('[RAG Chatbot] Using mock mode for query:', query);
    return {answer: 'Mock answer: ' + query, sources: []};
  }

  console.log('[RAG Chatbot] Fetching answer from backend...');
  try {
    const payload = {query, max_chunks: parseInt(maxChunksInput.value || 5)};
    const res = await fetch(`${state.apiUrl}/ask`, {
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify(payload)
    });

    if(!res.ok) throw new Error(await res.text());
    const data = await res.json();
    console.log('[RAG Chatbot] Backend response:', data);
    return data;

  } catch(err) {
    logError(err);
    throw err;
  }
}

// ====== Messages Rendering ======
function renderMessages() {
  messagesEl.innerHTML = '';
  const conv = state.convos[state.active];
  if(!conv) return;

  conv.messages.forEach(m => {
    const el = document.createElement('div');
    el.className = 'msg ' + (m.role === 'user' ? 'user' : 'bot');
    el.innerHTML = `<div>${escapeHtml(m.text).replace(/\n/g,'<br>')}</div>`;
    messagesEl.appendChild(el);
  });

  messagesEl.scrollTop = messagesEl.scrollHeight;
}

// ====== Button Event Listeners ======
sendBtn.addEventListener('click', sendMessage);
inputEl.addEventListener('keydown', e => { if(e.ctrlKey && e.key==='Enter') sendMessage(); });

clearBtn.addEventListener('click', () => {
  if(confirm('Clear all conversations?')) {
    state.convos = [];
    state.active = 0;
    saveState();
    renderMessages();
  }
});

settingsBtn.addEventListener('click', () => {
  apiUrlInput.value = state.apiUrl;
  maxChunksInput.value = 5;
  settingsModal.showModal();
});

cancelSettingsBtn.addEventListener('click', () => settingsModal.close());

saveSettingsBtn.addEventListener('click', () => {
  state.apiUrl = apiUrlInput.value || DEFAULT_API;
  saveState();
  settingsModal.close();
  console.log('[RAG Chatbot] Settings saved:', state.apiUrl);
});

newConvBtn.addEventListener('click', () => {
  state.convos.push({id: Date.now(), messages: []});
  state.active = state.convos.length - 1;
  saveState();
  renderMessages();
});

mockToggleBtn.addEventListener('click', () => {
  state.mode = state.mode === 'mock' ? 'real' : 'mock';
  localStorage.setItem('rag_mode', state.mode);
  mockToggleBtn.textContent = state.mode === 'mock' ? 'Use Real API' : 'Use Mock';
  console.log('[RAG Chatbot] Mode switched to', state.mode);
});

downloadBtn.addEventListener('click', () => {
  const conv = state.convos[state.active];
  if(!conv) return;
  const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(conv, null, 2));
  const dlAnchor = document.createElement('a');
  dlAnchor.setAttribute("href", dataStr);
  dlAnchor.setAttribute("download", "conversation.json");
  dlAnchor.click();
});

loadSampleBtn.addEventListener('click', () => {
  const sample = {id: Date.now(), messages: [{role:'user', text:'Sample question', ts:Date.now()}, {role:'bot', text:'Sample answer', ts:Date.now()}]};
  state.convos.push(sample);
  state.active = state.convos.length - 1;
  saveState();
  renderMessages();
});

// ====== Init ======
if(!state.convos.length) state.convos.push({id: Date.now(), messages: []});
renderMessages();
console.log('JS loaded! All buttons active.');
