import {RATES, EVENTS, simulate, memoryBytes} from './memory.mjs';

const $ = id => document.getElementById(id);
const number = (value, digits = 3) => new Intl.NumberFormat('uk-UA', {minimumFractionDigits: digits, maximumFractionDigits: digits}).format(value);
const formatBytes = bytes => `${number(bytes / (1024 ** 2), bytes < 10 * 1024 ** 2 ? 3 : 1)} MiB`;
let cursor = 0, timer = null;
let history = simulate();
const zero = {h: [0, 0, 0, 0], retention: [1, 1, 1, 1], retained: [0, 0, 0, 0], written: [0, 0, 0, 0], C: [0, 0, 0, 0], B: [0, 0, 0, 0], y: 0};

EVENTS.forEach((event, index) => {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = `token${event.signal ? ' signal' : ''}`;
  button.textContent = index + 1;
  button.title = event.label;
  button.setAttribute('aria-label', `Крок ${index + 1}: ${event.label}`);
  button.addEventListener('click', () => {stop(); cursor = index + 1; render();});
  $('token-strip').append(button);
});

function stateColor(value) {
  const intensity = Math.min(Math.abs(value) / .8, 1);
  // Sign has a text/numerical counterpart; color is supplementary.
  const base = [29, 49, 68];
  const target = value < 0 ? [172, 94, 53] : [38, 112, 194];
  return `rgb(${base.map((v, i) => Math.round(v + (target[i] - v) * intensity)).join(',')})`;
}
function stop() {
  if (timer !== null) clearInterval(timer);
  timer = null;
  $('play-demo').textContent = 'Відтворити';
  $('play-demo').setAttribute('aria-pressed', 'false');
}
function render() {
  const current = cursor ? history[cursor - 1] : zero;
  $('step-label').textContent = `Крок ${cursor} / ${EVENTS.length}`;
  $('output-value').textContent = number(current.y);
  $('current-delta').textContent = cursor ? number(current.delta) : '—';
  $('current-input').textContent = cursor ? number(current.event.x, 2) : '—';
  $('event-description').textContent = cursor ? `${current.event.label}. ${current.event.signal ? 'Заданий імпульс' : 'Заданий фон'}; ${$('selective-toggle').checked ? 'параметри залежать від типу входу.' : 'параметри постійні.'}` : 'Стан нульовий. Натисніть «Наступний крок».';
  $('prev-step').disabled = cursor === 0;
  $('next-step').disabled = cursor === EVENTS.length;
  $('token-strip').querySelectorAll('button').forEach((button, index) => {
    button.classList.toggle('visited', index < cursor);
    button.classList.toggle('current', index === cursor - 1);
    if (index === cursor - 1) button.setAttribute('aria-current', 'step');
    else button.removeAttribute('aria-current');
  });
  $('state-cells').replaceChildren();
  $('step-table').replaceChildren();
  current.h.forEach((value, i) => {
    const cell = document.createElement('div');
    cell.className = 'state-cell';
    cell.style.backgroundColor = stateColor(value);
    cell.innerHTML = `<b>${number(value)}</b><small>h${['₁', '₂', '₃', '₄'][i]}</small>`;
    $('state-cells').append(cell);
    const row = document.createElement('tr');
    [String(i + 1), current.retention[i], current.B[i], current.C[i], current.retained[i], current.written[i], value].forEach((n, j) => {
      const td = document.createElement(j ? 'td' : 'th');
      if (!j) td.scope = 'row';
      td.textContent = j ? number(n, 4) : n;
      row.append(td);
    });
    $('step-table').append(row);
  });
  $('lab-status').textContent = cursor ? `Крок ${cursor}. ${current.event.label}. Вихід ${number(current.y)}.` : 'Стан скинуто до нуля.';
}
function recompute() {
  stop();
  const scale = Number($('speed-slider').value);
  history = simulate({selective: $('selective-toggle').checked, scale});
  $('speed-value').textContent = `${number(scale, 1)}×`;
  render();
}
$('next-step').addEventListener('click', () => {stop(); cursor = Math.min(cursor + 1, EVENTS.length); render();});
$('prev-step').addEventListener('click', () => {stop(); cursor = Math.max(cursor - 1, 0); render();});
$('reset-demo').addEventListener('click', () => {stop(); cursor = 0; render();});
$('play-demo').addEventListener('click', () => {
  if (timer !== null) {stop(); return;}
  if (cursor === EVENTS.length) cursor = 0;
  $('play-demo').textContent = 'Пауза';
  $('play-demo').setAttribute('aria-pressed', 'true');
  timer = setInterval(() => {
    cursor = Math.min(cursor + 1, EVENTS.length);
    render();
    if (cursor === EVENTS.length) stop();
  }, 1050);
  render();
});
$('selective-toggle').addEventListener('change', recompute);
$('speed-slider').addEventListener('input', recompute);

