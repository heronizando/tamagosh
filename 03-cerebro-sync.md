# 03 — Cérebro Neural e Protocolo de Sincronização

**Escopo:** topologia LIF, canais, aprendizado, personalidade, snapshot, validação e
reconciliação. **Regra de ouro:** o cérebro governa **humor, comportamento e prontidão**;
ele **nunca** cria moeda, item, ovo ou raridade. Isso mantém o pior ataque possível em
"pet com humor estranho", não em "economia quebrada".

---

## 1. O que o cérebro decide (e o que não decide)

| Decide | Não decide (servidor) |
|---|---|
| Humor imediato (feliz, alerta, entediado…) | Idade, estágio, morte, saúde canônica |
| Reações a sensores e clima | Saldo, compras, vendas, mensalidades |
| Comportamento automático (andar, brincar, dormir) e **escolher ficar dentro ou fora de casa** | Reprodução e raridade do ovo |
| Eixos de personalidade (com histórico) | Posse de item, casa, cama, freezer |
| Prontidão para interagir com outro pet | Amizade canônica (o servidor soma) |

O servidor recebe dos eixos apenas um **escore de prontidão** (0–1) que entra na fórmula de
reprodução e no cálculo de ausência. Todo o resto é flavor.

---

## 2. Topologia de referência (port do Pestinha)

O projeto-irmão declara **470 neurônios e 15.939 sinapses**. O port mobile mantém o
**blueprint** e o número de sinapses, mas gera as conexões por código a partir de um JSON
versionado (`brain_topology_v1.json`), não de uma matriz densa 470×470 (883 KB).

| Grupo | Populações | Neurônios/pop | Total |
|---|---|---|---|
| Relé sensorial | 30 slots (27 ativos na topologia v2 — §3†) | 1 | **30** |
| Interneurônios | 10 | 22 | **220** |
| Motores | 15 | 12 | **180** |
| Neuromoduladores | 4 | 10 | **40** |
| | | | **470** |

Sinapses: **15.939**, distribuídas em adjacência esparsa (CSR):

| Conexão | Aprox. |
|---|---|
| sensorial → inter | 480 |
| inter → inter (intra + lateral) | ~7.800 |
| inter → motor | ~4.400 |
| motor → motor (recorrência) | ~2.600 |
| modulador → inter/motor | ~659 |
| **total** | **15.939** |

Memória: pesos `float32` = **62 KB**; estado de membrana + traços = **~35 KB**. Cabe em
qualquer celular de 2018.

### 2.1 Parâmetros LIF

| Parâmetro | Valor | Observação |
|---|---|---|
| `tau_m` | 20 ms | membrana rápida; o protótipo usava 80 ms |
| `V_rest` | 0 | |
| `V_thresh` | 1,0 com adaptação (+`a` após spike, decai com `tau_a = 200 ms`) | evita disparo em bloco |
| `V_reset` | 0 | |
| refratário | 2 ms | |
| ruído | gaussiano σ = 0,05 | semeado por PCG32 |
| `dt` interno | **5 ms** (10 subpassos por step de 50 ms) | 200 integrações/s |
| taxa máxima | 200 Hz | clamp de segurança |

Equação por sinapse (forma explícita, sem exponencial por sinapse):

```text
V_i(t+dt) = V_i + dt/tau_m * ( -(V_i - V_rest) + Σ_j w_ij * s_j(t) + I_ext_i + noise )
se V_i >= thresh_i: spike; V_i = reset; thresh_i += a; s_i = 1 por 2 ms
```

O laço de sinapses só roda para neurônios que dispararam no subpasso anterior (event-driven),
o que mantém o custo proporcional à atividade, não a 15.939 × 200.

### 2.2 Orçamento e fallback

| Cenário | Alvo |
|---|---|
| 1 pet em 20 Hz | **< 1,5 ms** de CPU por step de 50 ms (~3% de um núcleo) |
| 4 pets visíveis | **< 5 ms** por frame lógico (pets extras a 2 Hz) |
| Fallback | `dt` interno de 10 ms (5 subpassos) — muda só performance, não o protocolo |

