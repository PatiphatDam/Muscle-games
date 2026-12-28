// Records the real games being played by a drawn hand, for the how-to-play card (games/howto/*.webp).
// usage: npx vite --port 5175, then: node record.mjs <balloon|memory|conveyor|diameter> <empty folder>; then clips.py
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';
import { join } from 'node:path';

const [GAME, DIR] = process.argv.slice(2);
const BASE = `http://localhost:${process.env.MG_PORT || 5175}`;
const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = 9700 + ['balloon', 'memory', 'conveyor', 'diameter'].indexOf(GAME);
const profile = join(process.env.TEMP || '.', 'mg-play-' + Date.now());
mkdirSync(profile, { recursive: true });
const chrome = spawn(CHROME, [`--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`, '--headless=new', '--force-device-scale-factor=1.5', '--window-size=390,960', '--no-first-run', 'about:blank'], { stdio: 'ignore' });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let target;
for (let i = 0; i < 50 && !target; i++) {
  await sleep(200);
  try { target = (await (await fetch(`http://127.0.0.1:${PORT}/json`)).json()).find((t) => t.type === 'page'); } catch {}
}
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((r) => (ws.onopen = r));
let id = 0; const pending = new Map(); const posts = []; const errors = [];
ws.onmessage = (e) => {
  const m = JSON.parse(e.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
  if (m.method === 'Network.responseReceived' && /game-runs/.test(m.params.response.url)) posts.push(m.params.response.status);
  if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description?.slice(0, 200));
  if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') errors.push(m.params.entry.text.slice(0, 200));
};
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async (expression) => {
  const m = await send('Runtime.evaluate', { expression, awaitPromise: true, userGesture: true, returnByValue: true });
  if (m.result?.exceptionDetails) throw new Error(JSON.stringify(m.result.exceptionDetails).slice(0, 500));
  return m.result?.result?.value;
};

