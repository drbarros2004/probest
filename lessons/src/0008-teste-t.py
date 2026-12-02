"""Lesson 0008 source. Build: python lessons/src/0008-teste-t.py

Quotes from MIT18 are verbatim from the PDF text extracted with pymupdf (MIT OCW 18.05 Spring 2022, CC BY-NC-SA 4.0);
the symbols are written in LaTeX only for rendering.
Numbers checked with scipy against MIT18: Ex. 1 z = 1.79, p = 0.037 (two-sided 0.074); Ex. 2 s² = 6.7, t = 1.901, p = 0.065;
problem 2 z = 2.5, p = 0.012, t = 2.887, p = 0.063; Ex. 3 s_p² = 0.0187, t = −3.806, p = 0.00015.
MEX2 18: t = 2.625, exact two-sided p = 0.0116 (the MEX2G writes p < 0.01, which the df = 48 row of its own table does not give:
2.41 < 2.625 < 2.68). P2-23.2 Q3 (no official answer key): s_p² = 20, t = −1.118, df = 18, t_{18, 0.05} = 1.734, do not reject.
The t-table rows are the MEX2 table's (2 decimals).
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "assets"))
from build import build, mc, quote, pdf_plot  # noqa: E402

MIT18 = "https://drive.google.com/file/d/1mXl05vSel9G9xbanlrAEYH4t8nTTnihO/view"
MEX2 = "https://drive.google.com/file/d/1GrVVl5QZtlKpjc1ZMferBVI-sTk3rwMA/view"
MEX2G = "https://drive.google.com/file/d/1QqJq3wXWRIiaJaonbzpUTus8JRrpDAgb/view"
P2 = "https://drive.google.com/file/d/1UC2kRa6K_6zXryQe7irAKbvfMTQh12um/view"
L7 = "0007-testes-de-hipoteses.html"

ACC, MUT = "var(--accent)", "var(--muted)"


def src(where):
    return f'<a href="{MIT18}">MIT18</a>, {where}'


def num(answer, tol="0.002", width="4rem"):
    return f'<input data-answer="{answer}" data-tol="{tol}" style="width:{width}">'


def check(body, ok):
    return (f'<div class="check-group" data-ok="{ok}">{body}'
            f'<button class="check">Verificar</button><div class="feedback"></div></div>')


def tip(text):
    return f"<details><summary>Dica</summary><p>{text}</p></details>"


def Phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def t_pdf(x, df):
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    return c * (1 + x * x / df) ** (-(df + 1) / 2)


def curve(pdf, lo, hi):
    """pdf drawn on [lo, hi]: pdf_plot works on [0, 1], so u in [0, 1] is mapped to x = lo + u (hi − lo)."""
    return lambda u: pdf(lo + u * (hi - lo))


def U(x, lo, hi):
    return (x - lo) / (hi - lo)


def right_of(fn, a):
    return lambda u: fn(u) if u >= a else 0


def left_of(fn, a):
    return lambda u: fn(u) if u <= a else 0


def phi_table(zs):
    cells = "".join(f'<tr><td class="num">{z:.2f}</td><td class="num">{Phi(z):.4f}</td></tr>' for z in zs)
    return f'<table style="width:auto"><tr><th>\\(z\\)</th><th>\\(\\Phi(z) = P(Z \\le z)\\)</th></tr>{cells}</table>'


# ---------------------------------------------------------------- numbers (asserted against MIT18)
PS = (0.005, 0.010, 0.025, 0.05, 0.10)
TTAB = {3: (5.84, 4.54, 3.18, 2.35, 1.64), 4: (4.60, 3.75, 2.78, 2.13, 1.53), 10: (3.17, 2.76, 2.23, 1.81, 1.37),
        18: (2.88, 2.55, 2.10, 1.73, 1.33), 48: (2.68, 2.41, 2.01, 1.68, 1.30)}  # MEX2 t table, rows used here
ZTAB = (2.58, 2.33, 1.96, 1.645, 1.28)

Z1 = (3.6 - 2) / (2 / math.sqrt(5))                          # MIT18 Ex. 1
EX2 = [1, 2, 3, 6, -1]
XB2 = sum(EX2) / 5
S2_2 = sum((x - XB2) ** 2 for x in EX2) / 4                  # 6.7
SE2 = math.sqrt(S2_2) / math.sqrt(5)
T2 = XB2 / SE2                                               # 1.901
OWN = [3, 7, 8, 10]                                          # own data for the s² check
XBO = sum(OWN) / 4
S2O = sum((x - XBO) ** 2 for x in OWN) / 3                   # 26/3
PR2 = [2, 4, 4, 10]                                          # MIT18 problem 2
S2P = sum((x - 5) ** 2 for x in PR2) / 3                     # 12
TP2 = 5 / math.sqrt(S2P / 4)                                 # 5/√3
W3 = (774 * 7.77 + 632 * 4.95) / 1406                        # MIT18 Ex. 3
SP3 = math.sqrt(W3 * (1 / 775 + 1 / 633))
T3 = (39.08 - 39.60) / SP3
WC = (4 * 40 + 6 * 50) / 10                                  # own two-sample check: n = 5, m = 7
SPC2 = WC * (1 / 5 + 1 / 7)
TC = (72 - 65) / math.sqrt(SPC2)
SPQ2 = (9 * 100 + 9 * 100) / 18 * (1 / 10 + 1 / 10)          # P2-23.2 Q3
TQ = (45 - 50) / math.sqrt(SPQ2)
T18 = (6.25 - 4) / (6 / 7)                                   # MEX2 18
assert abs(Z1 - 1.789) < .001 and abs(1 - Phi(1.79) - .0367) < .0001
assert abs(S2_2 - 6.7) < 1e-9 and abs(T2 - 1.901) < .001 and S2P == 12 and abs(TP2 - 2.887) < .001
assert abs(W3 * (1 / 775 + 1 / 633) - .0187) < .0001 and abs(T3 + 3.8064) < .001
assert abs(SPQ2 - 20) < 1e-9 and abs(TQ + 1.118) < .001 and T18 == 2.625
assert TTAB[48][1] < T18 < TTAB[48][0] and TTAB[18][3] > abs(TQ) and TC < TTAB[10][3]

lt, ht = -4, 4
lt2, ht2 = -1, 4


def t_table(rows, mark=None):
    """Excerpt of the MEX2 t table: rows by df, columns by the right-tail area p; a row of z for comparison."""
    head = "".join(f'<th class="num">{p:g}</th>' for p in PS)
    body = "".join(f'<tr><td class="num">{df}</td>' + "".join(f'<td class="num">{v:.2f}</td>' for v in TTAB[df]) + "</tr>"
                   for df in rows)
    zrow = '<tr><td>\\(N(0, 1)\\)</td>' + "".join(f'<td class="num">{v:g}</td>' for v in ZTAB) + "</tr>"
    return (f'<table style="width:auto"><tr><th>\\(df\\) \\ \\(p\\)</th>{head}</tr>{body}{zrow}</table>'
            '<p style="font-size:.85rem;color:var(--muted)">Cada casa é \\(t_{df,\\,p}\\), o ponto com área \\(p\\) à direita na '
            't com \\(df\\) graus de liberdade. A última linha é o \\(z_p\\) da Normal padrão, para comparar.</p>')


# ---------------------------------------------------------------- recordação
recordacao = rf"""
<p>Esta lição usa o teste z, o p-valor e o nível de significância da <a href="{L7}">lição 0007</a>. Tente sem voltar lá. As linhas da
tabela da Normal padrão de que os itens precisam:</p>
""" + phi_table([1.78, 1.79, 2.00]) + check(
    r"""<p>Os dados seguem \(N(\mu, 4)\), com variância 4 conhecida. \(H_0: \mu = 2\) e \(H_A: \mu > 2\), com \(\alpha = 0.05\). Os 5 dados são