Medição obrigatória em **Moto G 2022** e **Galaxy A15**; se estourar, reduzir populações
(300 neurônios) e versionar a topologia (`topology = 2`).

---

## 3. Os canais (topologia v2 — 27 ativos)

O `TamagoshBrain` atual tem 12; a Fase 1 implementa **27 canais ativos** (v1.2 P0.2: com o
corte de `compass_delta` e `pressure_delta` decidido abaixo, a topologia dá bump para
`brain_topology_v2.json` — **canal é topologia, não UI**; os slots físicos permanecem 30 na
matriz, os dois cortados ficam pinados em 0/peso 0 por compatibilidade de snapshot).
Agrupados:

| Grupo | Canais | Fonte |
|---|---|---|
| Ambiente (10) | `light`, `motion`, `shake`, ~~`compass_delta`~~†, ~~`pressure_delta`~~†, `steps`, `battery_low`, `charging`, `covered` (proximidade), `circadian` | sensores + relógio |
| Clima/estação (6) | `rain`, `heat`, `cold`, `season_shift`, **`wind`**, **`storm_near`** | cache do servidor (§3.0a) |
| Casa (4) | `comfort`, `hunger`, `energy`, `stress` | simulação local validada |
| Social (4) | `owner_caress`, `friend_near`, `pet_near`, `play` | interação + presença |
| Comida (4) | `carnivore`, `veggie`, `sweet`, `weird` | digestão (rampa) |
| Atividade (4) | `workout`, `sleep`, `boredom`, `loneliness` | ações + homeostase |

Cada canal tem: ganho, habituação (`tau_rec` 30–300 s), ruído Poisson e um flag de
disponibilidade. Sensor ausente → canal constante em 0 e **peso 0** (não "quebra").

† **Corte de sensores no v1 (decisão do criador — 2026-12-06):** `compass_delta` e
`pressure_delta` (bússola/barômetro) saem do v1 — disponibilidade baixa em aparelhos
entry-level, impacto de gameplay ~0 e custo de permissão/LGPD sem contrapartida. Ficam
ligados de verdade: **luz → sono** (universal, sem permissão), **bateria → cansaço**
(universal), **acelerômetro → brincar** (`motion`/`shake`) e **passos → energia** (opt-in).
Regra geral: sensores só importam em **foreground**; não há foreground service — com o app
fechado, o pet "vive" no servidor via timestamps (D6), nunca via sensor.

### 3.0b Diretor de comportamento (camada por cima do LIF)

O LIF sozinho pode emergir como ruído legível para o pesquisador e ininteligível para o
jogador. O **diretor** é uma camada fina de prioridade que **traduz** estado interno em
expressão externa, sem nunca contradizer a rede (regra completa em `docs/02-behavior-director.md`):

- **Contrato:** todo evento interno relevante (volta do dono, emburrice, fome, hora de
  dormir, luz baixa) produz expressão visível em **≤ 2 s**, via animação própria ou fila de
  prioridade (cumprimento > necessidade > idle).
- O diretor escolhe *qual* expressão tocar e *quando*; o LIF decide *o estado*. Se os dois
  divergirem, o LIF vence e o diretor reagenda — nunca inventa comportamento.
- **Gate do port 470:** antes de portar 144→470 neurônios, roda A/B cego (mesma seed,
  mesmo estímulo, build 144 vs. 470 com diretor ativo). Se 470 não ganhar legibilidade
  perceptível (meta ≥ 80% de leitura correta por observador), o port é adiado — economiza
  semanas de trabalho por uma métrica de vaidade.

### 3.0a Dia/noite real e clima procedural (decisão do criador — 2026-12-05)

**Circadiano = relógio real do jogador.** `circadian` é uma função do horário local
(latência zero, sem rede): nascer/pôr do sol calculados por fórmula astronômica a partir da
celula geográfica (fallback: `America/Sao_Paulo` quando o usuário nega GPS). A cena aplica
um gradiente de cor/ambiente em 4 faixas — amanhecer (05–08), dia (08–17), entardecer
(17–20), noite (20–05) — interpolado suavemente, nunca "apaga e acende". Consequências:

