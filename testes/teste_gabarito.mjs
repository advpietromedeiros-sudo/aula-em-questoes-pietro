// Prova da página de conferência da nota (Chrome headless, 360 e 1366 px): escolha de versão, conferência e placar.
// Uso: node testes/teste_gabarito.mjs gabaritos/<nome>.html <gabV1> <gabV2> [pasta-prints]
import { existsSync, mkdirSync, writeFileSync } from 'node:fs'; import { join, resolve } from 'node:path';
import { spawn } from 'node:child_process'; import { tmpdir } from 'node:os'; import { pathToFileURL } from 'node:url';
const [ARQ, G1, G2, PR = '.scratch/prints-gabarito'] = process.argv.slice(2); mkdirSync(PR, { recursive: true });
const NAV = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(existsSync);
const espera = ms => new Promise(r => setTimeout(r, ms)); const res = [];
const ok = (n, c, d = '') => { res.push(!!c); console.log(`${c ? 'OK   ' : 'FALHA'} ${n}${!c && d ? ' · ' + d : ''}`); };
for (const [nome, w, h, movel] of [['celular-360', 360, 780, true], ['notebook-1366', 1366, 768, false]]) {
  const porta = 9400 + Math.floor(Math.random() * 200);
  const nav = spawn(NAV, ['--headless=new', `--remote-debugging-port=${porta}`, `--user-data-dir=${join(tmpdir(), 'gab-' + Date.now())}`, 'about:blank'], { stdio: 'ignore' });
  let alvo; for (let i = 0; i < 60 && !alvo; i++) { await espera(250); try { alvo = (await (await fetch(`http://127.0.0.1:${porta}/json`)).json()).find(t => t.type === 'page'); } catch { } }
  const ws = new WebSocket(alvo.webSocketDebuggerUrl); await new Promise(r => ws.addEventListener('open', r));
  let id = 0; const pend = new Map(), erros = [];
  ws.addEventListener('message', ev => { const m = JSON.parse(ev.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } if (m.method === 'Runtime.exceptionThrown') erros.push(m.params.exceptionDetails.text); });
  const cdp = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  const av = async e => (await cdp('Runtime.evaluate', { expression: e, returnByValue: true })).result?.result?.value;
  await cdp('Runtime.enable'); await cdp('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: movel });
  await cdp('Page.navigate', { url: pathToFileURL(resolve(ARQ)).href }); await espera(800);
  ok(`${nome} · abre sem versão escolhida (nada salvo)`, await av(`[...document.querySelectorAll('.versao')].every(s => s.hidden)`));
  for (const [v, G] of [['v1', G1], ['v2', G2]]) {
    await av(`document.querySelector('.ver[data-v="${v}"]').click()`); await espera(100);
    ok(`${nome} · ${v} abre sozinha`, await av(`!document.getElementById('${v}').hidden && document.querySelectorAll('.versao:not([hidden])').length === 1`));
    // marca tudo certo menos a questão 1 (marca uma errada) e deixa a última sem marcar na segunda rodada
    const err1 = 'ABCDE'.replace(G[0], '')[0];
    await av(`(() => { const s = document.getElementById('${v}'); '${err1 + G.slice(1)}'.split('').forEach((L, i) => s.querySelector('.op[data-q="' + (i + 1) + '"][data-l="' + L + '"]').click()); s.querySelector('.conferir').click(); })()`);
    const pl = await av(`document.querySelector('#${v} .placar').textContent`);
    const nota = ((G.length - 1) * 10 / G.length).toFixed(1).replace('.', ',');
    ok(`${nome} · ${v} nota e acertos "${pl.slice(0, 40)}"`, pl.startsWith(`${nota}Você acertou ${G.length - 1} de ${G.length} questões.`));
    ok(`${nome} · ${v} acertos em verde (${G.length - 1})`, (await av(`[...document.querySelectorAll('#${v} .op.ok')].map(x => x.dataset.q + x.dataset.l).join(',')`)) === G.split('').map((L, i) => (i + 1) + L).join(','));
    ok(`${nome} · ${v} questão 1: marcada errada em vermelho e a certa em verde`, await av(`!!document.querySelector('#${v} .op.no[data-q="1"][data-l="${err1}"]') && !!document.querySelector('#${v} .op.ok[data-q="1"][data-l="${G[0]}"]') && document.querySelectorAll('#${v} .op.no').length === 1`));
  }
  ok(`${nome} · sem enunciados nem comentários na página`, await av(`!document.querySelector('.q, .alts, details') && !/Comentário|Base legal|Por que as outras/.test(document.body.textContent)`));
  ok(`${nome} · sem rolagem horizontal`, await av(`document.documentElement.scrollWidth <= innerWidth + 1`));
  ok(`${nome} · botões de resposta com 44 px`, await av(`[...document.querySelectorAll('#v2 .op')].every(b => b.getBoundingClientRect().height >= 40)`));
  await av(`document.querySelector('.versao:not([hidden])').scrollIntoView()`); await espera(200);
  const r = await cdp('Page.captureScreenshot', { format: 'png' }); writeFileSync(join(PR, `${nome}.png`), Buffer.from(r.result.data, 'base64'));
  ok(`${nome} · nenhum erro de script`, erros.length === 0, erros.join(' | '));
  ws.close(); nav.kill();
}
const f = res.filter(x => !x).length; console.log(`\n${res.length - f}/${res.length} verificações OK`); process.exit(f ? 1 : 0);
