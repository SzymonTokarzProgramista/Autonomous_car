const API = (p) => `http://localhost:5000${p}`;

async function j(res) { if (!res.ok) throw new Error(await res.text()); return res.json(); }

async function fetchStatus() {
  const data = await j(fetch(API('/drive/status')));
  document.getElementById('status').textContent = JSON.stringify(data, null, 2);
  const s = document.getElementById('speed');
  s.value = data.speed ?? 0;
  document.getElementById('speed-val').textContent = `${Math.round((data.speed ?? 0) * 100)}%`;
}

async function fetchWaypoints() {
  const { items } = await j(fetch(API('/waypoints')));
  const ul = document.getElementById('wp-list');
  ul.innerHTML = '';
  items.forEach((w) => {
    const li = document.createElement('li');
    li.innerHTML = `<div><strong>${w.name}</strong> <code>x=${w.x}, y=${w.y}</code></div>`;
    const btn = document.createElement('button');
    btn.textContent = 'Usuń';
    btn.onclick = async () => { await j(fetch(API(`/waypoints/${w.id}`), { method: 'DELETE' })); fetchWaypoints(); };
    li.appendChild(btn);
    ul.appendChild(li);
  });
}

// Sterowanie
async function start(mode) { await j(fetch(API('/drive/start'), { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ mode }) })); fetchStatus(); }
async function stop() { await j(fetch(API('/drive/stop'), { method: 'POST' })); fetchStatus(); }
async function setSpeed(v) { await j(fetch(API('/drive/set-speed'), { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ speed: v }) })); fetchStatus(); }
async function startRoute() {
  const { items } = await j(fetch(API('/waypoints')));
  const ids = items.map((w) => w.id);
  await j(fetch(API('/drive/route'), { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ waypointIds: ids }) }));
  fetchStatus();
}

// UI bindings
window.addEventListener('DOMContentLoaded', () => {
  document.getElementById('start-manual').onclick = () => start('manual');
  document.getElementById('start-auto').onclick = () => start('autonomous');
  document.getElementById('stop').onclick = () => stop();
  document.getElementById('start-route').onclick = () => startRoute();
  const speed = document.getElementById('speed');
  speed.addEventListener('input', (e) => {
    const v = Number(e.target.value);
    document.getElementById('speed-val').textContent = `${Math.round(v * 100)}%`;
  });
  speed.addEventListener('change', (e) => setSpeed(Number(e.target.value)));

  fetchStatus();
  fetchWaypoints();
  setInterval(fetchStatus, 1500);
});