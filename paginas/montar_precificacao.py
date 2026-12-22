# Gera precificacao-2027.html: simulador de preço com a CBS de 2027.
# O dono responde o que vende (serviço, aluguel de máquina ou equipamento, mercadoria), o regime (Simples, Presumido,
# Real, não sei), o preço de hoje e o que o cliente empresa faz com a compra; a página mostra só o caso dele.
# Pele e cabeçalho: os de montar_paginas.py (404 e política), como a escala-6x1.html.
# Uso: python3 paginas/montar_precificacao.py
#
# Histórico
#   17/12/2026  4 cenários (serviço e locação); mercadoria no mesmo dia ("faltou falar de produto").
#   18/12/2026  Revisor de regras e revisor de UX independentes, pedidos pelo Cyr. Decisões do Cyr no seletor:
#               ICMS de 2027 com a CBS e o IBS na base, como a SEF/MG (Consulta 020/2026, 10/02/2026);
#               PIS/Cofins de hoje sem o ISS na base (STF, Tema 118, 21/10/2026); página com perguntas e um cartão só.
#               Segunda rodada: Simples sem campos; nota explicada em partes que somam; abatimento dito em reais;
#               barra fixa no celular; duas colunas no computador; uso da compra em quatro respostas
#               (revende/fabrica, usa no trabalho, escritório, só consumidor), porque prestador de serviço não abate
#               ICMS e o aluguel de máquina dá crédito de PIS/Cofins ao Real mesmo no escritório.
#
# Regra da conta
#   Quem vende mantém o que sobra hoje depois de ISS ou ICMS e PIS/Cofins (líquido L).
#   Hoje: PIS/Cofins (3,65% Presumido cumulativo; 9,25% Real) sobre o preço sem ISS (Tema 118) e sem ICMS (Tema 69).
#   2027: PIS/Cofins acabam. CBS 10,4% (referência 10,5% menos 0,1 p.p., LC 214, art. 347)
#         + IBS 0,1% (0,05% estadual + 0,05% municipal, art. 344), sobre L: ISS, ICMS, PIS/Cofins e IPI fora
#         da base de 2026 a 2032 (LC 214, art. 12, §2º).
#     serviço:     ISS por dentro do preço sem CBS: preço = L/(1-ISS); nota = preço + 10,5% de L.
#     aluguel:     sem ISS (Súmula Vinculante 31, aluguel sem operador): nota = L x 1,105.
#     mercadoria:  ICMS sobre a nota inteira, com CBS e IBS dentro (SEF/MG): nota = L x 1,105 / (1-ICMS).
#   Quem compra fora do Simples abate a CBS e o IBS em 2027, inclusive no uso e consumo (LC 214, arts. 47 e 57).
#   Hoje (comprador):
#     ICMS: só quem revende ou fabrica abate (LC 87, arts. 4º, 19-20, 33 I: uso e consumo só a partir de 2033).
#     PIS/Cofins no Real: 9,25% sobre a compra sem ICMS (Lei 10.833, art. 3º, II e §2º, III) quando revende,
#       fabrica ou usa no trabalho; no aluguel de máquina usada na empresa, também no escritório (art. 3º, IV).
#   Contas sem arredondar por dentro; arredonda só o que aparece, e as partes mostradas somam o total mostrado.
#
#   18/12/2026 (tarde), pedido do Cyr "quero o correto, da maneira da lei" e "coloca lá":
#     serviço com ISS de 2027 sobre a nota inteira (LC 116, art. 7º; SP e Ponta Grossa cobram assim): nota = L x 1,105 / (1-ISS).
#     Com isso os três tipos dão preço x (1 - PIS/Cofins) x 1,105. Tabela "As regras, uma a uma" na página.
#     Simples: faturamento de 12 meses e anexo; cartão do Simples como hoje (nota igual; cliente abate a CBS e o IBS
#     de dentro do DAS, LC 214, art. 47, §9º) e do Simples Híbrido (LC 123, art. 13, §§ 9º a 11, LC 227/2026):
#     DAS sem a parte da CBS e do IBS; CBS e IBS por fora sobre o preço sem eles; cliente abate tudo.
import pathlib, json
aqui = pathlib.Path(__file__).parent; raiz = aqui.parent

fonte = (aqui / 'montar_paginas.py').read_text(encoding='utf-8')
ns = {'__file__': str(aqui / 'montar_paginas.py')}
exec(fonte.split('# ---------- 404 ----------')[0], ns)
CSS, pagina, ZAP = ns['CSS'], ns['pagina'], ns['ZAP']

