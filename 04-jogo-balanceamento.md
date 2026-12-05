# 04 — Jogo, Loop e Balanceamento

**Objetivo:** transformar a visão do GDD em números jogáveis, calibráveis e testáveis por
uma pessoa. Todo número aqui é **ponto de partida**, não verdade: o simulador do §17 é quem
decide. Unidade de tempo: **hora real** (sem aceleração em produção).

---

## 1. O loop

| Escala | O jogador faz | O jogo responde |
|---|---|---|
| **30 s** | abre o app, vê o pet, dá carinho, alimenta | humor muda na hora; cérebro reage |
| **10 min** | limpa/edita a casa, brinca, treina, olha o freezer | amizade, energia, físico, moedas |
| **1 dia** | 2–3 sessões; deixa comida no freezer | digestão, sono, humor do dia |
| **1 semana** | acompanha personalidade, amizades, reprodução | novo traço, ovo, visita |
| **1 mês** | decide casa nova, academia, viagem | estágio de vida, linhagem, prestígio |

**Sessão-alvo:** 4–8 min, 2–3×/dia. Se o jogador precisar ficar 30 min para "não matar" o
pet, o design falhou.

**Legibilidade primeiro (revisão 2026-12-06):** as três escalas acima têm contrato
comportamental detalhado em `docs/01-core-loop.md` (sessão 30 s / ritual 5 min / ciclo de
dia) e garantia de expressão em `docs/02-behavior-director.md` (todo estado interno relevante
→ expressão externa em ≤ 2 s, sem HUD). Contagem de neurônios não é meta de produto;
legibilidade é — o port 144→470 só roda se o A/B cego do diretor justificar (02b §4).

---

## 2. Escalas e simulação

| Modo | Escala | Uso |
|---|---|---|
| Produção | 1:1 | tudo |
| Preview (dev) | ×60 | testar digestão/envelhecimento em minutos |
| Ausência | resolvida por timestamp | sem simular frame a frame |
| Parque (P5) | tempo real | servidor de salas |

---

## 3. Sinais vitais

Quatro barras visíveis + uma oculta (saúde) que só aparece quando cai:

| Vital | 0–100 | Sobe | Desce | Nota |
|---|---|---|---|---|
| **Fome** | saciedade | comer | 3,33/h (+50% acordado e ativo) | 100 → 0 em ~30 h |
| **Energia** | disposição | dormir (+12/h), comer (+8) | −4/h acordado; treino −20 | |
| **Estresse** | tensão | fome > 70 (+3/h), solidão (+2/h), barulho/queda | sono (−6/h), carinho (−8), comfort (−1/h) | |
| **Saúde** | integridade | +2/h se fome > 50 e estresse < 50 **e sem doença ativa** | −4/h se fome < 20; −2/h se estresse > 80; dreno da doença (§3.3) | só visível < 70 |
| **Amizade (dono)** | vínculo | carinho/comida/passeio | −1/dia após 3 dias sem contato | 0–100 |

### 3.1 Fórmulas

```text
fome(t)   = max(0, fome0 - 3.33 * h * mod_atividade)
energia   = clamp(energia0 + (dormindo ? 12 : -4) * h + 8*refeicoes, 0, 100)
estresse  = clamp(estresse0 + 3*h*(fome>70) + 2*h*(sozinho) - 6*h*(dormindo) - 1*h*comfort/10, 0, 100)
saude     = clamp(saude0 + 2*h*(fome>50 && estresse<50) - 4*h*(fome<20) - 2*h*(estresse>80), 0, 100)
```

`mod_atividade`: 1,0 dormindo; 1,5 acordado e brincando; 1,2 andando; 1,0 parado.
Integração em segmentos de 1 h (muda de estado no máximo 1×/h) — barato e estável.

### 3.2 Morte

*(Aprimorada na revisão de 2026-12-06 — regras completas, estados e causas em §8; antes
disso esta seção era a única especificação e tinha um buraco lógico: saúde 0 ≥ 12 h só
acontece com o dono presente, mas a condição 2 exigia ausência > autonomia+24 h.)*

Morte **só** quando, simultaneamente:

1. `saude = 0` por **≥ 12 h contínuas** (ou terminalidade declarada, ver §8.1); e
2. pelo menos uma **causa canônica** ativa durante toda a janela (§8.2); e
3. nenhum **guardião** ativo (pet sitter, visita solidária ou ninho-albergue, §8.4).

O tempo de ausência **não é mais gatilho direto de morte** — ele apenas drena os recursos
que sustentam a saúde (freezer → fome → saúde). Com a escada de avisos de §7, isso torna a
morte matematicamente inalcançável sem que o jogador tenha visto ~5 dias de avisos. Elimina
morte por bug, fuso, servidor fora — e agora também por "esqueci o app aberto".

Sem as três condições, o pet entra em **estado crítico** ("aninhado", HP 1) e o jogador
recebe aviso. Estado crítico não degrada sozinho para morte: exige causa ativa contínua.

### 3.3 Doenças (revisão 2026-12-06)

*(Antes desta revisão, "doença" existia apenas como sintoma — o ícone `Doente` de §15 e a
garantia E9 dos ovos. Não havia catálogo, transmissão, cura nem veterinário. A especificação
canônica está em §8.7; aqui vai só o essencial para os vitais.)*

- Saúde tem agora **dois caminhos**: dreno situacional (fome/estresse, §3.1) e dreno por
  doença (§8.7). Uma doença nunca drena saúde diretamente abaixo de 20 — ela empurra o pet
  para **debilitado**, e é a *causa* da doença que pode completar a janela de 12 h até a
  despedida (§8.1). Isso mantém a máquina de estados de §8 como única porta de óbito.
- Recuperação natural (+2/h) fica **bloqueada** enquanto houver doença ativa sem tratamento.
- Imunidade vem de cuidado, não de sorte: sono regular, dieta equilibrada e casa confortável
  reduzem a chance de infecção (§8.7.2). O oposto também vale — negligência prolongada abre
  portas. Nada de doença aleatória punitiva em pet bem cuidado: chance-alvo < 2%/semana.

---

## 4. Alimentação

### 4.1 Categorias e efeitos

| Categoria | Saciedade | Humor | Digestão | Ponto de dieta |
|---|---|---|---|---|
| Carnívoro | 35 | +8 | 8–12 h | +1 carnívoro |
| Vegetariano | 25 | +5 | 3–6 h | +1 vegetariano |
| Onívoro (misto) | 30 | +6 | 6–8 h | +1 onívoro |
| Doce/Estimulante | 15 | +18 agora, −12 depois | 2–4 h | +1 doce |
| Estranho | 5 | +10 (cômico) | 6–10 h | +1 estranho |

Regras: **2–3 refeições/dia** cobrem a fome. Doce dá pico de energia (dopamina +0,2) e
queda (cortisol +0,1) — viciante de propósito, mas com penalidade visível.

### 4.2 Digestão

- Ao comer: saciedade imediata; modificador de humor **rampa** de 0 → 100% em 25% do tempo
  de digestão e volta a 0 no fim.
- Digestão roda por timestamp no servidor (`digesting: {food, started_at, ends_at}`).
- Comer de novo com digestão ativa: **enfileira** (até 2); acima disso, +estresse.
- Overfeed (saciedade > 100): +10 estresse, sem ganho.

### 4.3 Dieta permanente

`diet_log` soma pontos por categoria. O **físico** (camada 3 do GDD) vem da proporção:

| Perfil | Condição | Efeito |
|---|---|---|
| Atlético | proteína ≥ 45% + treino ≥ 3×/semana | energia máx. +10, raridade +5% |
| Equilibrado | nenhuma categoria > 45% | neutro |
| Guloso | doce ≥ 35% | saciedade +10%, energia máx. −5 |
| Leve | vegetariano ≥ 55% | estresse −10%, força −5% |
| Excêntrico | estranho ≥ 20% | títulos raros, raridade +3% |
| Frágil | endogamia > 0,125 | saúde máx. 90 |

### 4.4 Catálogo inicial (30 comidas)

| Grupo | Itens |
|---|---|
| Carnívoro (10) | peixe grelhado, sardinha, ovo cozido, frango, carne, atum, camarão, fígado, bacon, linguiça |
| Vegetariano (8) | salada, maçã, banana, cenoura, brócolis, arroz, feijão, batata |
| Doce (6) | café, chocolate, bolo, sorvete, refrigerante, biscoito |
| Estranho (6) | teclado, pedra, plástico, meia, caneta, folha seca |

Cada item tem `id`, nome, categoria, nutrição, horas. Fonte única: `content/foods.json`
versionado; cliente e servidor leem o mesmo arquivo.

---

## 5. Freezer — [v1.0]

- Comum: **7 slots** (1 por dia da semana); upgrades 14 e 21.
- Comida guardada não estraga (freezer), mas **perde 10% de humor** após 7 dias (congelado).
- "Auto-alimentar" (opcional): se fome < 30 e há comida, o pet come sozinho — **consome
  estoque** e reduz o risco de morte. É a principal compra de QoL.
