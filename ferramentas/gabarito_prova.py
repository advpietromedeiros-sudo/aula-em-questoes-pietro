# Gera a página pública do GABARITO COMENTADO de uma prova (publicar só DEPOIS da aplicação).
# Pedido do titular, 30/11/2026: "QUANDO EU DER O OK VOCÊ GERAR O LINK NO GITHUB DO COMENTÁRIO" e "PODE PUBLICAR".
# Entrada: fontes/gabaritos/<nome>.json (fora de fontes/*.json, que o montar.py lê) (versões, questões, gabarito, comentários). Saída: gabaritos/<nome>.html (arquivo único).
# Uso: python -X utf8 -I ferramentas/gabarito_prova.py fontes/gabaritos/gabarito-penal-av2-noite.json
import html, json, pathlib, re, sys

ARQ = pathlib.Path(sys.argv[1]); RAIZ = pathlib.Path(__file__).resolve().parents[1]
D = json.loads(ARQ.read_text(encoding="utf-8"))
SAIDA = RAIZ / "gabaritos" / (ARQ.stem + ".html"); SAIDA.parent.mkdir(exist_ok=True)
e = html.escape

for v in D["versoes"]:
    for q in v["questoes"]:
        assert set(q["alt"]) == set("ABCDE") and q["gab"] in "ABCDE"
        assert set(q["erradas"]) == set("ABCDE") - {q["gab"]}


def negrito_leis(t):
    """Põe em negrito as referências legais e as súmulas (texto justificado e pontos principais em negrito, §G6.6)."""
    t = e(t)
    t = re.sub(r"((?:arts?\.|art\.) [\dº]+(?:[\w,º§ \-\"&;.]*?)(?=[;:.)]| e |$))", r"<b>\1</b>", t)
    t = re.sub(r"(Súmula \d+ d[oa] (?:STJ|STF))", r"<b>\1</b>", t)
    return t


def versao_html(v):
    out = [f'<section class="versao" id="{v["id"]}" hidden>']
    out.append(f'<div class="cartao"><h2>{e(v["nome"])} · suas respostas</h2>'
               '<p class="dica">Toque na letra que você marcou em cada questão e depois em <b>Conferir</b>.</p><div class="grade">')
    for i, q in enumerate(v["questoes"], 1):
        bts = "".join(f'<button type="button" class="op" data-q="{i}" data-l="{L}" aria-label="Questão {i}, letra {L}">{L}</button>' for L in "ABCDE")
        out.append(f'<div class="linha"><span class="num">{i:02d}</span>{bts}</div>')
    out.append('</div><button type="button" class="conferir">Conferir</button><p class="placar" aria-live="polite"></p></div>')
    for i, q in enumerate(v["questoes"], 1):
        alts = "".join(f'<li data-l="{L}" class="{"certa" if L == q["gab"] else ""}"><b>{L})</b> {e(q["alt"][L])}</li>' for L in "ABCDE")
        errs = "".join(f'<li><b>{L})</b> {negrito_leis(q["erradas"][L])}</li>' for L in "ABCDE" if L != q["gab"])
        out.append(f'''<article class="q" id="{v["id"]}-q{i}">
<h3>Questão {i:02d} <span class="tema">{e(q["tema"])}</span></h3>
<p class="enun">{e(q["enunciado"])}</p>
<ol class="alts" data-q="{i}">{alts}</ol>
<p class="gab">Gabarito: <b>letra {q["gab"]}</b></p>
<details open><summary>Comentário</summary><p>{negrito_leis(q["comentario"])}</p></details>
<details><summary>Por que as outras alternativas estão erradas</summary><ul class="errs">{errs}</ul></details>
<p class="base"><b>Base legal:</b> {negrito_leis(q["base"])}</p>
</article>''')
    out.append("</section>")
    return "\n".join(out)


gabs = {v["id"]: [q["gab"] for q in v["questoes"]] for v in D["versoes"]}
escolha = "".join(f'<button type="button" class="ver" data-v="{v["id"]}"><b>{e(v["nome"])}</b><span>{e(v["pista"])}</span></button>' for v in D["versoes"])

