# Dossiê Técnico — Mirim (ex-Tamagosh)

**Versão:** 1.1 · **Data:** 2026-12-06 · **Escopo:** projeto completo, execução solo
**Fontes:** `GDD_MIRIM.md` (ex-`GDD_TAMAGOSH.md`), `hud.md` e leitura do protótipo Unity em
`D:\Projetos\ANDROID\tamagosh\TamagoshUnity` (código + cena + `ProjectSettings`).

> **PATCH v1.2 (2026-12-07):** consolidação de duas revisões independentes como patches
> cirúrgicos sobre os docs existentes (nenhum bloco reespecifica 01–08): marca Mirim com
> identificadores internos congelados (P0.1), correção das contradições minSdk/determinismo/
> sensores (P0.2), gate A/B antes do port neural (P0.3), voz procedural antecipada p/ P2
> (P0.4), métrica de legibilidade em produção (P0.5), cartão compartilhável formalizado
> (`docs/05-cartao-compartilhavel.md`, entra no P3 — P0.6), throttle de render (P0.7) e higiene de repo (P1).
> Detalhes em §1.11.
>
> **Rebrand (2026-12-06, D15):** o produto passa de *Tamagosh* para **Mirim**. "Tamagosh" é
> derivativo de "Tamagotchi" (marca registrada da Bandai) — risco jurídico real e desnecessário.
> Bundle id: `com.heronizando.mirim`. Verificação INPI (classes 9/41 — "mirim" é palavra comum,
> preferir marca mista nominativa+logo), domínio e handles antes do soft launch.

Este documento fecha as decisões que o GDD deixou em aberto (§12) e transforma a visão em
um plano construível. Onde o GDD e o `hud.md` divergem, o dossiê aponta a divergência e
adota uma regra única.