- Freezer é um item de casa: ocupa tiles, pode ser movido, e visitantes **não** acessam.

---

## 6. Ciclo de vida — [v1.0]

| Estágio | Duração real | Comportamento | Mecânica |
|---|---|---|---|
| Ovo | 12 h | imóvel, pulsa | choca na incubadora ou na cama |
| Filhote | 5 dias | segue o dono, chora | plasticidade ×2, não reproduz, fome mais rápida |
| Jovem | 12 dias | explora, testa limites | personalidade consolida, treino começa |
| Adulto | 30 dias | ápice | reprodução, academia, parque |
| Sênior | **indefinido** | calmo, prestígio | aprendizado −50%, bônus de linhagem +10% |

- Idade = `born_at` + **qualidade de cuidado** (média de saúde/estresse/fome dos últimos 7
  dias), ±20%. Não é relógio puro: pet bem cuidado envelhece "melhor" (estágio mais tarde).
- Transição é sempre anunciada com uma cena curta (2 s) e um novo título.
- **Velhice não mata** (decisão D9). Sênior pode receber "Passagem" voluntária: ritual de 1
  dia, gera memorial + herdeiro com +10% de raridade. É escolha, não punição.

### 6.1 "Passagem" (opcional)

| Requisito | Efeito |
|---|---|
| Sênior há ≥ 14 dias | botão aparece no perfil |
| Confirmação dupla | não pode ser desfeito |
| Resultado | memorial, heirloom, cama liberada, +10% raridade no próximo ovo da linhagem |
| Custo | 0 (não é monetizado; seria antiético) |

---

## 7. Ausência do jogador — [v1.0]

Autonomia = quantas horas o pet "se vira" antes de a saúde começar a cair.

```text
autonomia = base_temperamento
          + comfort/10 * 24h
          + min(16h, 8h * amigos_na_casa)
          + min(36h, 12h * refeicoes_no_freezer_auto)
base: independente 120h | calmo 96h | sociável 72h | ansioso 48h | carente 36h
```

A tabela abaixo usa um pet **independente (120 h de autonomia)** como referência; para um
carente (36 h), a escada inteira comprime proporcionalmente.

| Tempo sem abrir | O que acontece | Comunicação |
|---|---|---|
| 24 h | saudade, humor cai | notificação "sentindo sua falta" |
| 48 h | fome, estresse sobem | "estou com fome" |
| 72 h | saúde começa a cair (se condições ruins) | "não estou bem" |
| 120 h | risco real | "por favor, volte" |
| > autonomia + 24 h | risco máximo, "chamado de socorro" (§8.3) | push prioritário + opção de guardião remoto |

- **Pet sitter:** 7 dias, 1 grátis por estação, depois 150 moedas. Pausa a morte (atua como
  guardião, §8.4), não a saudade (amizade ainda cai, mas menos).
- **Modo viagem:** o jogador declara ausência; o jogo sugere freezer cheio + sitter.
- Notificações locais são agendadas no pause; push cobre o caso de o app nunca reabrir.
- **Nunca** morrer por: servidor fora, fuso, atualização, bug. O cálculo só usa tempo
  canônico e condições explícitas.

---

## 7a. Escada de negligência — "fugiu" antes de "morreu" (revisão D6+D9 — 2026-12-06) — [v1.0]

A escada de §7 descreve o que o pet *sente*; esta seção define o que acontece com o *vínculo*
quando a ausência ultrapassa a autonomia. Regra central: **perda narrativa, não perda de
progresso**. Negligência nunca vira "pague ou morre".

| Tempo sem abrir | Estado | O que o jogador encontra ao voltar |
|---|---|---|
| até autonomia (§7) | esperando | avisos escalonados normais (notificações, diário) |
| autonomia + 24 h | **despedida** (§8.1) com guardiões ativos | resgate possível; se HP zerar aqui → morte `inania`/`descuridio` **somente** com freezer vazio e sem guardião |
| despedida esgotada sem guardião | **fugiu** (estado novo em `life_state`) | o pet foi viver sozinho; memorial parcial mostra "partiu explorando"; **recuperável na 1ª vez**: ele volta após 3–7 dias com presente ("sentiu sua falta"), arco de redenção |
| 2ª fuga em diante | vai para o **ninho-albergue** (§8.4) | resgate grátis 1×; depois, custo simbólico de moeda (nunca dinheiro real) |

Detalhes de regra:

- **Fuga ≠ morte.** Não gera epitáfio permanente na 1ª vez; linhagem e casa preservadas;
  amizade reinicia em neutra (não em ódio — sem punição tóxica).
- **Notificação desligada ≠ negligência total:** o contador da escada considera a permissão
  de notificação. Quem desligou push mas abre o app normalmente não é penalizado; quem nem
  abre é notificado pelo canal restante (e-mail, se opt-in).
- **Cap offline de 72 h (D6):** ações offline limitam-se às já previstas (freezer auto,
  digestão, sono); a escada de fuga só avança por **timestamp canônico do servidor**, nunca
  por relógio local — fuso/atualização/servidor fora não contam como ausência.
- **Sitter:** grátis limitado (ex.: 1 fim de semana/mês, substituindo "1 por estação");
  pago ilimitado (150 moedas). Sitter pausa a escada inteira (inclusive a fuga), não só a morte.
- **Métrica de beta:** pergunta direta pós-evento — *"como você se sentiu?"* com opções
  (emocionado / indiferente / **raiva**). Meta: raiva < 10%. Se estourar, a escada comprime
  para menos estados punitivos, não para mais notificações.

---

## 8. Morte, memorial e luto — [v1.0; doenças transmissíveis no §8.7 → P4]

*(Seção expandida na revisão de 2026-12-06: antes havia só a política de memorial; as
condições viviam em §3.2/§7 com uma contradição lógica entre eles. Agora §3.2 é o resumo
e §8 é a especificação canônica.)*

### 8.1 Máquina de estados (canônica)

```text
saudável ──(HP < 40 por 6 h)──► debilitado ──(HP = 0)──► crítico ("aninhado", HP travado em 1)
   ▲                                 │                        │
   └──────(causa resolvida)──────────┴────(causa resolvida)───┤
                                                             │ causa ativa ≥ 12 h contínuas
                                                             ▼
                                                          despedida (porta aberta ≥ 24 h)
                                                             │ sem intervenção
                                                             ▼
                                                            falecido ──► memorial + herdeiro
```

Regras da máquina:

- **crítico nunca degrada sozinho**: exige causa ativa contínua por 12 h. Dormir, lag,
  servidor fora ou app fechado **pausam o relógio da janela** (só `resolve-absent` avança
  condições, e ele mesmo trata ausência como dreno de recursos, não como timer de morte).
- **debilitado → crítico tem "freio de emergência"**: ao cruzar HP = 0 pela primeira vez,
  um pet com vínculo ≥ 90 (§9.1) ganha *último fôlego*: HP volta a 15 uma única vez por
  vida, com cena curta e aviso claro. Não é revive pago — é narrativa de vínculo, e métrica
  de design (deve salvar ~1 morte a cada muitas; se salvar > 30%, o dreno está forte demais).
- **despedida ≠ óbito**: ao esgotar a janela de 12 h, o jogo abre uma porta de 24 h em que
  qualquer guardião (§8.4) reverte para crítico estável. É a correção do caso "estava de
  férias, abri o app tarde". Depois de confirmada (ou expirada), é irreversível.

### 8.2 Causas (`death_cause`)

| Causa | Condição | Frequência esperada |
|---|---|---|
| `inania` | fome = 0 por ≥ 24 h (freezer vazio e sem alimentação) | dominante (~70%) |
| `descuridio` | estresse ≥ 90 e HP = 0 por ≥ 24 h (ambiente hostil crônico) | raro |
| `intemperie` | frio/calor extremo ≥ 12 h **com porta aberta e sem abrigo/aquecedor** (§14/§16) | sazonal |
| `agressao` | agressão recebida no parque com reatividade extrema (§9.2/§24) | episódico |
| `doenca` | doença não tratada que atingiu estágio grave e completou a janela de 12 h (§8.7) | raro, e deve ser evitável |
| `idade` | **não existe** — velhice nunca mata (D9); sênior tem Passagem voluntária (§6.1) | — |
| `bug/fuso/offline` | **impossível por construção** — tempo canônico + conditions explícitas | 0 |

A causa alimenta o epitáfio e o diário do memorial ("partiu dormindo ao lado da geladeira
cheia" vs. "partiu numa noite fria no quintal") — a mesma mecânica de E1/E6 dos ovos gera
história aqui de graça.

### 8.3 Chamado de socorro (novo)

Quando o pet entra em despedida com o dono ausente, dispara **um único push prioritário**
(opt-in no onboarding, respeitando os caps de §7 de notificações): *"{{nome}} precisa de
você agora."* Sem contagem regressiva na tela de login, sem som de alarme (coerente com a
regra anti-ansiedade de §15/§23). Se o jogador não puder intervir, pode contratar guardião
remoto direto na notificação (pet sitter com desconto de emergência, ou visita solidária).

