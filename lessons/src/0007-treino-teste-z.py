"""Practice page for lesson 0007 (z-test). Build: python lessons/src/0007-treino-teste-z.py

A ladder of one-step items, easy to hard, then MEX2 problems 1 and 17 (MIT 18.05 Spring 2022 practice exam 2).
Answers checked with the MEX2G solution: 1(a) 0.9332, 0.0668, 0.8664, 0.9479; 1(b) 1.64, 1.275, 0.675; 17 z = 1.575, p = 0.1152.
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "assets"))
from build import build, mc  # noqa: E402

MEX2 = "https://drive.google.com/file/d/1GrVVl5QZtlKpjc1ZMferBVI-sTk3rwMA/view"
MEX2G = "https://drive.google.com/file/d/1QqJq3wXWRIiaJaonbzpUTus8JRrpDAgb/view"
L7 = "0007-testes-de-hipoteses.html"


def Phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def T(z):
    """Φ as the table gives it: 4 decimals, rows every 0.05, linear interpolation in between (as MEX2G does)."""
    lo = math.floor(z / .05 + 1e-9) * .05
    a, b = round(Phi(lo), 4), round(Phi(lo + .05), 4)
    return a + (b - a) * (z - lo) / .05


def num(answer, tol="0.002", width="4.5rem"):
    return f'<input data-answer="{answer}" data-tol="{tol}" style="width:{width}">'


def check(body, ok):
    return (f'<div class="check-group" data-ok="{ok}">{body}'
            f'<button class="check">Verificar</button><div class="feedback"></div></div>')


def tip(text):
    return f"<details><summary>Dica</summary><p>{text}</p></details>"


# ---------------------------------------------------------------- numbers
SD, N, MU0, XBAR, MUA = 4, 16, 30, 31.8, 33
SE = SD / math.sqrt(N)                       # σ_x̄ = 1
Z = (XBAR - MU0) / SE                        # 1.8
P1 = 1 - T(Z)                                # 0.0359
Z05 = 1.645
C = MU0 + Z05 * SE                           # 31.645
POW = T((MUA - C) / SE)                      # Φ(1.355) ≈ 0.9123
Z17 = (6.25 - 4) / (10 / 7)                  # 1.575
P17 = 2 * (1 - T(Z17))
assert abs(Z - 1.8) < 1e-9 and round(P1, 4) == .0359 and abs(POW - .9123) < .0005
assert abs(Z17 - 1.575) < 1e-9 and abs(P17 - .1152) < .003   # MEX2G: 0.1152

rows = [round(.05 * k, 2) for k in range(61)]
cols = [rows[i:i + 16] for i in range(0, 61, 16)]
phi_table = ('<table style="width:auto"><tr>' + "".join(r'<th class="num">\(z\)</th><th class="num">\(\Phi(z)\)</th>' for _ in cols) + "</tr>"
             + "".join("<tr>" + "".join(f'<td class="num">{c[i]:.2f}</td><td class="num">{Phi(c[i]):.4f}</td>' if i < len(c) else "<td></td><td></td>"
                                       for c in cols) + "</tr>" for i in range(16)) + "</table>")

# ---------------------------------------------------------------- como usar
intro = rf"""
<p>Cada exercício pede um passo só do <a href="{L7}#testez">teste z da lição 0007</a>, do mais fácil ao mais difícil. Quando um travar, a
dica diz qual seção da 0007 rever. Os dois últimos blocos são problemas do MEX2, a prática de prova do MIT.</p>
<p>A tabela abaixo é a da Normal padrão, \(\Phi(z) = P(Z \le z)\), com linhas de 0.05 em 0.05, como na prova. Ela só tem \(z \ge 0\). Para
\(z\) negativo, use a simetria: \(\Phi(-a) = 1 - \Phi(a)\). Para um \(z\) entre duas linhas, interpole: \(\Phi(1.625)\) fica no meio de
\(\Phi(1.60)\) e \(\Phi(1.65)\).</p>
""" + phi_table

# ---------------------------------------------------------------- nível 1: a tabela (MEX2 1)
tabela = rf"""
<p>O problema 1 do <a href="{MEX2}">MEX2</a>. \(Z\) é a Normal padrão.</p>
""" + check(
    r"""<p>\(P(Z < 1.5)\) = """ + num("0.9332") + r"""</p>