await send('Page.enable'); await send('Network.enable'); await send('Runtime.enable'); await send('Log.enable');
const fs = await import('node:fs'); const OUT = `${DIR}/${GAME}`; fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT, { recursive: true });
const frames = []; let n = 0;
const old = ws.onmessage;
ws.onmessage = (e) => { old(e); const m = JSON.parse(e.data); if (m.method === 'Page.screencastFrame') { const f = String(n++).padStart(4, '0') + '.jpg'; fs.writeFileSync(`${OUT}/${f}`, Buffer.from(m.params.data, 'base64')); frames.push([f, m.params.metadata.timestamp * 1000]); send('Page.screencastFrameAck', { sessionId: m.params.sessionId }); } };
const HELP = `
 window.sleep = (ms) => new Promise((r) => setTimeout(r, ms)); window.marks = [];
 const PARTS = ['.mg-balloon-game__clue', '.mg-sky', '.mg-cork', '.mg-factory', '.mg-zp__clue', '.mg-zp__stage'];
 window.mark = (k) => marks.push([k, Date.now(), Object.fromEntries(PARTS.filter((q) => document.querySelector(q)).map((q) => [q, rect(q)]))]);
 window.rect = (sel) => { const r = document.querySelector(sel).getBoundingClientRect(); return [r.x, r.y, r.width, r.height].map(Math.round); };
 window.fib = (el) => el[Object.keys(el).find((k) => k.startsWith('__reactFiber'))];
 window.up = (el, p) => { for (let f = fib(el); f; f = f.return) if (f.memoizedProps && p(f.memoizedProps)) return f.memoizedProps; };
 const h = document.createElement('div'); h.id = 'hand';
 h.innerHTML = '<svg width="54" height="62" viewBox="0 0 54 62"><path d="M17 5c4 0 6 3 6 6v18l2-1c3-2 7-1 8 2 4-1 7 1 8 4 4 0 7 2 7 7v6c0 8-5 13-12 13H26c-5 0-8-3-10-6L5 38c-2-4 2-8 6-5l1 1V11c0-3 1-6 5-6z" fill="#fff6ee" stroke="#a81f28" stroke-width="3" stroke-linejoin="round"/><path d="M25 29v8M33 30v7M41 34v5" stroke="#a81f28" stroke-width="2.4" stroke-linecap="round"/></svg>';
 h.style.cssText = 'position:fixed;left:0;top:0;z-index:99999;pointer-events:none;transition:translate .5s cubic-bezier(.3,.8,.4,1),scale .12s;translate:300px 900px;filter:drop-shadow(0 3px 3px #0007);transform-origin:17px 6px';
 document.body.append(h);
 window.hand = async (el, dy = .5) => { const r = el.getBoundingClientRect(); h.style.translate = (r.x + r.width / 2 - 17) + 'px ' + (r.y + r.height * dy - 4) + 'px'; await sleep(520); };
 window.follow = async (el, ms, dy = .4) => { const t = performance.now(); while (performance.now() - t < ms) { const r = el.getBoundingClientRect(); h.style.translate = (r.x + r.width / 2 - 17) + 'px ' + (r.y + r.height * dy - 4) + 'px'; await sleep(40); } };
 window.press = async () => { h.style.scale = '.8'; await sleep(130); h.style.scale = '1'; };
 window.away = () => { h.style.translate = '330px 900px'; };
 window.pd = (el) => el.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, cancelable: true }));
`;
const PLAY = {
  balloon: ['balloon-pop', '', `
    const seen = {};
    // an ice orb in the second round and a fire orb in the third, whatever the dice say
    let qs; for (let f = fib(document.querySelector('.mg-sky')); f && !qs; f = f.return) for (let h = f.memoizedState; h && !qs; h = h.next) if (Array.isArray(h.memoizedState?.[0]) && h.memoizedState[0][0]?.options) qs = h.memoizedState[0];
    qs.forEach((q, k) => { q.special = { 1: 'ice', 2: 'bomb' }[k] ?? null; });
    for (let round = 0; round < 10 && !document.querySelector('.mg-result'); round++) {
      await sleep(1700);
      const bs = [...document.querySelectorAll('.mg-rider:not(:disabled)')]; if (!bs.length) break;
      const q = up(bs[0], (p) => p.q && p.q.answer).q;
      const right = bs.find((x) => x.querySelector('.mg-rider__banner').textContent === q.answer);
      const left = marks.filter((m) => /start/.test(m[0]));
      if (q.special && !seen[q.special]) { const fl = document.querySelector('.mg-flyer'); const box = document.querySelector('.mg-sky').getBoundingClientRect();
        for (let k = 0; k < 90; k++) { const r = fl.getBoundingClientRect(), x = r.x + r.width / 2 - box.x; if (x > 70 && x < box.width - 70) break; await sleep(80); }
        if (fl.isConnected) { mark(q.special + ' start'); await follow(fl, 650); pd(fl); await press(); away(); seen[q.special] = 1; await sleep(q.special === 'ice' ? 4600 : 2600); mark(q.special + ' end'); } }
      const atp = document.querySelector('.mg-gauge__atp:not(:disabled)');
      if (atp && !seen.atp) {
        // low enough for the picture, which is cut at the bottom of the sky where the bar is
        while (right.querySelector('.mg-rider__balloon').getBoundingClientRect().top < document.querySelector('.mg-sky').getBoundingClientRect().top + 165) await sleep(60);
        mark('atp start'); await hand(atp); await sleep(250); await press(); atp.click(); away(); seen.atp = 1; await sleep(3600); mark('atp end'); }
      if (!right.isConnected || right.disabled) continue;
      while (right.querySelector('.mg-rider__balloon').getBoundingClientRect().top < document.querySelector('.mg-sky').getBoundingClientRect().top + 10) await sleep(60);
      mark('tap' + round + ' start'); await sleep(700); await follow(right, 700); pd(right); await press(); away(); await sleep(1100); mark('tap' + round + ' end');
      if (seen.atp && seen.ice && seen.bomb) break;
    }
    return { clue: rect('.mg-balloon-game__clue'), sky: rect('.mg-sky'), seen };`, '.mg-balloon-game__clue'],
  memory: ['group-sort', 'memory', `
    const { STAGES } = await import('/src/muscle-games/games/sort/data.js'); const facts = STAGES[0].facts;
    const pics = [...document.querySelectorAll('.mg-pcard--pic')], txt = [...document.querySelectorAll('.mg-pcard--text')];
    const idOf = (p) => STAGES[0].groups.find((g) => g.label === p.querySelector('.mg-pcard__caption').textContent).id; const ans = (t) => facts.find((f) => f.text === t.textContent).answer;
    await sleep(500); const T = txt[2], P = pics.find((p) => idOf(p) === ans(T)); // the first row of facts is in the picture
    mark('pic start'); await sleep(400); await hand(P); await press(); P.click(); await sleep(1100); mark('pic end');
    mark('fact start'); await sleep(200); await hand(T); await press(); T.click(); await sleep(250); away(); await sleep(1700); mark('fact end');
    const T2 = txt[1], P2 = pics.find((p) => p !== P && idOf(p) !== ans(T2)) ?? pics.find((p) => idOf(p) !== ans(T2)); mark('wrong start'); await hand(P2); await press(); P2.click(); await sleep(250); await hand(T2); await press(); T2.click(); await sleep(1500); mark('wrong end');
    return { frame: rect('.mg-cork'), all: rect('.mg-memory') };`, '.mg-memory'],
  conveyor: ['group-sort', 'conveyor', `
    const lead = () => document.querySelector('.mg-crate--lead'), f = document.querySelector('.mg-factory').getBoundingClientRect();
    const till = async (p) => { for (let k = 0; k < 300; k++) { const r = lead()?.getBoundingClientRect(); if (r && r.x + r.width / 2 > f.x + f.width * p) return; await sleep(40); } };
    const bin = () => document.querySelector('[data-drop="bin-' + fib(lead()).memoizedProps.children.props.card.answer + '"]');
    await till(.33); mark('read start'); await follow(lead(), 1500, .75); mark('read end');
    mark('press start'); const b = bin(); await hand(b); await press(); b.click(); await sleep(300); away(); await sleep(1500); mark('press end');
    await till(.72); mark('fall start'); await sleep(2900); mark('fall end');
    return { factory: rect('.mg-factory'), panel: rect('.mg-panel'), all: rect('.mg-conveyor') };`, '.mg-conveyor'],
  diameter: ['diameter', '', `
    for (let k = 0; k < 40 && !document.querySelector('.mg-zp__piece'); k++) await sleep(100);
    const tap = (el) => { for (const t of ['pointerdown', 'pointerup']) el.dispatchEvent(new PointerEvent(t, { bubbles: true, isPrimary: true, pointerId: 1 })); el.click(); };
    const st = document.querySelector('.mg-zp__stage'); const clue = document.querySelector('.mg-zp__clue');
    await sleep(500); mark('clue start'); await hand(clue, .75); await sleep(1700); mark('clue end');
    const drag = async (id, fx, fy, end) => { const el = document.querySelector('.mg-zp__piece[data-piece="' + id + '"]'); await hand(el); await press(); const a = el.getBoundingClientRect(), b = st.getBoundingClientRect(); const x0 = a.x + a.width / 2, y0 = a.y + a.height / 2, x1 = b.x + b.width * fx, y1 = b.y + b.height * fy; const H = document.querySelector('#hand'); const o = { bubbles: true, cancelable: true, isPrimary: true, pointerId: 1 };
      el.dispatchEvent(new PointerEvent('pointerdown', { ...o, clientX: x0, clientY: y0 })); H.style.transition = 'none';
      for (let i = 1; i <= 24; i++) { const k = i / 24, e = k * k * (3 - 2 * k), x = x0 + (x1 - x0) * e, y = y0 + (y1 - y0) * e; for (const t of [el, window]) { t.dispatchEvent(new PointerEvent('pointermove', { ...o, clientX: x, clientY: y })); if (t === el) break; } H.style.translate = (x - 17) + 'px ' + (y - 4) + 'px'; await sleep(38); }
      await sleep(200); el.dispatchEvent(new PointerEvent('pointerup', { ...o, clientX: x1, clientY: y1 })); H.style.transition = ''; await sleep(200); away(); await sleep(1500); };
    mark('drag start'); await drag('biceps', .42, .5); mark('drag end');
    const d = [...document.querySelectorAll('.mg-zp__piece')].find((p) => /decoy/.test(p.dataset.piece)); mark('wrong start'); await drag(d.dataset.piece, .5, .5); mark('wrong end');
    return { clue: rect('.mg-zp__clue'), stage: rect('.mg-zp__stage'), tray: rect('.mg-zp__tray'), placed: document.querySelectorAll('.mg-zp__part.mg-on').length };`, '.mg-zp__clue'],
}[GAME];
await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 960, deviceScaleFactor: 0, mobile: true });
// no how-to-play card in the recordings
await send('Page.addScriptToEvaluateOnNewDocument', { source: `for (const k of ['balloon-pop', 'group-sort:memory', 'group-sort:conveyor', 'diameter']) localStorage.setItem('muscle-games:howto:guest:' + k, '1');` });
await send('Page.navigate', { url: `${BASE}/games/${PLAY[0]}` });
for (let i = 0; i < 80; i++) { await sleep(60); if (await ev(`!!document.querySelector('.mg-game-stage')`)) break; }
if (PLAY[1]) { await sleep(400); await ev(`document.querySelector('.mg-mode--${PLAY[1]}').click()`); await sleep(400); }
for (let i = 0; i < 80 && (await ev(`!document.querySelector('.mg-game-stage .mg-frame, .mg-game-stage .mg-zp') || !!document.querySelector('.mg-waiting')`)); i++) await sleep(60);
await ev(HELP + `; for (const e of document.querySelectorAll('body *')) if (['sticky', 'fixed'].includes(getComputedStyle(e).position) && e.id !== 'hand' && !e.closest('.mg-root')) e.style.position = 'static'; scrollTo(0, document.querySelector('${PLAY[3]}').getBoundingClientRect().top + scrollY - 8); 1`);
await send('Page.startScreencast', { format: 'jpeg', quality: 88, everyNthFrame: 1 });
let out; try { out = await ev(`(async () => { ${PLAY[2]} })()`); } catch (e) { out = { error: e.message }; }
const marks = await ev('marks'); await send('Page.stopScreencast');
fs.writeFileSync(`${OUT}/log.json`, JSON.stringify({ frames, marks, out }));
console.log(GAME, n, JSON.stringify(out), JSON.stringify(marks.map((m) => m[0])), JSON.stringify(errors)); ws.close(); chrome.kill(); process.exit(0);