### 8.4 Guardões (rede de segurança, novo)

Qualquer um pausa a janela de morte (não pausa saudade nem drenos já ativos):

1. **Pet sitter** pago (já existente, §7);
2. **Visita solidária**: amigo/amigo-do-parque com permissão de casa (§22) pode "cuidar por
   um dia" — grátis, máx. 1×/semana por pet, cria reciprocidade social sem chat;
3. **Ninho-albergue**: item de casa (tier médio+) que mantém 1 pet em modo custódia por até
   7 dias/lifetime — pensado para hospitalização/viagem longa declarada no modo viagem.

### 8.5 Política de contas abandonadas

Conta inativa **não mata pets**. Após 60 dias sem qualquer sync, os pets entram em
*custódia* (congelados, HP travado, sem dreno) com memorial parcial pronto caso o dono
nunca volte. Ao retornar: "seus pets estiveram seguros" — nunca "seus pets morreram".
Morte por abandono puro é vetada por design (é indistinguível de bug e gera review 1★).

### 8.6 Memorial e luto

- Tela de despedida com o histórico do pet (dias, apelidos, conquistas, **causa traduzida
  em frase**, sem culpa explícita).
- Memorial permanente na conta; linhagem continua; itens da casa são liberados.
- Herdeiro opcional: ovo da linhagem com bônus, **não** substitui automaticamente.
- Árvore genealógica registra a passagem (nó com data + causa + retrato; ecoa E2/E6 dos ovos).
- **Sem loot box de luto.** Nada de "pague para reviver".
- Métrica de produto: morte deve ser **rara e compreendida**. Se > 2% dos jogadores ativos
  perderem um pet por mês, o sistema está punitivo demais. Nova métrica irmã: **taxa de
  reversão em despedida** (meta: > 50% das despedidas terminam em resgate, não em óbito —
  se for menor, a escada de avisos ou o push estão falhando).

### 8.7 Doenças (revisão de 2026-12-06)

*(Preenche a última lacuna do modelo de saúde: até aqui, "doente" era só um ícone de §15.
Agora doença é um subsistema com catálogo, estágios, transmissão, cura e veterinário —
sempre subordinado à máquina de estados de §8.1: doença sozinha nunca mata, só a causa
`doenca` com janela completa chega à despedida.)*

#### 8.7.1 Catálogo de lançamento (12 doenças)

Nomes são descritivos e fofos, nunca clínicos/assustadores; cada uma tem **sintoma visual**
(além do ícone de sentimento), que é como o dono descobre sem dashboard.

| id | Nome | Gatilho principal | Dreno HP | Transmissível | Cura |
|---|---|---|---|---|---|
| `indigestao` | Indigestão | overfeed / comida estragada / doce ≥ 35% crônico | −1/h, ≤ 24 h | não | jejum + chá (caseiro) |
| `resfriado` | Resfriado | frio noturno sem cobertor, porta aberta no inverno (§14) | −1,5/h | sim (gota, casa) | sono + sopa; remédio se > 48 h |
| `dor_crescimento` | Dor de crescimento | filhote/jovem com treino ≥ 5×/semana | −0,5/h | não | descanso obrigatório 2 dias |
| `insolacao` | Insolação | calor extremo fora de casa ao meio-dia real | −3/h (rápido!) | não | entrar + água; sempre aviso prévio |
| `pulgas` | Pulgas | visitas ao parque sem banho há > 10 dias | −0,8/h + coceira | sim (parque) | banho + pente (item) |
| `fungo_casca` | Fungo na casca | ovo/choco em incubadora sem cama limpa | afeta eclosão (−raridade), não HP | sim (incubadora) | limpeza da incubadora |
| `estresse_agudo` | Calafrio nervoso | evento assustador (tempestade, agressão) em medroso | −1/h enquanto estresse > 80 | não | carinho + ambiente calmo |
| `alergia` | Alergia sazonal | pólen/clima (bioma × estação, §14/§24.1) | −0,6/h intermitente | não | anti-histamínico; genético (ver abaixo) |
| `bicho_do_park` | Enjoo de passeio | soltura no parque com energia < 20 | −1/h, ≤ 12 h | não | repouso em casa |
| `caramunha` | Caramunha (parasita) | comer "estranho" (pedra, meia) ≥ 3× | −1,2/h | sim (fezes, quintal) | vermífugo (veterinário) |
| `fraqueza` | Fraqueza | endogamia > 0,125 (perfil Frágil, §4.3) | teto de HP 90 + recaídas | não | manejo cuidadoso; não tem "cura", tem linhagem |
| `malestar_ovo` | Ovo apático | temperatura errada na incubadora (§16) | atrasa choco, pode levar a E9 | não | corrigir ninho antes de 12 h |

Regras transversais:

- Máx. **1 doença ativa** por pet (nada de pile-up); infecção nova com doença ativa → a mais
  forte prevalece, a outra vira "sequela leve" (humor −5 por 3 dias).
- Toda doença tem **fase prodrômica** (sintoma sutil por 6–12 h antes do dreno): o jogador
  sempre tem chance de agir cedo. Doença súbita fatal não existe.
- Doenças deixam **memória no genoma**: imunidade adquirida (mesma doença: chance −70% por
  30 dias) e predisposição hereditária leve (`alergia`, `caramunha` têm gene de suscetibilidade
  com herdabilidade ~0,2 — coerente com C8: no v1 só temperamento herda de verdade; o gene de
  suscetibilidade é flag futuro, não regra atual).
- Filhote: dreno ×0,5 mas fase prodrômica mais curta (mais vulnerável, menos letal — narrativa
  de "preciso cuidar melhor", não de punição).

#### 8.7.2 Transmissão (lenta e legível, nunca surpresa)

- Vetores: **contato próximo prolongado** (> 30 min juntos na mesma casa/parque), **gotículas**
  (dormir no mesmo quarto sem cama própria), **superfície** (brinquedo/cama compartilhada em
  até 6 h) e **incubadora** (ovos no mesmo slot).
- Janela contagiosa definida por doença (ex.: resfriado 24 h desde o sintoma; pulgas até banho).
- No parque: encontros de §24 contam como contato **apenas** para vetores de gotícula/superfície,
  com probabilidade baixa (~5%/encontro) — o parque não pode virar camera obscura de pragas.
- Pet em custódia/guardião (§8.4) não transmite nem adquire.
- Regra de UI: quando um pet do jogador pega algo contagioso, o diário registra **"pegou de
  {{pet}} na visita"** se houver rastreamento (só mostra nome do pet, nunca do dono — §22.4).

#### 8.7.3 Diagnóstico, veterinário e economia da cura

- **Autocuidado resolve ~70%** dos casos (descanso, higiene, alimentação adequada, aquecer/esfriar).
- **Veterinário** = prédio no parque/bairro (não loja de itens): consulta custa **30–80 moedas**
  conforme severidade; dá diagnóstico imediato (sem ele, o jogador vê só o sintoma) + receita.
  É sink econômico legítimo, **nunca** gate de sobrevivência: toda doença curável tem rota
  gratuita lenta (dias extras de cuidado). Pagamos conveniência, não vida.
- Remédios vêm como **receita** consumível (3–7 doses), não estoque infinito; item `kit_primeiros_socorros`
  na casa trata os 4 casos leves sem sair.
- Anti-pattern vetado: nada de "morre se não comprar o remédio em 24 h" — isso viola §8.5 e
  geraria review 1★.

#### 8.7.4 Sanidade emocional e tom

- Sintomas são **fofos-tristes**, não gore: bolhas, narizinho, penas arrepiadas, espirro com
  estrelinha. Coerente com §15 (ícones animados) e §23 (som de espirro fofo, zero som clínico).
- Nenhuma doença menciona doenças reais de animais de estimação de forma alarmista; nomes são
  inventados e o tooltip diz "nada grave se cuidarmos dele".
- Doença tratada a tempo rende **momento de vínculo**: cena curta de agradecimento, +amizade 3
  (reforço positivo pelo cuidado, não pela ansiedade).

#### 8.7.5 Telemetria e metas de balanceamento

- Taxa-alvo: pet médio adoece **1–2×/mês**; > 4× = sistema punitivo; 0 = sistema morto.
- % de doenças resolvidas por autocuidado (meta > 65%), taxa de visita ao veterinário
  (meta 20–40% — muito alta indica medo mal calibrado), óbitos por `doenca` (meta < 5% de
  todos os óbitos; se passar, aumentar fase prodrômica ou reduzir dreno).
- Tudo entra no simulador de §17 como novo eixo antes do port para Unity.

---

## 9. Amizade — [v1.0]

### 9.1 Dono ↔ pet

| Ação | Ganho | Limite |
|---|---|---|
| Carinho | +2 | 20/dia |
| Alimentar | +3 | 6/dia |
| Passeio no parque | +5 | 1/dia |
| Dormir junto | +1 | 3/dia |
| Ausência | −1/dia após 3 dias | — |