3, 2, 5, 7, 1, com média \(\bar x = 3.6\).</p>
<p>1. A estatística do teste z: \(z\) = """ + num(f"{Z1:.3f}", "0.005") + r"""</p>
<p>2. O p-valor unilateral à direita: \(p\) = """ + num("0.0367", "0.002") + r"""</p>
<p>3. Com a mesma \(z\), o p-valor bilateral (para \(H_A: \mu \ne 2\)): \(p\) = """ + num("0.0734", "0.003") + r"""</p>
<p>4. Outro teste: a estatística \(x\) tem distribuição nula \(N(4, 8^2)\), e a região de rejeição é \(x \ge 20\). O nível de significância é
""" + num(f"{1 - Phi(2):.4f}", "0.003") + "</p>"
    + tip(r"\(\sigma = \sqrt 4 = 2\), então \(\sigma_{\bar x} = 2/\sqrt5\). O p-valor bilateral soma as duas pontas. O nível de significância "
          r"é \(P(x \ge 20 \mid H_0)\): padronize com a média e o desvio de \(H_0\)."),
    "Isso. 1: σ_x̄ = 2/√5 = 0.894, e z = (3.6 − 2)/0.894 = 1.789. "
    "2: p = 1 − Φ(1.79) = 1 − 0.9633 = 0.0367, abaixo de 0.05, então rejeita-se H₀. "
    "3: p = 2 · 0.0367 = 0.0734, acima de 0.05, então não se rejeita. "
    "4: (20 − 4)/8 = 2, e 1 − Φ(2) = 1 − 0.9772 = 0.0228. São o Example 1, o Example 1b e a discussion question 1 do MIT18 "
    "(que arredonda o 4 para 0.025, usando a regra dos dois desvios padrão).") + mc(
    r"No item 4, qual é a potência do teste?",
    [("não dá para saber: falta a distribuição com \\(H_A\\)", True,
      "Isso. A potência é P(região de rejeição | H_A), e o enunciado não diz qual é H_A. O MIT18 chama o item de \"trick question\"."),
     ("0.9772, a área fora da região de rejeição com \\(H_0\\)", False,
      "Essa é P(não rejeitar | H₀), que soma 1 com α. A potência é P(região de rejeição | H_A), e falta a distribuição com H_A."),
     ("0.0228, a mesma área da região de rejeição com \\(H_0\\)", False,
      "Essa é α, a área com H₀. A potência é a área da mesma região com H_A, e o enunciado não diz qual é H_A.")])

# ---------------------------------------------------------------- σ desconhecido
SE_TAB = "".join(f'<tr><td class="num">{x}</td><td class="num">{x - XB2:.1f}</td><td class="num">{(x - XB2) ** 2:.2f}</td></tr>' for x in EX2)
desconhecido = r"""
<p>O teste z divide por \(\sigma_{\bar x} = \sigma/\sqrt n\), e para isso precisa de \(\sigma\), o desvio padrão de uma medição. Nos
exemplos da 0007, \(\sigma\) vinha no enunciado: o QI de uma pessoa tem \(\sigma = 15\). Quase sempre ninguém sabe
\(\sigma\). O que fazer então?</p>
""" + quote(r"""<p>For the \(z\)-test, we assumed that the variance of the underlying distribution of the data was known. However, it is often the case
that we don’t know \(\sigma\) and therefore we must estimate it from the data. In these cases, we use a one sample \(t\)-test instead of a
\(z\)-test and the studentized mean in place of the standardized mean</p>""", src("§5.4")) + r"""
<p>A estimativa de \(\sigma^2\) feita com os dados \(x_1, \dots, x_n\) é a <b>variância amostral</b>:</p>
$$s^2 = \frac{1}{n - 1} \sum_{i=1}^{n} (x_i - \bar x)^2$$
<ul class="spaced">
<li>\(x_i - \bar x\): a distância de cada dado até a média amostral \(\bar x\).</li>
<li>A soma dos quadrados dessas distâncias é dividida por \(n - 1\), e não por \(n\). É a definição que o MIT18 usa.</li>
<li>\(s = \sqrt{s^2}\) é o <b>desvio padrão amostral</b>, a estimativa de \(\sigma\).</li>
</ul>
<p>O MIT18 calcula \(s^2\) para os dados 1, 2, 3, 6, −1. São \(n = 5\) dados, com \(\bar x = 11/5 = 2.2\):</p>
<table style="width:auto"><tr><th class="num">\(x_i\)</th><th class="num">\(x_i - \bar x\)</th><th class="num">\((x_i - \bar x)^2\)</th></tr>
""" + SE_TAB + rf"""<tr><th>soma</th><th></th><th class="num">{sum((x - XB2) ** 2 for x in EX2):.2f}</th></tr></table>
$$s^2 = \frac{{26.8}}{{5 - 1}} = 6.7 \qquad s = \sqrt{{6.7}} = 2.588$$
<p>No teste z, o denominador era \(\sigma_{{\bar x}} = \sigma/\sqrt n\), o desvio padrão da média amostral. Sem \(\sigma\), ele é trocado por
\(s/\sqrt n\), o <b>desvio padrão estimado da média</b>. Com os 5 dados:</p>
$$\frac{{s}}{{\sqrt n}} = \frac{{2.588}}{{\sqrt 5}} = 1.158$$
<p>São duas coisas diferentes. \(\sigma_{{\bar x}}\) é um número fixo, que se conhece quando \(\sigma\) é conhecido. \(s/\sqrt n\) muda de uma
amostra para outra, porque \(s\) é calculado com os dados.</p>
""" + check(
    r"""<p>Dados 3, 7, 8, 10. \(\bar x\) = """ + num("7", "0.005", "3rem") + r""", \(s^2\) = """ + num("26/3", "0.01")
    + r""" e \(s/\sqrt n\) = """ + num(f"{math.sqrt(S2O) / 2:.4f}", "0.005") + "</p>"
    + tip(r"Monte a tabela: \(x_i - \bar x\), depois o quadrado, depois a soma. Divida por \(n - 1 = 3\). Para \(s/\sqrt n\), \(\sqrt 4 = 2\)."),
    f"Isso. x̄ = 28/4 = 7. As distâncias são −4, 0, 1, 3, e os quadrados 16, 0, 1, 9, com soma 26. s² = 26/3 = 8.667, s = 2.944 e "
    f"s/√n = 2.944/2 = {math.sqrt(S2O) / 2:.3f}.")

# ---------------------------------------------------------------- a distribuição t
nz = curve(lambda x: math.exp(-x * x / 2) / math.sqrt(2 * math.pi), lt, ht)
t2c = curve(lambda x: t_pdf(x, 2), lt, ht)
distt = r"""
<p>No teste z, \(z = (\bar x - \mu_0)/\sigma_{\bar x}\) segue \(N(0, 1)\) com \(H_0\). Trocando \(\sigma_{\bar x}\) por \(s/\sqrt n\), a conta
passa a ter dois números aleatórios, \(\bar x\) e \(s\). Quando \(s\) sai menor que \(\sigma\), a estatística fica maior do que \(z\) ficaria,
e valores longe de 0 ficam mais comuns. A distribuição dela é a <b>distribuição t</b>:</p>
""" + quote(r"""<p>The \(t\)-distribution is symmetric and bell-shaped like the normal distribution. It has a parameter \(df\) which stands for degrees of
freedom. For \(df\) small the \(t\)-distribution has more probability in its tails than the standard normal distribution. As \(df\) increases
\(t(df)\) becomes more and more like the standard normal distribution.</p>""", src("§5.2")) + r"""
<p>Os <b>graus de liberdade</b> \(df\) são o parâmetro da t. No teste t de uma amostra, \(df = n - 1\). O MIT18 não prova que a estatística
segue uma t; ele usa o resultado:</p>
""" + quote(r"""<p>In this case, we make use of a theorem that says, for normal data the Studentized mean follows a \(t\)-distribution.</p>""",
            src("§5.4, <i>Important note</i>")) + pdf_plot(
    [("N(0, 1)", nz, ACC, False, U(.35, lt, ht), .405), ("t(2)", t2c, MUT, True, U(2.4, lt, ht), .085)],
    "A Normal padrão e a t com 2 graus de liberdade. A t(2) tem o pico mais baixo e as pontas mais altas: mais probabilidade longe de 0.",
    xlabel="x", xlo=lt, xscale=ht - lt, ymax=.45) + r"""