MOTOR = r"""
/* ==== MOTOR CBS 2027 (v4, 18/12/2026) ==== */
var CBS27 = 0.104, IBS27 = 0.001, PISCOF = { presumido: 0.0365, real: 0.0925 }, CRED_REAL_HOJE = 0.0925;
function r2(x) { return Math.round((x + 1e-9) * 100) / 100; }
/* tipo: 'serv', 'loc' ou 'merc'. imp: ISS (serv) ou ICMS (merc).
   uso (o que o cliente empresa faz com a compra): 'rev' revende ou fabrica; 'trab' usa no trabalho; 'adm' escritório; 'pf' só consumidor. */
function cenario(preco, imp, regime, uso, tipo) {
  var pc = PISCOF[regime], t = CBS27 + IBS27, L, nota, imp27 = 0, precoSemCbs;
  if (tipo === 'serv') { L = preco * (1 - imp) * (1 - pc); nota = L * (1 + t) / (1 - imp); imp27 = nota * imp; precoSemCbs = nota - L * t; }
  else if (tipo === 'loc') { L = preco * (1 - pc); precoSemCbs = L; nota = L * (1 + t); }
  else { L = preco * (1 - imp) * (1 - pc); nota = L * (1 + t) / (1 - imp); imp27 = nota * imp; precoSemCbs = nota - L * t; }
  var trib = L * t, merc = tipo === 'merc', rev = merc && uso === 'rev';
  var icmsHoje = rev ? preco * imp : 0, icms27 = rev ? imp27 : 0;
  var credPis = uso === 'rev' || uso === 'trab' || (tipo === 'loc' && uso === 'adm');
  var realHoje = preco - icmsHoje - (credPis ? (preco - (merc ? preco * imp : 0)) * CRED_REAL_HOJE : 0);
  var empresa27 = nota - trib - icms27;
  return {
    liquido: r2(L), preco: r2(precoSemCbs), imp27: r2(imp27), cbs: r2(L * CBS27), ibs: r2(L * IBS27), trib: r2(trib), nota: r2(nota),
    icmsHoje: r2(icmsHoje), icms27: r2(icms27),
    compra: [
      { k: 'pf', quem: 'Consumidor ou empresa do Simples como hoje', hoje: r2(preco), depois: r2(nota) },
      { k: 'hib', quem: 'Empresa no Simples Híbrido', hoje: r2(preco), depois: r2(nota - trib) },
      { k: 'pres', quem: 'Empresa no Lucro Presumido', hoje: r2(preco - icmsHoje), depois: r2(empresa27) },
      { k: 'real', quem: 'Empresa no Lucro Real', hoje: r2(realHoje), depois: r2(empresa27) }
    ]
  };
}
/* Simples Nacional em 2027 e 2028 (LC 214, Anexos XVIII a XXII, que dão nova redação aos Anexos I a V da LC 123).
   Faixas 1 a 5 (até R$ 3,6 milhões em 12 meses): nominal, dedução, parte da CBS e do IBS no DAS. */
var SN27 = {
  I:   { nom: [4, 7.3, 9.5, 10.7, 14.3], ded: [0, 5940, 13860, 22500, 87300], cbs: [15.33, 15.33, 15.33, 15.33, 15.33], ibs: [0.17, 0.17, 0.17, 0.17, 0.17], icms: [34, 34, 33.5, 33.5, 33.5] },
  II:  { nom: [4.5, 7.8, 10, 11.2, 14.7], ded: [0, 5940, 13860, 22500, 85500], cbs: [13.85, 13.85, 13.85, 13.85, 13.85], ibs: [0.15, 0.15, 0.15, 0.15, 0.15], icms: [32, 32, 32, 32, 32] },
  III: { nom: [6, 11.2, 13.5, 16, 21], ded: [0, 9360, 17640, 35640, 125640], cbs: [15.43, 16.91, 16.41, 16.41, 15.43], ibs: [0.17, 0.19, 0.19, 0.19, 0.17], teto: [14.92537, 23.20, 0.26] },
  IV:  { nom: [4.5, 9, 10.2, 14, 22], ded: [0, 8100, 12420, 39780, 183780], cbs: [21.26, 24.73, 23.74, 22.75, 21.76], ibs: [0.24, 0.27, 0.26, 0.25, 0.24], teto: [12.5, 36.27, 0.40] },
  V:   { nom: [15.5, 18, 19.5, 20.5, 23], ded: [0, 4500, 9900, 17100, 62100], cbs: [16.96, 16.96, 17.95, 18.94, 16.96], ibs: [0.19, 0.19, 0.20, 0.21, 0.19] }
};
var FAIXAS = [180000, 360000, 720000, 1800000, 3600000];
/* Alíquota efetiva do DAS e a parte dele que é CBS e IBS, em fração do faturamento.
   Na 5ª faixa dos Anexos III e IV, acima do teto, o ISS fica em 5% e a CBS e o IBS saem de (efetiva - 5%). */
var ISS_III = [33.5, 32, 32.5, 32.5, 33.5];
/* loc: locação de bens móveis vai no Anexo III deduzida a parcela do ISS (LC 123, art. 18, §4º, V). */
function das(rbt12, anexo, loc) {
  var A = SN27[anexo], f = 0;
  while (f < 4 && rbt12 > FAIXAS[f]) f++;
  var a = (rbt12 * A.nom[f] / 100 - A.ded[f]) / rbt12;
  if (f === 0) a = A.nom[0] / 100;
  var s = a * (A.cbs[f] + A.ibs[f]) / 100;
  var teto = A.teto && f === 4 && a * 100 > A.teto[0];
  if (teto) s = (a - 0.05) * (A.teto[1] + A.teto[2]) / 100;
  if (loc) a = a - (teto ? 0.05 : a * ISS_III[f] / 100);
  return { faixa: f + 1, a: a, s: s, ic: A.icms ? a * A.icms[f] / 100 : 0 };
}
/* hib false: Simples como hoje (nota igual; quem compra abate a CBS e o IBS de dentro do DAS, LC 214, art. 47, §9º, II).
   hib true: Simples Híbrido (LC 123, art. 13, §9º): CBS e IBS fora do DAS, sobre o preço sem eles; quem compra abate inteiro.
   O DAS do Híbrido é a alíquota efetiva menos a parte da CBS e do IBS. A CBS das compras de quem vende fica fora da conta. */
function simples(preco, rbt12, anexo, uso, tipo, hib) {
  var d = das(rbt12, anexo, tipo === 'loc'), t = CBS27 + IBS27, L = preco * (1 - d.a), semCbs, nota, dasV, trib, cred27;
  if (hib) { semCbs = L / (1 - (d.a - d.s)); dasV = semCbs * (d.a - d.s); trib = semCbs * t; nota = semCbs + trib; cred27 = trib; }
  else { semCbs = preco; dasV = preco * d.a; trib = preco * d.s; nota = preco; cred27 = trib; }
  var credPis = uso === 'rev' || uso === 'trab' || (tipo === 'loc' && uso === 'adm');
  /* Quem compra mercadoria para revender ou fabricar abate o ICMS de dentro do DAS (LC 123, art. 23, §§ 1º e 2º). */
  var rev = tipo === 'merc' && uso === 'rev', icH = rev ? preco * d.ic : 0, ic27 = rev ? semCbs * d.ic : 0;
  var depois = r2(nota) - r2(cred27) - r2(ic27);
  return {
    faixa: d.faixa, aliq: d.a, liquido: r2(L), das: r2(dasV), trib: r2(trib), nota: r2(nota), dasHoje: r2(preco * d.a), icmsHoje: r2(icH), icms27: r2(ic27),
    compra: [
      { k: 'pf', quem: 'Consumidor ou empresa do Simples como hoje', hoje: r2(preco), depois: r2(nota) },
      { k: 'hib', quem: 'Empresa no Simples Híbrido', hoje: r2(preco), depois: r2(nota) - r2(cred27) },
      { k: 'pres', quem: 'Empresa no Lucro Presumido', hoje: r2(preco - icH), depois: r2(depois) },
      { k: 'real', quem: 'Empresa no Lucro Real', hoje: r2(preco - icH - (credPis ? (preco - icH) * CRED_REAL_HOJE : 0)), depois: r2(depois) }
    ]
  };
}
/* ==== /MOTOR CBS 2027 ==== */
"""

TIPOS = {'serv': 'Serviço', 'loc': 'Aluguel de máquina ou equipamento', 'merc': 'Venda de mercadoria'}
REGIMES = {'presumido': 'Lucro Presumido', 'real': 'Lucro Real'}
CLIENTES = {'rev': 'cliente empresa que revende ou fabrica', 'trab': 'cliente empresa que usa no trabalho',
            'adm': 'cliente empresa que usa no escritório', 'pf': 'vendo só para consumidor'}
TRAB = {'serv': 'Usa no trabalho dela: produção, obra ou serviço', 'loc': 'Usa no trabalho dela: produção, obra ou serviço',
        'merc': 'Usa no serviço que ela presta'}