Limiares: 20 (conhecido), 50 (amigo), 75 (melhor amigo), 90 (vínculo). Vínculo alto reduz
a autonomia? Não: aumenta a **resistência** à ausência (+20% autonomia) — o pet "confia".

### 9.2 Pet ↔ pet

- +1/h de convivência (cap 8/dia), +3 por brincadeira, +2 por conforto, −2 por briga.
- Decai −1/dia após 3 dias separados.
- 20 conhecidos, 50 amigos, 75 melhores, 90 vínculo (reprodução exige **≥ 80**).
- Brigas: só se estresse > 70 **e** amizade < 20; nunca matam, no máximo −5 e um dia de "gelo".

### 9.3 Interação automática

A cada 30–60 s, cada pet escolhe uma ação por **softmax** sobre 6 opções:

| Ação | Peso base | Modificado por |
|---|---|---|
| Aproximar/cheirar | 0,30 | curiosidade, amizade |
| Brincar | 0,25 | energia, sociabilidade, amizade |
| Oferecer conforto | 0,15 | estabilidade, amizade > 50 |
| Disputar espaço | 0,10 | estresse, territorialidade |
| Ignorar | 0,15 | estabilidade, fome |
| Fugir/esconder | 0,05 | ansiedade, barulho |

Temperatura do softmax = `1 + estresse`. O jogador **vê** a interação (balão + animação),
mas não precisa autorizá-la. Isso é o "ecossistema" do GDD sem microgestão.

---

## 10. Reprodução — [acasalamento v1.0; vitrine/escrow P2P → P4; melhorias E3–E10 → backlog]

Condições (todas, verificadas no servidor):

| # | Condição |
|---|---|
| 1 | Ambos adultos, vivos, sem cooldown (7 dias desde o último ovo de cada um) |
| 2 | Amizade pet↔pet ≥ 80 |
| 3 | Saúde ≥ 70, fome ≥ 50, estresse ≤ 40 |
| 4 | Mesma casa/visita por ≥ 2 h **ou** encontro no parque |
| 5 | Cama livre **ou** fila de ovos < 2 (o ovo não precisa de cama imediata) |
| 6 | "Celibato" desligado nos dois e "modo sossego" global desligado |

Fluxo: cortejo (24 h) → gestação (72 h) → ovo (24 h para incubar) → choca (24–72 h conforme
raridade) → filhote.

- Sem cama no nascimento: o ovo fica "pronto" na geladeira/incubadora até liberar espaço;
  nunca morre por falta de cama.
- Aviso **antes**: "eles estão se aproximando" + botão "segurar" (evita ovo indesejado).
- Limite duro: `pets vivos ≤ camas × 2` (berçário conta como cama temporária).

### 10.1 Comercialização de ovos (decisão do criador — 2026-12-05)

Ovos deixam de ser só subproduto da reprodução e viram **bem negociável entre jogadores**
(moeda do jogo no v1; ver §12). Regras:

| Aspecto | Regra | Por quê |
|---|---|---|
| O que é vendido | o **genoma empacotado** (`seed + dna_version + pais`), nunca sprite | determinismo: o comprador renderiza o mesmo bicho (`11-gerador-procedural.md` §2.8) |
| Onde | vitrine social (aba Amigos → "ovos disponíveis") + Mercado da praça (Fase 2) | descoberta vem da genealogia, não de anúncio pago |
| Preço | piso = custo de criação (ração consumida na gestação ≈ 120–400); teto dinâmico por raridade esperada e geração | evita dumping e lavagem de moeda |
| Taxa da casa | **10%** via ledger (`wallet_txn kind='egg_sale'`) | sink de moeda já previsto em `07-auditoria.md` §8.2 |
| Raridade | **rolada pelo servidor na eclosão**, nunca anunciada como garantida; vitrine mostra a *família*, não o resultado | mantém "sem compra de raridade" (§11.2) intacto |
| Genealogia na vitrine | card do ovo mostra até **3 gerações** (pais, avós, bisavós) com os arquétipos de temperamento de cada um | é o argumento de venda: "vem de linhagem de Zen + Explorador" |
| Cooldowns | comprar ovo **não** fura cooldown dos pais do vendedor nem o teto de camas do comprador | sem fazenda de ovos |
| Reputação | vendedor tem rating (ovos que chocam saudáveis, sem abandono); fraude = ban do mercado | protege P2P |
| Escrow | pagamento entra em escrow; libera ao chocar, reverte se expirar (§6 de `02-modelo-de-dados.md`) | ovo nunca muda de dono sem transação atômica |
| Menores | sem compras P2P para contas menores sem autorização parental (`05-seguranca-lgpd.md`) | LGPD/compliance |

**Nunca:** vender ovo com raridade pronta, loot box de ovos, ou ovo por dinheiro real direto
(o dinheiro real continua só em cosméticos/casas/QoL — D14 do README).

### 10.2 Melhorias propostas para o sistema de ovos (backlog priorizado)

| # | Melhoria | Ideia concreta | Por quê / risco que resolve | Fase |
|---|---|---|---|---|
| E1 | **Casca procedural = produto visual** | A vitrine renderiza a casca a partir do hash do genoma: padrão (listras/pintas/zigue-zague), cor e brilho mudam por linhagem; brilho sutil entrega *classe* da família sem revelar raridade rolada | Transforma "gato por caixa" em compra informada dentro da regra §11.2; vira meme orgânico ("aquela casca azul-rugosa é sempre Excêntrico") | MVP |
| E2 | **Certificado de linhagem** | Card do ovo = pedigree 3D-ish (avós/bisavós com arquétipo + mini-retrato), taxa de eclosão histórica do vendedor, assinatura do criador e `genome.seed` verificável no app | Reduz fraude e assimetria de informação no P2P; rating solto (§10.1) ganha substância auditável | MVP |
| E3 | **Leilões avulsos** | Formato `open` (preço fixo) + `auction` (24–72 h, lances, anti-sniping: lance nos últimos 2 min estende a janela); escrow igual, taxa 10% | Ovos de linhagem rara hoje teriam preço arbitrado pelo piso/teto; leilão descobre preço real e cria eventos sociais ("leilão do domingo") | Fase 2 |
| E4 | **Diário da incubadora** | Tela do ovo mostra: dias restantes, pulsação da casca, "eco" (uma frase enigmática por dia derivada do temperamento pré-natal de §11.1a, nunca um número) | Antecipação é o loop emocional do ovo; hoje há só timers secos (cortejo→gestação→ovo→choca) | MVP |
| E5 | **Custo de oportunidade honesto** | Exibir na criação: "este ovo custa ~Xração + Y camas/dia"; incubadora própria acelera eclosão −25%, aluguel não | Evita fazendas inconscientes de ovos; alinha com o sink de economia (§12) | MVP |
| E6 | **Ovo herdeiro póstumo** | Se o pet morre durante gestação/cortejo, o ovo existente recebe selo "herdeiro de [nome]" + memorial vinculado na árvore (`02` §3.1) | Momento emocional forte, zero código novo de genética — só um join na closure table | Fase 2 |
| E7 | **Amostra de temperamento** | Na eclosão, revelar 1 dos 4 eixos (ex.: "curioso desde o primeiro minuto"); restante se revela jogando | Converte a rolagem de raridade em narrativa; protege "sem compra de raridade" mantendo valor de linhagem | Fase 2 |
| E8 | **Sincronia de cooldowns** | Anti-fazenda: se os mesmos dois pets geraram ≥3 ovos, cooldown escala 7→14→21 dias; criar conta nova para contornar = flag de farm | Fecha o único loophole de inflação de ovos que as regras atuais deixam aberto | MVP |
| E9 | **Garantia de saúde pós-escrow** | Janela de 48 h após eclosão: filhote nasce doente/inviável → devolução parcial automática via ledger, penalidade leve no rating | Sem isso, o comprador absorve risco que deveria ser do vendedor; reduz disputas/manuais | Fase 2 |
| E10 | **Decisão pendente: moeda real em ovos** | Opção A (atual): só moeda do jogo. Opção B: ovo "premium" por dinheiro real **somente** de NPCs/linhagens fundadoras, nunca P2P | B abre receita direta mas exige compliance pesado (LGPD/menores, `05`); recomendação: manter A até haver base ativa | Pós-launch |

**Ordem sugerida:** E1+E4+E5 (polimento do loop atual, baixo custo) → E2+E8 (integridade do
mercado antes de abrir a vitrine) → E3/E6/E7/E9 (Fase 2) → E10 só com tração.

---

## 11. Genética e raridade — [v1.0]

### 11.1 Genes

8 genes contínuos (0–1): tamanho, pelagem, energia, sociabilidade, metabolismo, resistência,
curiosidade, afinidade. Filho = média dos pais ± mutação (5% por gene, ±0,15).

