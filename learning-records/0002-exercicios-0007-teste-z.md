# Exercícios da 0007: teste z nos três lados, erros tipo I e II

Sessão de correção (2026-12-01), antes da 0008. Feitos: L05 8.4.6 problemas 3 (z à direita, S no lugar de σ), 5 (z à esquerda e p-valor) e 2(a) (bilateral, σ conhecido); MPS08 problema 2 (polígrafo); L05 exemplo 8.24 (feito, sem correção, a pedido).

Acertou: hipóteses e lado do teste em todos; a estrutura em cinco passos (hipóteses → estatística e distribuição nula → regra com z_α → z observado → decisão) a partir do problema 5, com a regra escrita antes do dado; o p-valor com o número no lugar do z minúsculo e a área do lado de H_A; α/2 em cada cauda sem errar os sinais no bilateral; σ_x̄ = σ/√n; a correspondência entre a tabela do polígrafo e a tabela dos erros.

Travou ou errou:
- Subtração 1 − Φ: 1 − 0.9938 = 0.042 (o certo é 0.0062) no problema 3. No problema 5 a leitura Φ ≈ 0.9599 estava certa para a tabela de 0.05 em 0.05 (a linha mais próxima de 1.766 é 1.75); interpolando, dá 0.9612.
- Sinais: z ≤ z_α com z_α = −1.645 (z_α é sempre positivo; à esquerda a regra é z ≤ −z_α), e depois "−1.766 ≤ 1.645", sem o sinal de menos.
- Notação: μ no lugar de μ₀ no z; p = P(Z ≤ z | H₀) num teste à direita; "p-value" na casa do erro tipo I (é α); "supondo H₀, definimos a estatística" (H₀ dá a distribuição, não a estatística); a linha da distribuição nula às vezes falta.
- Condicional: P(erro tipo I) = 9/280 (o certo é 9/140, a coluna de quem fala a verdade).
- Dúvidas conceituais, resolvidas na conversa: z × x̄ (as duas réguas: c ↔ z_α, x̄ ↔ z); Φ(z) não é o p-valor; Z maiúsculo × z minúsculo; se o p-valor é obrigatório (não é, só quando o enunciado pede); onde fica a regra (logo depois da distribuição nula, antes do dado).
- 8.4.6 2(b) (β bilateral como função de μ): travou em "P(… | H_A)" com H_A composta, porque não ligou com a potência da moeda da 0007 (uma linha para cada θ). Deixou para depois.

Pendentes: 8.4.6 2(b) e exemplo 8.25, MPS08 problema 4, 8.4.6 problema 1 (Geométrica).

**Implications**: na 0008 e nas próximas correções, cobrar a linha "Z ~ … sob H₀" e as fronteiras com sinal; separar α (do teste) e p-valor (do dado) sempre que aparecerem juntos; em erro tipo I/II, perguntar qual coluna fica depois da barra. Para retomar o 2(b), partir da moeda da 0007 (#erros, "Potência com H_A composta") e fazer primeiro com μ = 2.5 (β ≈ 0.736 com α = 0.1).
