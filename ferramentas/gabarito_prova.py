# Gera a página pública de CONFERÊNCIA DA NOTA de uma prova (publicar só DEPOIS da aplicação).
# Pedido do titular, 30/11/2026: "NO LINK DO GUITHUB A UNICA FUNÇÃO É O ALUNO COLOCAR SEU GABARITO... E DIZER QUANTAS
# QUESTÕES E QUANTO ELE TIROU... NÃO PRECISA DA PROVA COMENTADA". A página não mostra enunciados, comentários nem a
# letra correta de cada questão antes da conferência. Depois de "Ver minha nota" (pedido do titular, 30/11/2026, 09h40):
# acerto em VERDE; erro em VERMELHO, com a letra que deveria ser marcada em VERDE.
# Entrada: fontes/gabaritos/<nome>.json (fora de fontes/*.json, que o montar.py lê), com as versões e seus gabaritos.
# Saída: gabaritos/<nome>.html (arquivo único, sem nada externo).
# Uso: python -X utf8 -I ferramentas/gabarito_prova.py fontes/gabaritos/gabarito-penal-av2-noite.json
import html, json, pathlib, sys

ARQ = pathlib.Path(sys.argv[1]); RAIZ = pathlib.Path(__file__).resolve().parents[1]
D = json.loads(ARQ.read_text(encoding="utf-8"))
SAIDA = RAIZ / "gabaritos" / (ARQ.stem + ".html"); SAIDA.parent.mkdir(exist_ok=True)
PREF = ARQ.stem + "_"
e = html.escape
for v in D["versoes"]:
    assert v["gabarito"] and set(v["gabarito"]) <= set("ABCDE"), v

gabs = {v["id"]: v["gabarito"] for v in D["versoes"]}
# 02/12/2026 (Adm. II, DIR5N): "extras" = quantas questões do FIM do gabarito são extras; a nota (0 a 10) vem só das
# principais, e as extras aparecem à parte, rotuladas E1, E2... Sem o campo, nada muda nas páginas antigas.
EXTRAS = int(D.get("extras", 0))
escolha = "".join(f'<button type="button" class="ver" data-v="{v["id"]}"><b>{e(v["nome"])}</b><span>{e(v["pista"])}</span></button>' for v in D["versoes"])


def rot(v, i):
    n = len(v["gabarito"]) - EXTRAS
    return f"{i:02d}" if i <= n else f"E{i - n}"


def grade(v):
    n = len(v["gabarito"])
    def linhas(de, ate):
        return "".join(
            f'<div class="linha"><span class="num">{rot(v, i)}</span>'
            + "".join(f'<button type="button" class="op" data-q="{i}" data-l="{L}" aria-label="Questão {rot(v, i)}, letra {L}">{L}</button>' for L in "ABCDE")
            + "</div>" for i in range(de, ate + 1))
    # 07/12/2026, 19h28 (pedido do titular): as extras contam e aparecem SEPARADAS, em bloco e placar próprios.
    if EXTRAS:
        np = n - EXTRAS
        corpo = (f'<h3>Questões principais (01 a {np:02d})</h3><div class="grade">{linhas(1, np)}</div>'
                 f'<div class="bloco-extra"><h3>Questões extras (E1 a E{EXTRAS})</h3>'
                 '<p class="dica">Contam à parte: não entram na nota das principais.</p>'
                 f'<div class="grade">{linhas(np + 1, n)}</div></div>')
    else:
        corpo = f'<div class="grade">{linhas(1, n)}</div>'
    return (f'<section class="cartao versao" id="{v["id"]}" hidden><h2>{e(v["nome"])} · suas respostas</h2>'
            '<p class="dica">Toque na letra que você marcou em cada questão e depois em <b>Ver minha nota</b>.</p>'
            f'{corpo}<button type="button" class="conferir">Ver minha nota</button>'
            '<div class="placar" aria-live="polite"></div></section>')