PAG = f'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(D["titulo"])} · gabarito comentado</title>
<style>
:root{{--fundo:#f6f4ef;--cartao:#fff;--texto:#1d232a;--suave:#5b6570;--linha:#d9d4c8;--acento:#7a1f2b;--certo:#1b6e3a;--certo-f:#e5f3ea;--erro:#a3261b;--erro-f:#fbe7e4}}
@media (prefers-color-scheme:dark){{:root{{--fundo:#14171b;--cartao:#1d2227;--texto:#e9ecef;--suave:#a8b0b8;--linha:#343b42;--acento:#e08a95;--certo:#6fd394;--certo-f:#17321f;--erro:#ff8f84;--erro-f:#3a1d1a}}}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--fundo);color:var(--texto);font:17px/1.6 Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}}
main{{max-width:860px;margin:0 auto;padding:16px}} header{{padding:22px 16px 6px;text-align:center}}
h1{{font-family:"Cormorant Garamond",Georgia,serif;font-size:clamp(26px,5vw,38px);margin:0;color:var(--acento)}}
header p{{margin:6px 0 0;color:var(--suave)}}
p,li{{text-align:justify;hyphens:auto}}
.escolha{{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));margin:18px 0}}
.ver{{display:flex;flex-direction:column;gap:4px;text-align:left;padding:16px;border:2px solid var(--linha);border-radius:14px;background:var(--cartao);color:var(--texto);font:inherit;cursor:pointer;min-height:44px}}
.ver b{{font-size:20px;color:var(--acento)}} .ver span{{color:var(--suave);font-size:15px}} .ver.ativa{{border-color:var(--acento)}}
.cartao,.q{{background:var(--cartao);border:1px solid var(--linha);border-radius:14px;padding:16px 18px;margin:14px 0}}
h2{{margin:0 0 4px;font-size:20px}} h3{{margin:0 0 8px;font-size:19px;color:var(--acento)}} .tema{{display:block;font-size:14px;color:var(--suave);font-weight:400}}
.dica{{margin:0 0 10px;color:var(--suave)}} .grade{{display:grid;gap:8px}} .linha{{display:flex;gap:6px;align-items:center;flex-wrap:wrap}}
.num{{width:34px;font-weight:700}} .op{{width:44px;height:44px;border-radius:10px;border:1px solid var(--linha);background:var(--fundo);color:var(--texto);font-family:inherit;font-weight:600;font-size:17px;line-height:1;cursor:pointer}}
.op.sel{{background:var(--acento);color:#fff;border-color:var(--acento)}} .op.ok{{background:var(--certo);color:#fff;border-color:var(--certo)}} .op.no{{background:var(--erro);color:#fff;border-color:var(--erro)}}
.conferir{{margin-top:12px;min-height:44px;padding:10px 22px;border:0;border-radius:10px;background:var(--acento);color:#fff;font-family:inherit;font-weight:600;font-size:17px;cursor:pointer}}
.placar{{font-size:19px;font-weight:700;margin:10px 0 0;text-align:left}}
.alts{{list-style:none;padding:0;margin:10px 0}} .alts li{{padding:8px 10px;border-radius:10px;margin:4px 0;border:1px solid transparent}}
.alts li.certa{{background:var(--certo-f);border-color:var(--certo)}} .alts li.marcou-errado{{background:var(--erro-f);border-color:var(--erro)}}
.gab{{font-size:18px;margin:8px 0}} .gab b{{color:var(--certo)}}
details{{margin:8px 0}} summary{{cursor:pointer;font-weight:700;min-height:32px}} .errs{{padding-left:18px}} .base{{color:var(--suave);font-size:15px}}
footer{{text-align:center;color:var(--suave);font-size:14px;padding:20px 16px 40px}}
@media print{{.escolha,.cartao{{display:none}} .versao{{display:block!important}} details{{display:block}} details>*{{display:block}}}}
</style></head><body>
<header><h1>{e(D["titulo"])}</h1><p>{e(D["subtitulo"])} · Prof. Pietro Medeiros</p></header>
<main>
<p><b>Qual é a sua versão?</b> As duas versões têm as mesmas questões, em ordem diferente e com outros nomes. Veja de quem fala a <b>questão 1</b> da sua prova:</p>
<div class="escolha">{escolha}</div>
{"".join(versao_html(v) for v in D["versoes"])}
</main>
<footer>{e(D["fontes"])}<br>Material educacional: não substitui a análise do caso concreto.</footer>
<script>
var GAB = {json.dumps(gabs)}, atual = null, marc = {{}};
function abrir(v) {{
  atual = v; marc = {{}};
  document.querySelectorAll('.versao').forEach(function (s) {{ s.hidden = s.id !== v; }});
  document.querySelectorAll('.ver').forEach(function (b) {{ b.classList.toggle('ativa', b.dataset.v === v); }});
  try {{ localStorage.setItem('gabarito-penal-av2-noite_versao', v); }} catch (e) {{}}
}}
document.querySelectorAll('.ver').forEach(function (b) {{ b.addEventListener('click', function () {{ abrir(b.dataset.v); document.getElementById(b.dataset.v).scrollIntoView({{behavior: 'smooth'}}); }}); }});
document.querySelectorAll('.op').forEach(function (b) {{
  b.addEventListener('click', function () {{
    var s = b.closest('.versao'), q = b.dataset.q; marc[q] = b.dataset.l;
    s.querySelectorAll('.op[data-q="' + q + '"]').forEach(function (x) {{ x.classList.remove('sel', 'ok', 'no'); x.classList.toggle('sel', x === b); }});
  }});
}});
document.querySelectorAll('.conferir').forEach(function (b) {{
  b.addEventListener('click', function () {{
    var s = b.closest('.versao'), g = GAB[s.id], ac = 0, n = g.length;
    s.querySelectorAll('.alts li').forEach(function (li) {{ li.classList.remove('marcou-errado'); }});
    for (var i = 1; i <= n; i++) {{
      var m = marc[i], c = g[i - 1];
      s.querySelectorAll('.op[data-q="' + i + '"]').forEach(function (x) {{ x.classList.remove('sel', 'ok', 'no'); if (x.dataset.l === c) x.classList.add('ok'); else if (x.dataset.l === m) x.classList.add('no'); }});
      if (m === c) ac++; else if (m) {{ var li = s.querySelector('.alts[data-q="' + i + '"] li[data-l="' + m + '"]'); if (li) li.classList.add('marcou-errado'); }}
    }}
    s.querySelector('.placar').textContent = 'Você acertou ' + ac + ' de ' + n + ' (' + (ac * 10 / n).toFixed(1).replace('.', ',') + ' de 10,0).';
  }});
}});
(function () {{ var v = null; try {{ v = localStorage.getItem('gabarito-penal-av2-noite_versao'); }} catch (e) {{}} if (v && GAB[v]) abrir(v); }})();
</script>
</body></html>
'''
SAIDA.write_text(PAG, encoding="utf-8", newline="\n")
print("ok", SAIDA, round(len(PAG.encode()) / 1024, 1), "KB")