<h3>A tabela t</h3>
<p>A tabela t dá os valores críticos: \(t_{df,\,p}\) é o ponto com área \(p\) à direita numa t com \(df\) graus de liberdade. É o mesmo papel
do \(z_\alpha\) na Normal. (O MIT18 escreve \(t_{0.05}\) e diz os graus de liberdade no texto.) O trecho da tabela usado nesta lição:</p>
""" + t_table([3, 4, 10, 18, 48]) + r"""
<p>Com \(df = 4\) e área 0.05 à direita, \(t_{4,\,0.05} = 2.13\). Na Normal, o mesmo ponto é \(z_{0.05} = 1.645\). A ponta da t(4) é mais
pesada, então é preciso ir mais longe para deixar só 0.05 à direita. Descendo uma coluna, os valores se aproximam da linha da Normal, porque
a t fica mais parecida com a Normal quando \(df\) cresce.</p>
<p>A tabela também se usa ao contrário, para o p-valor. Ela não dá a área para qualquer \(t\), só para as colunas. Para \(t = 1.90\) com
\(df = 4\), procure na linha 4 entre que colunas 1.90 cai:</p>
$$t_{4,\,0.10} = 1.53 \;<\; 1.90 \;<\; 2.13 = t_{4,\,0.05}$$
<p>A área à direita de 1.90 fica entre 0.05 e 0.10. O valor exato, com software, é 0.065.</p>
<p>Para a ponta esquerda, use a simetria: o ponto com área \(p\) à esquerda é \(-t_{df,\,p}\).</p>
""" + check(
    r"""<p>Com \(df = 3\): o ponto com área 0.025 à direita é """ + num("3.18", "0.005") + r""". Para \(t = 2.0\), a área à direita fica
entre """ + num("0.05", "0.001") + " e " + num("0.10", "0.001") + "</p>"
    + tip(r"Linha 3 da tabela. 2.0 fica entre duas casas dessa linha; as colunas dessas casas são as áreas."),
    "Isso. Na linha 3, a coluna 0.025 dá 3.18. Na mesma linha, 1.64 < 2.0 < 2.35, e essas casas estão nas colunas 0.10 e 0.05.")

# ---------------------------------------------------------------- teste t de uma amostra
t4c = curve(lambda x: t_pdf(x, 4), lt2, ht2)
tuma = r"""
<p>O <b>teste t de uma amostra</b> é o teste z com \(s/\sqrt n\) no lugar de \(\sigma_{\bar x}\) e a t no lugar da Normal:</p>
""" + quote(r"""<ul>
<li>Data: we assume \(x_1, x_2, \dots, x_n \sim N(\mu, \sigma^2)\), where both \(\mu\) and \(\sigma\) are unknown.</li>
<li>Null hypothesis: \(\mu = \mu_0\) for some specific value \(\mu_0\)</li>
<li>Test statistic: \(t = \dfrac{\bar x - \mu_0}{s/\sqrt n}\) […] Here \(t\) is called the Studentized mean and \(s^2\) is called the sample
variance. The latter is an estimate of the true variance \(\sigma^2\).</li>
<li>Null distribution: \(\phi(t \mid H_0)\) is the pdf of \(T \sim t(n-1)\), the \(t\) distribution with \(n - 1\) degrees of freedom.</li>
</ul>""", src("§5.4")) + r"""
<p>A <b>estatística t</b> (o MIT18 diz <i>Studentized mean</i>) se lê como a z: a distância entre o observado e o esperado com \(H_0\), medida
agora no desvio padrão estimado da média.</p>
$$t = \frac{\overbrace{\bar x}^{\text{observado}} - \overbrace{\mu_0}^{\text{esperado com } H_0}}{\underbrace{s/\sqrt{n}}_{\text{desvio estimado da média}}}$$
<p>O que muda em relação ao teste z:</p>
<table style="width:auto">
<tr><th></th><th>teste z</th><th>teste t de uma amostra</th></tr>
<tr><td>\(\sigma\)</td><td>conhecido</td><td>desconhecido</td></tr>
<tr><td>denominador</td><td>\(\sigma_{\bar x} = \sigma/\sqrt n\)</td><td>\(s/\sqrt n\)</td></tr>
<tr><td>distribuição nula</td><td>\(N(0, 1)\)</td><td>\(t(n - 1)\)</td></tr>
<tr><td>valor crítico (à direita)</td><td>\(z_\alpha\)</td><td>\(t_{n-1,\,\alpha}\)</td></tr>
</table>
<p>A região de rejeição segue a mesma tabela dos três lados do teste z, com \(t_{n-1,\,\alpha}\) no lugar de \(z_\alpha\):</p>
<table style="width:auto">
<tr><th>\(H_A\)</th><th>rejeita \(H_0\) se</th></tr>
<tr><td>\(\mu > \mu_0\) (à direita)</td><td>\(t \ge t_{n-1,\,\alpha}\)</td></tr>
<tr><td>\(\mu < \mu_0\) (à esquerda)</td><td>\(t \le -t_{n-1,\,\alpha}\)</td></tr>
<tr><td>\(\mu \ne \mu_0\) (bilateral)</td><td>\(|t| \ge t_{n-1,\,\alpha/2}\)</td></tr>
</table>
<h3>Exemplo: os dados 1, 2, 3, 6, −1</h3>
<p>O Example 2 do MIT18. Os dados seguem uma Normal com média \(\mu\) e variância desconhecidas.</p>
<ul class="spaced">
<li>\(H_0: \mu = 0\), então \(\mu_0 = 0\).</li>
<li>\(H_A: \mu > 0\), um teste unilateral à direita.</li>
<li>\(\alpha = 0.05\).</li>
<li>\(n = 5\), \(\bar x = 2.2\) e \(s^2 = 6.7\) (a conta da tabela na seção da variância amostral).</li>
</ul>
<p>Como \(\sigma\) é desconhecido, o teste é o t de uma amostra, com \(df = 5 - 1 = 4\):</p>
""" + rf"""$$\begin{{aligned}}
\frac{{s}}{{\sqrt n}} &= \frac{{\sqrt{{6.7}}}}{{\sqrt 5}} = 1.158 \\[6pt]
t &= \frac{{\bar x - \mu_0}}{{s/\sqrt n}} = \frac{{2.2 - 0}}{{1.158}} = {T2:.3f}
\end{{aligned}}$$
<p>Na tabela, \(t_{{4,\,0.05}} = 2.13\). Rejeita-se \(H_0\) se \(t \ge 2.13\). Como \(t = 1.90 < 2.13\), os dados não sustentam rejeitar
\(H_0\). Pelo p-valor, a mesma decisão: \(P(T \ge 1.90)\) fica entre 0.05 e 0.10 (seção da tabela t), e o MIT18 dá o valor exato:</p>
""" + quote(r"""<p>\(p = P(T > t) = P(T > 1.901) = \) 1-pt(1.901,4) \( = 0.065\)</p>
<p>Since \(p > 0.05\), we do not reject the null hypothesis.</p>""", src("§5.4, Example 2")) + pdf_plot(
    [("t(4)", t4c, ACC, False, U(.3, lt2, ht2), .395)],
    "Distribuição nula t(4). A área pintada, à direita de 2.13, é α = 0.05; a área hachurada, à direita de 1.90, é o p-valor 0.065, maior que a pintada.",
    xlabel="t", xlo=lt2, xscale=ht2 - lt2, ymax=.43, ticks=range(-1, 5),
    fills=[(right_of(t4c, U(2.13, lt2, ht2)), ACC, "α", U(2.9, lt2, ht2), .045),
           (right_of(t4c, U(T2, lt2, ht2)), MUT, "p", U(2.02, lt2, ht2), .022, "hatch")],
    marks=[(U(2.13, lt2, ht2), lambda u: .2, "2.13", ACC), (U(T2, lt2, ht2), lambda u: .13, "1.90", MUT)]) + r"""