- Pets noturnos (eixo `novelty` alto + hábito) ficam mais ativos no quintal à noite; diurnos
  dormem mais cedo. É diferenciação de temperamento visível, não punição.
- Notificações respeitam a janela: nada de push entre 22h e 07h locais (§7 de `08`).
- O servidor usa o mesmo cálculo para validar snapshots (`sleep` fora do padrão circadiano
  plausível = flag leve, não ban).

**Clima = híbrido (procedural determinístico + camada real).** Duas fontes, mesma interface:

1. Usuário deu GPS → célula geohash-5 → Open-Meteo via `weather_cache` (TTL 3 h, D11).
2. Negou ou offline → **PRNG determinístico**: `seed = hash(cell_id + dia_juliano)` gera uma
   cadeia de estados (Markov de 6 condições: limpo, nublado, garoa, chuva, tempestade,
   neblina) com transições suaves e persistência de 3–9 h por estado. Todos os jogadores na
   mesma célula veem o mesmo céu — o clima parece "do mundo", não do app. Custo: zero API.

O payload exposto ao cérebro (`wind`, `storm_near` inclusos) passa pelos mesmos 6 canais; o
cliente interpola visualmente entre leituras (nunca "troca de repente"). Chuva forte/tempestade
também empurra o pet para dentro (§5.1 de `02`) e desliga partículas externas do quintal.

**Sentimentos derivados dos canais (04 §15).** Os ícones animados sobre o pet não são estado
novo do LIF: cada sentimento é uma função determinística de vitais + canais + clima
(ex.: `frio = weather=='cold' && !heater_on && zone=='outside'`; `medo = storm_near &&
axis_caution > 60`). O cliente avalia a cada tick de 30 s com debounce de 10 min; o servidor
reavalia no tick de ausência e grava `pet_feeling_log` (02 §5). Regras de temperamento
(§5 abaixo) ajustam limiares — medroso sente medo com tempestade distante, excêntrico sente
fascínio no lugar. Para o cérebro, sentimento é **saída legível**, nunca entrada: ele não
"decide ficar triste porque o ícone apareceu" — a seta causal é sempre LIF → vital → ícone.

### 3.1 Neuromoduladores

| Modulador | Efeito | Faixa |
|---|---|---|
| Dopamina | ganho de `Playful`, plasticidade (+), limiar (−) | 0–1 |
| Serotonina | estabilidade, decaimento de estresse, ruído (−) | 0–1 |
| Cortisol | ganho de `Frustration`, limiar (−), plasticidade (−) | 0–1 |
| Energia metabólica | multiplica o drive global (0,4–1,0) | 0–1 |

Atualização: EMA de 5 min + eventos (carinho +0,14 dopamina, fome −cortisol etc.).
Sem multiplicar neurônios: moduladores alteram **ganho/limiar/taxa**, não a topologia.

---

## 4. Aprendizado

| Mecanismo | Implementação | Limite por snapshot |
|---|---|---|
| Habituação | `h_c = h_c + (1-h_c)·dt/τ_rec − act·k`, piso 0,25 | — |
| STDP de 3 fatores | traço de elegibilidade por sinapse; recompensa (carinho/comida) consolida; punição (fome/estresse) reverte | `abs(Δw) ≤ 0,25`; `Σ abs(Δw) ≤ 0,05·N` |
| Rescorla–Wagner | canais preditores (ex.: `charging` antes de dormir) reforçam expectativa | idem |
| Bandit contextual | 30 contextos × 6 ações, Q-values com ε-greedy (ε = 0,1) | Q ∈ [−1, 1] |

Pesos finais em `[-2, 2]`; quantização `q = round(w · 8192)` em `int16`.

**Não há backprop.** O cérebro não "aprende a jogar"; ele aprende associações locais —
exatamente o que gera personalidade emergente sem risco de explosão.

---

## 5. Personalidade em 4 eixos

Calculados por EMA de 7 dias sobre taxas motoras + histórico (dieta, presença, clima):