> A auditoria do protótipo Unity existente — como ele foi feito, o que funciona, o que
> quebra e o que corrigir primeiro — está em
> [`09-analise-tecnica-do-prototipo.md`](09-analise-tecnica-do-prototipo.md). A variedade
> visual atual e o gerador procedural validado estão em
> [`10-variedade-visual.md`](10-variedade-visual.md) e
> [`11-gerador-procedural.md`](11-gerador-procedural.md).
>
> **Decisão de arte (2026-12-05):** os sprites atuais foram reprovados esteticamente. O
> caminho adotado é o gerador procedural com renderizador melhorado (degraus D1–D5 do
> dossiê 11 §2.5 — contorno, luz fake-3D, curvas, padrões em máscara, rosto expressivo e rig
> de animação), entregando **muitos bichos via seed única por jogador** sem depender de
> artista; o atlas autoral (dossiê 11 §4.2) entra depois, sobre o mesmo fenótipo JSON.
>
> **Decisões sociais/econômicas (2026-12-05):** (a) **partículas procedurais por raridade**
> aprovadas como degrau D4½ (estrelas, halo, faíscas, fumacinha leve — dossiê 11 §2.7);
> (b) **comercialização P2P de ovos** aprovada com escrow, taxa da casa de 10% e vitrine com
> **árvore genealógica de 3 gerações pesando no temperamento herdado** (dossiês 04 §10.1 e
> §11.1a, 02 §6, 06 P4). Regra inegociável mantida: raridade nunca é comprada nem anunciada
> antes de chocar. Backlog de melhorias do sistema de ovos registrado em 04 §10.2 (E1–E10;
> MVP: casca procedural, certificado de linhagem, diário da incubadora, custo honesto,
> anti-fazenda de cooldowns) e fluxo de UI em 08 §5.3.
>
> **Decisões de casa/mundo (2026-12-05):** (a) **tiers de casa** pequeno → médio → mansão,
> com camas, slots de incubadora e quintal derivados de móveis/template — ovo só entra na
> vitrine com slot físico de incubadora (04 §16, 02 §5.1); (b) **quintal** onde o pet fica
> **por escolha própria** (LIF decide dentro/fora; o jogador só alterna a câmera ou abre a
> porta — 03 §1, 08 §5.4a); (c) **dia/noite pelo relógio real do jogador** (03 §3.0a) e
> **clima procedural determinístico** por célula geográfica, substituído por Open-Meteo
> quando há GPS (03 §3.0a, D11/D22). Quintal + dia/noite + clima offline entram na vertical
> slice P1 (06 §3).
>
> **Decisões de leitura emocional e loja (2026-12-05):** (a) **~18 sentimentos com ícone
> animado sobre o pet** (fome, frio, medo, tédio, saudade, ciúme, orgulho…), derivados dos
> vitais + LIF + clima, máx. 2 simultâneos, debounce de 10 min, temperamento modula limiares,
> dono-only para estresse/saudade/dor (04 §15, 03 §3.0a, 02 `feeling_def`/`pet_feeling_log`,
> UX em 08 §5.4b); (b) **casa sempre começa pequena e a loja vende expansão funcional** —
> camas extras, geladeiras maiores, armário, incubadora, aquecedor e upgrade de tier linear
> (04 §16.1). Progressão da casa = progressão do jogador; slots visíveis e moderáveis.
>
> **Revisão de lacunas (2026-12-05, 04 §21–§23):** fechadas as ausências que o dossiê
> ainda tinha — **moderação** (filtro de nomes/bio, sem chat livre na v1, visita curada),
> **integridade econômica do mercado** (fee mínimo + piso de preço anti-lavagem, colusão
> com revisão manual), **áudio/háptica** (SFX curtos, vocalização procedural por tamanho
> do genoma, háptica leve desligável) e perguntas abertas C6–C8. Offline foi verificado:
> já coberto em 01/08 (local-first). Acessibilidade e i18n já tinham donos (08 §8, D17).
>
> **Morte aprimorada (2026-12-06, 04 §8):** corrigida contradição entre as condições antigas
> (§3.2 exigia ausência + saúde 0 simultâneos — inalcançável para quem joga todo dia). Agora:
> máquina de estados (saudável→debilitado→crítico→despedida→falecido), causas nomeadas
> (`inania`, `descuridio`, `intemperie`, `agressao`, `passagem`), "último fôlego" por vínculo,
> despedida resgatável 24 h, guardiões (sitter/visita solidária/ninho-albergue) e custódia —
> conta abandonada nunca mata. Esquema: `pet.life_state`, `memorial.cause*`, `death_guardian`.
>
> **Doenças (2026-12-06, 04 §8.7):** "doente" deixou de ser só um ícone de sentimento e virou
> subsistema: catálogo de 12 doenças com gatilho, dreno e cura; estágios prodrômico→ativa→grave
> (sempre com aviso antes do dreno); transmissão lenta e legível (contato/gotícula/superfície/
> incubadora); veterinário como sink opcional que **nunca** gateia sobrevivência (toda cura tem
> rota gratuita lenta); causa `doenca` na máquina de morte. v1 = 6 doenças sem transmissão (C9).
> Esquema: `pet_illness`, `illness_def` (02 §8). UX em 08 §5.4c.
>
> **Parque Nacional — regras de mundo (2026-12-05, 04 §24, 02 §8, 08 §5.6):** campo aberto
> contínuo com shards costurados por faixas de transição; **bioma real da região** (coluna
> `biome` + PostGIS); soltar pet só em zona segura com LIF autônomo e encontros que viram
> amizade/reprodução; comunicação curada em escada (bolhas de sentimento → gestos → frase
> pronta ~30/idioma), chat texto livre fora de v1–v3; segurança física (zero recompensa por
> velocidade/distância); kill criterion de custo/população de instância.
>
> **Plano de melhoria v1.1 — consolidação (2026-12-06):** 10 itens da revisão independente
> aplicados aos docs: (1) FTUE tela a tela com ritual do nome e meta hatch→name→feed < 3 min
> (`docs/03-ftue.md`); (2) catch-up **O(1)** — vitais como funções puras de Δt, LIF só em
> foreground (01 §5a); (3) anti-cheat de tempo contra rollback de relógio via
> `elapsedRealtime` + server anchor (05 §3.4); (4) save com double-buffer + journal —
> corrupção é bug P0, nunca narrativa (03 §8); (5) frame rate adaptativo 60/30/10 em vez de
> 60 fixo (01 §3.5); (6) notificações como superfície de produto: copy sem culpa, quiet
> hours, timing do `POST_NOTIFICATIONS` no F6 (08 §7); (7) tabela fontes×pias com horizonte
> de compra-alvo (04 §12.0); (8) métricas de legibilidade em produção + funil canônico
> (04 §18.1); (9) pipeline de conteúdo remoto para live-ops barato (04 §19.1); (10) ASO de
> "Mirim" (palavra comum) e Play Data Safety coerente com PRIVACY.md (06 P3). Menções
> honrosas já cobertas: acessibilidade (08 §8) e cold start com cache de rig (01 §3.5).

---

## 1. Sumário executivo