<h3>E se \(\sigma\) fosse conhecido?</h3>
<p>Suponha que alguém dissesse \(\sigma = \sqrt{6.7}\), o mesmo valor de \(s\). A conta daria o mesmo número, agora chamado \(z\), mas a
distribuição nula seria a \(N(0, 1)\):</p>
<table style="width:auto">
<tr><th></th><th class="num">estatística</th><th class="num">valor crítico</th><th class="num">p-valor</th><th>decisão</th></tr>
<tr><td>\(\sigma\) conhecido (z)</td><td class="num">1.901</td><td class="num">1.645</td><td class="num">0.029</td><td>rejeita \(H_0\)</td></tr>
<tr><td>\(\sigma\) desconhecido (t)</td><td class="num">1.901</td><td class="num">2.13</td><td class="num">0.065</td><td>não rejeita</td></tr>
</table>
<p>Com \(\sigma\) estimado, há mais incerteza, e a t pede uma evidência maior para rejeitar \(H_0\).</p>
""" + check(
    r"""<p>O problema de aula 2 do MIT18: os dados 2, 4, 4, 10 vêm de \(N(\mu, \sigma^2)\). \(H_0: \mu = 0\), \(H_A: \mu \ne 0\) e
\(\alpha = 0.05\). A média é \(\bar x = 5\).</p>
<p>(b) Com \(\sigma^2 = 16\) conhecida: \(z\) = """ + num("2.5", "0.005") + r""" e o p-valor bilateral é """
    + num(f"{2 * (1 - Phi(2.5)):.4f}", "0.002") + r""". A linha da tabela: \(\Phi(2.50) = 0.9938\).</p>
<p>(c) Com \(\sigma^2\) desconhecida: \(s^2\) = """ + num("12", "0.01", "3rem") + r""", \(t\) = """ + num(f"{TP2:.4f}", "0.005")
    + r""" e a região de rejeição é \(|t| \ge\) """ + num("3.18", "0.005") + "</p>"
    + tip(r"(b) \(\sigma = 4\) e \(\sigma_{\bar x} = 4/\sqrt 4 = 2\). (c) \(df = 4 - 1 = 3\); bilateral, então a coluna é \(\alpha/2 = 0.025\)."),
    f"Isso. (b) σ_x̄ = 4/2 = 2 e z = (5 − 0)/2 = 2.5; p = 2(1 − 0.9938) = 0.0124 < 0.05, rejeita-se H₀. "
    f"(c) distâncias −3, −1, −1, 5, quadrados 9 + 1 + 1 + 25 = 36, s² = 36/3 = 12; s/√n = √12/2 = √3 = 1.732; t = 5/1.732 = {TP2:.3f}. "
    "Com df = 3 e α/2 = 0.025, a tabela dá 3.18, e 2.887 < 3.18: não se rejeita H₀. O MIT18 dá p ≈ 0.063. "
    "É a tabela acima de novo: com σ conhecido rejeita, com σ estimado não.")

# ---------------------------------------------------------------- teste t de duas amostras
tduas = r"""
<p>Até aqui, \(H_0\) comparava uma média com um número fixo, \(\mu_0\). E quando a pergunta compara dois grupos, como dois tratamentos, e
nenhuma das duas médias é conhecida?</p>
""" + quote(r"""<ul>
<li>Data: We assume we have two sets of data drawn from normal distributions
\(x_1, x_2, \dots, x_n \sim N(\mu_1, \sigma^2)\), \(y_1, y_2, \dots, y_m \sim N(\mu_2, \sigma^2)\)
where the means \(\mu_1\) and \(\mu_2\) and the variance \(\sigma^2\) are all unknown. Notice the assumption that the two distributions have
the same variance. Also notice that there are \(n\) samples in the first group and \(m\) samples in the second.</li>
<li>Null hypothesis: \(\mu_1 = \mu_2\) (the values of \(\mu_1\) and \(\mu_2\) are not specified)</li>
<li>Test statistic: \(t = \dfrac{\bar x - \bar y}{s_p}\), where \(s_p^2\) is the pooled variance
\(s_p^2 = \dfrac{(n-1)s_x^2 + (m-1)s_y^2}{n + m - 2}\left(\dfrac{1}{n} + \dfrac{1}{m}\right)\)
Here \(s_x^2\) and \(s_y^2\) are the sample variances of the \(x_i\) and \(y_j\) respectively. […]</li>
<li>Null distribution: \(\phi(t \mid H_0)\) is the pdf of \(T \sim t(n + m - 2)\).</li>
</ul>""", src("§5.5")) + r"""
<p>O <b>teste t de duas amostras</b> compara as médias amostrais \(\bar x\) e \(\bar y\) de dois grupos. Os dois grupos têm a mesma
variância \(\sigma^2\), desconhecida. \(H_0\) diz que as médias são iguais, então com \(H_0\) espera-se \(\bar x - \bar y\) perto de 0.</p>
<p>O denominador \(s_p\) junta as duas variâncias amostrais em duas etapas:</p>
$$s_p^2 = \underbrace{\frac{(n-1)s_x^2 + (m-1)s_y^2}{n + m - 2}}_{\text{média ponderada de } s_x^2 \text{ e } s_y^2} \cdot \left(\frac{1}{n} + \frac{1}{m}\right)$$
<ul class="spaced">
<li>A fração é uma média de \(s_x^2\) e \(s_y^2\) com pesos \(n - 1\) e \(m - 1\): o grupo com mais dados pesa mais. Ela estima \(\sigma^2\),
a variância de uma medição.</li>
<li>Multiplicar por \(\dfrac{1}{n} + \dfrac{1}{m}\) passa da variância de uma medição para a variância de \(\bar x - \bar y\). É o mesmo passo
de dividir por \(n\) no teste de uma amostra.</li>
<li>\(s_p\) é o <b>desvio padrão estimado de \(\bar x - \bar y\)</b>. O MIT18 avisa que outros livros chamam a fração sozinha de "pooled
variance":</li>
</ul>
""" + quote(r"""<p>[…] and what we called the pooled variance they point out is the estimated variance of \(\bar x - \bar y\).</p>""",
            src("§5.5, Note 1")) + r"""