| Eixo | Derivação | Baixo → Alto |
|---|---|---|
| Energia | motor `Wander/Cheer` + passos do dono | Letárgico → Hiperativo |
| Sociabilidade | `PlaySocial` + amizades + visitas | Arredio → Festeiro |
| Estabilidade | `Settle` − `Angry` − cortisol | Ansioso → Zen |
| Curiosidade | `Curious` + canais novos + exploração | Caseiro → Explorador |

Arquétipo = centróide mais próximo entre os **12 do GDD** (Explorador, Zen, Estressado,
Atleta, Preguiçoso, Carente, Rebelde, Sociável, Guloso, Guardião, Excêntrico, Noturno),
com histerese de 1 dia para não "piscar" de personalidade.

**Título por IA (Fase 3):** a IA **não** inventa fatos. Ela recebe um *fact sheet*
(`eixos`, top-3 hábitos, clima vivido, dieta dominante, arquétipo) e só parafraseia em 1
frase. Saída validada contra uma lista de fatos; se citar algo fora dela, cai no template.
Cache de 7 dias; custo ~US$ 0,002/pet/mês.

---

## 6. Snapshot: formato e cadência

### 6.1 Protobuf (v1)

```proto
syntax = "proto3";
package mirim.brain.v1;  // ex-tamagosh.brain.v1 — rebrand D15 (2026-12-06); schema/field numbers congelados, só o namespace muda

message BrainSnapshot {
  uint32 schema        = 1;   // 1
  uint32 topology      = 2;   // 1 = 470 neurônios
  string pet_id        = 3;
  string device_id     = 4;
  uint64 seq           = 5;   // monotônico por pet
  uint64 tick          = 6;   // passos de 50 ms desde o nascimento
  int64  client_time   = 7;   // ms UTC (informativo)
  bytes  weights_q     = 8;   // int16 LE, len = synapse_count, escala 8192
  repeated float homeostasis = 9  [packed = true]; // [dop, ser, cort, atp]
  repeated float axes        = 10 [packed = true]; // [energia, social, estab, curios]
  bytes  event_digest  = 11;  // sha256 dos últimos 100 eventos canônicos
  bytes  hmac          = 12;  // HMAC-SHA256(device_key, campos 1..11)
  string integrity     = 13;  // token Play Integrity (curto)
  uint32 crc32         = 14;
  repeated uint32 recent_feelings = 15; // [id, started_tick] × ≤3 (04 §15.1; só p/ reconciliar
                                        // ausência e telemetria — servidor revalida gatilhos)
}

message BrainDelta {
  uint32 schema    = 1;
  uint64 base_seq  = 2;
  uint64 seq       = 3;
  repeated uint32 index = 4 [packed = true]; // índices alterados (varint)
  repeated sint32 value = 5 [packed = true]; // valores int16
  // demais campos iguais ao snapshot
}
```

### 6.2 Tamanho

| Item | Bytes |
|---|---|
| Full: 15.939 × int16 | 31.878 |
| + header/homeostase/eixos | ~32.200 |
| zstd nível 3 | **~16–19 KB** |
| Delta típico (1–3% dos pesos) | **0,9–2,5 KB** |
| Delta pós-sono (sem aprendizado) | ~0,3 KB (só homeostase) |

### 6.3 Cadência e armazenamento

- **Foreground:** a cada **180 s**, um pet por vez (round-robin).
- **Pause/background:** snapshot final de todos os pets.
- **Servidor:** mínimo 60 s entre snapshots; máximo 30/hora.
- **Storage:** último por pet + 1/dia por 30 dias; deltas não são guardados (o full é barato).
- **Custo:** 10k DAU × 20 snapshots/dia × 18 KB ≈ **3,6 GB/dia** se tudo fosse guardado;
  guardando 1/dia + último, **~250 MB** de repouso.

---

## 7. Validação no servidor

Duas camadas: **rápida (síncrona, <10 ms)** e **profunda (fila, offline)**. O jogador nunca
espera a profunda.