def bloco(k):
    return f"""
  <article class="cen" id="cen-{k}" hidden>
    <h2 id="h-{k}"></h2>
    <p class="sub" id="s-{k}"></p>
    <p class="nota-preco"><span class="t">Sua nota em 2027</span><b id="n-{k}">—</b><span class="var" id="v-{k}"></span></p>
    <p class="comp" id="c-{k}"></p>
    <div id="tw-{k}">
    <table>
      <caption>Quanto a compra custa para o seu cliente, depois que ele abate o imposto da nota</caption>
      <thead><tr><th scope="col">Quem compra</th><th scope="col">Hoje</th><th scope="col">2027</th><th scope="col">Muda</th></tr></thead>
      <tbody id="t-{k}"></tbody>
    </table>
    </div>
    <p class="leitura" id="l-{k}"></p>
  </article>"""

CSS_EXTRA = """
:root{--azul:#2F7DD1;--azul-forte:#1F5FA8;--azul-tx:#6FA8E6}
.lead{font-size:1.125rem;color:var(--tx2);max-width:62ch}
.fonte{font-size:.86rem;color:var(--tx3);max-width:62ch;margin-top:8px}
.simula{margin-top:32px}
form{display:grid;gap:24px;max-width:560px}
label,.rot{display:block;font:600 .98rem/1.3 var(--fm);color:var(--tx);margin-bottom:4px}
.dica{display:block;font-size:.92rem;color:var(--tx3);margin-bottom:10px}
.campo-num{display:flex;align-items:center;gap:10px;max-width:260px}
input[type=text]{width:100%;min-height:52px;padding:0 14px;background:var(--card);color:var(--tx);border:1px solid var(--line-forte);
  font:500 1.125rem/1 var(--ff);border-radius:0;-webkit-appearance:none;appearance:none}
input[type=text]:focus{outline:2px solid var(--azul);outline-offset:1px}
.un{color:var(--tx3);font:400 .8rem/1 var(--mono);letter-spacing:.08em;white-space:nowrap;min-width:22px}
.opcoes{display:flex;gap:10px;flex-wrap:wrap}
.opcoes button{min-height:48px;padding:10px 16px;background:transparent;color:var(--tx2);border:1px solid var(--line-forte);
  font:600 .95rem/1.25 var(--fm);cursor:pointer;text-align:left}
.opcoes button[hidden]{display:none}
.opcoes button[aria-pressed=true]{background:var(--azul-forte);border-color:var(--azul-forte);color:#fff}
.opcoes button:focus-visible{outline:2px solid var(--tx);outline-offset:2px}
.erro{color:#F2A65A;font-size:.92rem;margin-top:6px}
.res{margin-top:40px;border-top:1px solid var(--line-forte)}
.cen p,.res .aviso{max-width:none}
.res .aviso{margin:24px 0 0;font-size:1rem;color:var(--tx);max-width:640px}
.cen{padding:28px 0;border-bottom:1px solid var(--line);min-width:0;max-width:640px;transition:opacity .2s}
.cen.velho{opacity:.4}
.cen h2{font:600 1.35rem/1.25 var(--fm);margin:0 0 6px;color:var(--tx)}
.cen .sub{font-size:.95rem;color:var(--tx2);margin:0 0 18px}
.nota-preco{margin:0 0 6px;display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 12px}
.nota-preco .t{flex-basis:100%;font:600 .8rem/1.2 var(--fm);color:var(--tx3)}
.nota-preco b{font:300 clamp(1.9rem,6vw,2.4rem)/1.1 var(--fm);letter-spacing:-.02em;color:var(--azul-tx);white-space:nowrap}
.nota-preco .var{font:600 1rem/1.2 var(--fm);color:var(--tx)}
.comp{font-size:.95rem;color:var(--tx2);margin:0 0 18px}
table{width:100%;border-collapse:collapse;font-size:.92rem}
caption{text-align:left;font:600 .8rem/1.35 var(--fm);color:var(--tx3);padding-bottom:8px}
th,td{padding:9px 0;border-top:1px solid var(--line);text-align:right;white-space:nowrap}
th{font:600 .78rem/1.2 var(--fm);color:var(--tx3)}
th:first-child,td:first-child{text-align:left;white-space:normal;padding-right:8px}
td+td,th+th{padding-left:10px}
td.dif{font-weight:600;color:var(--tx)}
td.dif.cai{color:var(--azul-tx)}
.leitura{margin-top:14px;font-size:.98rem;color:var(--tx)}
.fazer{margin-top:36px;max-width:640px}
.fazer h2{font:600 1.2rem/1.3 var(--fm);color:var(--tx);margin:0 0 10px}
.fazer ol{margin:0;padding-left:1.2em;color:var(--tx2)}
.fazer li{margin:6px 0}
details.nota{font-size:.92rem;color:var(--tx3);margin-top:28px;max-width:66ch;border-top:1px solid var(--line)}
details.nota summary{min-height:48px;display:flex;align-items:center;cursor:pointer;font:600 .95rem/1.3 var(--fm);color:var(--tx2)}
details.nota p{margin:0 0 8px}
.regras{margin-top:40px;max-width:900px}
.regras h2{font:600 1.2rem/1.3 var(--fm);color:var(--tx);margin:0 0 10px}
.regras th,.regras td{white-space:normal;text-align:left;vertical-align:top;padding:10px 12px 10px 0;font-size:.92rem}
.regras td:first-child{color:var(--tx);font-weight:600}
.regras td{color:var(--tx2)}
@media screen and (max-width:640px){
  .regras thead{display:none}
  .regras tr{display:block;border-top:1px solid var(--line);padding:10px 0}
  .regras td{display:block;border:0;padding:2px 0}
  .regras td:last-child{color:var(--tx3);font-size:.86rem}
  .regras td:last-child::before{content:'Fonte: '}
}
.btn-prim.azul{background:var(--azul-forte);color:#fff}
.btn-prim.azul:hover{background:var(--azul)}
.barra{position:fixed;left:0;right:0;bottom:0;z-index:40;min-height:52px;padding:10px 20px;display:flex;align-items:center;justify-content:center;
  flex-wrap:wrap;gap:4px 8px;background:var(--azul-forte);color:#fff;text-decoration:none;font:600 .98rem/1.25 var(--fm)}
.barra[hidden]{display:none}
.barra b{white-space:nowrap}
@media screen and (min-width:1100px){
  main.wrap,.wrap.topo,.wrap.rp{max-width:1120px}
  .simula{display:grid;grid-template-columns:minmax(0,460px) minmax(0,1fr);grid-template-areas:"perg res" "fazer res";grid-template-rows:auto 1fr;column-gap:64px;align-items:start}
  .simula form{grid-area:perg;max-width:none}
  .simula .res{grid-area:res;margin-top:0;border-top:0}
  .simula .res .aviso:not([hidden]){margin-top:0;padding-bottom:20px;border-bottom:1px solid var(--line)}
  .simula .res .aviso+.aviso{padding-top:20px}
  .simula .cen{max-width:none;padding-top:0;padding-bottom:32px;margin-bottom:32px}
  .simula .aviso:not([hidden])~.cen:first-of-type{padding-top:24px}
  .simula .fazer{grid-area:fazer;margin-top:48px;padding-top:28px;border-top:1px solid var(--line-forte)}
  .regras,details.nota{max-width:none}
  .barra{display:none}
}
@media screen and (max-width:400px){table{font-size:.86rem}td+td,th+th{padding-left:6px}.opcoes button{flex:1 1 100%}}
"""