function renderDecay() {
  const delta = Number($('delta-slider').value);
  $('delta-value').textContent = number(delta, 2);
  $('decay-bars').replaceChildren();
  RATES.forEach((rate, i) => {
    const retention = Math.exp(-rate * delta);
    const row = document.createElement('div');
    row.className = 'decay-row';
    row.innerHTML = `<span>λ = ${number(rate, rate === .15 ? 2 : 1)}</span><div class="decay-track"><span style="width:${100 * retention}%"></span></div><span>${number(100 * retention, 1)}%</span>`;
    row.setAttribute('aria-label', `Компонента ${i + 1}, λ ${rate}: збережено ${number(100 * retention, 1)} відсотка`);
    $('decay-bars').append(row);
  });
}
$('delta-slider').addEventListener('input', renderDecay);

function renderMemory() {
  const length = 2 ** Number($('context-slider').value);
  const stateSize = Number($('state-size').value);
  const bytes = Number($('precision').value);
  const m = memoryBytes({length, stateSize, bytes});
  const mamba = m.ssm + m.conv;
  const maximum = Math.max(mamba, m.kv);
  $('context-value').textContent = new Intl.NumberFormat('uk-UA').format(length);
  $('mamba-bytes').textContent = formatBytes(mamba);
  $('attention-bytes').textContent = formatBytes(m.kv);
  $('mamba-breakdown').textContent = `SSM ${formatBytes(m.ssm)} + згортка ${formatBytes(m.conv)}`;
  $('mamba-memory-bar').style.width = `${100 * mamba / maximum}%`;
  $('attention-memory-bar').style.width = `${100 * m.kv / maximum}%`;
  $('memory-status').textContent = `Обидві смужки мають спільний лінійний масштаб. При L = ${length}, N = ${stateSize} та ${bytes} байтах на число: Mamba ${formatBytes(mamba)}, KV ${formatBytes(m.kv)}. Лише кеші декодування.`;
}
['context-slider', 'state-size', 'precision'].forEach(id => $(id).addEventListener('input', renderMemory));

$('gif-toggle').addEventListener('click', () => {
  const playing = $('gif-toggle').getAttribute('aria-pressed') === 'true';
  $('memory-gif').src = playing ? 'assets/memory-walkthrough-poster.png' : 'assets/memory-walkthrough.gif';
  $('gif-toggle').textContent = playing ? 'Відтворити GIF' : 'Зупинити GIF';
  $('gif-toggle').setAttribute('aria-pressed', String(!playing));
});
document.addEventListener('visibilitychange', () => {if (document.hidden) stop();});
$('print-article').addEventListener('click', () => window.print());
if ('IntersectionObserver' in window) {
  const links = [...document.querySelectorAll('.toc nav a')];
  const observer = new IntersectionObserver(entries => {
    const active = entries.find(entry => entry.isIntersecting);
    if (active) links.forEach(link => link.classList.toggle('active', link.hash === `#${active.target.id}`));
  }, {rootMargin: '-10% 0px -65% 0px'});
  links.forEach(link => observer.observe(document.querySelector(link.hash)));
}
render(); renderDecay(); renderMemory();