| # | Regra | Ação se falhar |
|---|---|---|
| V1 | `schema`/`topology` conhecidos | 409 + cliente atualiza |
| V2 | pet pertence ao usuário autenticado | 403 |
| V3 | `seq > last_seq` e `gap ≤ 5` | 409 (reconcilia) |
| V4 | `tick` coerente com `seq` (±2%) | clamp + flag |
| V5 | `client_time` dentro de ±10 min do servidor | ignora campo |
| V6 | pesos finitos, em `[-2, 2]` | rejeita snapshot |
| V7 | `abs(Δw) ≤ 0,25` e `Σ abs(Δw) ≤ 0,05·N` por sinapse/snapshot | **clamp** (aceita o válido) |
| V8 | homeostase ∈ [0,1], Δ ≤ 0,25/snapshot | clamp |
| V9 | homeostase compatível com fome canônica ±0,15 | clamp para o valor do servidor |
| V10 | eixos ∈ [0,100], Δ ≤ 10/snapshot | clamp |
| V11 | `event_digest` = hash dos últimos 100 eventos do servidor | rejeita |
| V12 | Play Integrity `PLAY_RECOGNIZED`, emitido < 1 h | degrada (sem rewards) |
| V13 | HMAC do dispositivo válido | rejeita |
| V14 | ≤ 30 snapshots/hora | 429 |
| V15 | estatísticas impossíveis (ex.: amizade +50 em 3 min) | quarentena + análise |

**Poder de voto:** o snapshot aceito influencia humor/comportamento local e o escore de
prontidão; **não** altera saldo, ovos ou raridade. Um cérebro forjado só produz um pet
"estranho", nunca vantagem econômica.

### 7.1 Determinismo honesto (revisão D4 — 2026-12-06)

Float IEEE em LIF **diverge entre ARM (celular) e x86 (servidor/simulador)** após poucos
minutos de simulação caótica; plasticidade e estímulos externos tornam replay exato
impossível de prometer. Decisão: **manter float e não prometer replay**. O que vale:

- **Determinismo = mesma seed + mesmos estímulos + mesma versão de topologia**, dentro do
  mesmo aparelho. É o que o teste EditMode de seed fixa valida (Sprint A).
- O servidor **não re-simula** o cérebro para auditar; ele valida **limites** (tabela V1–V15
  acima: deltas clampados, estatísticas plausíveis, digest de eventos). Anti-cheat por
  bounds, não por replay.
- Consequência prática: nada no produto (certificado de linhagem E2, "seed verificável")
  pode afirmar "reproduza e obtenha o mesmo comportamento". Seed determina **genoma/
  fenótipo inicial**, não a história viva do pet. Textos de marketing seguem essa linha.
- Alternativa descartada: ponto fixo Q16.16 no passo LIF (daria replay cross-platform, mas
  custa performance, complexidade e reescreve o POC validado — não paga o custo solo).

### 7.2 Detecção de anomalia (fila)

- Distribuição de pesos vs. população da mesma topologia (z-score > 4 → quarentena).
- Aprendizado impossível: `Σ|Δw|` alto por muitas horas seguidas.
- Snapshots "perfeitos" demais (variância ~0) — sinal de replay.
- Replay de `seq`/`hmac` antigo → nonce + janela de 10 min.

Quarentena não pune: apenas marca, mantém o último snapshot válido e gera relatório. Ban só
com evidência repetida e revisão humana.

### 7.3 Reconciliação no cliente

```text
POST /brain -> 409 { accepted_seq, reason }
cliente:
  baixa objeto do snapshot aceito (pré-assinado)
  substitui pesos e homeostase
  mantém a UI e a casa (nada do jogador é perdido)
  exibe "Pestinha piscou e voltou a si" (1,5 s)
```

---

## 8. Save local e integridade

```text
brain-{petId}.bin
  magic   "TGB1"        4 B
  schema  u16           2
  topo    u16           2
  seq     u64           8
  tick    u64           8
  seed    u64           8
  crc32   u32           4
  weights int16[15939]  31.878 B
  homeo   f32[4]        16 B
  axes    f32[4]        16 B
  gzip + AES-GCM (chave no Keystore)
```