PAG = f'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(D["titulo"])} · confira sua nota</title>
<style>
:root{{--fundo:#f6f4ef;--cartao:#fff;--texto:#1d232a;--suave:#5b6570;--linha:#d9d4c8;--acento:#7a1f2b;--certo:#1b7a3d;--erro:#b3261e}}
@media (prefers-color-scheme:dark){{:root{{--fundo:#14171b;--cartao:#1d2227;--texto:#e9ecef;--suave:#a8b0b8;--linha:#343b42;--acento:#e08a95;--certo:#2e9d57;--erro:#d4453a}}}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--fundo);color:var(--texto);font:17px/1.6 Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}}
main{{max-width:640px;margin:0 auto;padding:16px}} header{{padding:22px 16px 6px;text-align:center}}
h1{{font-family:"Cormorant Garamond",Georgia,serif;font-size:clamp(26px,5vw,36px);margin:0;color:var(--acento)}}
header p{{margin:6px 0 0;color:var(--suave)}} p{{text-align:justify}}
.escolha{{display:grid;gap:12px;margin:16px 0}}
.ver{{display:flex;flex-direction:column;gap:4px;text-align:left;padding:16px;border:2px solid var(--linha);border-radius:14px;background:var(--cartao);color:var(--texto);font:inherit;cursor:pointer;min-height:44px}}
.ver b{{font-size:20px;color:var(--acento)}} .ver span{{color:var(--suave);font-size:15px}} .ver.ativa{{border-color:var(--acento)}}
.cartao{{background:var(--cartao);border:1px solid var(--linha);border-radius:14px;padding:16px 18px;margin:14px 0}}
h2{{margin:0 0 4px;font-size:20px}} .dica{{margin:0 0 12px;color:var(--suave)}}
.grade{{display:grid;gap:8px}} .linha{{display:flex;gap:6px;align-items:center;flex-wrap:wrap}} .num{{width:34px;font-weight:700}}
.op{{width:44px;height:44px;border-radius:10px;border:1px solid var(--linha);background:var(--fundo);color:var(--texto);font-family:inherit;font-weight:600;font-size:17px;cursor:pointer}}
.op.sel{{background:var(--acento);color:#fff;border-color:var(--acento)}}
.op.ok{{background:var(--certo);color:#fff;border-color:var(--certo)}} .op.no{{background:var(--erro);color:#fff;border-color:var(--erro)}}
.legenda{{color:var(--suave);font-size:15px;margin-top:6px}} .legenda b.v{{color:var(--certo)}} .legenda b.r{{color:var(--erro)}}
.conferir{{margin-top:14px;min-height:44px;padding:10px 22px;border:0;border-radius:10px;background:var(--acento);color:#fff;font-family:inherit;font-weight:600;font-size:17px;cursor:pointer}}
.placar{{margin-top:14px;text-align:center}} .placar .nota{{font-size:44px;font-weight:800;color:var(--acento);line-height:1.1}}
.placar .acertos{{font-size:19px;font-weight:700}} .placar .aviso{{color:var(--suave);font-size:15px}}
h3{{margin:12px 0 8px;font-size:17px;color:var(--acento)}} .bloco-extra{{margin-top:16px;padding-top:12px;border-top:2px dashed var(--linha)}}
.placar .rotulo{{color:var(--suave);font-size:15px;font-weight:600;text-transform:uppercase;letter-spacing:.04em}}
.placar-extra{{margin-top:16px;padding-top:12px;border-top:2px dashed var(--linha)}} .placar-extra .nota{{font-size:34px}}
footer{{text-align:center;color:var(--suave);font-size:14px;padding:16px 16px 40px}}
</style></head><body>
<header><h1>{e(D["titulo"])}</h1><p>{e(D["subtitulo"])} · Prof. Pietro Medeiros</p></header>
<main>
<p><b>Qual é a sua versão?</b> As duas versões têm as mesmas questões, em ordem diferente. Veja de quem fala a <b>questão 1</b> da sua prova:</p>
<div class="escolha">{escolha}</div>
{"".join(grade(v) for v in D["versoes"])}
</main>
<footer>A nota mostrada aqui é uma prévia; vale a correção oficial do professor.</footer>
<script>
var EXTRAS = {EXTRAS}, GAB = {json.dumps(gabs)}, marc = {{}};
function abrir(v) {{
  marc = {{}};
  document.querySelectorAll('.versao').forEach(function (s) {{ s.hidden = s.id !== v; s.querySelector('.placar').innerHTML = ''; s.querySelectorAll('.op').forEach(function (x) {{ x.classList.remove('sel', 'ok', 'no'); }}); }});
  document.querySelectorAll('.ver').forEach(function (b) {{ b.classList.toggle('ativa', b.dataset.v === v); }});
  try {{ localStorage.setItem('{PREF}versao', v); }} catch (e) {{}}
}}
document.querySelectorAll('.ver').forEach(function (b) {{ b.addEventListener('click', function () {{ abrir(b.dataset.v); }}); }});
document.querySelectorAll('.op').forEach(function (b) {{
  b.addEventListener('click', function () {{
    var s = b.closest('.versao'), q = b.dataset.q; marc[q] = b.dataset.l;
    s.querySelectorAll('.op[data-q="' + q + '"]').forEach(function (x) {{ x.classList.remove('ok', 'no'); x.classList.toggle('sel', x === b); }});
  }});
}});
document.querySelectorAll('.conferir').forEach(function (b) {{
  b.addEventListener('click', function () {{
    var s = b.closest('.versao'), g = GAB[s.id], n = g.length, ac = 0, br = 0;
    for (var i = 1; i <= n; i++) {{
      if (!marc[i]) br++; else if (marc[i] === g[i - 1]) ac++;
      s.querySelectorAll('.op[data-q="' + i + '"]').forEach(function (x) {{ x.classList.remove('sel', 'ok', 'no'); if (x.dataset.l === g[i - 1]) x.classList.add('ok'); else if (x.dataset.l === marc[i]) x.classList.add('no'); }});
    }}
    var np = n - EXTRAS, acp = 0, acx = 0;
    for (var k = 1; k <= n; k++) {{ if (marc[k] && marc[k] === g[k - 1]) {{ if (k <= np) acp++; else acx++; }} }}
    var nota = (acp * 10 / np).toFixed(1).replace('.', ',');
    s.querySelector('.placar').innerHTML = (EXTRAS ? '<div class="rotulo">Questões principais</div>' : '')
      + '<div class="nota">' + nota + '</div><div class="acertos">Você acertou ' + acp + ' de ' + np + ' questões.</div>'
      + (EXTRAS ? '<div class="placar-extra"><div class="rotulo">Questões extras (contam separado)</div><div class="nota">' + acx + ' de ' + EXTRAS + '</div><div class="acertos">Você acertou ' + acx + (acx === 1 ? ' questão extra' : ' questões extras') + '.</div></div>' : '')
      + '<div class="legenda"><b class="v">Verde</b>: a letra certa · <b class="r">vermelho</b>: a letra que você marcou e errou.</div>'
      + (br ? '<div class="aviso">' + br + (br > 1 ? ' questões ficaram' : ' questão ficou') + ' sem resposta marcada aqui.</div>' : '');
  }});
}});
(function () {{ var v = null; try {{ v = localStorage.getItem('{PREF}versao'); }} catch (e) {{}} if (v && GAB[v]) abrir(v); }})();
</script>
</body></html>
'''
SAIDA.write_text(PAG, encoding="utf-8", newline="\n")
print("ok", SAIDA, round(len(PAG.encode()) / 1024, 1), "KB")