O Mirim (ex-Tamagosh) é viável **desde que a Fase 1 não dependa de servidor em tempo real**. A parte
cara do GDD não é o cérebro neural (que roda em ~1 ms por pet no celular), é o
**ecossistema social/mundo real**: parques, instâncias, economia P2P, moderação e suporte.
Por isso o projeto é organizado em duas verdades:

1. **O pet é local.** Sensores, LIF, humor e personalidade rodam no aparelho, sem rede.
   O jogador abre o app e o bicho responde em menos de 1,5 s, mesmo no avião.
2. **A progressão é do servidor.** Idade, fome acumulada, digestão, saúde, morte, moedas,
   ovos e raridade são calculados por **timestamps** no backend. O cliente nunca é a
   autoridade sobre nada que possa ser comprado, perdido ou vendido.

Com esse recorte, **a v1.0 (P1–P3) cabe em ~5 meses de trabalho solo** (20–25 h/semana)
partindo do protótipo atual — mas apenas porque os sistemas especificados nas rodadas
2026-12-05/06 (doenças transmissíveis + veterinário, mercado P2P completo com escrow,
parque nacional com bioma real/shards, chat) foram **taggeados para P4/P5/backlog**, não
para a v1.0 (ver 06 e o registro de escopo abaixo). O GDD inteiro é um plano de
**24–30 meses revisado para cima** na auditoria de escopo de 2026-12-07 — o número antigo
de 18–24 meses foi medido contra o escopo pré-expansão e violava o guardrail "não
adicionar feature sem cortar outra". Se as horas reais de 06 §10 não fecharem com o novo
escopo, a regra é cortar para backlog, não estender prazo.

### O que já existe (medido, não estimado)

| Área | Estado no protótipo |
|---|---|
| Engine | Unity **6000.3.29f1**, URP 2D, Input System, Cinemachine, AI Navigation, Splines, TextMeshPro |
| Cena | `Assets/Scenes/TamagoshPreview.unity`, câmera ortográfica em `size = 8`; `hud.md` §4.3 recomenda 8 (o GDD ainda fala em 18 — ver §1.3) |
| Cérebro | `TamagoshBrain.cs`: **12 canais sensoriais**, 7 populações interneurônios × 12 neurônios, 6 populações motoras × 10, passo LIF de 50 ms, `tau_m = 80 ms`, pesos plásticos 13×7 |
| Sensores | Acelerômetro, giroscópio, luz e bateria via Input System, com detecção de disponibilidade e liga/desliga individual. **Corte v1 (2026-12-06):** barômetro e bússola fora — baixa disponibilidade, impacto ~0, custo de permissão/LGPD (03 §3) |
| Casa | 2 cômodos em grade **1×1**, `maxBeds = 2`, itens Cama/Freezer/Academia/Computador/Incubadora, limites de caminhada em retângulos fixos no código |
| Genética | `CreatureDNA` com 4 presets + gerador procedural — **apenas visual** (sem herança, sem raridade jogável) |
| HUD | Construída em código (uGUI), `1080×1920`, `matchWidthOrHeight = 0.5`, orientação automática, zoom de câmera clampeado em 2–8 |
| Persistência | Nenhuma. Estado vive em memória e reseta ao fechar |
| Backend | Nenhum. Sem auth, sync, ledger, telemetria ou loja |
| Android | `minSdk 26` (**decisão v1.2 P0.2** — o README dizia 25; propagado de 07 §8.9, que é a spec de suporte), `targetSdk` = exigência vigente da Play na data do upload (verificar em P3), bundle id Mirim (`com.heronizando.mirim`, D15). **Identificadores internos CONGELADOS (v1.2):** asmdefs `Tamagosh.*`, protobuf `tamagosh.brain.v1`, magic `TGB1`, arquivo `tamagosh.db` — renomeá-los quebra save/sync e não traz benefício de marca | build Windows em `BuildWindows/Tamagosh.exe` |

### Lacunas por seção do GDD

