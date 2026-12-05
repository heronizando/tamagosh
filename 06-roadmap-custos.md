# 06 — Roadmap, Produção e Custos

**Premissa:** **1 pessoa**, 20–25 h/semana, com o protótipo atual como ponto de partida.
Números de custo são estimativas de dez/2026 (câmbio de referência **R$ 5,50/US$**) e devem
ser reconferidos antes de virarem orçamento.

---

## 1. Realidade do escopo

O GDD completo (cérebro + sensores + clima + ciclo de vida + alimentação + casas + genética +
reprodução + parques + economia P2P + IA de visão + IA de personalidade) é um jogo de
**~3 pessoas-ano**. Uma pessoa entregaria em 3–4 anos — tempo suficiente para o mercado, a
tecnologia e a motivação mudarem.

A estratégia não é cortar a visão: é **fatiar em versões jogáveis**, cada uma vendável e
testável:

| Versão | Conteúdo | Tempo |
|---|---|---|
| **0.1** (interna) | 1 pet, cérebro, sensores, fome/sono, casa, save local | 10 semanas |
| **0.5** (beta) | idade, digestão, morte, freezer, backend, notificações | +12 semanas |
| **1.0** (soft launch) | conteúdo, cosméticos, loja, LGPD, polish | +8 semanas |
| **1.1** | amizade, visitas, reprodução, ovos, genealogia | +16 semanas |
| **2.0** | parques, GPS, academias, aeroporto, títulos por IA | +24 semanas |

Total até 2.0: **~70 semanas (~16 meses)**, com 20% de folga → **~19 meses**.

---

## 2. Capacidade e gargalos