<p>Lida em palavras, a estatística tem a forma de sempre:</p>
$$t = \frac{\overbrace{\bar x - \bar y}^{\text{diferença observada}} - \overbrace{0}^{\text{esperada com } H_0}}{\underbrace{s_p}_{\text{desvio estimado de } \bar x - \bar y}}
\qquad df = n + m - 2$$
<h3>Qual hipótese é a nula?</h3>
""" + quote(r"""<p>The null hypothesis is often the ‘cautious hypothesis’. The lower we set the significance level, the more “evidence” we will
require before rejecting our cautious hypothesis in favor of a more sensational alternative.</p>""", src("§3.1, Notes")) + r"""
<p>Com dois grupos, a hipótese cautelosa é "as médias são iguais": nada mudou. \(H_A\) é o que se quer mostrar, como "o tratamento novo dá
média maior". O sinal de \(\bar x - \bar y\) decide o lado. Com \(\bar x\) do primeiro grupo:</p>
<table style="width:auto">
<tr><th>\(H_A\)</th><th>rejeita \(H_0\) se</th></tr>
<tr><td>\(\mu_1 > \mu_2\) (à direita)</td><td>\(t \ge t_{n+m-2,\,\alpha}\)</td></tr>
<tr><td>\(\mu_1 < \mu_2\) (à esquerda)</td><td>\(t \le -t_{n+m-2,\,\alpha}\)</td></tr>
<tr><td>\(\mu_1 \ne \mu_2\) (bilateral)</td><td>\(|t| \ge t_{n+m-2,\,\alpha/2}\)</td></tr>
</table>
<h3>Exemplo: a duração da gravidez</h3>
<p>O Example 3 do MIT18:</p>
""" + quote(r"""<p>Example 3. The following data comes from a real study in which 1408 women were admitted to a maternity hospital for (i) medical
reasons or through (ii) unbooked emergency admission. The duration of pregnancy is measured in complete weeks from the beginning of the last
menstrual period.</p>""", src("§5.5")) + rf"""
<ul class="spaced">
<li>Grupo médico: \(n = 775\), \(\bar x = 39.08\) semanas, \(s_x^2 = 7.77\).</li>
<li>Grupo de emergência: \(m = 633\), \(\bar y = 39.60\) semanas, \(s_y^2 = 4.95\).</li>
<li>\(H_0: \mu_1 = \mu_2\) e \(H_A: \mu_1 \ne \mu_2\), bilateral: a pergunta é se a duração média difere.</li>
</ul>
$$\begin{{aligned}}
\text{{média ponderada}} &= \frac{{774 \cdot 7.77 + 632 \cdot 4.95}}{{775 + 633 - 2}} = \frac{{6013.98 + 3128.40}}{{1406}} = {W3:.3f} \\[6pt]
s_p^2 &= {W3:.3f} \cdot \left(\frac{{1}}{{775}} + \frac{{1}}{{633}}\right) = {W3:.3f} \cdot 0.002870 = {SP3 ** 2:.4f} \\[6pt]
s_p &= \sqrt{{{SP3 ** 2:.4f}}} = {SP3:.4f} \\[6pt]
t &= \frac{{39.08 - 39.60}}{{{SP3:.4f}}} = \frac{{-0.52}}{{{SP3:.4f}}} = {T3:.3f}
\end{{aligned}}$$
<p>São \(df = 1406\) graus de liberdade. Com tantos graus de liberdade, a t é quase a Normal (a última linha da tabela t), e o corte bilateral
com \(\alpha = 0.05\) fica em 1.96. Como \(|t| = 3.81 \ge 1.96\), rejeita-se \(H_0\): as durações médias diferem. O p-valor, com software, é
0.00015. O MIT18 termina com uma ressalva sobre a hipótese de variâncias iguais:</p>
""" + quote(r"""<p>We assumed the data was normal and that the two groups had equal variances. Given the large difference between the sample variances
this assumption may not be warranted.</p>""", src("§5.5, Example 3")) + check(
    r"""<p>Duas turmas fizeram a mesma prova. A turma A tem \(n = 5\) alunos, com \(\bar x = 72\) e \(s_x^2 = 40\). A turma B tem \(m = 7\),