| GDD | O que falta |
|---|---|
| §2 cérebro 470 neurônios / 15.939 sinapses | Port completo do Pestinha, determinismo por seed, save/load de pesos, neuromoduladores explícitos |
| §2.4 personalidades | 4 eixos contínuos, arquétipos por centróide, títulos gerados com guarda-corpo factual |
| §3 sensores | Passos, GPS, proximidade e permissões Android; agregação e opt-in persistido; ciclo de vida em background |
| §3.2 clima | API + cache por célula geográfica + efeito no LIF |
| §4 ciclo de vida | Estágios por timestamp, envelhecimento, ausência, morte, memorial |
| §5 alimentação | Catálogo em banco, digestão real, foto com IA on-device, freezer persistente de 7 slots |
| §6 casa | Grade multi-tile (`2×1`, `2×2`), rotação, validação de layout no servidor, layout JSON |
| §7 amizade/genética | 3 eixos de amizade, interação automática, reprodução condicional, ovos, genealogia, raridade |
| §8 mundo real | GPS, parque unificado, aeroporto, academias com mensalidade, ledger |
| §9 segurança | Tudo |

### 1.1 Stack recomendada (decisão)

| Camada | Escolha | Por quê |
|---|---|---|
| Cliente | **Unity 6.3 LTS + URP 2D + IL2CPP ARM64** | Já é o protótipo; um único código para Android hoje e iOS depois (reavaliação formal em §1.9, decisão D25) |
| Persistência local | **SQLite** (`sqlite-net-pcl`) + arquivos binários para o cérebro | Consultas por pet/dia, migração versionada, funciona offline |
| Backend | **TypeScript**: Fastify + Drizzle ORM + `pg-boss` + Zod, monólito modular | Um idioma, tipagem fim-a-fim, ecossistema de WebSocket maduro, contratação fácil |
| Banco | **PostgreSQL 16** | Transações ACID para o ledger, `jsonb` para layouts, CTE recursiva para genealogia |
| Cache/fila | **Redis 7** (sessões, rate limit, filas leves) | Barato e resolve 90% dos casos antes de precisar de Kafka |
| Arquivos | **S3-compatível (Cloudflare R2 ou MinIO na Fase A)** | Snapshots neurais, exports LGPD, assets |
| Hospedagem A (0–3k DAU) | **1 VPS em São Paulo** (Magalu Cloud/Hostinger) via Docker Compose + Caddy | Latência BR, custo ~R$ 80/mês, zero vendor lock-in |
| Hospedagem B (>5k DAU) | **Fly.io `gru` + Neon/Supabase + Upstash** | Escala horizontal, backup gerenciado, sem operar Postgres |
| Observabilidade | Sentry (app + API), OpenTelemetry, PostHog | Erros, traces e funil no mesmo lugar |

> **Alternativa descartada:** .NET 8 + EF Core no servidor. Reaproveitaria o C#, mas o custo
> de hospedagem é maior, o ecossistema de WebSocket para jogos é menor e não há ganho real
> de compartilhamento de tipos com o Unity (o cérebro fica no cliente de qualquer forma).

### 1.2 Decisões fechadas (GDD §12 + o que faltava)