| Recurso | Situação | Consequência |
|---|---|---|
| Programação | 1 dev (C#/Unity; TypeScript a aprender ou já conhecido) | backend simples, sem microserviços |
| Arte | tilesets comprados + DNA procedural existente | pouco trabalho de pixel art manual |
| Áudio | pacote comprado | 1 dia de integração |
| Design | o próprio dev | simulador de balanceamento é obrigatório |
| Suporte | o próprio dev | sem chat; FAQ + Discord |
| Marketing | orgânico (TikTok/YouTube/Reddit) | orçamento ~R$ 0–500/mês |

**Gargalo real:** conteúdo e balanceamento, não código. O código do cérebro é a parte fácil.

---

## 3. Fases, entregas e critérios de aceite

> **Reordenação v1.1 (plano do criador — 2026-12-06):** a execução segue
> **B0** (decisões/docs; contratação de arte em paralelo) → **B1** (higiene de repo = P0) →
> **B2** (Sprint A "reproduzível/mobile") → **B3** (Sprint B "virar jogo" — inclui estado/
> save/tempo autoritativo, diretor de comportamento docs/02, áudio procedural e mundo físico
> mínimo) → **B5** (cartão compartilhável/vitrine mínima — aquisição antes de social) →
> **B4** (variedade visual MVP; genética só depois) → port 470 (só se o A/B cego justificar)
> → backend P2. As tabelas de fase abaixo permanecem válidas; o que muda é a ordem e os gates.

### P0 — Fundação (2 semanas)

| Entrega | Aceite |
|---|---|
| Repo limpo (Unity + backend), `.gitignore`, LFS para arte | clone + build em 1 comando |
| Bundle id próprio, paisagem travada, `1280×720` match 1 | build no aparelho sem UI cortada |
| CI (GameCI) + Sentry + PostHog + feature flags | build verde e erro de teste no Sentry |
| Formato de save (SQLite + `.bin`) | save sobrevive a kill/restart |
| Catálogo de conteúdo v0 (10 comidas, 5 móveis) | JSON validado por schema |

### P1 — Vertical slice (6–8 semanas)

Escopo: **1 pet, 1 casa de 2 cômodos, 4 sensores, cérebro 470 (→ **condicional**: só se o
A/B cego do diretor justificar; senão 144 + docs/02), fome/sono/brincar, freezer,
save local. Sem backend, sem morte, sem reprodução.** Novidades de escopo (decisão do
criador — 2026-12-05): quintal vira parte da vertical (é onde o "parecer vivo" acontece), e
o dia/noite real é barato o bastante para entrar já aqui. Revisado 2026-12-06 (plano v1.1):
**áudio procedural por genoma entra na vertical**, não "depois".

| Entrega | Aceite |
|---|---|
| Brain determinístico (144 ou 470 conforme gate 02b §4) + snapshot local | teste de determinismo passa |
| Sensores com opt-in e degradação (v1: luz, bateria, acelerômetro, passos opt-in — 03 §3) | desligar sensor não quebra nada |
| Casa com grade 1×1 e 2×2, cama/freezer | editar, salvar, reabrir idêntico |
| Quintal 8 tiles + `want_outside` no LIF + toggle de câmera dentro↔fora (02 §5.1, 08 §5.4a) | pet sai e volta sozinho em cena; portão bloqueável = bug |
| Dia/noite pelo relógio real (03 §3.0a) | abrir às 22h = noite na tela; transição suave entre faixas |
| Clima procedural offline (Markov por seed, 03 §3.0a) | mesma célula/dia = mesmo céu; chuva empurra pet p/ dentro |
| Loop de fome/energia/estresse | 30 min de jogo sem tocar = pet reclama, não morre |
| Diretor de comportamento (docs/02) + cena de retorno | emoção sem HUD ≥ 80% com 3 observadores |
| Vocalização procedural por genoma (04 §23) | dono reconhece o bicho pelo som em ≥ 3 de 5 testes |
| 60 fps no Moto G 2022 | profiler < 16 ms, sem GC por frame |

**Gate G1:** se o pet não parecer "vivo" em 5 min de teste com 3 pessoas, **parar e ajustar o
cérebro antes de seguir** (não adicionar features). Teste específico do quintal: um dos 3
deve comentar espontaneamente algo que o pet fez lá fora ("ele foi olhar a chuva").

### P2 — Beta fechado (10–12 semanas)

| Entrega | Aceite |
|---|---|
| Backend v1: auth guest/OTP, state, actions, brain sync, ledger-lite | 20 testadores jogando 2 semanas |
| Idade, digestão real, ausência, morte, memorial | simulação de 90 dias bate as metas (04 §17) |
| Notificações locais + push | aviso chega com app fechado |
| 20 comidas, 10 móveis (expansão de casa funcional — 04 §16.1), ~8 ícones de sentimento (04 §15) | conteúdo sem placeholder |
| Anti-cheat básico (03 §7) | tentativa de snapshot adulterado é clampada |

**Gate G2:** crash-free ≥ 99%, D7 do beta ≥ 25%, **voz procedural no build** (dono reconhece o próprio bicho só pelo som entre 5, ≥ 60% — v1.2 P0.4; sem isso G2 mede um beta mudo), nenhuma duplicação de moeda/ovo em 2 semanas. Se falhar, não lançar.

### P3 — Soft launch BR (8 semanas)

| Entrega | Aceite |
|---|---|
| Loja: ícone, screenshots, vídeo 30 s, ficha PT/EN | revisão aprovada |
| **ASO "Mirim" (plano v1.1, item 10):** palavra comum = descobrível zero sozinho — título `Mirim` + subtítulo **"seu bicho de bolso"** (PT) / "your pocket pet" (EN), keywords (`tamagotchi-like`, `virtual pet`, `bicho virtual`, `pet game offline`), ícone legível a **48 px** (silhueta do pet, não logo tipográfico) | busca por "bicho virtual" na Play BR entra top 20 em 60 dias (meta mensurável) |
| **Play Data Safety coerente com PRIVACY.md:** sensores agregados on-device, **sem upload de acelerômetro bruto**, TTLs e export/delete espelhando 05 §10.1/§10.3 (LGPD art. 18) | formulário aprovado sem pendência; diff PRIVACY.md ↔ Data Safety = zero |
| Cosméticos (10), 30 comidas, 20 móveis, tiers de casa + loja de expansão (04 §16.1), ~18 ícones de sentimento | compra sandbox OK; sentimento nunca vira alerta de cobrança (08 §5.4b) |
| LGPD completo (05 §12) | checklist 100% |
| Tutoriais, onboarding < 90 s | 80% dos testadores entendem sem ajuda |
| Suporte (FAQ + Discord + e-mail) | resposta < 48 h |
| Analytics de funil + economia | painel diário |
| **Cartão compartilhável (v1.2 P0.6 — `docs/05-cartao-compartilhavel.md`):** PNG via PixelSpriteAssembler + share sheet nativo; é a feature que produz a aquisição orgânica barata que §5.4 assume mas não especificava | geração < 1 s; ≥ 5% dos ativos compartilham na 1ª semana |

**Gate G3 (kill criteria):** após 4 semanas e ≥ 1.000 instalações: **D1 < 30%** ou
**D7 < 10%** ou **crash-free < 98%** ou **> 5% das avaliações reclamam de morte** → pausar
aquisição e corrigir antes de investir em marketing.

### P4 — Social e genética (14–16 semanas)

| Entrega | Aceite |
|---|---|
| Amizade dono↔pet e pet↔pet | 3 eixos visíveis, decaimento testado |
| Visitas assíncronas entre casas | visitante não escreve no dono |
| Reprodução condicional + cortejo | 0,3–0,6 ovo/pet/semana no simulador |
| Ovos, raridade, genealogia | distribuição de raridade dentro de ±10%; herança de temperamento 3+ gerações testada no simulador (04 §11.1a) |
| Incubadora própria + aluguel com escrow | ovo nunca muda de dono fora de `egg_sale`; vitrine exige slot físico de incubadora (04 §16) |
| **Venda P2P de ovos** (escrow + taxa 10% + rating) | nenhum caso de duplicação/órfão em `egg_listing`; estorno sempre possível (04 §10.1, 02 §6) |
| Memoriais e heirloom | linhagem persistente |

### P5 — Mundo real (20–24 semanas)

| Entrega | Aceite |
|---|---|
| Check-in GPS com prova de caminhada | spoof simples barrado |
| Parque unificado por região (40 jogadores) | sala estável por 2 h |
| Bioma real por parque + faixas de transição entre shards | ecótono visível na borda (04 §24.1) |
| Soltar pet em zona segura + encontros → amizade | `park_encounter` alimenta vínculo (04 §24.2, 02 §8) |
| Comunicação curada no parque (bolhas/gestos/frase pronta) | zero texto livre; denúncia funcional |
| Estruturas comerciais + academia | mensalidade no ledger, inadimplência |
| Aeroporto + viagens | débito e retorno corretos |
| Títulos de personalidade por IA | custo < US$ 0,01/pet/mês, sem contradição |

**P5 é opcional para o sucesso do jogo.** Se P4 estiver saudável e a operação do parque
custar mais do que rende, adiar indefinidamente. Critério de encolhimento (04 §24.5): se a
instância média tiver < 8 players online ou custo/mês de salas acima do teto, o parque passa
a janelas marcadas de 2 h antes de ser cortado.

---

## 4. Cronograma (semanas)

```text
Semana   1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16 17 18 19 20 21 22
P0       ██ ██
P1             ██ ██ ██ ██ ██ ██ ██ ██
P2                                     ██ ██ ██ ██ ██ ██ ██ ██ ██ ██ ██ ██
P3                                                                        ██ ...
```

| Bloco | Semanas | Horas (25 h/sem) |
|---|---|---|
| P0 | 2 | 50 |
| P1 | 8 | 200 |
| P2 | 12 | 300 |
| P3 | 8 | 200 |
| P4 | 16 | 400 |
| P5 | 24 | 600 |
| **Total até 1.0** | **30** | **750** |
| **Total até 2.0** | **70** | **1.750** |

Com folga de 20%: **~2.100 h** até 2.0. Em 25 h/semana, **~19 meses**.

**Nota de re-estimação (auditoria de escopo — 2026-12-07):** a tabela acima foi medida
contra o escopo pré-expansão (antes das rodadas de casa/quintal, doenças+vet, mercado P2P
com escrow, parque com bioma/shards e moderação). Desde então entraram sistemas que **não
estão nas horas de P1–P3**: clima procedural completo, tiers de casa + loja de expansão,
catálogo ~18 sentimentos, doenças transmissíveis + veterinário, vitrine/escrow de ovos,
parque (bioma real, PostGIS, shards Colyseus), chat escalonado e pipeline de moderação.
Cada um desses recebeu tag de fase em 04 (v1.0 / P4 / P5 / backlog) na coluna do título.
Re-estimativa honesta com esse conteúdo todo: **P4 ≈ 24–28 semanas (~600 h)** e
**P5 ≈ 32–40 semanas (~800 h)**, levando o total até 2.0 para **~24–30 meses**, não 19.
O v1.0 (P0–P3) continua em ~5 meses **porque** o corte foi feito: nada de P4/P5 entra no
launch. Regra permanente: se uma feature nova aparecer sem tag de fase, ela está proibida
de entrar em sprint até ser estimada aqui — e estimar significa cortar algo, não somar.

---

## 5. Custos

### 5.1 Fixos iniciais

| Item | Valor | Quando |
|---|---|---|
| Play Console | **US$ 25** (uma vez) | P3 |
| Domínio `.com` / `.com.br` | R$ 40–60/ano | P0 |
| Tilesets (Sprout Lands, Serene Village) | R$ 150–500 | P1 |
| Pacote de áudio | R$ 100–300 | P3 — cobre **UI/ambiente apenas**; a voz do pet é procedural por genoma e entra no P2 (v1.2 P0.4), não depende deste pacote |
| Fonte licenciada (se pixel font) | R$ 0–200 | P3 |
| Revisão jurídica LGPD/termos | R$ 800–2.500 | P3 |
| Contador (MEI/Simples) | R$ 100–200/mês | P3 |
| **Total inicial** | **R$ 1.500–4.000** | |

### 5.2 Mensal por estágio

| Estágio | Infra | Ferramentas | Marketing | Total |
|---|---|---|---|---|
| Dev/beta (P0–P2) | R$ 80–160 (VPS SP + R2 + backup) | R$ 0 (free tiers) | R$ 0 | **R$ 80–160** |
| Soft launch 1–5k DAU | R$ 250–450 | R$ 100 (Sentry/PostHog pagos se passar do free) | R$ 300 | **R$ 650–850** |
| 10k DAU | US$ 150–400 (~R$ 800–2.200) | R$ 200 | R$ 1.000 | **R$ 2.000–3.400** |
| 50k DAU | US$ 600–1.200 (~R$ 3.300–6.600) | R$ 400 | R$ 3.000 | **R$ 6.700–10.000** |

### 5.3 Custos por unidade (para não explodir)

| Item | Custo unitário | Volume típico | Observação |
|---|---|---|---|
| Snapshot neural | ~0,02 MB | 20/dia/pet | retenção 30 d |
| Chamada de API | ~0,1 ms de CPU | 200/dia/jogador | 10k DAU ≈ 23 req/s |
| Clima (cache) | 1 chamada/célula/3 h | ~50 células BR | desprezível |
| Visão on-device | **R$ 0** | ilimitado | ML Kit/TFLite |
| Visão em nuvem (fallback) | US$ 0,001–0,003/foto | < 5% das fotos | cap 20/mês/usuário |
| IA de personalidade | US$ 0,002/pet/mês | 1 título/semana | cache 7 d |
| E-mail OTP | US$ 0,0004 | 1/login | provedor transacional |
| Storage de assets | R$ 0,10/GB/mês | 2 GB | CDN incluso |

### 5.4 Receita e break-even (recalculado 2026-12-06 — D14 revisada)

Cenário realista para o **v1.0 sem social** (D13/D20): conversão **0,8–1,2%** (F2P mobile
solo, sem plateia/viral de parque), **ARPPU R$ 25/mês** (cosméticos/casas), loja com 15% de taxa.

```text
receita líquida/DAU ≈ 0,01 × 25 × 0,85 / 30 ≈ R$ 0,007/dia
10.000 DAU → ~R$ 70/dia → ~R$ 2.100/mês
infra 10k DAU → ~R$ 2.000–3.400/mês
break-even operacional (conversão 1%):
  infra Fase A (VPS, R$ 650–850/mês)    → ~4.500–5.500 DAU
  infra gerenciada (R$ 2.000–3.400/mês) → ~12.000–15.000 DAU
```

O número antigo (2% → ~2.000–2.500 DAU) assumia conversão de jogo social; sem social no
v1.0 estava otimista ~2×. **Consequências:** (a) manter infra na Fase A (VPS) pelo máximo
de tempo; (b) a vitrine mínima/cartão compartilhável (Bloco 5 do plano v1.1, README §1.10) é
**pré-requisito de receita**, não opcional — aquisição orgânica barata (TikTok do pet "vivo")
precisa de palco; (c) se o break-even não fechar em beta, a alavanca é preço/mix (premium
R$ 19,90 como plano B, teste A/B no soft launch), **nunca** antecipar parque/GPS/P2P fora de fase.
Com conversão 0,8% e ARPPU R$ 15, break-even passa de ~25k DAU — nesse cenário premium vira
a aposta principal.

---

## 6. Ferramentas

| Função | Ferramenta | Custo |
|---|---|---|
| Build Android | GameCI (GitHub Actions) | free (2.000 min/mês) |
| Crash/erro | Sentry | free até 5k erros/mês |
| Produto | PostHog | free 1M eventos |
| IAP | Google Play Billing + RevenueCat | free até US$ 2,5k/mês |
| Localização | Localazy | free/€ 20 |
| Backend | Fastify + Drizzle + pg-boss | open source |
| Infra | Docker Compose + Caddy (P0–P2) | incluso no VPS |
| Design/UI | Figma free + Aseprite (R$ 100) | ~R$ 100 |
| Áudio | Audacity + pacote | ~R$ 200 |
| Suporte | Discord + FAQ estático | free |
| E-mail | Resend/Postmark | ~US$ 0–10 |

---

## 7. Pipeline de arte e conteúdo

> **Atualização 2026-12-05:** os sprites do protótipo foram reprovados esteticamente ("feinho")
> e a via principal de pets passou a ser o **gerador procedural** (dossiê 11), na configuração
> híbrida do §2.9 dele: renderizador paramétrico melhorado primeiro (degraus D1–D5, só código),
> atlas autoral depois. **Muitos bichos (~1,9 milhão de combinações nominais, seed única por
> jogador) são possíveis sem artista**, com custo marginal zero por criatura.

1. **Tilesets comprados** (16×16) definem a paleta; o DNA modular do protótipo já monta o pet
   em 4 direções a partir de JSON.
2. **Pet (via adotada):** gerador procedural portado para C# no Unity — fenótipo JSON →
   montagem em sockets com contorno, luz fake-3D, curvas, padrões em máscara e rosto expressivo
   (dossiê 11 §2.5). Fase 1 = 1–2 semanas de código, sem arte manual; fase 2 = atlas autoral
   (~350 frames, 4–6 semanas de pixel artist) plugado no mesmo fenótipo, substituindo as peças
   paramétricas gradualmente. Os ~240 frames estimados antes viram **opcional**.
3. **Casa**: 20 móveis em 3 temas; cada móvel é um PNG + metadata (tamanho, tags, comfort).
4. **Conteúdo**: tudo em JSON (`foods.json`, `items.json`, `houses.json`) com `content_version`;
   publicar = subir versão, cliente baixa manifesto.
5. **QA de arte**: checklist de recorte, pivô, escala 16 px, sombra, ordem de camada; para o
   gerador, soma-se o contact sheet de 100 seeds por mudança de atlas/regras (dossiê 11 §5, item 9).

**Regra:** nenhum asset entra no build sem `id` estável e metadados — senão vira dívida.

---

## 8. Riscos

| # | Risco | Prob. | Impacto | Mitigação | Gatilho |
|---|---|---|---|---|---|
| R1 | Escopo estoura | Alta | Alto | fases + kill criteria | P2 atrasar > 4 semanas |
| R2 | Morte afasta jogadores | Média | Alto | avisos, sitter, memorial, herdeiro | > 5% das reviews |
| R3 | Anti-cheat furado | Média | Alto | cérebro sem poder econômico | duplicação detectada |
| R4 | Custo de IA/API | Baixa | Médio | on-device, cache, caps | custo/DAU > R$ 0,20 |
| R5 | Solo burnout | Alta | Alto | 1 semana off a cada 8; escopo menor | 2 semanas sem commit |
| R6 | Arte insuficiente | Média | Médio | comprar packs; contratar 40 h | 20 móveis sem variedade |
| R7 | Android fragmentado | Média | Médio | matriz de 6 aparelhos | crash > 1% em um modelo |
| R8 | LGPD/menores | Baixa | Alto | 13+, sem ads, revisão jurídica | antes do soft launch |
| R9 | Retenção baixa | Alta | Alto | loop 4–8 min, notificações | D7 < 10% |
| R10 | Concorrência (Tamagotchi/Peridot) | Média | Médio | diferencial = cérebro + mundo real | monitorar loja |

---

## 9. O que **não** fazer

- Microserviços, Kubernetes, Kafka, GraphQL antes de 50k DAU.
- Chat livre, UGC aberto, moderação em tempo real no v1.
- iOS antes de o Android pagar as contas.
- Parque/GPS antes de retenção provada.
- IA generativa para personalidade antes de a personalidade determinística funcionar.
- Loja com loot box, energia paga ou "revive".
- Multiplayer em tempo real antes de P5.

---

## 10. Próximos 14 dias (P0)

| Dia | Tarefa |
|---|---|
| 1 | Congelar D1–D20; criar issues por fase; escolher nome/bundle id |
| 2 | Travar paisagem; canvas 1280×720 match 1; safe area; testar 3 aparelhos |
| 3 | GameCI: build AAB assinado + Sentry + PostHog |
| 4 | `SaveService` (SQLite + migração) e formato `.bin` com CRC |
| 5 | **Gate A/B cego 144 vs 470 (docs/04, v1.2 P0.3)** — só se 470 ganhar perceptivelmente: port do brain + teste de determinismo; senão: congelar 144 e seguir |
| 6–7 | 10 comidas + 5 móveis em JSON com schema validado |
| 8 | Simulador de balanceamento (headless) rodando 10k pets |
| 9–10 | Loop de fome/energia/estresse integrado ao brain |
| 11–12 | Casa: grade 2×2, rotação, validação de sobreposição |
| 13 | Build interno 0.1 + sessão de teste com 3 pessoas |
| 14 | Retrospectiva: manter, cortar ou reordenar P1 |