def opcoes(nome, itens, marcado):
    bts = ''.join(f'<button type="button" data-{nome}="{v}" aria-pressed="{"true" if v == marcado else "false"}">{t}</button>' for v, t in itens)
    return f'<div class="opcoes" role="group" aria-labelledby="rot-{nome}">{bts}</div>'

CORPO = """
<span class="cota">Reforma Tributária · CBS em 2027</span>
<h1>Quanto o seu preço muda <b>com a CBS em 2027</b></h1>
<p class="lead">Em 1º de março de 2027, o PIS e a Cofins saem da sua nota. Até fevereiro, tudo segue como hoje. Entram a CBS e o IBS, somados ao preço. Responda as perguntas e veja quanto cobrar para sobrar para você o mesmo que sobra hoje. A página mostra também quanto o seu cliente passa a pagar.</p>
<p class="fonte">10,4% de CBS e 0,1% de IBS em 2027 (LC 214/2025). A referência da CBS foi aprovada pelo Senado em 09/12/2026. O início passou de janeiro para 1º de março de 2027 por acordo homologado no STF em 21/12/2026.</p>

<div class="simula">
<form id="conta" novalidate onsubmit="return false">
  <div>
    <span class="rot" id="rot-tipo">O que você vende?</span>
    <span class="dica">Aluguel de máquina com operador conta como serviço.</span>
    """ + opcoes('tipo', [('serv', 'Serviço'), ('loc', 'Aluguel de máquina ou equipamento'), ('merc', 'Mercadoria')], 'serv') + """
  </div>
  <div>
    <span class="rot" id="rot-reg">Em que regime está a sua empresa?</span>
    <span class="dica">Se você paga o imposto numa guia só, o DAS, a sua empresa está no Simples. Na dúvida, marque Não sei.</span>
    """ + opcoes('reg', [('simples', 'Simples Nacional'), ('presumido', 'Lucro Presumido'), ('real', 'Lucro Real'), ('nao', 'Não sei')], 'presumido') + """
  </div>
  <div id="campo-fat" hidden>
    <label for="fat">Quanto a empresa faturou nos últimos 12 meses?</label>
    <span class="dica">Troque pelo seu. Está no extrato do DAS, como receita dos últimos 12 meses. Até R$&nbsp;3,6 milhões.</span>
    <div class="campo-num"><span class="un">R$</span><input type="text" id="fat" inputmode="decimal" autocomplete="off" value="180.000,00"></div>
    <p class="erro" id="erro-fat" role="alert" hidden></p>
  </div>
  <div id="campo-anexo" hidden>
    <span class="rot" id="rot-anexo">Em que anexo do Simples a sua empresa está?</span>
    <span class="dica" id="dica-anexo"></span>
    """ + opcoes('anexo', [('I', 'Anexo I: revendo'), ('II', 'Anexo II: fabrico'), ('III', 'Anexo III: a maioria dos serviços'), ('IV', 'Anexo IV: obra, limpeza, vigilância, advocacia'), ('V', 'Anexo V: serviço técnico com folha baixa')], 'III') + """
  </div>
  <div id="campo-preco">
    <label for="preco">Preço de hoje</label>
    <span class="dica">O total da sua nota hoje, com imposto.</span>
    <div class="campo-num"><span class="un">R$</span><input type="text" id="preco" inputmode="decimal" autocomplete="off" value="100,00"></div>
    <p class="erro" id="erro-preco" role="alert" hidden></p>
  </div>
  <div id="campo-iss">
    <label for="iss">ISS da sua nota</label>
    <span class="dica">Está na sua nota de serviço. Vai de 2% a 5%.</span>
    <div class="campo-num"><span class="un">%</span><input type="text" id="iss" inputmode="decimal" autocomplete="off" value="5"></div>
    <p class="erro" id="erro-iss" role="alert" hidden></p>
  </div>
  <div id="campo-icms" hidden>
    <label for="icms">ICMS da sua nota</label>
    <span class="dica">Venda dentro de Minas: 18% na maior parte dos produtos. Venda a empresa de outro estado: 12%, ou 7% para o Norte, o Nordeste, o Centro-Oeste e o Espírito Santo. Produto importado: 4%.</span>
    <div class="campo-num"><span class="un">%</span><input type="text" id="icms" inputmode="decimal" autocomplete="off" value="18"></div>
    <p class="erro" id="erro-icms" role="alert" hidden></p>
  </div>
  <div id="campo-cred">
    <span class="rot" id="rot-cred">Quando uma empresa compra de você, o que ela faz com a compra?</span>
    <span class="dica">Hoje, a empresa só abate imposto da sua nota quando revende, fabrica ou usa a compra no trabalho dela. No Lucro Real, o aluguel de máquina usada na empresa também entra. Em 2027, a empresa fora do Simples e a do Simples Híbrido abatem a CBS da sua nota em quase toda compra, inclusive na do escritório.</span>
    """ + opcoes('cred', [('rev', 'Revende ou usa para fabricar'), ('trab', TRAB['serv']), ('adm', 'Usa no escritório ou na administração'), ('pf', 'Vendo só para consumidor')], 'trab') + """
  </div>
</form>

<section class="res" id="res" aria-live="polite">
  <p class="aviso" id="aviso" hidden></p>
  <p class="aviso" id="compara" hidden></p>""" + bloco('a') + bloco('b') + """
</section>
<div class="fazer" id="fazer">
  <h2>O que fazer agora</h2>
  <ol>
    <li>Confirme com o seu contador o regime da empresa e se o seu produto ou serviço tem alíquota reduzida.</li>
    <li id="passo2">Refaça a sua tabela de preços para valer em 1º de março.</li>
    <li>Se quiser a tabela inteira refeita, me chame no WhatsApp.</li>
  </ol>
<div class="acoes">
  <a class="btn btn-prim azul" id="zap" href="#" target="_blank" rel="noopener">Quero a minha tabela refeita</a>
  <a class="btn btn-sec" href="/#reforma">Voltar ao site</a>
</div>
</div>
</div>


<section class="regras" aria-labelledby="h-regras">
  <h2 id="h-regras">As regras, uma a uma</h2>
  <table>
    <thead><tr><th scope="col">Ponto da conta</th><th scope="col">Pela lei</th><th scope="col">Fonte</th></tr></thead>
    <tbody>
      <tr><td>PIS e Cofins de hoje, no serviço</td><td>Calculados sem o ISS na base</td><td>STF, Tema 118 (RE 592.616), 21/10/2026, com repercussão geral</td></tr>
      <tr><td>PIS e Cofins de hoje, na mercadoria</td><td>Calculados sem o ICMS na base</td><td>STF, Tema 69</td></tr>
      <tr><td>Início da CBS e do IBS</td><td>1º de março de 2027. Em janeiro e fevereiro, PIS, Cofins, IPI, ICMS e ISS como hoje</td><td>Acordo homologado no STF, ADIs 8053 e 8071 (21/12/2026)</td></tr>
      <tr><td>Base da CBS e do IBS em 2027</td><td>Sem ISS, ICMS, PIS e Cofins</td><td>LC 214/2025, art. 12, §2º, V (2026 a 2032)</td></tr>
      <tr><td>ICMS de 2027</td><td>Sobre a nota inteira, com a CBS dentro</td><td>SEF/MG, Consulta 020/2026. Entendimento do fisco, em discussão na Justiça</td></tr>
      <tr><td>ISS de 2027</td><td>Sobre o preço do serviço, com a CBS dentro</td><td>LC 116, art. 7º. Não há exclusão em lei federal; São Paulo e Ponta Grossa já cobram assim</td></tr>
      <tr><td>Aluguel de máquina</td><td>Sem ISS</td><td>Súmula Vinculante 31</td></tr>
      <tr><td>Simples em 2027</td><td>O DAS fica igual; dentro dele, o PIS e a Cofins viram CBS e IBS</td><td>LC 214/2025, Anexos XVIII a XXII (novos Anexos I a V da LC 123)</td></tr>
      <tr><td>Simples Híbrido</td><td>A empresa do Simples pode pagar a CBS e o IBS fora do DAS, por semestre. A escolha é feita em setembro, para valer em janeiro, ou em março, para valer em julho. Para 2027, a próxima é em março, para valer em julho</td><td>LC 123, art. 13, §§ 9º a 11 (LC 227/2026)</td></tr>
      <tr><td>Quem compra do Simples</td><td>Abate só a CBS e o IBS que estão dentro do DAS. Do Simples Híbrido, abate tudo. Na mercadoria para revender ou fabricar, abate também o ICMS de dentro do DAS</td><td>LC 214/2025, art. 47, §9º; LC 123, art. 23, §§ 1º, 1º-A e 2º (o percentual vem informado na nota)</td></tr>
      <tr><td>Quem está no Simples Híbrido e compra</td><td>Abate a CBS e o IBS da nota de quem vende, como a empresa fora do Simples. O ICMS e o ISS seguem no DAS e não entram</td><td>LC 214/2025, art. 41, §3º</td></tr>
    </tbody>
  </table>
</section>

<details class="nota">
  <summary>Como a conta é feita (para o seu contador)</summary>
  <p>O preço de 2027 mantém o que sobra para você hoje, depois de ISS ou ICMS, PIS e Cofins. No Simples, o que sobra depois do DAS.</p>
  <p>O PIS e a Cofins de hoje são calculados sem o ISS e sem o ICMS dentro, como o STF decidiu (Temas 69 e 118). O STF ainda vai decidir a partir de quando vale a decisão sobre o ISS. Se o seu contador ainda calcula o PIS e a Cofins com o ISS dentro, a sua nota de 2027 sobe um pouco menos do que a conta mostra.</p>
  <p>A CBS e o IBS vêm somados na nota e, de 2026 a 2032, não são calculados sobre o ISS nem sobre o ICMS (LC 214, art. 12).</p>
  <p>Em Minas, a Fazenda entende que a partir de 2027 o ICMS é calculado sobre a nota inteira, já com a CBS e o IBS (Consulta 020/2026). Os municípios de São Paulo e de Ponta Grossa fazem o mesmo com o ISS. Os dois pontos estão em discussão na Justiça, e a conta segue o que os fiscos cobram. Se o seu município não calcular o ISS sobre a CBS, a nota do serviço fica menor: cerca de R$ 0,50 a cada R$ 100 com ISS de 5%, e R$ 0,20 com ISS de 2%.</p>
  <p>No Simples Híbrido, o DAS fica sem a parte da CBS e do IBS, e os dois vêm somados na nota. A conta não inclui a CBS das suas compras, que no Híbrido você abate. Quem compra muito de fornecedor fora do Simples paga menos CBS do que a conta mostra. A faixa e o anexo seguem as tabelas do Simples de 2027, até R$ 3,6 milhões de faturamento. Na mercadoria do Simples, a empresa fora do Simples que revende ou fabrica abate o ICMS de dentro do DAS, informado na nota: 34% ou 33,5% do DAS no Anexo I e 32% no Anexo II (LC 123, art. 23, §§ 1º e 2º). Esse abatimento é o mesmo hoje e em 2027. No Híbrido, a conta põe a CBS sobre o preço inteiro, inclusive a parte de ISS ou ICMS do DAS. A lei não diz. Se a Receita tirar essa parte, a nota cai de R$ 0,15 a R$ 0,50 a cada R$ 100, conforme a faixa. O aluguel de máquina paga o Anexo III sem a parte do ISS (LC 123, art. 18, §4º, V).</p>
  <p>O cliente abate o ICMS destacado na sua nota: 18% se ele está em Minas, na maior parte dos produtos; 12% ou 7% se está em outro estado; 4% no produto importado. Só abate quem é contribuinte do ICMS e compra para revender ou fabricar. Mercadoria com substituição tributária não entra nesta conta, porque a sua nota não tem ICMS próprio. Na venda a consumidor de outro estado, você paga também a diferença de alíquota, que a conta não inclui.</p>
  <p>Em 2027, o cliente abate a CBS da sua nota depois que ela é paga. Para a empresa que compra, a diferença pode demorar um pouco a aparecer.</p>
  <p>Quem vende no Lucro Presumido passa a abater em 2027 a CBS das próprias compras. Isso pode deixar o aumento menor do que a conta mostra.</p>
  <p>Quem vende no Lucro Real hoje abate 9,25% das compras, inclusive das feitas a fornecedor do Simples. Em 2027, da compra ao Simples como hoje, abate só a CBS de dentro do DAS: de 0,6% a 1,8% da nota na mercadoria e de 0,9% a 4,4% no serviço. Quem compra muito do Simples precisa subir o preço mais do que a conta mostra.</p>
  <p>As alíquotas do ISS e do ICMS ficam iguais até 2028, caem de 2029 a 2032 e os dois impostos acabam em 2033. Na indústria, o IPI vai a zero em março de 2027 para quase todos os produtos e fica fora desta conta.</p>
  <p>A alíquota de cada produto ou serviço pode ter redução. As regras da Reforma Tributária continuam em regulamentação, e a tabela de cada item é refeita junto com o seu contador.</p>
</details>

<a class="barra" id="barra" href="#res" hidden><span id="barra-t">Nota em 2027:</span> <b id="barra-n"></b> <span aria-hidden="true" id="barra-v">· ver a conta</span></a>
"""