| # | Tema | Decisão |
|---|---|---|
| D1 | Plataforma | **Android primeiro**; iOS só depois de retenção D7 ≥ 25% e receita que pague o port |
| D2 | Orientação/tela | **Paisagem travada**, canvas `1280×720`, `matchWidthOrHeight = 1` (conforme `hud.md`) |
| D3 | Câmera | Presets **Close 2 / View 4 / Edit 6 / Wide 8**; o `18` do GDD está obsoleto para a arte atual |
| D4 | Cérebro | **Local, 20 Hz, determinístico por seed do genoma**; topologia Pestinha adaptada (470 neurônios). **Determinismo honesto (revisado 2026-12-06):** float LIF diverge ARM↔x86; plasticidade quebra replay exato → o servidor valida **bounds**, não replay (03 §6.1). O port 144→470 só acontece se o A/B cego de legibilidade do diretor (docs/02) justificar |
| D5 | Sync neural | **Snapshot protobuf delta a cada 3 min** em foreground e ao pausar; servidor valida limites |
| D6 | Tempo | **Servidor autoritativo** com `lease` de 30 min para jogo offline; ações offline limitadas a 72 h |
| D7 | Save | **SQLite local + Postgres remoto**; o servidor guarda o estado canônico e o último snapshot válido |
| D8 | Economia | **Ledger de dupla entrada**, moeda inteira, `idempotency_key` em toda transação; **sem troca de itens entre jogadores no v1.0** |
| D9 | Morte | **Só por negligência** (nunca por calendário/idade/offline); máquina de estados com despedida resgatável, causas nomeadas e custódia p/ conta abandonada (04 §8, revisado 2026-12-06); sênior tem "Passagem" opcional. **Escada de fuga (revisado 2026-12-06):** a negligência prolongada termina em `fugiu` (recuperável na 1ª vez), não em morte direta — ver 04 §7a |
| D10 | Visão | **100% on-device no v1** (ML Kit/TFLite); nuvem só para reclassificação opt-in, limitada |
| D11 | Clima | **Cache por célula geohash-5, TTL 3 h**, Open-Meteo (conferir licença comercial) |
| D12 | Widget | **Fora do v1**; notificações locais agendadas + push para avisos de ausência |
| D13 | Social | **Fase 2** (amizade, visitas assíncronas, reprodução); parque em tempo real só na Fase 3 |
| D14 | Monetização | **Cosméticos, casas e QoL**; sem venda de raridade, moeda forte ou vantagem competitiva. **Break-even recalculado (2026-12-06):** conversão **0,8–1,2%** no v1.0 (sem social, sem plateia — D13/D20), não 2% (06 §5.4). Se não fechar: vitrine/cartão compartilhável (docs/05-cartao-compartilhavel.md) antes de qualquer antecipação de social |
| D15 | Nome | **Mirim** (rebrand aprovado pelo criador em 2026-12-06; ex-working-title "Tamagosh", descartado por proximidade com "Tamagotchi"/Bandai). Bundle id `com.heronizando.mirim`. Pendências: INPI classes 9/41 (marca mista), domínio, handles — antes do soft launch |
| D16 | Idade mínima | **13+** com *age gate*; abaixo disso bloqueado (LGPD art. 14 simplificada) |
| D17 | Idiomas | pt-BR no lançamento; en/es por arquivo de localização desde o início |
| D18 | Multi-dispositivo | **1 sessão ativa por conta**; troca de aparelho exige confirmação por e-mail |
| D19 | Anti-cheat | **Play Integrity + validação de snapshots + autoridade de tempo**; sem ofuscação pesada |
| D20 | Escopo do v1.0 | Fases 1–2 do GDD (solo + social assíncrono) **sem parques/GPS**; parque é v1.1 |
| D21 | Casa e quintal | **Tiers pequeno/médio/mansão** com camas, incubadoras e quintal derivados de móveis/template; pet fica dentro/fora **por escolha do LIF**, jogador só alterna câmera ou abre a porta (02 §5.1, 04 §16, 08 §5.4a) |
| D22 | Tempo e clima da cena | **Dia/noite = relógio real do jogador** (4 faixas interpoladas); **clima procedural determinístico por célula+dia** quando sem GPS/offline, Open-Meteo quando com consentimento (03 §3.0a) |
| D23 | Sentimentos | **~18 estados derivados com ícone animado sobre o pet** (máx. 2 simultâneos, debounce 10 min, temperamento modula limiares; dono-only para estresse/saudade/dor). Saída legível do LIF, nunca entrada (04 §15, 03 §3.0a, 08 §5.4b) |
| D24 | Loja da casa | **Todos começam na casa pequena**; a loja vende expansão funcional (cama extra, geladeira maior, armário, incubadora, aquecedor) e upgrade de tier linear pequeno→médio→mansão — não casas prontas como cosmético (04 §16.1) |
| D25 | Engine | **Unity 6.3 LTS confirmada** (ver §1.9 para a reavaliação formal); gatilhos de reavaliação definidos — só migrar se um deles disparar |

### 1.3 Divergências encontradas nos documentos

| Ponto | GDD | `hud.md` / código | Regra adotada |
|---|---|---|---|
| Câmera | padrão `18.0`, faixa `14–18` | presets 2/4/6/8; cena em 8 | **Vale o `hud.md`** (medido contra a arte 1376×768) |
| Orientação | não fixa | recomenda paisagem travada | **Paisagem travada** |
| Canvas | não define | `1280×720`, match 1 | **Vale o `hud.md`** (hoje o código está em 1080×1920, match 0.5) |
| `maxBeds` | exemplo 1 ou 2 | 2 | **2 na casa inicial**, 1 no apartamento de entrada |
| Tamanho do cérebro | 470 neurônios / 15.939 sinapses | 12 canais, 84+60 neurônios | O protótipo é **prova de conceito**; a Fase 1 porta a topologia completa |

### 1.4 Fases em uma tabela