<p>\(P(Z > 1.5)\) = """ + num("0.0668") + r"""</p>
<p>\(P(-1.5 < Z < 1.5)\) = """ + num("0.8664") + r"""</p>
<p>\(P(Z \le 1.625)\) = """ + num("0.9479", "0.001") + "</p>"
    + tip(r"A tabela dá a área à esquerda. A área à direita é o resto, \(1 - \Phi\). A área entre \(-a\) e \(a\) é a da esquerda de \(a\) "
          r"menos a da esquerda de \(-a\), que pela simetria é \(1 - \Phi(a)\)."),
    "Isso.<br>P(Z &lt; 1.5) = Φ(1.5) = 0.9332, direto da tabela.<br>P(Z &gt; 1.5) = 1 − 0.9332 = 0.0668.<br>"
    "P(−1.5 &lt; Z &lt; 1.5) = 0.9332 − 0.0668 = 0.8664 (tira as duas pontas).<br>"
    "P(Z ≤ 1.625): 1.625 fica no meio de 1.60 e 1.65, então (0.9452 + 0.9505)/2 = 0.9479.") + check(
    r"""<p>O \(z\) da ponta direita com área \(\alpha = 0.05\): \(z\) = """ + num("1.645", "0.006") + r"""</p>
<p>A região bilateral com \(\alpha = 0.2\) é \(|z| \ge\) """ + num("1.28", "0.008") + r"""</p>
<p>Os 50% do meio vão de \(-a\) a \(a\), com \(a\) = """ + num("0.675", "0.008") + "</p>"
    + tip(r"Procure a área à esquerda dentro da coluna de \(\Phi\). Ponta direita com 0.05: \(\Phi(z) = 0.95\). Bilateral com 0.2: 0.1 em cada "
          r"ponta, \(\Phi(z) = 0.9\). Meio com 50%: 25% em cada ponta, \(\Phi(a) = 0.75\)."),
    "Isso.<br>Φ(z) = 0.95 fica entre Φ(1.60) = 0.9452 e Φ(1.65) = 0.9505, quase em 1.65: z ≈ 1.645.<br>"
    "Bilateral com α = 0.2: 0.1 em cada ponta, Φ(z) = 0.9 entre Φ(1.25) = 0.8944 e Φ(1.30) = 0.9032: z ≈ 1.28.<br>"
    "50% no meio: 0.25 em cada ponta, Φ(a) = 0.75 entre Φ(0.65) = 0.7422 e Φ(0.70) = 0.7580: a ≈ 0.675.<br>"
    f"O <a href='{MEX2G}'>MEX2G</a> dá 1.64, 1.275 e 0.675, lidos na mesma tabela.")

# ---------------------------------------------------------------- nível 2: montar o teste
cenario = r"""<p>Um aplicativo promete entregas em 30 minutos, em média. O tempo de uma entrega segue \(N(\mu, 4^2)\) minutos, e a suspeita é que as
entregas ficaram mais lentas. Foram cronometradas 16 entregas, com média \(\bar x = 31.8\) minutos. Use \(\alpha = 0.05\).</p>"""
montar = cenario + mc(
    r"Quais são \(H_0\) e \(H_A\)?",
    [(r"\(H_0: \mu = 30\) e \(H_A: \mu > 30\), à direita", True,
      "Isso. H₀ é a promessa, \"nada mudou\"; H_A é a suspeita, mais lento, e só um lado interessa."),
     (r"\(H_0: \mu > 30\) e \(H_A: \mu = 30\), trocadas", False,
      "Está trocado. H₀ é o padrão, a promessa de 30; o que se quer mostrar, mais lento, fica em H_A."),
     (r"\(H_0: \mu = 30\) e \(H_A: \mu \ne 30\), bilateral", False,
      "A suspeita tem um lado só, mais lento. Entregas mais rápidas não falam a favor dela: H_A: μ > 30.")]) + mc(
    r"Supondo \(H_0\), qual é a distribuição de \(\bar x\), a média das 16 entregas?",
    [(r"\(N(30, 1^2)\), com o desvio da média, \(4/\sqrt{16}\)", True,
      "Isso. É a distribuição nula de x̄: média μ₀ = 30 e desvio σ_x̄ = σ/√n = 4/4 = 1."),
     (r"\(N(30, 4^2)\), com o \(\sigma = 4\) de uma entrega", False,
      "N(30, 4²) é a distribuição de uma entrega só. A média de 16 entregas varia menos: σ_x̄ = 4/√16 = 1."),
     (r"\(N(0, 1^2)\), porque ela é a Normal padrão", False,
      "N(0, 1) é a distribuição nula de z, depois de padronizar. A de x̄, em minutos, é N(30, 1²).")]) + check(
    r"""<p>\(\sigma_{\bar x}\) = """ + num("1", "0.005", "3.5rem") + r""" e \(z\) = """ + num("1.8", "0.005", "3.5rem") + "</p>"
    + tip(rf'\(z = (\bar x - \mu_0)/\sigma_{{\bar x}}\): observado menos esperado com \(H_0\), em desvios padrão da média amostral '
          rf'(<a href="{L7}#testez">0007, o teste z</a>).'),
    "Isso.<br>σ_x̄ = σ/√n = 4/√16 = 4/4 = 1.<br>z = (31.8 − 30)/1 = 1.8: a média ficou 1.8 desvios padrão acima do esperado com H₀.")

# ---------------------------------------------------------------- nível 3: decidir
decidir = r"""<p>O mesmo teste das entregas: \(H_0: \mu = 30\), \(H_A: \mu > 30\), \(\sigma_{\bar x} = 1\), \(z = 1.8\), \(\alpha = 0.05\).</p>""" + mc(
    r"Com \(z = 1.8\), qual é a decisão?",
    [(r"rejeitar \(H_0\), porque \(1.8 \ge z_{0.05} = 1.645\)", True,
      "Isso. Unilateral à direita: rejeita se z ≥ z_α, e 1.8 passa de 1.645."),
     (r"não rejeitar, porque \(1.8 < z_{0.025} = 1.96\)", False,
      "1.96 é o limite bilateral, com 0.025 em cada ponta. Aqui H_A tem um lado só, e toda a área 0.05 fica à direita: z_α = 1.645."),
     (r"não rejeitar, porque \(\Phi(1.8) = 0.96 > 0.05\)", False,
      "Φ(1.8) é a área à esquerda de z. O que se compara com α é a área à direita, o p-valor: 1 − 0.9641 = 0.036 < 0.05.")]) + check(
    r"""<p>O p-valor, \(P(Z \ge 1.8)\) = """ + num(f"{P1:.4f}") + r"""</p>
