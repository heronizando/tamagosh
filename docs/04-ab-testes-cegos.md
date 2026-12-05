# 04 — Protocolos de teste cego (v1.2 P0.3 / P0.5)

Versão 1.0 · 2026-12-07. Substitui o "teste com 3 pessoas" informal do Gate G1 (06 §P2) por
protocolos reprodutíveis. Cada teste tem ID, e é referenciado pelos gates do roadmap.
Alterar n/roteiro/critério = bump de versão deste arquivo + ADR curto no README.

## T1 — A/B legibilidade: cérebro 144 vs 470 (gate do port neural)

**Pergunta:** 470 neurônios produzem comportamento perceptivelmente mais legível que 144?
**Bloqueia:** port 144→470 (06 §10 dia 5, D4). Se falhar → congelar 144, investir em docs/02.

- **Material:** clipes de 90 s gravados dos DOIS builds (mesmo genoma, mesma seed de
  estímulos, sem HUD, sem som), alternando cena: volta do dono, fome subindo, noite real.
- **Participantes:** n ≥ 10 observadores ingênuos (não jogaram Tamagosh/Mirim), pareados
  AB/BA para controlar ordem; cada um assiste 8 clipes (4×144, 4×470) em ordem randomizada.
- **Tarefa:** a cada 15 s, pausar e responder "o que o pet está sentendo/quere?" (aberta) +
  escolha forçada entre 4 estados da taxonomia de sentimentos (04 §15).
- **Métrica:** acerto da identificação do estado interno real (ground truth logado pelo build).
- **Critério de decisão:** 470 precisa superar 144 em **≥ 10 pontos percentuais absolutos**
  de acerto agregado. Empate técnico (< 10 pp) = adiar port. Δ negativo = bug no port, não
  mérito do 144.
- **Custo:** ~2 h de gravação + 10 × 20 min. Sem custo monetário.

## T2 — Emoção sem HUD (valida docs/02 na vertical slice)

- Clipe mudo de 60 s do pet em 3 situações (alegria ao retorno, recusa de comida ruim,
  sono circadiano). n ≥ 8. Acerto ≥ 80% por situação (meta da tabela de validação v1.1).
- Falha ⇒ corrigir expressão no diretor (fila/prioridade/animação), nunca adicionar HUD.

## T3 — Voz por genoma (aceite P0.4, entra no G2)

- 5 pets distintos, cada um com 3 vocalizações (20 s total). Dono de um dos pets identifica
  o dele entre 5. n ≥ 8 donos. Meta ≥ 60%.
- Variáveis controladas: pitch/timbre derivados de `genome.seed` (04 §23); sem repetição de
  clip entre testes.

## Registro

| Data | Teste | n | Resultado | Decisão |
|---|---|---|---|---|
| — | T1 | — | pendente (requer os dois builds) | port adiado até rodar |