- CRC valida antes de decifrar (rápido) e depois (integridade).
- **Double-buffer + journal (plano v1.1, item 4):** grava em `brain-{petId}.A.bin` e
  `.B.bin` alternando a cada snapshot, com header `{slot, seq}`; o loader pega o slot de
  maior `seq` com CRC válido. Se **ambos** falharem, fallback na ordem: último snapshot do
  servidor (`GET /brain/latest`) → re-semeia do genoma mantendo vitais/idade do servidor
  (o pet "acorda confuso" — nunca perde progresso por bug de disco). Journal append-only
  `brain-journal.log` registra as últimas ~200 mutações de peso para reconstrução parcial.
  **Regra:** perda de save por corrupção é bug P0, não narrativa — morte narrativa existe
  (04 §8), morte por I/O não.
- `tampered = true` → apaga, baixa o último snapshot válido, mantém progresso do pet.
- Migração versionada: `schema` u16 incrementa a cada mudança de formato; loader tem
  migrador por par (n→n+1) e teste EditMode que roda todos os golden saves antigos.
- Save local do SQLite usa WAL; `Application.persistentDataPath`; backup Android
  (`allowBackup=false` — o estado vai para a nuvem, não para o backup do sistema).

---

## 9. Ciclo de vida do cérebro

| Evento | Ação |
|---|---|
| Ovo | brain "dormente": topologia semeada, sem simulação |
| Nascimento | brain inicializado com `seed = genome.seed` e pré-treino de 1.000 passos com canais neutros |
| Sono do app | snapshot final; brain pausa |
| Ausência | servidor aplica homeostase; ao voltar, cliente recebe vitais e reaquece o brain por 30 s de simulação acelerada |
| Morte | brain congelado; snapshot final vai para o memorial |
| Reprodução | genoma novo = nova seed; **nada** do brain dos pais é herdado diretamente. O servidor semeia os eixos iniciais via herança de temperamento na árvore genealógica (04 §11.1a: pais 50% / avós 25% / bisavós 15% / ruído 10%) — o brain só parte da semente, nunca recalcula herança |

**Decisão:** o cérebro não roda no servidor. Simular 10k cérebros em background custaria
mais que o jogo inteiro e não muda o gameplay: ausência é regra, não emergência neural.

---

## 10. Testes obrigatórios

| Teste | Critério |
|---|---|
| Determinismo | Escopo explícito (v1.2 P0.2): **mesma build + mesma arquitetura (ARM↔ARM, x86↔x86) + mesma seed + mesmos estímulos → taxas motoras dentro de ε = 1e-3 por tick acumulado ≤ 24 h** (float LIF diverge ARM↔x86; não há promessa de replay entre plataformas). Golden seeds versionados **por arquitetura** (`golden-{arch}-v{n}.json`). Alternativa só se o gate exigir: Q16.16 na membrana. Anti-cheat continua validando **bounds**, não replay (§6.1) |
| Estabilidade | 24 h de simulação acelerada sem NaN, sem saturação de pesos |
| Sensibilidade | escuro → `Drowse` sobe; carinho → `Cheer`/`Settle` sobem |
| Fome | fome > 80 por 2 h → `Frustration` sobe e muda humor |
| Performance | Moto G 2022: < 1,5 ms/step, < 4%/h de bateria |
| Fuzz | snapshots truncados/aleatórios nunca derrubam o parser |
| Regressão | golden seeds com hashes de motor rates versionados |

---

## 11. Perguntas em aberto

| # | Questão | Recomendação |
|---|---|---|
| B1 | 470 neurônios ou 300 no low-end? | Medir primeiro; 300 é fallback, não padrão |
| B2 | Guardar traço de elegibilidade no save? | Sim, 15.939 × 4 B = 64 KB, vale a continuidade |
| B3 | zstd no cliente ou só gzip? | zstd (Unity tem plugin); ganho de 15–20% |
| B4 | IA de título na Fase 3 ou já no beta? | Fase 3; template determinístico resolve o beta |
| B5 | Recompensa pode alterar pesos? | Só via 3 fatores; nunca escrever peso direto do servidor |