<p>Se a suspeita fosse só "mudou" (\(H_A: \mu \ne 30\)), com os mesmos dados, o p-valor seria """ + num(f"{2 * P1:.4f}", "0.003") + "</p>"
    + tip(rf'Unilateral: a área à direita de \(z\). Bilateral: as duas pontas, \(2\,(1 - \Phi(|z|))\) (<a href="{L7}#pvalor">0007, o p-valor</a>).'),
    f"Isso.<br>Unilateral: p = 1 − Φ(1.8) = 1 − 0.9641 = {P1:.4f}, menor que 0.05: rejeita H₀.<br>"
    f"Bilateral: p = 2 · {P1:.4f} = {2 * P1:.4f}, maior que 0.05: não rejeita.<br>"
    "Os mesmos dados dão decisões diferentes, porque o bilateral divide α entre as duas pontas. Por isso o lado vem do enunciado, antes da conta.")

# ---------------------------------------------------------------- nível 4: valor crítico e α
critico = r"""<p>Ainda as entregas: \(H_0: \mu = 30\), \(H_A: \mu > 30\), \(\sigma_{\bar x} = 1\), \(\alpha = 0.05\). Agora em minutos, e não em \(z\).</p>""" + check(
    r"""<p>O valor crítico: rejeita-se \(H_0\) se \(\bar x \ge c\), com \(c\) = """ + num(f"{C:.3f}", "0.01") + r""" minutos.</p>