com \(\bar y = 65\) e \(s_y^2 = 50\). \(H_0: \mu_A = \mu_B\), \(H_A: \mu_A > \mu_B\) e \(\alpha = 0.05\).</p>
<p>Média ponderada das variâncias: """ + num(f"{WC:g}", "0.01") + r"""</p>
<p>\(s_p^2\) = """ + num(f"{SPC2:.4f}", "0.01") + r""" e \(t\) = """ + num(f"{TC:.4f}", "0.006") + r"""</p>
<p>Graus de liberdade: """ + num("10", "0.01", "3rem") + r""" e valor crítico: """ + num("1.81", "0.005") + "</p>"
    + tip(r"Pesos \(n - 1 = 4\) e \(m - 1 = 6\), divididos por \(n + m - 2\). Depois multiplique por \(1/5 + 1/7\). "
          r"Unilateral à direita: coluna \(\alpha = 0.05\) da tabela t."),
    f"Isso. Média ponderada (4 · 40 + 6 · 50)/10 = 460/10 = 46. s_p² = 46 · (1/5 + 1/7) = 46 · 0.3429 = {SPC2:.2f}, s_p = {math.sqrt(SPC2):.3f}, "
    f"t = (72 − 65)/{math.sqrt(SPC2):.3f} = {TC:.3f}. df = 5 + 7 − 2 = 10, e a linha 10, coluna 0.05, dá 1.81. Como {TC:.2f} < 1.81, os dados não "
    "sustentam rejeitar H₀, por pouco.")

# ---------------------------------------------------------------- qual teste
qual = r"""
<div class="callout"><p><b>Qual teste usar.</b> Olhe o que o enunciado diz de \(\sigma\) e quantos grupos há.</p>
<table style="width:auto">
<tr><th>o enunciado dá</th><th>teste</th><th>estatística</th><th>distribuição nula</th></tr>
<tr><td>um grupo, \(\sigma\) conhecido</td><td>z</td><td>\(\dfrac{\bar x - \mu_0}{\sigma/\sqrt n}\)</td><td>\(N(0, 1)\)</td></tr>
<tr><td>um grupo, \(\sigma\) desconhecido</td><td>t de uma amostra</td><td>\(\dfrac{\bar x - \mu_0}{s/\sqrt n}\)</td><td>\(t(n - 1)\)</td></tr>
<tr><td>dois grupos, variâncias desconhecidas e iguais</td><td>t de duas amostras</td><td>\(\dfrac{\bar x - \bar y}{s_p}\)</td><td>\(t(n + m - 2)\)</td></tr>
</table></div>
""" + mc(
    r"Uma máquina deveria encher pacotes com 500 g. Pesam-se 12 pacotes, com \(\bar x = 497\) g e \(s = 4\) g; ninguém sabe o \(\sigma\) da "
    r"máquina. Qual é o teste e a sua distribuição nula?",
    [(r"t de uma amostra, com distribuição \(t(11)\)", True,
      "Isso. Um grupo só, comparado com o número fixo 500, e σ desconhecido: t de uma amostra com df = 12 − 1 = 11."),
     (r"t de uma amostra, com distribuição \(t(12)\)", False,
      "O teste está certo, mas os graus de liberdade são n − 1 = 11, e não n."),
     (r"teste z (\(s\) no lugar de \(\sigma\)), com \(N(0, 1)\)", False,
      "Com σ estimado por s, a estatística não segue a N(0, 1), e sim a t(n − 1) = t(11).")])

# ---------------------------------------------------------------- objetivo
t18c = curve(lambda x: t_pdf(x, 18), lt, ht)
t48c = curve(lambda x: t_pdf(x, 48), lt, ht)
objetivo = r"""
<p><b>Notação da P2.</b> A P2 escreve \(H_1\) para a hipótese alternativa, que o MIT18 chama de \(H_A\). Ela chama de "região de aceitação"
a região de não rejeição. E, quando pergunta se "\(H_0\) é verdadeira ou não", a resposta de um teste é rejeitar ou não rejeitar \(H_0\);
o teste nunca prova que \(H_0\) é verdadeira.</p>
<h3>P2-23.2 Q3</h3>
""" + quote(r"""<p>Suponha um serviço de busca na web cujo tempo médio de resposta é de 50ms. Uma nova versão do serviço foi desenvolvida na
tentativa de diminuir o tempo de resposta. Nesta nova versão, o tempo médio de resposta é de 45ms. Foram coletadas 10 amostras para o sistema
antigo e 10 amostras para o sistema novo. As variâncias são desconhecidas mas são iguais, sendo a variância amostral para ambos os sistemas
100ms².</p>
<p>1. (1.0) Formule um teste para saber se a nova versão do serviço oferece um tempo de resposta menor que a versão atual.</p>
<p>2. (1.0) A partir da estatística do teste, calcule as regiões de aceitação e rejeição do teste e indique se a hipótese \(H_0\) é verdadeira
ou não. Considere \(\alpha = 0.05\).</p>""", f'<a href="{P2}">P2-23.2</a>, 3ª questão', lang="pt-BR") + r"""
<p>Os números, com o primeiro grupo sendo o sistema novo:</p>
<ul class="spaced">
<li>Sistema novo: \(n = 10\) amostras, média amostral \(\bar x = 45\) ms, variância amostral \(s_x^2 = 100\).</li>
<li>Sistema antigo: \(m = 10\) amostras, média amostral \(\bar y = 50\) ms, variância amostral \(s_y^2 = 100\).</li>
</ul>
<h3>1. Formular o teste</h3>
""" + mc(
    r"Com \(\mu_1\) a média do sistema novo e \(\mu_2\) a do antigo, quais são as hipóteses?",
    [(r"\(H_0: \mu_1 = \mu_2\); \(H_1: \mu_1 < \mu_2\)", True,
      "Isso. A hipótese cautelosa é \"nada mudou\", e a nova versão ser mais rápida é o que se quer mostrar, então vai em H₁. "
      "Também se escreve H₀: μ₁ ≥ μ₂; a conta usa a fronteira μ₁ = μ₂."),
     (r"\(H_0: \mu_1 < \mu_2\); \(H_1: \mu_1 = \mu_2\)", False,
      "Está trocado. \"A nova versão é mais rápida\" é a afirmação que se quer mostrar, então vai em H₁. Na cópia da prova, essa troca levou zero."),
     (r"\(H_0: \mu_1 = \mu_2\); \(H_1: \mu_1 \ne \mu_2\)", False,
      "A pergunta é se a nova versão é mais rápida, um lado só. Com ≠, um sistema novo mais lento também contaria a favor de H₁.")]) + mc(
    "Qual teste e qual distribuição nula?",
    [(r"t de duas amostras, com distribuição \(t(18)\)", True,
      "Isso. Dois grupos, variâncias desconhecidas e iguais: t de duas amostras, com df = 10 + 10 − 2 = 18."),
     (r"t de duas amostras, com distribuição \(t(19)\)", False,
      "O teste está certo, mas são n + m − 2 = 18 graus de liberdade."),
     (r"t de uma amostra, com distribuição \(t(9)\)", False,
      "O t de uma amostra compara um grupo com um número fixo. Aqui as duas médias vêm de amostras: t de duas amostras, df = 18.")]) + check(
    r"""<p>Média ponderada das variâncias: """ + num("100", "0.01") + r"""</p>
<p>\(s_p^2\) = """ + num("20", "0.01", "3rem") + r""", \(s_p\) = """ + num(f"{math.sqrt(20):.4f}", "0.005") + r""" e
\(t = (\bar x - \bar y)/s_p\) = """ + num(f"{TQ:.4f}", "0.005") + "</p>"
    + tip(r"As duas variâncias amostrais são 100, então a média ponderada também é 100. Depois multiplique por \(1/10 + 1/10\)."),
    f"Isso. Média ponderada (9 · 100 + 9 · 100)/18 = 100. s_p² = 100 · (1/10 + 1/10) = 20, s_p = √20 = 4.472. "
    f"t = (45 − 50)/4.472 = {TQ:.3f}. O sinal é negativo porque o sistema novo teve média menor.") + r"""