| Fase | Duração (solo) | Entrega |
|---|---|---|
| P0 — Fundação | 2 semanas | Repo, CI, analytics, crash, save versionado, decisões deste dossiê |
| P1 — Vertical slice | 6–8 semanas | 1 pet, cérebro 470, 4 sensores, fome/sono/brincar, freezer, casa 2 cômodos, save local |
| P2 — Beta fechado | 10–12 semanas | Idade/digestão/morte, notificações, backend v1 (auth, estado, sync, ledger-lite), build Android, 20 testadores |
| P3 — Soft launch BR | 8 semanas | 30 comidas, 20 itens, 5 casas, cosméticos, loja, LGPD, suporte, 500–2.000 instalações |
| P4 — Social e genética | 3–4 meses | Amizade, visitas assíncronas, reprodução, ovos, incubadoras, escrow |
| P5 — Mundo real | 4–6 meses | GPS, parque unificado, academias, aeroporto, títulos por IA |

### 1.5 Custos em uma tabela

| Estágio | Mensal (estimativa) |
|---|---|
| Desenvolvimento/beta (até 2k DAU) | **R$ 90–160** (VPS SP, R2, domínio, Sentry free) |
| 10k DAU | **US$ 150–400** (PG gerenciado, Redis, 2 réplicas de API, storage, fallback de visão) |
| 50k DAU | **US$ 600–1.200** + suporte |
| Custo fixo inicial | **< R$ 2.000** (Play Console US$ 25, tilesets, fontes) |

Break-even com cosméticos: conversão **0,8–1,2%** no v1.0 (sem social — D14 revisada
2026-12-06) e ARPPU de R$ 25 fica em **~4.500–5.500 DAU** com a infra da Fase A (VPS) e
**~12.000–15.000 DAU** se a infra gerenciada entrar cedo. O cartão compartilhável (docs/05-cartao-compartilhavel.md)
é pré-requisito de receita, não opcional.

### 1.6 Riscos que podem matar o projeto

1. **Escopo** — o GDD inteiro é ~3 pessoas-ano. Mitigação: D20 e fases.
2. **Morte por negligência** — pode gerar 1-estrela e abandono. Mitigação: escada de avisos,
   "pet sitter", memorial e herdeiro (ver **04 §8** — morte; §5 é Freezer).
3. **Anti-cheat do cérebro** — se o snapshot virar vetor de fraude, a economia quebra.
   Mitigação: o cérebro **não** concede moeda/raridade; só humor e comportamento (ver 03 §6).
4. **Capacidade solo** — 18–24 meses é muito tempo sem receita. Mitigação: lançar P3.
5. **Conteúdo** — 30 comidas e 20 itens parecem pouco; sem pipeline, o jogo morre em 3 semanas.

### 1.7 Próximas ações (duas semanas) — reescrito na revisão pós-PATCH v1.2

1. Congelar as decisões **D1–D25** neste dossiê e abrir issues por fase.
2. **Versionar o código Unity real** (`D:\Projetos\ANDROID\tamagosh\TamagoshUnity`) com LFS — pré-requisito de tudo (P1/Bloco 1).
3. Rodar o **gate A/B cego 144 vs 470** (`docs/04-ab-testes-cegos.md` T1) — o port neural **não** acontece sem ele (D4 revisada; contradiz a versão antiga deste item).
4. Criar `SaveService` (SQLite) com double-buffer A/B + journal e CRC (03 §8); trocar bundle id, travar paisagem, `1280×720` + `match=1`.
5. Instrumentar Sentry + PostHog, eventos pareados de legibilidade (04 §18.2) e funil FTUE (docs/06-analytics.md); um `FeatureFlag` local.
6. Definir o catálogo inicial de **10** comidas em JSON versionado via pipeline remoto (04 §19.1).
7. Construir o simulador offline de balanceamento (**04 §15**) antes de calibrar números.
8. Escrever o `PRIVACY.md` + inventário de dados (05 §5) e coerência com Play Data Safety (06 P3) — LGPD não é depois.

### 1.8 Perguntas que só o criador responde

1. **Monetização:** qual o teto aceitável? Cosméticos + casas bastam ou precisa de passe sazonal?
2. **Morte:** 1 estrela de avaliação por pet perdido é aceitável? Ou o pet deve virar "memorial + herdeiro" sempre?
3. **Arte:** comprar tilesets (Sprout Lands/Serene Village) ou contratar um pixel artist? Muda o cronograma em 2 meses.
4. **Orçamento:** há verba para freelancer de arte/backend ou é 100% solo?
5. ~~**Nome:** "Tamagosh" fica?~~ **RESOLVIDO (D15, v1.2):** marca = **Mirim**; "Tamagosh" permanece apenas em identificadores internos congelados (`Tamagosh.*`, `tamagosh.brain.v1`, `TGB1`, `tamagosh.db`). Falta só a verificação externa: INPI (marca mista), domínio e handles.
6. **Parque:** o parque unificado é diferencial de lançamento ou pode ser v1.1? (recomendo v1.1)

