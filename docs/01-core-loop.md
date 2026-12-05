# docs/01 — Core Loop (o que o jogador faz momento a momento)

**Status:** decisão do criador — 2026-12-06 (plano v1.1, Bloco 0.6). Complementa o loop
abstrato de `04` §1 com o contrato de experiência em três escalas de tempo. Se uma feature
não serve a nenhuma das três escalas, ela não entra no v1.

**Tese:** Tamagotchi prendia por **ritual + culpa saudável + simplicidade** — não por
complexidade de simulação. Legibilidade > tecnologia: o jogador precisa *sentir* que o bicho
é vivo em 30 segundos, sem HUD explicativo.

---

## 1. As três escalas

### 1.1 Sessão de 30 segundos (leitura emocional + 1 ação)

Abriu o app → em ≤ 2 s sabe como o pet está, **sem ler número**:

| O pet mostra | O jogador faz |
|---|---|
| corre até a câmera / pula | carinho (toque longo) |
| ignora, de costas (emburrado) | pedido de desculpas (mini-interação) ou deixa para depois |
| olha fixo para a geladeira | dá comida |
| boceja / arrasta os pés | coloca para dormir |
| vibra perto da porta | solta no quintal |

Regra: **uma sessão mínima válida = 1 leitura + 1 ação.** Nada exige mais para "não perder
nada". Recompensa extra existe para quem brinca mais, nunca punição para quem veio rápido.

### 1.2 Ritual de 5 minutos (alimentar, brincar, arrumar)

O "banho do Tamagotchi" moderno — sequência reconhecível que ancora o dia:

1. **Checar freezer/cama/litter** (30 s) — manutenção com consequência visível;
2. **Alimentar** (1 min) — escolher comida tem efeito observável na digestão/animação de comer;
3. **Brincar** (2–3 min) — 1 dos mini-games curtos; resultado expresso pelo LIF (vitória
   humilde, derrota emburrada), não por placar;
4. **Arrumar/acariciar** (30 s) — fechar o dia com o pet visivelmente satisfeito.

O ritual deve ser **executável em uma mão, no ônibus**. Sem telas de menu profundas: tudo a
no máximo 2 toques do palco principal (`hud.md`).

### 1.3 Ciclo de 1 dia (retorno, consequência, progresso)

- **Retorno:** ao abrir após horas, o diretor de comportamento (`docs/02`) garante cena de
  recepção proporcional à ausência (alegria, frieza ou fuga — 04 §7a). "Meu bicho sentiu
  minha ausência" é o produto, não o LIF.
- **Consequência:** ações de ontem são visíveis hoje (cocô não limpo, comida acabada, humor
  alterado, traço novo no diário).
- **Progresso:** 1 novidade marcável por dia no diário ("aprendeu a sentar", "fez amizade",
  "o pelo mudou de tom"). Progresso silencioso é progresso inexistente.

## 2. Gancho de culpa saudável

Definição operacional — a linha entre emoção e manipulação:

| ✅ Culpa saudável (fica) | ❌ Culpa tóxica (fora) |
|---|---|
| Pet lembra de você (cena de retorno) | Contagem regressiva de morte na tela de login |
| Consequências lentas e recuperáveis | Prazos que estouram enquanto você dorme |
| Fuga/volta narrativa (04 §7a) | "Pague X para reverter sua negligência" |
| Push raro, empático, opt-in, 0–7h protegido | Push de urgência falso / duplo |
| Métrica raiva < 10% no beta | Qualquer dark pattern de retenção |

Teste de design para toda mecânica nova: *"se o jogador ignorar isso por 2 dias, ele sente
vontade de voltar (✓) ou vontade de desinstalar (✗)?"*

## 3. O que NÃO é o core loop do v1

Social em tempo real, parque, GPS, ranking, daily quests com timer, energia de sessão,
battle, troca de itens. Ver guardrails no README (plano v1.1).

## 4. Validação

- Teste de emoção sem HUD ≥ 80% (observador lê o estado do pet só pela tela) — Sprint B;
- Tempo até primeira ação bem-sucedida em sessão nova ≤ 45 s (telemetria 04 §18);
- Distribuição de duração de sessão: mediana alvo 4–8 min (04 §1); mediana < 90 s no D3 =
  o loop de 5 min não ancorou.
