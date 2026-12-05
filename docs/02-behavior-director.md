# docs/02 — Behavior Director (camada de legibilidade por cima do LIF)

**Status:** decisão do criador — 2026-12-06 (plano v1.1, Bloco 0.7). Parceiro de
`docs/01-core-loop.md`: o core loop promete leitura emocional em ≤ 2 s; este doc especifica
**como** isso é garantido mesmo com um cérebro spiking que, sozinho, pode emergir como ruído.

**Princípio:** contagem de neurônios é métrica de vaidade; legibilidade é métrica de produto.
O jogador não compra "LIF de 470 neurônios" — compra "meu bicho sentiu minha ausência".

---

## 1. Arquitetura em duas camadas

```text
sensores/clima/eventos ──► LIF (20 Hz, local)     ← decide ESTADO (humor, eixos, prontidão)
                              │
                              ▼
                     BehaviorDirector             ← decide EXPRESSÃO (qual animação/som, quando)
                              │
                    fila de prioridade ──► animação + vocalização + háptica + ícone
```

- O diretor **traduz**, nunca contradiz: se o LIF está dormindo, nenhuma expressão de alerta
  toca; o diretor reagenda a mensagem para o próximo despertar.
- O diretor é **stateless e barato** (~0,1 ms/frame): máquina de eventos → templates.
- Toda saída passa pelo contrato do §2. Nada de lógica de gameplay dentro do diretor (moeda,
  item, progresso continuam no servidor — regra de ouro de `03` §1).

## 2. Contrato de legibilidade

| # | Regra |
|---|---|
| C1 | Todo evento interno relevante produz expressão visível/audível em **≤ 2 s** |
| C2 | Fila de prioridade única: `cumprimento > necessidade > social > idle`; sem sobreposição de dois "grandes gestos" |
| C3 | Cada estado tem **animação própria** (não só ícone): emburrado = vira de costas + cruza os braços; faminto = espreita a geladeira; com sono = arrasta os pés |
| C4 | Vocalização acompanha o gesto (pitch/timbre por genoma — 04 §23), volume sob mute global |
| C5 | Histerese: nenhum gesto grande repete antes de 90 s (anti-spam visual) |
| C6 | Em teste A/B ou debug, o estado interno pode ser sobreposto (flag), mas **nunca** no build padrão |

## 3. Mapa mínimo de eventos → expressões (v1)

| Evento (fonte) | Expressão (diretor) | Prazo |
|---|---|---|
| `app_resumed` após > 6 h (shell) | cena de recepção proporcional à ausência e ao humor (alegre/morno/frio — 04 §7a) | 1,5 s |
| `hunger < 25` (canal casa) | espreitar geladeira + olhar para ela + blip de pedido | 2 s |
| `owner_caress` (social) | reação imediata ao toque (gosto/indiferença/não agora) | 0,3 s |
| `circadian` noite + energia baixa | bocejo, procura cama | 2 s |
| `light ≈ 0` (sensor) | sonolência progressiva, olhos semicerrados | contínuo |
| humor `emburrado` (LIF) | vira de costas ao chamado, ignora carinho fraco | 2 s |
| `storm_near` + eixo cautela alto | treminho + busca porta/abrigo | 1 s |
| conclusão de digestão | arrotinho raro (easter egg, cap 1/dia) | — |

Novos eventos exigem nova linha nesta tabela — a tabela é o backlog de animações do atlas.

## 4. Gate do port 144 → 470 (obrigatório, antes de qualquer port)

Experimento cego, mesma seed, mesmos estímulos scripted (10 min de log reproduzível):

1. Gravar 6 clipes do build atual (144 neurônios + diretor) e 6 do build 470 + diretor;
2. Observadores (5–10 pessoas) respondem "o que o pet sente/faz?" sem saber o build;
3. **Meta:** 470 precisa superar 144 em acerto de leitura (base ≥ 80%, §5) com diferença
   perceptível (> 10 p.p.) e sem piorar latência (< 1,5 ms/step no Moto G 2022);
4. Se não superar: **port adiado sine die** — investir as semanas em conteúdo/animação, que
   têm retorno de legibilidade comprovadamente maior. Registrar resultado como ADR curto.

Custo do experimento: ~2 dias (clips já saem do modo preview do forge/cena). Economia
potencial: semanas.

## 5. Validação transversal

| Teste | Meta | Quando |
|---|---|---|
| Emoção sem HUD (observador lê estado pela tela) | ≥ 80% acerto | fim do Sprint B |
| A/B cego 144 vs. 470 (§4) | 470 ganha perceptivelmente ou port é adiado | antes do port |
| Reconhecer o próprio bicho pelo som | ≥ 60% entre 5 | Sprint B (com 04 §23) |
| Latência evento→expressão | p95 ≤ 2 s | profiler, todo sprint |

## 6. Riscos

- **Teatro vs. vida:** se o diretor virar script paralelo, o LIF vira enfeite. Mitigação:
  toda expressão deriva de estado real do LIF/vitais (C1–C3 ligam na fonte), revisado no code review.
- **Overfit nos testes de leitura:** metas infladas por amigos. Mitigação: observadores fora
  do círculo, via post de recrutamento no beta fechado.
- **Custo de animação:** cada linha do §3 é trabalho de arte. Mitigação: tabela v1 limitada
  a 8 linhas; resto entra por demanda de telemetria.

## 7. Métricas de legibilidade em produção (plano v1.1, item 8)

Os testes cegos do §5 validam o design; a manutenção da legibilidade é medida em produção
via proxy operacional definido em **04 §18.1** (`ask_food → feed ≤ 30 s ≥ 75%`, interação
pós-humor negativo, retorno por vínculo). O diretor expõe esses eventos canônicos
(`director_expressed {template_id, latency_ms}`) para o funil — latência > 2 s no template
é bug P1 por violar o contrato do §2.