### 1.9 Reavaliação formal da engine (D25 — 2026-12-05)

A pergunta "Unity é mesmo a melhor opção?" foi refeita contra os requisitos que o dossiê
acumulou (LIF local a 20 Hz, SQLite offline, protobuf, URP 2D + rig, partículas por
raridade, dia/noite/clima, widgets/notificações, parque Fase 3+). Veredito: **sim, Unity
6.3 LTS continua sendo a escolha correta para este projeto** — não por inércia, mas porque
os três requisitos que mais pesam apontam para ela:

| Requisito decisivo | Unity 6.3 | Godot 4.x | Defold |
|---|---|---|---|
| Cérebro LIF em C# puro (`Core` sem `UnityEngine`) com port trivial do POC Python | ✅ nativo | ⚠️ GDScript lento p/ 470 neurônios; C# só no build .NET, ecossistema mobile menor | ❌ Lua/JNI |
| Mobile Android maduro (IL2CPP ARM64, `POST_NOTIFICATIONS`, Play Integrity, ML Kit/TFLite) | ✅ pacotes oficiais | ⚠️ iOS/export e plugins de terceiros historicamente frágeis; ML Kit exige bridge | ✅ leve, mas ecossistema pequeno |
| 2D tooling do plano de arte (URP 2D Light for Masking p/ luz fake-3D, Sprite Skin/bone 2D p/ viradas D5, ParticleSystem p/ D4½) | ✅ tudo first-party | ✅ bom, menos integrado a lighting mask | ⚠️ manual |
| Custo de licença | ✅ grátis até US$ 1 mi/ano (faixa Runtime Fee removida em 2024) | grátis MIT | grátis |
| O protótipo já existe em Unity (`TamagoshPreview.unity`, 09) | ✅ zero port | ❌ reescrever cena/shader Toon | ❌ reescrever |

**Por que não as alternativas:** *Godot* é genuinamente melhor para um 2D puro e leve, mas
perde exatamente onde este projeto é incomum — C# fim-a-fim com o cérebro determinístico,
ML Kit on-device e Play Integrity — e o protótipo existente seria descartado. *Unreal* é
overkill para 2D mobile. *Defold/libGDX* exigiriam reescrever o gerador/animação em
ecossistemas menores. *Flutter/RN* não servem ao loop de simulação em tempo real.

**Custos aceitos conscientemente:** binário inicial maior (~25–35 MB), editor pesado em
notebook modesto, e memória runtime acima de Godot/Defold. Mitigação já prevista: IL2CPP
com `link.xml` enxuto, assets via Resources+Addressables só quando necessário, e o teste de
pacote APK ≤ 40 MB como critério de aceite em P1 (06 §3).

**Gatilhos de reavaliação (só migrar se um disparar):**
1. A taxa de instalação→primeiro-choco cair >15% atribuível ao tamanho/performance do
   build Unity em aparelhos de entrada (Android Go / 2 GB RAM);
2. Unity reintroduzir cobrança que atinja a faixa de receita do projeto;
3. O pipeline de arte migrar definitivamente para atlas estático sem rig (elimina a única
   vantagem técnica restante sobre Godot).

Enquanto nenhum gatilho ocorrer, a decisão D25 está fechada e não deve ser reaberta —
trocar de engine na Fase 1 custaria ~6 semanas e destruiria o único ativo de código que já
existe (a cena de preview).

### 1.10 PATCH v1.2 — registro de aplicação (2026-12-07)

REGRA ZERO cumprida: antes de cada patch, verificou-se o doc+seção citados pelo plano; os
itens abaixo listam **apenas o que o existente não cobria ou contradizia**.