### 11.1a Herança de temperamento pela árvore genealógica (decisão do criador — 2026-12-05)

O temperamento pré-natal do filhote (que semeia os 4 eixos de personalidade do cérebro LIF —
`03-cerebro-sync.md` §5 e §9) é calculado no servidor sobre a **closure table `lineage`**
(`02-modelo-de-dados.md` §3.1), com pesos decaindo por geração:

```text
temperamento[eixo] =
    0,50 · média(pais)            # traços observados no fim da vida útil de cada pai/mãe
  + 0,25 · média(avós)            # depth 2
  + 0,15 · média(bisavós)         # depth 3
  + 0,10 · ruído(seed_filho)      # imprevisibilidade controlada (mutação comportamental)
clamp(0, 1) por eixo; se ancestral morto cedo (< jovem), entra só com peso 0,5×
```

Pontos de design:

- **Traço observado ≠ genético puro:** usa o histórico real do ancestral (ex.: avó que virou
  "Carente" por negligência puxa o eixo de estabilidade do neto para baixo). Cuidado e
  ambiente deixam marca na linhagem — é isso que torna a árvore emocional e dá valor de
  mercado aos ovos de linhagem (§10.1).
- **Consanguinidade:** `inbreeding_coef > 0,125` corta o topo das rolagens pela metade
  (§11.2) **e** amplia o ruído hereditário para 0,25 (linhagens fechadas ficam imprevisíveis).
- **Heirlooms comportamentais:** arquétipo raro (ex.: Guardião) na árvore dá 8% de chance de
  "atavismo" — o filhote nasce com viés forte para o arquétipo do ancestral distante,
  anunciado na vitrine ("puxou o bisavô").
- **Determinismo:** tudo deriva de `genome.seed` + dados canônicos dos ancestrais; o cliente
  recebe o temperamento pronto e semeia o brain dormente (nunca recalcula herança local).
- **Privacidade:** a árvore exibida mostra nome + arquétipo + dono anônimo; nada de dados
  pessoais de jogadores ancestrais (LGPD).

### 11.2 Raridade

| Raridade | Base | Bônus máximo | Efeito (VFX = partículas procedurais, dossiê 11 §2.7) |
|---|---|---|---|
| Comum | 62,0% | — | cosmético |
| Incomum | 24,0% | +2 | 1 traço extra, 1 partícula ocasional |
| Raro | 9,5% | +3 | 2 traços, faíscas periódicas |
| Épico | 3,5% | +4 | 3 traços, cor única, faíscas contínuas + rastro |
| Lendário | 0,9% | +5 | 4 traços, halo + estrelas orbitando |
| Mítico | 0,1% | +6 | título único, linhagem dourada, halo + fumacinha sutil |

Rolagem no servidor: `peso_final = base × (1 + bônus_diversidade + bônus_cuidado) ×
(1 − penalidade_endogamia)`, normalizado. Bônus de diversidade: até +25% por ancestrais
distintos; cuidado: até +15%; endogamia > 0,125: topo cortado pela metade.

**Sem compra de raridade.** Nenhum item de loja altera a rolagem.

---

## 12. Economia — [v1.0]

### 12.0 Balanço diário: fontes × pias (plano v1.1, item 7)

Regra de projeto: **nenhuma moeda entra sem um destino proporcional saindo** — moeda sem
pia vira pó e cosmético sem preço-alvo não converte nem com palco (Bloco 5). Tabela de
referência para jogador ativo (validada no simulador §17 antes do beta):

| Dia típico | Entra | Sai |
|---|---|---|
| Rotina (login+ações+missões) | ~140–170 | comida 20–90 · cama/incubadora amortizadas ~10 | 
| Semana 1 (compras iniciais) | ~1.000 | casa média só via meta de 3–4 semanas; extras: decoração 100–600 |
| Regime estacionário | ~140/dia | ~125–155/dia (manutenção de pets extras, expansão de incubadora, passagens) |

- **Horizonte de compra-alvo:** 1 cosmético (300–600) a cada **2–4 dias** de jogo ativo;
  upgrade de tier (2.000–8.000) a cada **2–5 semanas**. Se o simulador mostrar qualquer
  item essencial > 6 semanas ou cosmético < 1,5 dia, recalibrar faucet/sink.
- Pias recorrentes obrigatórias (senão o saldo médio explode): manutenção por pet extra,
  consumo de incubadora, taxas de escrow (10%), eventos sazonais cosméticos.
- Telemetria de saúde econômica: `saldo_medio_p50/p90`, `% jogadores com saldo > 5× preço
  mediano de cosmético` (> 20% = pia insuficiente → evento/sumidouro novo, nunca cortar
  faucet em seco).

### 12.1 Fontes (por jogador ativo/dia)

| Fonte | Moedas | Limite |
|---|---|---|
| Login | 10 | 1/dia |
| Carinho/comida/brincar | 2–4 cada | ~60/dia |
| Passeio (a pé) | 20 | 1/dia |
| Foto classificada | 3 | 5/dia |
| Missões diárias | 40 | 3 missões |
| Conquistas | 50–500 | uma vez |
| Aluguel de incubadora | 50–150 | por ovo |
| Academia (mensalidade) | 200–400 | por aluno |

Média ativa: **~140–170 moedas/dia**.

### 12.2 Sumidouros

| Item | Preço | Frequência |
|---|---|---|
| Comida no catálogo | 10–30 | 2–3/dia |
| Upgrade de freezer (14/21) | 500/1.200 | uma vez |
| Cama extra | 300 | por cama |
| Casa nova | 2.000–8.000 | progressão |
| Incubadora própria | 1.500 | uma vez |
| Mensalidade de academia | 200–400 | mensal |
| Passagem aérea | 800–2.500 | eventual |
| Cosméticos | 100–600 | eventual |

Meta: **faucet/sink entre 1,05 e 1,15** para jogador ativo; jogador casual fica levemente
positivo (não punir quem joga pouco). Inflação monitorada por `saldo médio` e `moedas por
jogador ativo`; se subir > 20% em 30 dias, aumenta sumidouro (evento, cosmético, taxa).

### 12.3 Regras antiabuso

- Sem troca de itens entre jogadores no v1 (D8) — elimina RMT e lavagem.
- Mensalidade e aluguel com **escrow** e taxa de 10% (some do jogo, controla inflação).
- Preço de academia com teto; anúncio claro do valor; cancelamento a qualquer momento.
- Nada de "pague para não morrer".

---

## 13. Parques e academias (Fase 5) — [P5 — não é v1.0]

- **Parque Nacional Unificado** por região (shard), instância de 40 jogadores, 12 vagas
  comerciais por instância.
- O parque é **campo aberto contínuo**, não sala fechada: os shards vizinhos se costuram
  por faixas de transição (~2 km de sobreposição com players dos dois shards), dando a
  sensação de país conectado sem exigir uma sala global (detalhes em §24).
- Entrada **grátis a pé**: check-in GPS + passos + permanência de 2 min. Passe local pago
  (50 moedas) para quem não pode caminhar (acessibilidade).
- **Anti-monopólio:** 30% das vagas reservadas a jogadores com < 10 estruturas; rodízio
  semanal; máx. 2 estruturas por jogador por parque; leilão com teto; visualização com
  *boost* para novatos.
- **Academia:** mensalidade 200–400, teto 500, taxa do parque 10%, aluno ganha +10% de
  físico e XP social. Dono recebe no ledger; inadimplência cancela o acesso.
- **Aeroporto:** viagem 800–2.500 moedas, destino por país; é sumidouro e conteúdo.

---

## 14. Clima e sensores no gameplay — [sensores v1.0; clima procedural completo → P4]

| Condição | Efeito |
|---|---|
| Chuva | +comfort dentro de casa; −energia no parque; ansiosos +estresse, excêntricos +humor |
| Calor | +consumo de água/energia; parque mais visitado |
| Frio | precisa de cobertor/aquecedor; comidas quentes valem +20% |
| Vento forte | quintal menos atraente; folhas/poeira como partículas ambientes (§11 de `03`) |
| Tempestade | pet fora volta sozinho; medo em medrosos (+estresse), fascínio em excêntricos |
| Primavera/verão | +energia basal, eventos sociais |
| Outono/inverno | +recolhimento, cosméticos sazonais |
| Passos do dono | +energia, −tédio (cap diário) |
| Luz | escuro → sono; claro → vigília |
| Barômetro | variação rápida → humor sutil (−2 a +2) |
| Bateria baixa | −energia do pet (metáfora) |
| Carregando | +comfort |
| Chacoalhar | +estresse (−5 humor) |

## 15. Sentimentos e ícones animados (decisão do criador — 2026-12-05) — [núcleo v1.0; catálogo ~18 completo → P4]

Os vitais (§3) são a **física interna**; os sentimentos são a **camada de leitura** — estados
derivados, com nome, gatilho e um **ícone animado sobre o pet**. Nada de barras novas: o
jogador lê o bicho, não o dashboard.

### 15.1 Regras de exibição