<p>Desenhe a distribuição nula \(N(30, 1^2)\) e pinte a área à direita de \(c\). Essa área vale """ + num("0.05", "0.002", "3.5rem") + "</p>"
    + tip(rf'\(c = \mu_0 + z_\alpha\,\sigma_{{\bar x}}\) desfaz a padronização de \(z \ge z_\alpha\). A área não precisa de conta: \(c\) foi '
          rf'escolhido para ela ser \(\alpha\) (<a href="{L7}#critico">0007, o valor crítico</a>).'),
    f"Isso.<br>c = 30 + 1.645 · 1 = {C:.3f} minutos.<br>A área à direita de c, supondo H₀, é α = 0.05: foi assim que c foi escolhido.<br>"
    "Conferindo: x̄ = 31.8 ≥ 31.645, a mesma decisão que z = 1.8 ≥ 1.645.")

# ---------------------------------------------------------------- nível 5: potência
potencia = rf"""<p>Ainda as entregas: rejeita-se \(H_0\) se \(\bar x \ge c = {C:.3f}\), com \(\sigma_{{\bar x}} = 1\).</p>""" + check(
    r"""<p>Se a média verdadeira for \(\mu_A = 33\) minutos, a potência, \(P(\bar x \ge 31.645 \mid \mu_A = 33)\), é """ + num(f"{POW:.4f}", "0.004") + "</p>"
    + tip(rf'A barra diz \(\mu_A = 33\): com \(H_A\), \(\bar x \sim N(33, 1^2)\). Padronize \(c\) com 33, e não com 30 '
          rf'(<a href="{L7}#potencia">0007, potência</a>).'),
    f"Isso.<br>Com H_A, x̄ ~ N(33, 1²).<br>(c − μ_A)/σ_x̄ = (31.645 − 33)/1 = −1.355.<br>"
    f"Potência = P(Z ≥ −1.355) = Φ(1.355), pela simetria.<br>Φ(1.355) fica entre Φ(1.35) = 0.9115 e Φ(1.40) = 0.9192: ≈ {POW:.4f}.<br>"
    "Um app que entrega em 33 minutos é pego 91% das vezes. O −1.355 não é o z do teste, que usa sempre μ₀ = 30.")

# ---------------------------------------------------------------- MEX2 17
mex17 = rf"""
<p>O problema 17 do <a href="{MEX2}">MEX2</a>: são 49 dados, com média amostral 6.25 e variância amostral 12. As hipóteses são</p>
<ul class="spaced">
<li>\(H_0\): os dados vêm de \(N(4, 10^2)\);</li>
<li>\(H_A\): os dados vêm de \(N(\mu, 10^2)\), com \(\mu \ne 4\).</li>
</ul>
<p>(a) Teste com \(\alpha = 0.05\), usando a tabela para o p-valor. (b) Desenhe a distribuição nula, a região de rejeição e a área do p-valor.</p>
""" + check(
    r"""<p>\(\sigma_{\bar x}\) = """ + num(f"{10 / 7:.4f}", "0.003", "4rem") + r""", \(z\) = """ + num("1.575", "0.005", "4rem") + r"""</p>
<p>Região de rejeição: \(|z| \ge\) """ + num("1.96", "0.006", "3.5rem") + r"""</p>
<p>p-valor = """ + num("0.1152", "0.003") + "</p>"
    + tip(r"O teste z usa o \(\sigma\) dado em \(H_0\), 10. A variância amostral 12 vem dos dados e não entra: ela é a do teste t, no MIT18. "
          r"\(H_A\) tem \(\ne\): bilateral."),
    "Isso.<br>σ = 10 (de H₀; a variância amostral 12 não entra) e σ_x̄ = 10/√49 = 10/7 ≈ 1.429.<br>"
    "z = (6.25 − 4)/(10/7) = 2.25 · 0.7 = 1.575.<br>Bilateral com α = 0.05: 0.025 em cada ponta, |z| ≥ 1.96.<br>"
    f"p = 2 · (1 − Φ(1.575)) ≈ 2 · 0.058 = {P17:.3f} (o <a href='{MEX2G}'>MEX2G</a> dá 0.1152).<br>"
    "z = 1.575 fica fora da região e p &gt; 0.05: não rejeita H₀.<br>"
    "O desenho (b): N(0, 1) com as duas pontas além de ±1.96 pintadas (α) e as áreas além de ±1.575 hachuradas (p). A hachura cobre a pintura, porque z ficou fora da região.")

SPEC = {
    "title": "0007T · Treino: teste z",
    "subtitle": "Treino da lição 0007 · um passo por exercício, do mais fácil ao mais difícil · MEX2 problemas 1 e 17",
    "sections": [
        {"id": "como", "heading": "Como usar e a tabela Φ", "html": intro},
        {"id": "tabela", "heading": "1. Ler a tabela da Normal", "html": tabela},
        {"id": "montar", "heading": "2. Montar o teste", "html": montar},
        {"id": "decidir", "heading": "3. Decidir: z e p-valor", "html": decidir},
        {"id": "critico", "heading": "4. O valor crítico em minutos", "html": critico},
        {"id": "potencia", "heading": "5. A potência", "html": potencia},
        {"id": "mex17", "heading": "6. MEX2 problema 17", "html": mex17},
    ],
}

if __name__ == "__main__":
    build(SPEC, ROOT / "lessons" / "0007-treino-teste-z.html")