<h3>2. Regiões e decisão</h3>
""" + check(
    r"""<p>Com \(H_1: \mu_1 < \mu_2\), a região de rejeição fica na ponta esquerda. O valor crítico: rejeita-se \(H_0\) se \(t \le\) """
    + num("-1.73", "0.005") + r"""</p>
<p>A região de aceitação é \(t >\) o mesmo número, e \(t\) calculado é """ + num(f"{TQ:.3f}", "0.005") + "</p>"
    + tip(r"Linha 18 da tabela t, coluna 0.05 (unilateral). Na ponta esquerda, use a simetria: \(-t_{18,\,0.05}\)."),
    f"Isso. A linha 18, coluna 0.05, dá 1.73, então a região de rejeição é t ≤ −1.73 e a de aceitação é t > −1.73. t = {TQ:.2f} fica na de aceitação.") + mc(
    r"Com \(t = -1.12\) e a região de rejeição \(t \le -1.73\), o que se responde?",
    [(r"não se rejeita \(H_0\): \(t\) caiu na região de aceitação", True,
      "Isso. A nova versão teve média menor, mas a diferença de 5 ms está a 1.12 desvios estimados de 0, e não basta para α = 0.05. "
      "A P2 não tem gabarito oficial; esta resposta foi calculada aqui."),
     (r"rejeita-se \(H_0\): a média nova, 45, é menor que 50", False,
      "45 < 50 nos dados, mas a pergunta é se a diferença passa do que o acaso explica. t = −1.12 não chega a −1.73."),
     (r"\(H_0\) é verdadeira: \(t\) caiu na região de aceitação", False,
      "O teste não prova H₀. Cair na região de aceitação quer dizer que os dados não sustentam rejeitar H₀.")]) + pdf_plot(
    [("t(18)", t18c, ACC, False, U(.3, lt, ht), .41)],
    f"Distribuição nula t(18). A área pintada, à esquerda de −1.73, é α = 0.05: a região de rejeição. O t = −{-TQ:.2f} fica fora dela.",
    xlabel="t", xlo=lt, xscale=ht - lt, ymax=.44,
    fills=[(left_of(t18c, U(-1.73, lt, ht)), ACC, "α = 0.05", U(-3.1, lt, ht), .06)],
    marks=[(U(-1.73, lt, ht), lambda u: .2, "−1.73", ACC), (U(TQ, lt, ht), lambda u: .03, f"−{-TQ:.2f}", MUT, "ur")]) + r"""
<h3>MEX2 18</h3>
""" + quote(r"""<p>Problem 18. \(t\)-test Suppose we have 49 data points with sample mean 6.25 and sample variance 36. We want to test the following
hypotheses:</p>
<p>(a) \(H_0\): the data is drawn from \(N(4, \sigma^2)\), where \(\sigma\) is unknown. \(H_A\): the data is drawn from \(N(\mu, \sigma^2)\)
where \(\mu \ne 4\). Test for significance at the \(\alpha = 0.05\) level. Use the \(t\)-table to find the \(p\) value.</p>
<p>(b) Draw a picture showing the null pdf, the rejection region and the area used to compute the \(p\)-value for part (a).</p>""",
            f'<a href="{MEX2}">MEX2</a>, problema 18') + r"""
<ul class="spaced">
<li>\(n = 49\), \(\bar x = 6.25\), \(s^2 = 36\), então \(s = 6\).</li>
<li>\(H_0: \mu = 4\), então \(\mu_0 = 4\). \(H_A: \mu \ne 4\), bilateral.</li>
<li>\(\sigma\) desconhecido: teste t de uma amostra.</li>
</ul>
""" + check(
    r"""<p>\(s/\sqrt n\) = """ + num("6/7", "0.003") + r""", \(t\) = """ + num("2.625", "0.005") + r""" e \(df\) = """
    + num("48", "0.01", "3rem") + r"""</p>
<p>Região de rejeição: \(|t| \ge\) """ + num("2.01", "0.005") + r"""</p>
<p>Pela linha 48 da tabela, o p-valor bilateral fica entre """ + num("0.01", "0.0005") + " e " + num("0.02", "0.0005") + "</p>"
    + tip(r"Bilateral: a região usa a coluna \(\alpha/2 = 0.025\). Para o p-valor, ache entre que casas da linha 48 o 2.625 cai e dobre "
          r"as áreas das colunas, porque o p-valor soma as duas pontas."),
    "Isso. s/√n = 6/7 = 0.857 e t = (6.25 − 4)/0.857 = 2.625, com df = 49 − 1 = 48. A linha 48, coluna 0.025, dá 2.01, e 2.625 ≥ 2.01: rejeita-se H₀. "
    "Na linha 48, 2.41 < 2.625 < 2.68, nas colunas 0.010 e 0.005; dobrando, p fica entre 0.01 e 0.02 (o valor exato é 0.0116). "
    f"O <a href='{MEX2G}'>MEX2G</a> escreve p < 0.01; pela própria tabela, 2.625 não chega a 2.68, então o certo é entre 0.01 e 0.02. "
    "A decisão é a mesma.") + r"""