- **Máx. 2 ícones simultâneos** sobre o pet (prioridade = intensidade × urgência); o resto
  fica no perfil/drawer. Tela limpa > HUD completo.
- **Sempre visível:** humor básico (cauda do LIF), sono (Zzz), fome ≥ 70, frio/calor, medo,
  doente, animado, solitário.
- **Só para o dono:** estresse alto, saudade, dor. Não vazam para visitas (privacidade
  emocional do pet alheio).
- **Intensidade por animação, não por número:** o ícone treme/pulsa/friza conforme a
  magnitude; nenhum texto numérico no balão.
- **Debounce:** sentimento só aparece após **≥ 10 min contínuos** no gatilho (evita flicker
  por ruído do LIF) e some com fade de 2 s. Derivado no cliente; snapshot guarda só os
  últimos 3 eventos (`recent_feelings`) para reconciliação de ausência.
- **Acessibilidade:** forma distinta por família (contorno, preenchimento, movimento) +
  alt-text — nunca depender só de cor (08 §8).

### 15.2 Catálogo inicial (~18)

| # | Sentimento | Gatilho (derivado) | Ícone animado | Duração | Tempera |
|---|---|---|---|---|---|
| 1 | Com fome | saciedade < 30 | prato tremendo | até comer | — |
| 2 | Saciado / feliz | saciedade > 80 e estresse < 30 | coração pulsando suave | 1 h | +humor |
| 3 | Cansado | energia < 40 acordado | olhinho caindo (½ Zzz) | até dormir | — |
| 4 | Dormindo | estado `sleeping` | Zzz flutuando em loop | contínuo | −estresse |
| 5 | Entediado | boredom LIF alto, sem interação | suspiro com nuvenzinha | 2 h | busca quintal |
| 6 | Animado / brincalhão | energia > 80 e humor alto | estrela saltitante | 1 h | +amizade |
| 7 | Estressado | estresse > 60 | gotas de suor + zigue-zague | contínuo | vê comportamento |
| 8 | Com medo | trovão, tempestade, predador, queda | escudo/tremor | evento ± 10 min | medroso: mais forte |
| 9 | Com frio | clima frio sem cobertor/aquecedor | floco de neve azul | contínuo | busca cama/lareira |
| 10 | Com calor | clima calor, energia alta fora | sol pingando | contínuo | busca sombra/água |
| 11 | Doente | saúde < 70 ou digestão falhou **ou doença ativa (§8.7)** | termômetro esverdeado + sintoma específico (nariz, penas arrepiadas) | contínuo | só dono |
| 12 | Indigesto | overfeed/comida estragada | redemoinho na barriga | 2–4 h | recusa comida |
| 13 | Solitário | solidão > 12 h sem contato | fantasma abraçando próprio rabo | contínuo | +estresse |
| 14 | Com saudade | dono ausente > 24 h | envelope/cartinha flutuando | até retorno | notificação |
| 15 | Apaixonado | cortejo ativo com outro pet | 2 corações orbitando | sessão | habilita cruzamento |
| 16 | Maternal/Paternal | cuidando de filhote nas últimas 24 h | ninho pequeno | contínuo | protege ninhada |
| 17 | Curioso | `want_outside` novo, cheirou item | ponto de interrogação quicando | 10–30 min | excêntrico: mais frequente |
| 18 | Orgulhoso | subiu de estágio ou venceu mini-game | medalha girando | 24 h | boost leve de humor |