| Item | Onde já estava | O que faltava → correção aplicada |
|---|---|---|
| P0.1 Rebrand marca-only | README D15, §1.9 tabela de estado | Nada definia o congelamento de IDs internos → regra explícita em §1 "O que já existe" (asmdefs `Tamagosh.*`, `tamagosh.brain.v1`, magic `TGB1`, `tamagosh.db` intocáveis) |
| P0.2 Contradições | minSdk: README dizia 25 vs 07 §8.9 = 26 → unificado em **26**; determinismo: 03 §10 dizia "tolerância 0", incompatível com a D4 revisada (float ARM↔x86) → escopo epsilon + golden por arquitetura em 03 §10; sensores: corte barômetro/bússola já decidido (README §1.9/03 §3†), mas contagem "30 canais" e B8 do 09 ainda desatualizados → bump para topologia **v2** (27 ativos) e B8 corrigido |
| P0.3 Ordem do port neural | 06 §2 já condicionalizava o port ao A/B cego, mas o cronograma §10 mantinha "dia 5 = port 470" incondicional → linha substituída pelo gate A/B formal (docs/04) |
| P0.4 Voz antecipada | 06 §2 (Sprint B) já trazia voz procedural; porém 06 §custos tinha "pacote de áudio R$ 100–300 / P3" sem dizer que a **voz** não depende dele → nota: pacote cobre UI/ambiente só; aceite ≥60% entre 5 vinculado a G2 |
| P0.5 Métrica de legibilidade | 04 §18.1 define proxy agregado, mas sem par de eventos pareado nem protocolo de teste cego versionado → `pet_expressed_need`/`player_responded` em 04 §18.2 + `docs/04-ab-testes-cegos.md` |
| P0.6 Cartão compartilhável | 06 §5.4 declara que o modelo fecha com aquisição orgânica, mas nenhuma spec existia → criado `docs/05-cartao-compartilhavel.md`; entra no P3 (não no beta fechado, onde não há plateia) |
| P0.7 Throttle de render | Já coberto em 01 §3.5 (60/30/10) → nada alterado; aceite mAh Moto G 2022 registrado em 06 P2 |
| P1 Higiene de repo | Bloco 1 do v1.1 continua pendente externo: código Unity fora do repo, GDD/hud.md ausentes, forge.py versionado mas contact sheets precisam ir a `docs/img/`, LICENSE/.gitignore a criar |

**Pendências externas que este patch não resolve:** commit do projeto Unity real
(`D:\Projetos\ANDROID\tamagosh\TamagoshUnity`), verificação INPI/domínio/handles, e rodar
o teste A/B 144×470 (precisa dos dois builds + recrutamento de 10 observadores).

---

## 2. Índice dos documentos

| Doc | Conteúdo |
|---|---|
| README.md (este arquivo) | Sumário executivo, decisões D1–D25, riscos, próximas ações |
| 01-arquitetura.md | Arquitetura "duas verdades", camadas asmdef, save, catch-up O(1) (§5a), orçamento de performance (§3.5) |
| 02-modelo-de-dados.md | Schemas Postgres/SQLite, genoma, linhagem (closure table), ledger, snapshots |
| 03-cerebro-sync.md | LIF, topologia/canais (v2), plasticidade, snapshot binário, testes (§10), protocolo de rede |
| 04-jogo-balanceamento.md | Regras de gameplay: vitais, morte (§3.2/§8), doenças (§9–§10), ovos/genealogia (§10.2), casa (§16), sentimentos (§15), métricas de legibilidade (§18), conteúdo remoto (§19.1), parque (§24), moderação (§22), áudio (§23) |
| 05-seguranca-lgpd.md | Auth, anti-cheat de tempo (§3.4), LGPD, Data Safety (§11) |
| 06-roadmap-custos.md | Fases P0–P4, cronograma, custos, gates G1/G2, conversão recalculada |
| 07-auditoria.md | Auditoria documental e achados |
| 08-ux-e-fluxos.md | Telas, fluxos, notificações como produto (§7), acessibilidade (§8); FTUE resumido em §4 (spec completa em docs/03) |
| 09-analise-tecnica-do-prototipo.md | Estado medido do protótipo, dívidas e backlog B1–B10 |
| 10-variedade-visual.md | Escada visual, estágios, paletas, contact sheets |
| 11-gerador-procedural.md | forge.py, matemática da variedade, partículas por raridade (§2.7), decisões de arte |
| docs/01-core-loop.md | Loop momento a momento (30 s / 5 min / dia) |
| docs/02-behavior-director.md | Camada de expressão sobre o LIF, contrato ≤2 s, métricas de latência (§5) |
| docs/03-ftue.md | Onboarding tela a tela, ritual do nome, meta < 3 min |
| docs/04-ab-testes-cegos.md | Protocolos versionados: A/B 144×470, emoção sem HUD, voz (n≥10) |
| docs/05-cartao-compartilhavel.md | Cartão PNG compartilhável — aquisição orgânica (P0.6) |
| docs/06-analytics.md | Taxonomia de eventos, funil FTUE, painel mínimo, gate de rollback |