<p>(b) O esboço: a curva t(48), com as duas pontas além de ±2.01 pintadas (\(\alpha = 0.05\)) e as áreas além de ±2.625 hachuradas (o
p-valor, dentro das pintadas).</p>
""" + pdf_plot(
    [("t(48)", t48c, ACC, False, U(.3, lt, ht), .41)],
    "Distribuição nula t(48). As áreas pintadas, além de ±2.01, somam α = 0.05; as hachuradas, além de ±2.625, somam o p-valor 0.012, um pedaço das pintadas.",
    xlabel="t", xlo=lt, xscale=ht - lt, ymax=.44,
    fills=[(right_of(t48c, U(2.01, lt, ht)), ACC, "α/2", U(2.3, lt, ht), .085),
           (left_of(t48c, U(-2.01, lt, ht)), ACC, "α/2", U(-2.3, lt, ht), .085),
           (right_of(t48c, U(T18, lt, ht)), MUT, "", 0, 0, "hatch"),
           (left_of(t48c, U(-T18, lt, ht)), MUT, "", 0, 0, "hatch")],
    marks=[(U(2.01, lt, ht), lambda u: .2, "2.01", ACC), (U(-2.01, lt, ht), lambda u: .2, "−2.01", ACC),
           (U(T18, lt, ht), t48c, "2.625", MUT, "ur")])

# ---------------------------------------------------------------- receita
receita = r"""
<div class="callout"><p>Teste t, passo a passo:</p>
<ol class="spaced">
<li>Hipóteses: \(H_0\) é a cautelosa ("a média é \(\mu_0\)", "as médias são iguais"); \(H_A\) é o que se quer mostrar. O sinal de \(H_A\) dá o lado.</li>
<li>Teste: um grupo com \(\sigma\) desconhecido, t de uma amostra; dois grupos com variâncias desconhecidas e iguais, t de duas amostras.</li>
<li>Estatística: \(t = (\bar x - \mu_0)/(s/\sqrt n)\) com \(df = n - 1\), ou \(t = (\bar x - \bar y)/s_p\) com \(df = n + m - 2\). Para \(s_p^2\), primeiro a média ponderada de \(s_x^2\) e \(s_y^2\), depois \(\times (1/n + 1/m)\).</li>
<li>Região de rejeição: na linha \(df\) da tabela t, coluna \(\alpha\) (unilateral) ou \(\alpha/2\) (bilateral); à esquerda, com sinal negativo.</li>
<li>Decisão: rejeite \(H_0\) se \(t\) cair na região. Senão, "os dados não sustentam rejeitar \(H_0\)".</li>
<li>p-valor pela tabela: ache entre que casas da linha \(df\) o \(|t|\) cai; as colunas dão o intervalo da área de uma ponta (dobre se for bilateral).</li>
</ol></div>
"""

# ---------------------------------------------------------------- fontes
fontes = rf"""
<p>O arquivo do <a href="{MIT18}">MIT18</a> tem a nota <i>Null Hypothesis Significance Testing II</i> e os problemas de aula com as soluções.
Esta lição usou a distribuição t (§5.2), o teste t de uma amostra (§5.4, Example 2), o teste t de duas amostras (§5.5, Example 3 e Note 1), a
nota da hipótese cautelosa (§3.1) e, dos problemas de aula, o problema 2 e a discussion question 1. O que ficou de fora:</p>
<table>
<tr><th>trecho</th><th>faz falta na P2?</th><th>por que ficou de fora</th></tr>
<tr><td>§3: os passos de um teste, os erros tipo I e II, a potência</td><td>sim, já visto</td><td>é revisão do MIT17, ensinada na <a href="{L7}">0007</a></td></tr>
<tr><td>§4: perguntas para entender um teste publicado</td><td>não</td><td>roteiro de leitura de artigos, sem conta</td></tr>
<tr><td>§5.1, Examples 1 e 1b: o teste z</td><td>sim, já visto</td><td>é o teste z da 0007; entrou na recordação</td></tr>
<tr><td>§5.3: as funções pt, dt, qt, rt do R</td><td>não</td><td>na prova se usa a tabela t</td></tr>
<tr><td>§5.5, Note 2: duas amostras com variâncias diferentes</td><td>não</td><td>o MIT18 só cita; a conta (teste de Welch) está no MIT19</td></tr>
<tr><td>Problema de aula 1 (moeda, Binomial(10, θ)) e concept questions 1 a 3</td><td>sim, já visto</td><td>são a moeda, o valor crítico e a potência da 0007</td></tr>
<tr><td>Discussion questions 2 a 4 (a revista, Jerry e Jen)</td><td>sim, já visto</td><td>são a ordem da condicional da 0007: \(P(H_0 \mid \text{{rejeitou}})\) precisa de prior</td></tr>
</table>
<div class="callout">Se ficou alguma dúvida, pergunte ao seu professor, que é o agente nesta conversa. Vale um passo da conta, um termo ou "por que isso funciona?".</div>
<p style="font-size:.8rem;color:var(--muted)">As citações em inglês são de J. Orloff e J. Bloom, <i>18.05 Introduction to Probability and Statistics</i>,
Spring 2022, MIT OpenCourseWare, licença CC BY-NC-SA 4.0, e da prova da Profª Rosa Leão (COE241). Trechos omitidos aparecem como […]. Os valores
da tabela t são os da tabela do MEX2 (MIT 18.05), com 2 casas; os de \(\Phi\) saem da Normal padrão com 4 casas.</p>
"""

SPEC = {
    "title": "0008 · Teste t",
    "subtitle": "Lição 0008 · COE241 P2 · MIT18 · variância amostral, distribuição t, teste t de uma e de duas amostras · meta: P2-23.2 Q3 e MEX2 18",
    "sections": [
        {"id": "recordacao", "heading": "Recordação: teste z, p-valor e nível de significância", "html": recordacao},
        {"id": "desconhecido", "heading": "Quando σ é desconhecido: a variância amostral", "html": desconhecido},
        {"id": "distt", "heading": "A distribuição t", "html": distt},
        {"id": "tuma", "heading": "O teste t de uma amostra", "html": tuma},
        {"id": "tduas", "heading": "O teste t de duas amostras", "html": tduas},
        {"id": "qual", "heading": "Qual teste usar", "html": qual},
        {"id": "objetivo", "heading": "O objetivo: P2-23.2 Q3 e MEX2 18", "html": objetivo},
        {"id": "receita", "heading": "Como resolver", "html": receita},
        {"id": "fontes", "heading": "O que ficou de fora do MIT18", "html": fontes},
    ],
    "quiz": [
        {"question": r"Um teste t de uma amostra usa 10 dados. Quantos graus de liberdade tem a distribuição nula?",
         "ref": [("tuma", "O teste t de uma amostra")],
         "options": [
             {"text": "9", "correct": True, "feedback": r"Isso: \(df = n - 1 = 9\)."},
             {"text": "10", "correct": False, "feedback": r"No teste t de uma amostra, \(df = n - 1 = 9\)."},
             {"text": "8", "correct": False, "feedback": r"\(n - 2\) é de duas amostras com o total de dados. Aqui \(df = n - 1 = 9\)."}]},
        {"question": r"Um teste t de duas amostras tem \(n = 12\) e \(m = 15\). Quantos graus de liberdade?",
         "ref": [("tduas", "O teste t de duas amostras")],
         "options": [
             {"text": "25", "correct": True, "feedback": r"Isso: \(df = n + m - 2 = 25\)."},
             {"text": "26", "correct": False, "feedback": r"Cada grupo perde um grau: \(df = n + m - 2 = 25\)."},
             {"text": "27", "correct": False, "feedback": r"Esse é o total de dados. \(df = n + m - 2 = 25\)."}]},
        {"question": r"Com a mesma estatística 1.9 e \(\alpha = 0.05\) unilateral, o teste z rejeita \(H_0\) e o t com \(df = 4\) não. Por quê?",
         "ref": [("distt", "A distribuição t")],
         "options": [
             {"text": "a t tem pontas mais pesadas, e o corte fica em 2.13", "correct": True,
              "feedback": r"Isso: \(t_{4,\,0.05} = 2.13\), mais longe que \(z_{0.05} = 1.645\), porque \(s\) também varia."},
             {"text": "a t tem pontas mais leves, e o corte fica em 1.53", "correct": False,
              "feedback": r"É o contrário: com poucos graus de liberdade, a t tem mais área nas pontas, e o corte com 0.05 vai para 2.13."},
             {"text": "o teste t é bilateral, e o corte fica em 2.78", "correct": False,
              "feedback": r"O lado vem de \(H_A\), e não do teste. Unilateral com \(df = 4\), o corte é \(t_{4,\,0.05} = 2.13\)."}]},
    ],
}

if __name__ == "__main__":
    build(SPEC, ROOT / "lessons" / "0008-teste-t.html")