Variação por temperamento (eixos de `03` §5): **medroso** dispara #8 com limiar menor;
**excêntrico** transforma chuva/tempestade em fascínio (#6 em vez de #8); **carente** antecipa
#13/#14; **caseiro** raramente mostra #17. O mesmo gatilho pode render ícones opostos — é a
assinatura de personalidade, não bug.

### 15.3 Custo e implementação

Ícones vêm do **mesmo atlas procedural** dos pets (dossiê 11 §2.5, degrau D2/D3): ~18 sprites
de 16×16 px com 2–4 frames cada, gerados pelo forge e tintáveis por paleta. No Unity: um
`FeelingsLayer` acima do pet, fila de prioridade, animação via `SpriteAnimation` simples +
squash/stretch — orçamento de performance já coberto em `01` §3.5 (< 1 draw call extra por
pet com atlas compartilhado).

---

## 16. Casa, quintal e dia/noite (decisão do criador — 2026-12-05) — [casa pequena + quintal v1.0; tiers mansão/expansões loja → P4]

### 16.1 Tiers e loja de expansão (decisão do criador — 2026-12-05)

**Todos começam com a casa pequena.** A loja vende **espaço/expansão**, não casas inteiras
como cosmético: upgrade de tier + itens funcionais que aumentam slots (cama extra, geladeira
maior, armário, incubadora). Progressão da casa = progressão do jogador.

**Tiers de casa** (schema em §5.1 de `02`):

| Tier | Camas | Pets vivos | Slots de incubadora | Quintal | Preço alvo |
|---|---|---|---|---|---|
| Casa pequena (inicial) | 2 | 4 | 0–1 (incubadora básica) | 8 tiles | grátis |
| Casa média | 4 | 8 | 1–2 | 16 tiles | 2.000–4.000 moedas ou IAP (D14) |
| Mansão | 6–8 | 12–16 | 2–3 (incubadoras grandes) | 32 tiles + fonte | 6.000–8.000 ou IAP premium |

- **Cama = teto de pets** (`pets ≤ camas × 2`, C5 de §20) e cama extra é item comprável — a
  casa é o maior sink de progressão do jogo, exatamente como planejado em §12.2.
- **Ovo comercializável exige slot físico**: sem incubadora com slot livre, o ovo não entra na
  vitrine (§10.1). Isso amarra a economia P2P ao espaço da casa: criar uma "fazenda de ovos"
  significa investir em mansão + incubadoras, que são itens finitos e visíveis — mais fácil
  de moderar do que um número escondido num campo.
- **Geladeira/freezer = teto de comida** (já era regra §5); casa maior comporta freezer maior.

**Loja de expansão (itens funcionais, não cosméticos):**

| Item | Efeito | Faixa de preço (moedas) | Limite |
|---|---|---|---|
| Cama extra | +1 cama → +2 pets (teto `camas × 2`, C5 de §20) | 400–900 | ≤ max_beds do tier |
| Geladeira pequena/média/grande | slots de comida 7/14/24 | 300 / 800 / 1.800 | 1 por tier de casa |
| Armário | +cosméticos/ração seca (storage secundário) | 250–600 | 2 |
| Incubadora básica/de luxo | +1/+2 slots de ovo comercializável; luxo −25% tempo | 1.200 / 3.500 | ≤ slots do tier (§16.1) |
| Aquecedor / ventilador | anula os ícones de frio/calor (#9/#10 de §15) quando ligado | 200–400 | 1 |
| Upgrade de tier | pequeno→médio→mansão (move itens, BFS preservado) | 2.000–4.000 / 6.000–8.000 ou IAP (D14) | linear, sem pular tier |

Regra anti-inflação: incubadoras e camas têm `max_per_house` por tier — a mansão é o único
caminho para "fazenda" grande, e ela é visível/moderável (decisão de 2026-12-05 sobre vitrine).

**Dentro vs. fora — escolha do pet, câmera do jogador:**

- O LIF decide ir para o quintal (`want_outside`: tédio alto, energia cheia, clima bom,
  curiosidade) ou voltar (fome, sono, chuva, frio, solidão). Ver §1 e §3.0a de `03`.
- O jogador **nunca arrasta o pet**; ele alterna a visualização: `dentro ↔ porta/janela ↔
  quintal` (toggle de 1 toque, presets D3 Close/View já servem). Se o pet está fora e o dono
  abre a app à noite, vê o pet voltando pela trilha — esse é o momento fofo do loop.
- Brincar no quintal rende +energia e +amizade menor que o carinho direto; dentro de casa
  rende mais carinho mas gasta mais `boredom`. Trade-off suave, nunca punição.
- Visitantes (Fase 2) veem a casa inteira incluindo quintal; pets dormindo não atendem.

**Dia/noite pelo relógio real do jogador** (spec técnica em §3.0a de `03`): 4 faixas
(amanhecer/dia/entardecer/noite) interpoladas; afeta atividade por temperamento, cores da
cena, janelas de notificação (nada entre 22h–07h) e eventos (vaga-lumes no quintal à noite,
neblina de manhã). Sem avanço próprio de tempo: se o jogador fecha o app, a cena congela no
horário real quando reabre — coerência com D6 (tempo autoritativo).

**Clima procedural** (fallback quando sem GPS, spec em §3.0a de `03`): cadeia de Markov
determinística por célula geográfica + dia, 6 condições, persistência 3–9 h. Com GPS, dados
reais via Open-Meteo (D11) substituem o procedural; mesma interface para o cérebro. Efeitos
de gameplay na tabela acima; efeitos visuais (chuva, vento, poças refletindo as partículas
de raridade de §2.7 de `11`) no cliente.

---

## 17. Balanceamento: simulador e metas — [ferramenta — P1/P2]

**Antes de calibrar no jogo**, rodar um simulador headless (C# console ou Python) com os
mesmos parâmetros em JSON:

- 10.000 pets × 90 dias.
- Perfis de jogador: casual (2 sessões/dia, 6 min), regular (4×10 min), engajado (6×20 min),
  churn (abandona no dia 7).
- Métricas: mortes por coorte, ovos/pet/semana, moedas medianas, tempo até comprar casa,
  tempo até esgotar conteúdo, fila de camas,% de jogadores com 0 moedas.

| Métrica | Meta |
|---|---|
| Morte/mês — casual | **< 0,5%** |
| Morte/mês — regular | **< 2%** |
| Ovos/pet/semana | 0,3–0,6 |
| Moedas medianas (regular, dia 30) | 800–1.500 |
| Jogadores sem moeda | < 5% |
| Tempo até 1ª casa nova | 10–20 dias |
| Conteúdo esgotado (30 comidas) | > 45 dias |

Gate: nenhuma fase vai para a loja sem o simulador rodar 3 cenários e o relatório anexado.

---

## 18. Telemetria mínima — [v1.0]

`session_start/end`, `pet_action`, `feed`, `freezer_store`, `stage_up`, `death`, `egg`,
`hatch`, `purchase`, `absence_return`, `notification_open`, `park_enter`, `gym_join`,
`brain_reject`, `snapshot_size`. Mais o funil FTUE (`ftue_start/hatch/name_set/first_feed/
powerup_optin/ftue_complete` — docs/03-ftue.md §4).

Cada evento com `pet_id`, `day_index`, `coins`, `stage`, `personality_axes`. Sem PII.

### 18.1 Taxonomia e métricas de legibilidade em produção (plano v1.1, item 8)

A tese "legibilidade > complexidade" precisa virar dashboard, não opinião de beta:

| Sinal | Definição operacional | Meta |
|---|---|---|
| Pedido de comida respondido | feed dentro de ≤ 30 s após evento `ask_food` (ícone/animação do diretor) | ≥ 75% |
| Resposta a humor negativo | interação (carinho/brincar) em ≤ 2 min após sentimento #estresse/#tristeza | ≥ 50% |
| Retorno por vínculo | sessão iniciada em ≤ 3 h após notificação de saudade | ≥ 35% |
| Confusão de estado | toques repetidos (> 4) em elemento sem resposta nos primeiros 7 dias | tendência ↓ |
| Apego pelo nome | % de pets renomeados vs. sugestão (`name_set.used_suggestion`) | informativo (tese dotação) |

Funil canônico: `install → ftue_start → hatch → name_set → first_feed → D1 → D7 → purchase`.
Proxy agregado de legibilidade = média ponderada dos 3 primeiros sinais; se cair < meta por
7 dias seguidos em versão nova, o release é considerado regressão de UX (gate de rollback).

### 18.2 Par de eventos pareados + protocolo cego versionado (v1.2 P0.5)

§18.1 mede só comida. Para medir legibilidade **de forma geral**, todo evento do
BehaviorDirector (docs/02 §4) emite par:

- `pet_expressed_need {need_type, stage, valence}` — no instante da expressão (≤ 2 s do gatilho interno);
- `player_responded {need_type, latency_s, action}` — quando uma ação do jogador satisfaz aquela necessidade (pareamento por `need_type` + janela de 5 min; sem match dentro da janela = não atendida).

Métrica de produto única e agregável: **% de necessidades expressas atendidas em ≤ 30 s**.
Painel ao lado de D1/D7/D30. Interpretação obrigatória: se a taxa cair, o problema é
**expressão** (diretor/sprite/ícone), não o cérebro — proibir "soluções" que adicionem
neurônios antes de auditar o pipeline docs/02. Protocolo de teste cego (n, roteiro,
critério de decisão) versionado em `docs/04-ab-testes-cegos.md`, substituindo o G1 informal.

---

## 19. Conteúdo de lançamento — [v1.0]

| Tipo | Quantidade | Observação |
|---|---|---|
| Comidas | 30 | §4.4 |
| Móveis | 20 | cama, geladeira (3 tamanhos), armário, incubadora (2), aquecedor/ventilador, academia, computador, comfort, decoração — §16.1 |
| Casas | 3 tiers | pequeno (inicial, todos começam aqui) → médio → mansão; upgrade linear na loja (§16.1) |
| Ícones de sentimento | ~18 × 2–4 frames | gerados pelo forge no mesmo atlas dos pets (§15.3) |
| Temas de tileset | 3 | Sprout Lands, Serene Village, Modern Interiors (licenciados) |
| Eventos sazonais | 4 | um por estação, 2 semanas cada |

Sem isso, não há retenção: 30 comidas parecem pouco, mas é o mínimo para 45 dias de
novidade se cada uma tiver efeito e personalidade próprios.

### 19.1 Pipeline de conteúdo — live-ops barato para dev solo (plano v1.1, item 9)

Catálogo estático no APK não retém; adicionar comida/item/cosmético **sem update** é
infraestrutura, não feature de fase 5:

- **Catálogo remoto:** JSON versionado servido por `content_version` + CDN/R2 (manifesto
  assinado; validação Zod no backend, schema no cliente). O job `content-publish` (01 §4)
  já existe — vira a esteira oficial: publicar = bumpar versão, sem deploy.
- **Regras:** só adiciona dados/itens/strings; nunca muda fórmula de vital nem topologia
  neural (isso segue release com teste golden). Cliente mantém catálogo embutido como
  fallback offline; conteúdo novo aparece na loja com selo "novo".
- **Cadência alvo do solo dev:** rotação semanal leve (destaque da semana, 1 item em
  promoção, missão sazonal recombina itens existentes) + **1 evento sazonal no soft
  launch** (4/ano, reuse de mecânicas existentes — nunca sistema novo por evento).
- Custo por peça de conteúdo deve ser ~1 h de trabalho (linha de JSON + ícone do forge);
  se passar disso, cortar a ideia, não contratar ajuda.

---

## 20. Perguntas em aberto

| # | Questão | Recomendação |
|---|---|---|
| C1 | 1 ou 3 sessões/dia como alvo? | 2–3 curtas; o pet "sente falta" mas não pune |
| C2 | Morte permanente ou "fantasma"? | **Fechada na revisão 2026-12-06 (§8)**: permanente com memorial + herdeiro, sem revive pago; máquina de estados com despedida resgatável e custódia para contas abandonadas (abandono nunca mata) |
| C3 | Academia já no v1? | Não; só quando houver parque (P5) |
| C4 | Doce vicia demais? | Testar no simulador; se > 50% da dieta, nerfar +18 → +12 |
| C5 | Sênior indefinido pode encher a casa? | Limite `pets ≤ camas × 2` e Passagem voluntária |
| C6 | Nome do pet tem filtro? | Sim: lista de profanidade + limite 16 chars; renomear grátis 1×/90 dias (08 §5.1) |
| C7 | Mercado tem piso de preço e fee mínimo? | Sim: piso por raridade estimada pós-eclosão + fee mínimo em moedas (evita lavagem de moeda via ovos baratos) |
| C8 | Pets herdam sensibilidade ao frio/calor dos avós? | Não no v1 — só temperamento herda pela árvore (11.1a); traços físicos ficam no genoma visual |
| C9 | Doenças entram no v1 ou Fase 2? | **Parcial no v1** (§8.7): 6 doenças sem transmissão (indigestão, resfriado, dor de crescimento, insolação, estresse agudo, ovo apático) + sintomas visuais; transmissão e veterinário na Fase 2. Sistema de saúde sem doenças é decorativo — mas catálogo completo exige simulador calibrado primeiro |

---

## 21. Lacunas cobertas nesta revisão (2026-12-05)

Itens que não estavam especificados em lugar nenhum e foram fechados aqui ou em docs
irmãos. Cada linha aponta onde vive a regra:

| # | Lacuna | Onde foi resolvida |
|---|---|---|
| L1 | **Offline**: o que acontece sem conexão (jogável? punido?) | **Já coberto** — 01 §4/§(falhas), 08 §6: local-first, servidor fora = "modo caseiro", morte só com tempo canônico |
| L2 | **Moderação social** (nomes, bio, mensagens, visita de casa) | novo §22 abaixo + 05 (LGPD/denúncia) |
| L3 | **Anti-inflação da economia P2P** (botijo de ovos baratos, colusão) | novo §22.3 + taxa/fee mínimo (§22.2) |
| L4 | **Áudio e feedback háptico** | novo §23 |
| L5 | **Filtro de nomes de pet** | §22.1 |
| L6 | **Piso de preço e fee mínimo no mercado** | §22.2 |
| L7 | **Exportação/exclusão de conta (LGPD)** já cobre backup de progresso? | 05 §(direitos) + nota em §22.4 |
| L8 | **Parque: biomas, soltar pet, chat, segurança física, custo de sala** | novo §24 + 02 §8 (`park`/`park_visit`/`park_encounter`) + 08 §5.6 + 05 §9 + 06 P5 |
| L9 | **Morte**: condições contraditórias entre §3.2 e §7; sem causas nomeadas, sem resgate de despedida, sem política para conta abandonada | revisão 2026-12-06 — §3.2 reescrito + §8 expandido (máquina de estados, causas, chamado de socorro, guardões, custódia) |
| L10 | **Doenças**: "doente" era só um ícone de sentimento; sem catálogo, transmissão, cura, veterinário nem integração com a morte | revisão 2026-12-06 — novo §8.7 (12 doenças, estágios, vetores, economia da cura) + §3.3 nos vitais + causa `doenca` em §8.2 + tabela `pet_illness` em 02 §8 |

---

## 22. Moderação e proteção social (decisão nesta revisão — 2026-12-05) — [filtro de nomes v1.0; §§22.2–22.3 mercado/colusão → P4; §22.4 visitas → P5]

O jogo tem três superfícies onde jogadores escrevem ou trocam valor: nomes, mercado P2P e
visitas à casa. Nenhuma pode ficar sem regra.

### 22.1 Nomes (pet, criador/motivo da criação, bio curta)

- Filtro de profanidade pt-BR/en/es na escrita (lista versionada em `content`, não no app).
- Limite: pet 16 chars, criador 24, bio 80. Sem URLs, @menções ou contato embutido.
- Renomear pet: grátis 1× a cada 90 dias; depois via item QoL da loja (nunca afeta genoma).
- Violação confirmada → nome volta para apelido gerado ("Pet #4821") + aviso; reincidência
  segue a escada de punição de 05.

### 22.2 Mercado de ovos — integridade econômica

- **Fee mínimo** além dos 10% (`fee_bp` de 02 §6): piso absoluto em moedas por listagem,
  para inviabilizar "vender ovo por 1 moeda" como canal de lavagem entre contas coniventes.
- **Piso de preço pós-eclosão**: o comprador só vê raridade depois de chocar (regra
  inegociável), mas o *pagamento* do escrow é liberado com base no fenótipo real; anúncio
  abaixo do piso da classe estimada da linhagem é bloqueado na criação da listagem.
- Rate limit de listagens por conta/dia e cooldown por par (E8, §10.2) já cobrem botijo.
- Denúncia de fraude na tela do pedido (ovo morto/inviável ≠ descrição) alimenta o rating
  do vendedor e a garantia E9.

### 22.3 Colusão e multi-conta

- Mesma conta Google/device fingerprint aparecendo como vendedor e comprador repetidamente
  → listagens entram em revisão manual (fila simples, solo-friendly: flag + decisão minha).
- Não perseguir perfeitamente no v1; o custo de fraudar precisa ser maior que o ganho, e o
  fee mínimo + piso fazem isso na prática.

### 22.4 Visitas à casa e conteúdo gerado

- Visita assíncrona (Fase 2) mostra só: pets, casa decorada, memorial público se habilitado.
- Nenhum chat livre na v1 — interações sociais são curadas (aceno, deixar petisco). Chat
  texto livre exige pipeline de moderação que um solo dev não deve operar no lançamento.
- Exportação de conta (LGPD, 05) inclui o histórico do jogador mas nunca dados de terceiros
  vinculados (ovos comprados exportam só o hash do genoma, não a identidade do vendedor).

---

## 23. Áudio e háptica (decisão nesta revisão — 2026-12-05) — [voz procedural v1.0 (P0.4); pacote ambiente/háptica → P4]

Feeling "vivo" depende tanto de som quanto de sprite; estava ausente do dossiê inteiro.

- **Paleta sonora minimalista**: 1 tema ambiente dia/noite (variação de intensidade pelo
  clima), SFX curtos por ação (comer, carinho, porta do quintal, ovo rachando). ~30 SFX no
  lançamento; banco CC0 licenciado no MVP, substituição gradual por sons autorais.
- **Voz do pet**: sem fala; vocalização procedural curta (pitch ligado ao tamanho do corpo
  do genoma — bicho pequeno chia, grande ronrona grave). Barato e reforça a unicidade.
- **Háptica leve**: pulso curto em carinho confirmado, duplo-pulso quando um sentimento
  forte surge (medo/frio), tick no diário da incubadora. Mobile-first (Android `Vibrator`);
  desligável em Acessibilidade (08 §8).
- Regra anti-ansiedade: notificações e alertas internos **nunca** usam som alarme agressivo
  — o tom do projeto é cuidado, não culpa (§15, 08 §7).

---

## 24. Parque Nacional — regras de mundo (revisão de lacunas — 2026-12-05) — [P5 — NÃO é v1.0 nem P4; especificação antecipada por pedido do criador, implementação só com retenção validada]

§13 cobre economia/anti-monopólio; esta seção fecha o que faltava para o parque ser jogável:
biomas, pets soltos, comunicação e segurança física.

### 24.1 Biomas reais, arte procedural

- Cada parque instancia o **bioma real da região** (Cerrado, Mata Atlântica, Caatinga,
  Pantanal, Amazônia, Pampa, restinga litorânea…), definido por polígono + classificação
  no registro do parque (`park` em 02 §8 ganha coluna `biome text`). A "conexão do país"
  segue as faixas de transição de §13: quem atravessa a borda do shard vê o bioma vizinho
  mudar gradualmente (ecótono), não um portal brusco.
- Cenário gerado pelo mesmo motor do forge (11 §2.5): paleta sazonal derivada do clima local
  (§14) + tiles/props procedurais no MVP; props autorais viram atlas na Fase 2, mesma escada
  D1–D6 dos pets. Sem artista bloqueando o parque.
- O clima do parque vem do mesmo provedor do quintal (04 §14) — chuva no parque significa
  chuva para todos na instância, o que vira evento social ("todo mundo correndo pra fora").

### 24.2 Soltar o pet (mecânica central, regra do pet decide)

- Dentro do raio de pastagem demarcada (zonas seguras do parque), o dono pode **soltar**:
  o LIF local assume controle autônomo — o pet explora, cumprimenta pets alheios, rola,
  cheira. Fora da zona segura, soltar é desabilitado (pets não podem "vagar" para dentro
  de tráfego/eventos).
- **Encontros geram vínculo**: dois pets soltos que interagem ≥ N min acumulam familiaridade
  (§9 de 04, tabela de amizade). É o funil orgânico para reprodução na Fase 2 — o parque é
  onde casais nascem, não o formulário de amizade.
- **Perdido**: se o dono sair do alcance (> ~300 m) ou fechar o app com o pet solto, o pet
  volta sozinho para a casa na próxima janela de sync (mesma regra da tempestade, §14), com
  um "relato do passeio" no diário. Nunca há punição por perder o pet no parque — só história.
- Recompensa balanceada: +energia e −tédio com cap diário (§14 "Passeio no parque +5"), sem
  moeda direta — o ganho do parque é social/emocional, não econômico, o que também reduz
  incentivo a GPS spoof (05 §6).

### 24.3 Comunicação no parque (curada, escalonada)

- **Sem chat livre**, coerente com §22.4. Escada de expressão, da mais barata à mais rica:
  1. **Bolhas de sentimento** — os ícones animados de §15 aparecem sobre o pet dos outros
     (o pet "fala" pelo estado, não por texto digitado);
  2. **Gestos curados** (aceno, sentar, oferecer petisco — mesmos verbos da visita);
  3. **Frase pronta selecionável** (~30 frases pré-aprovadas por idioma, D17) — nada de
     texto livre, mas dá conversa de fila de padaria;
  4. Chat texto livre continua **fora de v1–v3**; só com pipeline de moderação real (06
     kill-criteria: nunca antes de ter equipe/ferramenta de mods).
- Reações anônimas por padrão: ninguém sabe *quem* acenou, só que "um visitante" acenou —
  protege menores e reduz assédio (05).

### 24.4 Segurança física (vida real)

- Notificação suave única ao entrar: "você está soltando o pet em área pública — fique de
  olho no trânsito/pessoas". Nada de gamificação perigosa: **zero recompensas por velocidade,
  distância percorrida ou locais raros**; check-in exige permanência (imóvel), o que já mata
  o incentivo a correr olhando pro celular.
- Eventos nunca marcam pontos GPS obrigatórios; participação presencial é opcional (versão
  assíncrona "eco do parque" para quem não pôde ir).

### 24.5 Capacidade e custo (confirmação de 01 §9.5)

- Sala Colyseus por instância (40 players + pets como entidades leves: só id + pose +
  gesto, sem snapshot do cérebro trafegando). Faixas de transição trocam apenas lista de
  entities visíveis — sem servidor global.
- Kill criterion operacional (06 §parque): se o custo/mês de salas > X ou a instância média
  tiver < 8 players online, o parque encolhe para horários marcados (janelas de 2 h) antes
  de ser cortado. Campo aberto é desejo do criador; viabilidade econômica decide a forma.