SIMPLES = ('Em 2027, a empresa do Simples tem duas opções: o Simples como hoje ou o Simples Híbrido. No Simples como hoje, a nota fica igual. '
           'No Híbrido, a CBS e o IBS saem do DAS e vêm somados na nota, e a empresa fora do Simples ou no Híbrido que compra de você abate tudo. '
           'A escolha vale por semestre e não pode ser desfeita nele. Quem não fez a opção em setembro de 2026 fica no Simples como hoje até junho de 2027. A opção feita em março de 2027 vale a partir de julho.')
NAO_SEI = ('Se você paga o imposto numa guia só, o DAS, marque Simples Nacional para ver a sua conta. '
           'Fora do Simples, veja abaixo os dois regimes e confirme o seu com o contador.')
DICA_ANEXO = {'serv': 'Está no extrato do seu DAS. O Anexo V vale para serviço técnico, como engenharia, consultoria e tecnologia, quando a folha de pagamento fica abaixo de 28% do faturamento. Na dúvida, marque o Anexo III.',
              'merc': 'Revenda é o Anexo I. Quem fabrica o que vende está no Anexo II.'}

def js(d):
    return json.dumps(d, ensure_ascii=False)

SCRIPT = """<script>
""" + MOTOR + """
(function () {
  var ZAPNUM = '5532988431897';
  var TIPOS = """ + js(TIPOS) + """, REGIMES = """ + js(REGIMES) + """, CLIENTES = """ + js(CLIENTES) + """, TRAB = """ + js(TRAB) + """;
  var SIMPLES = """ + js(SIMPLES) + """, NAO_SEI = """ + js(NAO_SEI) + """, DICA_ANEXO = """ + js(DICA_ANEXO) + """;
  var est = { tipo: 'serv', reg: 'presumido', cred: 'trab', anexo: 'III' };
  function numBR(t) { t = String(t || '').replace(/[^0-9,\\.]/g, ''); if (t.indexOf(',') >= 0) t = t.replace(/\\./g, '').replace(',', '.'); else t = t.replace(/\\.(?=\\d{3}(\\D|$))/g, ''); return Number(t); }
  function reais(v) { return 'R$\\u00a0' + v.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
  function pct(v, c) { return v.toLocaleString('pt-BR', { minimumFractionDigits: c, maximumFractionDigits: 2 }) + '%'; }
  function el(id) { return document.getElementById(id); }
  function erro(id, msg) { var p = el('erro-' + id); p.textContent = msg || ''; p.hidden = !msg; }
  function quanto(d, plural) { var v = plural ? 'pagam' : 'paga'; return Math.abs(d) < 0.005 ? v + ' o mesmo' : v + ' ' + reais(Math.abs(d)) + (d > 0 ? ' a mais' : ' a menos'); }

  /* Uma frase por empresa compradora, com o abatimento em reais. Tudo sai dos números já arredondados da tabela. */
  function frase(quem, x, P, nota, pl) {
    var dd = r2(x.depois - x.hoje), abH = r2(P - x.hoje), ab27 = r2(nota - x.depois), dn = r2(nota - P);
    var ab = pl ? 'elas abatem' : 'ela abate', s = quem + ' ' + quanto(dd, pl);
    if (Math.abs(dd) < 0.005) return s + ': o que a nota sobe, ' + ab + '.';
    if (dd < 0) return s + ', porque em 2027 ' + ab + ' ' + reais(ab27) + ' da sua nota' + (abH < 0.005 ? ', e hoje não ' + (pl ? 'abatem' : 'abate') + ' nada.' : ', e hoje ' + (pl ? 'abatem ' : 'abate ') + reais(abH) + '.');
    if (dn > 0 && ab27 - abH > 0.004) return s + ': a nota sobe ' + reais(dn) + ' e ' + ab + ' só ' + reais(r2(ab27 - abH)) + ' a mais do que hoje.';
    if (abH - ab27 > 0.004 && dn > 0.004) return s + ': a nota sobe ' + reais(dn) + ' e ' + ab + ' ' + reais(r2(abH - ab27)) + ' a menos do que hoje (' + reais(abH) + ' hoje, ' + reais(ab27) + ' em 2027).';
    if (abH - ab27 > 0.004) return s + ', porque hoje ' + ab + ' ' + reais(abH) + ' da sua nota e em 2027 ' + (pl ? 'abatem ' : 'abate ') + reais(ab27) + '.';
    return s + '.';
  }
  /* Leitura da tabela: o Simples Híbrido e o Presumido juntos quando o número é o mesmo. */
  function leitura(c, P, nota, dn) {
    var h = c[1], p = c[2], f = 'O consumidor e a empresa do Simples como hoje ' + quanto(dn, true) + '. ';
    f += (h.hoje === p.hoje && h.depois === p.depois)
      ? frase('A empresa do Simples Híbrido e a do Lucro Presumido', p, P, nota, true)
      : frase('A empresa do Simples Híbrido', h, P, nota) + ' ' + frase('A do Lucro Presumido', p, P, nota);
    return f + ' ' + frase('A do Lucro Real', c[3], P, nota);
  }

  function tela(k, preco, imp, reg) {
    var tipo = est.tipo, uso = est.cred;
    var r = cenario(preco, imp, reg, uso, tipo);
    var P = r2(preco), L = r.liquido, impHoje = tipo === 'loc' ? 0 : r2(preco * imp), pis = r2(P - L - impHoje);
    var nome = tipo === 'serv' ? 'ISS' : 'ICMS', i27 = r2(r.nota - L - r.trib);
    var card = el('cen-' + k);
    el('s-' + k).hidden = false;
    card.hidden = false; card.classList.remove('velho');
    el('h-' + k).textContent = TIPOS[tipo] + ' no ' + REGIMES[reg];
    el('s-' + k).textContent = 'Hoje, da sua nota de ' + reais(P) + ', ficam com você ' + reais(L) + '. O resto é ' +
      (impHoje > 0 ? nome + ' (' + reais(impHoje) + ') e ' : '') + 'PIS e Cofins (' + reais(pis) + ').';
    el('n-' + k).textContent = reais(r.nota);
    var v = (r.nota / P - 1) * 100;
    el('v-' + k).textContent = Math.abs(v) < 0.005 ? 'igual à nota de hoje' : pct(Math.abs(v), 2) + (v > 0 ? ' a mais' : ' a menos') + ' que a nota de hoje';
    el('c-' + k).textContent = 'Em 2027, o PIS e a Cofins saem. A nota de ' + reais(r.nota) + ' tem ' + (i27 > 0 ? 'três' : 'duas') + ' partes. ' +
      reais(L) + ' ficam com você, como hoje. ' +
      (i27 > 0 ? reais(i27) + ' são de ' + nome + (tipo === 'merc' ? ', que a Fazenda de Minas passa a calcular sobre a nota inteira' : ': os mesmos ' + pct(imp * 100, 0) + ', agora calculados também sobre a CBS e o IBS') + '. ' : '') +
      reais(r.trib) + ' são de CBS e IBS, 10,5% do que fica com você.';
    var dn = r2(r.nota - P);
    if (uso === 'pf') {
      el('tw-' + k).hidden = true;
      el('l-' + k).textContent = 'O seu cliente ' + quanto(dn) + '.';
    } else {
      el('tw-' + k).hidden = false;
      linhas(k, r.compra);
      var f = leitura(r.compra, P, r.nota, dn);
      if (r.icmsHoje > 0) f += ' Na coluna Hoje, a empresa já tirou os ' + reais(r.icmsHoje) + ' de ICMS que abate.';
      el('l-' + k).textContent = f;
    }
    if (k === 'a') el('barra-n').textContent = reais(r.nota);
  }

  /* Simples: cartão a = como hoje; cartão b = Simples Híbrido. */
  function telaS(k, P, fat, hib) {
    var tipo = est.tipo, uso = est.cred, anexo = tipo === 'loc' ? 'III' : est.anexo;
    var r = simples(P, fat, anexo, uso, tipo, hib), L = r.liquido;
    var card = el('cen-' + k);
    card.hidden = false; card.classList.remove('velho');
    el('h-' + k).textContent = TIPOS[tipo] + (hib ? ' no Simples Híbrido' : ' no Simples, como hoje');
    el('s-' + k).hidden = hib;
    el('s-' + k).textContent = 'Hoje, da sua nota de ' + reais(P) + ', ficam com você ' + reais(L) + '. O resto, ' + reais(r2(P - L)) +
      ', é o DAS: ' + pct(r2(r.aliq * 10000) / 100, 2) + ' na ' + r.faixa + 'ª faixa do Anexo ' + anexo + (tipo === 'loc' ? ', sem a parte do ISS' : '') + '.';
    el('n-' + k).textContent = reais(r.nota);
    var v = (r.nota / P - 1) * 100;
    el('v-' + k).textContent = Math.abs(v) < 0.005 ? 'igual à nota de hoje' : pct(Math.abs(v), 2) + ' a mais que a nota de hoje';
    el('c-' + k).textContent = hib
      ? 'A nota de ' + reais(r.nota) + ' tem três partes. ' + reais(L) + ' ficam com você, como hoje. ' + reais(r.das) +
        ' são do DAS, agora sem a CBS e o IBS. ' + reais(r.trib) + ' são de CBS e IBS, e a empresa fora do Simples ou no Híbrido que compra de você abate os ' + reais(r.trib) + '.' +
        (r.icms27 > 0 ? ' A empresa fora do Simples que revende ou fabrica abate também os ' + reais(r.icms27) + ' de ICMS de dentro do DAS, que vêm informados na nota.' : '')
      : 'O DAS continua o mesmo. Dentro dele, ' + reais(r.trib) + ' passam a ser CBS e IBS, e é isso que a empresa fora do Simples ou no Híbrido que compra de você abate de CBS.' +
        (r.icmsHoje > 0 ? ' A empresa fora do Simples que revende ou fabrica abate também os ' + reais(r.icmsHoje) + ' de ICMS de dentro do DAS, como hoje.' : '');
    var dn = r2(r.nota - P);
    if (uso === 'pf') {
      el('tw-' + k).hidden = true;
      el('l-' + k).textContent = 'O seu cliente ' + quanto(dn) + '.';
    } else {
      el('tw-' + k).hidden = false;
      linhas(k, r.compra);
      el('l-' + k).textContent = leitura(r.compra, P, r.nota, dn) + (r.icmsHoje > 0 ? ' Na coluna Hoje, a empresa fora do Simples já tirou os ' + reais(r.icmsHoje) + ' de ICMS que abate.' : '');
    }
    if (k === 'b') el('barra-n').textContent = reais(r.nota);
    return r;
  }

  function linhas(k, compra) {
    el('t-' + k).innerHTML = compra.map(function (x) {
      var dd = r2(x.depois - x.hoje);
      var txt = Math.abs(dd) < 0.005 ? 'igual' : (dd > 0 ? '+' : '\\u2212') + reais(Math.abs(dd));
      return '<tr><td>' + x.quem + '</td><td>' + reais(x.hoje) + '</td><td>' + reais(x.depois) + '</td><td class="dif' + (dd < -0.004 ? ' cai' : '') + '">' + txt + '</td></tr>';
    }).join('');
  }

  function some(k) { el('cen-' + k).hidden = true; }
  function esmaece() { ['a', 'b'].forEach(function (k) { if (!el('cen-' + k).hidden) el('cen-' + k).classList.add('velho'); }); }

  /* As respostas sobre o uso mudam com o que se vende: "revende ou fabrica" só existe na mercadoria. */
  function usos() {
    var merc = est.tipo === 'merc', bRev = document.querySelector('[data-cred=rev]');
    bRev.hidden = !merc;
    document.querySelector('[data-cred=trab]').textContent = TRAB[est.tipo];
    if (!merc && est.cred === 'rev') est.cred = 'trab';
    [].forEach.call(document.querySelectorAll('[data-cred]'), function (o) { o.setAttribute('aria-pressed', String(o.getAttribute('data-cred') === est.cred)); });
  }

  /* Anexo: serviço III, IV ou V; mercadoria I ou II; aluguel de máquina é sempre Anexo III (sem pergunta). */
  function anexos() {
    var ok = { serv: ['III', 'IV', 'V'], merc: ['I', 'II'], loc: ['III'] }[est.tipo];
    [].forEach.call(document.querySelectorAll('[data-anexo]'), function (b) { b.hidden = ok.indexOf(b.getAttribute('data-anexo')) < 0; });
    if (ok.indexOf(est.anexo) < 0) est.anexo = ok[0];
    [].forEach.call(document.querySelectorAll('[data-anexo]'), function (o) { o.setAttribute('aria-pressed', String(o.getAttribute('data-anexo') === est.anexo)); });
    el('dica-anexo').textContent = DICA_ANEXO[est.tipo] || '';
  }

  function conta() {
    var simples = est.reg === 'simples';
    usos(); anexos();
    el('campo-fat').hidden = !simples;
    el('campo-anexo').hidden = !simples || est.tipo === 'loc';
    el('campo-iss').hidden = simples || est.tipo !== 'serv';
    el('campo-icms').hidden = simples || est.tipo !== 'merc';
    el('passo2').textContent = simples ? 'Com o seu contador, decida até março de 2027 se passa ao Híbrido em julho.' : 'Refaça a sua tabela de preços para valer em 1º de março.';
    var aviso = el('aviso');
    var bruto = el('preco').value, p = numBR(bruto), ok = true, imp = 0;
    if (/-/.test(bruto) || !(p >= 0.01)) { erro('preco', 'Digite o preço de hoje, em reais.'); ok = false; }
    else if (p > 100000000) { erro('preco', 'Esse valor passa de R$ 100 milhões. Confira os zeros.'); ok = false; }
    else erro('preco');
    if (simples) {
      erro('iss'); erro('icms');
      var fb = el('fat').value, fat = numBR(fb);
      if (/-/.test(fb) || !(fat >= 1)) { erro('fat', 'Digite o faturamento dos últimos 12 meses, em reais.'); ok = false; }
      else if (fat > 3600000) { erro('fat', 'Acima de R$ 3,6 milhões, o ICMS, o ISS e o IBS saem do DAS e a conta é outra. Acima de R$ 4,8 milhões, a empresa sai do Simples. Me chame no WhatsApp.'); ok = false; }
      else erro('fat');
      aviso.textContent = SIMPLES; aviso.hidden = false;
      if (!ok) { esmaece(); zap(null, 0); barra(); return; }
      var ra = telaS('a', p, fat, false), rb = telaS('b', p, fat, true);
      var dEmp = r2(rb.compra[1].depois - ra.compra[1].depois), dCon = r2(rb.nota - ra.nota);
      el('compara').textContent = (est.cred === 'pf' ? '' : 'Para a empresa fora do Simples que compra de você, o Híbrido sai ' +
        (Math.abs(dEmp) < 0.005 ? 'pelo mesmo preço' : reais(Math.abs(dEmp)) + (dEmp < 0 ? ' mais barato' : ' mais caro')) + '. ') +
        'Para o consumidor e a empresa do Simples, sai ' + reais(dCon) + ' mais caro. O ganho maior do Híbrido é você abater a CBS das suas compras, e essa parte fica fora desta conta.';
      el('compara').hidden = false;
      el('barra-t').textContent = 'Como hoje: ' + reais(ra.nota) + ' · Híbrido:';
      el('zap').textContent = 'Quero saber se o Híbrido vale para mim';
      el('barra-v').hidden = true; zap(p, 0); barra(); return;
    }
    erro('fat'); el('compara').hidden = true; el('zap').textContent = 'Quero a minha tabela refeita';
    if (est.tipo === 'serv') { var s = numBR(el('iss').value); if (/-/.test(el('iss').value) || !(s >= 2 && s <= 5)) { erro('iss', 'O ISS vai de 2% a 5%.'); ok = false; } else { erro('iss'); imp = s / 100; } } else erro('iss');
    if (est.tipo === 'merc') { var m = numBR(el('icms').value); if (/-/.test(el('icms').value) || !(m >= 0 && m <= 35) || String(el('icms').value).trim() === '') { erro('icms', 'Digite o ICMS da sua nota, de 0% a 35%.'); ok = false; } else { erro('icms'); imp = m / 100; } } else erro('icms');
    var dois = est.reg === 'nao';
    aviso.textContent = dois ? NAO_SEI : ''; aviso.hidden = !dois;
    if (!ok) { if (el('cen-a').hidden) aviso.hidden = true; esmaece(); zap(null, 0); barra(); return; }
    tela('a', p, imp, dois ? 'presumido' : est.reg);
    if (dois) tela('b', p, imp, 'real'); else some('b');
    el('barra-t').textContent = dois ? 'No Presumido:' : 'Nota em 2027:'; el('barra-v').hidden = false;
    zap(p, imp); barra();
  }

  function zap(p, imp) {
    var t = 'Olá, Cyr. Vim pela conta da CBS em 2027 no site.';
    if (est.reg === 'simples') t += ' Estou no Simples' + (est.tipo === 'loc' ? '' : ', Anexo ' + est.anexo) + ', vendo ' + TIPOS[est.tipo].toLowerCase() + ', ' + CLIENTES[est.cred] + '. Quero saber se o Simples Híbrido vale para mim.';
    else if (p) {
      t += ' Fiz a conta com ' + reais(p).replace('\\u00a0', ' ') + ', ' + TIPOS[est.tipo].toLowerCase();
      if (est.tipo === 'serv') t += ' com ISS de ' + pct(imp * 100, 0);
      if (est.tipo === 'merc') t += ' com ICMS de ' + pct(imp * 100, 0);
      t += (est.reg === 'nao' ? ', sem saber o meu regime' : ', no ' + REGIMES[est.reg]) + ', ' + CLIENTES[est.cred] + '. Quero a minha tabela de preços refeita.';
    }
    el('zap').href = 'https://wa.me/' + ZAPNUM + '?text=' + encodeURIComponent(t);
  }

  function barra() {
    var a = el('cen-a'), on = !a.hidden && !a.classList.contains('velho') && window.innerWidth < 1100 &&
      el('res').getBoundingClientRect().top > window.innerHeight - 60;
    el('barra').hidden = !on;
  }

  ['tipo', 'reg', 'cred', 'anexo'].forEach(function (nome) {
    [].forEach.call(document.querySelectorAll('[data-' + nome + ']'), function (b) {
      b.addEventListener('click', function () {
        est[nome] = b.getAttribute('data-' + nome);
        [].forEach.call(document.querySelectorAll('[data-' + nome + ']'), function (o) { o.setAttribute('aria-pressed', String(o === b)); });
        conta();
      });
    });
  });
  ['preco', 'iss', 'icms', 'fat'].forEach(function (id) { el(id).addEventListener('input', conta); });
  window.addEventListener('scroll', barra, { passive: true });
  window.addEventListener('resize', barra);
  conta();
})();
</script>"""

DESC = 'Simulador da CBS em 2027: quanto fica a sua nota em serviço, aluguel de máquina ou mercadoria, no Lucro Presumido ou no Real, e quanto o seu cliente passa a pagar.'
HEAD = ('<link rel="canonical" href="https://cyrandrade.com.br/precificacao-2027.html">\n'
        '<meta property="og:title" content="Quanto o seu preço muda com a CBS em 2027">\n'
        f'<meta property="og:description" content="{DESC}">\n'
        '<meta property="og:image" content="https://cyrandrade.com.br/og-capa.png">\n'
        '<meta property="og:url" content="https://cyrandrade.com.br/precificacao-2027.html">\n'
        '<style>' + CSS_EXTRA + '</style>\n')
saida = pagina('Preço com a CBS em 2027', DESC, CORPO, extra_head=HEAD, script=SCRIPT)
(raiz / 'precificacao-2027.html').write_text(saida, encoding='utf-8')
print('precificacao-2027.html:', len(saida) // 1024, 'KB')
