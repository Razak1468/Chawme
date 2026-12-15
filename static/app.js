const form = document.getElementById('chat-form');
const input = document.getElementById('message');
const send = document.getElementById('send');
const conversation = document.getElementById('conversation');
const intro = document.getElementById('intro');

function addMessage(role, text, sources = []) {
  const row = document.createElement('div');
  row.className = `message ${role}`;
  const avatar = document.createElement('div');
  avatar.className = 'avatar';
  avatar.textContent = role === 'user' ? 'You' : '✦';
  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.textContent = text;
  row.append(avatar, bubble);
  if (sources.length) {
    const box = document.createElement('div'); box.className = 'sources';
    const title = document.createElement('div'); title.className = 'sources-title'; title.textContent = 'Web sources';
    const list = document.createElement('div'); list.className = 'source-list';
    sources.forEach(source => {
      try {
        const url = new URL(source.url);
        if (!['http:', 'https:'].includes(url.protocol)) return;
        const link = document.createElement('a'); link.className = 'source-link';
        link.href = url.href; link.target = '_blank'; link.rel = 'noopener noreferrer';
        link.textContent = source.title || url.hostname; link.title = source.url;
        list.append(link);
      } catch (_) {}
    });
    if (list.children.length) { box.append(title, list); bubble.append(box); }
  }
  conversation.append(row);
  row.scrollIntoView({behavior:'smooth', block:'start'});
  return row;
}

async function ask(question) {
  intro.style.display = 'none';
  addMessage('user', question);
  const pending = addMessage('assistant', 'Searching the web and preparing an answer…');
  pending.querySelector('.bubble').classList.add('typing');
  send.disabled = true;
  try {
    const response = await fetch('/api/chat', {
      method: 'POST', headers: {'Content-Type':'application/json'},
      body: JSON.stringify({message: question})
    });
    const data = await response.json();
    pending.remove();
    if (!response.ok) addMessage('assistant error', data.error || 'Something went wrong.');
    else addMessage('assistant', data.answer, data.sources || []);
  } catch (error) {
    pending.remove();
    addMessage('assistant error', 'Could not reach the local app server. Make sure it is running and try again.');
  } finally {
    send.disabled = false; input.focus();
  }
}

form.addEventListener('submit', event => {
  event.preventDefault(); const question = input.value.trim();
  if (!question || send.disabled) return;
  input.value = ''; input.style.height = 'auto'; ask(question);
});
input.addEventListener('keydown', event => {
  if (event.key === 'Enter' && !event.shiftKey) { event.preventDefault(); form.requestSubmit(); }
});
input.addEventListener('input', () => { input.style.height = 'auto'; input.style.height = `${Math.min(input.scrollHeight,180)}px`; });
document.querySelectorAll('.suggestion').forEach(button => button.addEventListener('click', () => ask(button.textContent)));
