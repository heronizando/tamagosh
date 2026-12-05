# 01 — Arquitetura

**Status:** proposta fechada para a Fase 1 · **Depende de:** `README.md` §1.2 (D1–D20)

---

## 1. Princípios

1. **O pet responde na hora.** Nada entre o jogador e o bicho depende de rede. O cérebro, os
   sensores e a casa rodam no aparelho.
2. **O servidor manda no que é escasso.** Tempo, fome acumulada, saúde, morte, moedas, ovos,
   raridade e posse de itens são calculados no backend. O cliente envia *intenções*, não
   *resultados*.
3. **Simulação preguiçosa.** Contas inativas não são simuladas. O estado é resolvido quando
   alguém o toca (login, sync, comando) ou por um job que só olha limiares de notificação.
4. **Offline é o modo normal, não o modo de erro.** O app abre e funciona sem rede; a
   sincronização reconcilia depois.
5. **Um escritor por pet.** Toda mutação passa por uma transação com `SELECT ... FOR UPDATE`
   na linha do pet. É o que impede duplicação de moeda e ovo clonado.

---

## 2. Visão de componentes

```text
+---------------------------- ANDROID (Unity 6.3, IL2CPP) ----------------------------+
|                                                                                     |
|  [Sensores]        [Brain 20 Hz]        [Sim local]         [Casa/Tiles]            |
|   accel/giro   ->  470 neurônios   ->   fome/energia   ->   grade, móveis, path      |
|   luz/baro          neuromoduladores    sono/humor          colisão, portas          |
|   passos/GPS*       plasticidade        digestão otimista                            |
|        |                  |                   |                    |                 |
|        +------------------+---------+---------+--------------------+                 |
|                                     ▼                                               |
|                        [Estado local: SQLite + .bin]                                |
|                        [Outbox de eventos idempotentes]                             |
|                                     │                                               |
|                        [Net layer: JWT, retry, backoff]                             |
+-------------------------------------┼───────────────────────────────────────────────+
                                      │ HTTPS (sync 3 min / pausa / ação)
                                      ▼
+------------------------------- SERVIDOR (TS) ---------------------------------------+
|  [API Fastify]  auth · state · actions · brain-sync · economy · content              |
|  [Workers]      resolve-absent · notifications · weather · GC · recon                |
|  [Postgres 16]  pets, ledger, ovos, casas, snapshots(meta), amizades                 |
|  [Redis]        sessões, rate limit, locks leves, cache de clima                     |
|  [R2/MinIO]     snapshots binários, exports LGPD, assets                             |
+-------------------------------------------------------------------------------------+
```

\* Passos e GPS exigem plugin Android nativo (Kotlin) ou package dedicado; o Input System
cobre acelerômetro, giroscópio, luz, pressão e campo magnético.

---

## 3. Cliente Unity

### 3.1 Camadas e `asmdef`

| Assembly | Responsabilidade | Pode referenciar |
|---|---|---|
| `Tamagosh.Core` | Contratos, relógio, eventos, resultados, save DTOs | nada do jogo |
| `Tamagosh.Brain` | LIF, neuromoduladores, snapshot, determinismo | Core |
| `Tamagosh.Simulation` | Homeostase, digestão, idade, ausência, regras locais | Core, Brain |
| `Tamagosh.Sensors` | Bridge Android, opt-in, agregação, permissões | Core |
| `Tamagosh.World` | Grade, móveis, pathfinding, câmera, tilesets | Core, Simulation |
| `Tamagosh.Presentation` | Sprites, animação, VFX, áudio | Core, World |
| `Tamagosh.UI` | HUD, menus, acessibilidade | Core, Simulation |
| `Tamagosh.Net` | HTTP, auth, sync, retry | Core |
| `Tamagosh.Data` | SQLite, migrações locais, cripto | Core |

Regra: **`Core` não conhece `UnityEngine`** (exceto structs de matemática). Isso mantém as
regras testáveis em EditMode e permite reusar o simulador no servidor de balanceamento.

### 3.2 Ciclo de vida

```text
Cold start
  ├─ prefs cifradas (Keystore)            ~60 ms
  ├─ abre SQLite + migração                ~120 ms
  ├─ carrega último resumo do pet          ~40 ms
  ├─ primeiro frame útil                   < 1,5 s  (mesmo offline)
  └─ async: refresh JWT -> GET /v1/state -> reconcilia

Foreground
  ├─ Brain.Step() 20 Hz, sensores amostrados, UI 60 fps
  ├─ ações do jogador -> evento local + outbox
  └─ a cada 180 s: POST /v1/pets/{id}/brain (snapshot) + POST /actions (lote)

Pause (OnApplicationPause true / foco perdido)
  ├─ flush SQLite
  ├─ snapshot final + lote de eventos (timeout 3 s, best-effort)
  └─ agenda notificações locais (fome, digestão, sono)

Kill
  └─ nada a perder: tudo já foi gravado no pause
```

**Decisão:** não existe serviço em background no Android na Fase 1. O estado do pet é
reconstruído por timestamp ao reabrir. Notificações de ausência são agendadas localmente com
antecedência; push (FCM) entra na Fase 2, quando o servidor precisa avisar sobre reprodução
e visitas.

### 3.3 Armazenamento local

SQLite (`Application.persistentDataPath/tamagosh.db`), `user_version` = migrações:

| Tabela | Conteúdo |
|---|---|
| `pet` | id, owner, nome, genoma, estágio, vitais, `resolved_through`, versão |
| `diet_log` | pet, comida, categoria, pontos, `eaten_at` |
| `house` | layout JSON, `layout_version`, cômodos |
| `item` | instância, def, x, y, rotação, estado |
| `freezer_slot` | freezer, índice, comida |
| `snapshot_meta` | pet, seq, tick, hash, caminho do `.bin` |
| `outbox` | evento, `client_id` (UUIDv7), payload, tentativas, `acked_at` |
| `settings` | sensores ligados, consentimentos, som, idioma |

Cérebro em `brain-{petId}.bin`: header (magic `TGB1`, versão, seq, tick, seed, CRC32) +
pesos `int16` + estado homeostático `float32` + eixos. Cifrado com AES-GCM e chave no
**Android Keystore** (plugin nativo). Se o CRC falhar ou a decifra falhar, o app marca
`tampered = true`, descarta o arquivo e rebaixa o snapshot do servidor — sem punir o jogador.

### 3.4 Android

| Recurso | Como | Permissão |
|---|---|---|
| Acelerômetro/giroscópio/luz/pressão/magnético | Input System | nenhuma |
| Passos | plugin nativo (Step Counter) | `ACTIVITY_RECOGNITION` (API 29+) |
| GPS | plugin nativo, `LocationManager` | `ACCESS_COARSE_LOCATION` (clima) e `FINE` (parque) |
| Bateria/carregamento | `SystemInfo` | nenhuma |
| Notificações | `Unity Mobile Notifications` | `POST_NOTIFICATIONS` (API 33+) |
| Keystore | plugin JNI | nenhuma |

Regras de transparência (GDD §3.1): cada sensor tem estado `Disponível/Indisponível` +
`Ligado/Desligado`, persistido; desligar não quebra o cérebro (o canal fica em zero).
Negar permissão não bloqueia o app — apenas aquele canal.

### 3.5 Orçamento de performance

Alvo: **Moto G 2022 / Android 12**. Frame rate **adaptativo** (plano v1.1, item 5 — cozy
idle game não precisa de 60 fps fixos; precisou de bateria e térmica):

| Modo | FPS | Quando | Sensores |
|---|---|---|---|
| Interativo | 60 | toque/arraste nos últimos 3 s, animação de ação em curso | polling normal (luz 1 Hz, accel no evento) |
| Idle | 30 | app aberto, sem interação | polling reduzido; LIF segue a 20 Hz (é fixo por spec) |
| Dormindo | 10 | pet dormindo / tela ociosa > 60 s com cena estática | só relógio + luz; accel/passos em pausa |

Implementação: `Application.targetFrameRate` trocado por estado do BehaviorDirector; nunca
abaixo de 10; transições com hysteresis de 5 s para não "piscar". Meta mensurável:
**mAh/sessão** registrada em beta (proxy: < 4%/h aberto, coerente com abaixo).

| Item | Orçamento |
|---|---|
| Passo do cérebro (470 neurônios, 15.939 sinapses) | **< 1,5 ms** por step de 50 ms |
| Pets visíveis em 20 Hz | até **4**; os demais a 2 Hz e sem VFX |
| Draw calls | **< 80** (atlas 2048×2048, SRP Batcher) |
| Memória | **< 350 MB**, texturas **< 120 MB** |
| Cold start | **< 1,5 s** até interativo — exige cache do rig/sprite do último pet no primeiro frame (plano v1.1, menção honrosa): gerar fenótipo na main thread no boot é proibido; rebuild assíncrono só se o genoma mudou |
| Bateria | **< 4%/h** com app aberto (medido em modo idle, que é o regime dominante) |
| Tamanho do APK (AAB) | **< 90 MB** no download |

Se o passo passar de 2 ms, a topologia cai para uma variante de 300 neurônios sem quebrar o
protocolo (o servidor não simula a rede, só valida limites).

---

## 4. Servidor

### 4.1 Módulos (monólito modular)

| Módulo | Rotas | Notas |
|---|---|---|
| `auth` | `POST /auth/guest`, `/auth/otp/request`, `/auth/otp/verify`, `/auth/refresh`, `/auth/logout` | JWT 15 min + refresh 60 dias rotativo |
| `state` | `GET /state`, `GET /pets/{id}`, `GET /clock` | `state` roda a simulação preguiçosa |
| `actions` | `POST /pets/{id}/actions` | lote de eventos idempotentes |
| `brain` | `POST /pets/{id}/brain`, `GET /pets/{id}/brain/latest` | snapshot + validação |
| `economy` | `GET /wallet`, `POST /shop/purchase`, `GET /ledger` | ledger dupla entrada |
| `content` | `GET /content/manifest`, `GET /weather?cell=` | catálogo versionado, cache |
| `social` (P4) | `/friends`, `/visits`, `/breeding`, `/eggs` | assíncrono no v1 |
| `admin` | `/admin/flags`, `/admin/ban`, `/admin/compensate` | protegido por SSO |

### 4.2 Rotas: contrato mínimo

```http
POST /v1/pets/{id}/actions
Idempotency-Key: 0191f2...  (UUIDv7)
{
  "events": [
    { "type": "feed", "food_instance": "…", "client_time": "2026-12-04T19:00:00Z" },
    { "type": "pet",  "intensity": 1.0 }
  ]
}
=> 200 { "accepted": 2, "pet": { …estado canônico… }, "wallet": { … } }
```

Erros: `409` conflito de estado (retorna o estado atual), `422` regra de negócio, `429`
rate limit. Toda resposta inclui `server_time` e `pet.resolved_through`.

### 4.3 Simulação preguiçosa

```sql
BEGIN;
SELECT * FROM pet WHERE id = $1 FOR UPDATE;          -- trava por pet
-- dt = now() - pet.resolved_through (limitado a 30 dias)
-- 1. fome/energia/estresse: decaimento fechado em segmentos de 1 h
-- 2. digestão: consome fila, aplica modificadores por segmento
-- 3. idade: recalcula estágio por timestamps + qualidade média
-- 4. saúde: integra só enquanto fome < 20 ou estresse > 80
-- 5. morte: avalia limiar e janela de avisos
-- 6. reprodução: recalcula elegibilidade (não cria ovo sem gatilho)
UPDATE pet SET …, resolved_through = now(), version = version + 1;
INSERT INTO pet_event (pet_id, type, payload, occurred_at) VALUES (…);
COMMIT;
```

Por que não tick global: 10.000 pets a 20 Hz = 200.000 steps/s de CPU para 99% de contas
paradas. A simulação preguiçosa custa **uma transação por acesso**, não por segundo.

### 4.4 Idempotência e ordenação

- Todo evento carrega `client_id` UUIDv7; índice único `(pet_id, client_id)`.
- Duplicata → devolve o resultado já gravado (`200`, não `409`).
- Eventos de um mesmo lote são aplicados na ordem recebida; eventos de lotes diferentes
  podem chegar fora de ordem — o servidor usa `occurred_at` + regra monotônica (ex.: não
  aceita alimentar antes de `resolved_through`).
- O cliente mantém `outbox` até receber `acked_at`; retry com backoff exponencial + jitter.

### 4.5 Jobs

| Job | Frequência | Função |
|---|---|---|
| `resolve-absent` | 15 min | Pets com `resolved_through < now()-6h`: calcula só o necessário para notificação/morte |
| `notify-thresholds` | 15 min | Agenda 24/48/72 h de ausência, ovo pronto, digestão concluída |
| `weather-refresh` | 30 min | Atualiza células ativas (geohash-5), TTL 3 h |
| `ledger-recon` | diário | Soma do ledger = saldo das carteiras; alerta se divergir |
| `snapshot-gc` | diário | Mantém último + 1 por dia por 30 dias |
| `content-publish` | manual | Versiona catálogo/comidas/itens |

---

## 5. Tempo, lease e reconciliação

O cliente **nunca** usa o relógio do aparelho como verdade. Ao abrir:

```text
GET /v1/clock  ->  { server_time, lease_seconds: 1800, nonce }
cliente guarda: offset = server_time - monotonic_now
```

- **Com rede:** cada resposta traz `server_time`; o offset é reancorado.
- **Sem rede:** o tempo decorrido é `monotonic_elapsed`, limitado a `min(lease, 72 h)`.
- **Ao reconectar:** o servidor devolve o estado canônico e `resolved_through`. O cliente
  **descarta os vitais otimistas** e reconcilia. Divergência > 2 h ou > 15% de fome vira
  animação curta de "acordar" — nunca erro na cara do jogador.

Ações offline permitidas: dar carinho, brincar, dormir, alimentar do freezer local, editar
a casa (inclusive quintal) e abrir/fechar a porta (`door_toggle`). Ações que **exigem** servidor: comprar, vender, reproduzir, incubar, viajar, resgatar
ovo. Elas entram na fila e são aplicadas no próximo contato (ou expiram em 72 h).

**Estado de lugar dentro/fora (02 §5.1):** `pet_location.zone` viaja em batch com o snapshot
(não é ação própria); em conflito de reconciliação vale o último `changed_at`. Offline, o pet
continua escolhendo dentro/fora localmente; o servidor só usa `zone` para resolver ausência
(ficou fora sem comida → estresse, não morte instantânea — coerente com §7 de `04`).

---

## 6. Fluxos

### Abrir o app

```text
[app] prefs+db+último resumo ──► render
   │
   ├─ refresh token ──► GET /state ──► reconcilia vitais, wallet, ovos
   │                        └─ servidor roda lazy sim e devolve delta
   └─ se offline: usa último estado + tempo monotônico
```

### Sincronizar o cérebro

```text
a cada 3 min / ao pausar
  snapshot = { seq, tick, int16 pesos, homeostasis, eixos, event_digest, integrity }
  POST /brain  ──► 202 aceito (validação rápida)
                 ──► 409 rejeitado (cliente baixa o último válido e reconcilia)
  validação profunda assíncrona ──► flag/rollback/análise (nunca bloqueia o jogador)
```

### Resolver ausência de 5 dias

```text
job resolve-absent
  ├─ calcula fome, estresse, saúde, amizades, digestão, idade
  ├─ se HP = 0 com causa ativa: avança a janela crítica (12 h de tempo canônico)
  │    └─ janela esgotada -> estado "despedida" (resgatável por guardião por 24 h;
  │       ausência pura NUNCA é causa — só drena recursos. Ver 04 §8)
  ├─ grava pet_event e memória
  └─ agenda push/notificação (se houver token)
```

## 5a. Catch-up O(1): vitais são funções puras de Δt (plano v1.1, item 2)

**Regra:** o catch-up **nunca** dá step no LIF. Fome, energia, humor parcial, digestão,
idade e progresso da escada de negligência (§7a de `04`) são **funções analíticas fechadas
de Δt**, avaliadas em O(1) no servidor e replicáveis no cliente:

```text
vital(t) = f(vital_at_t0, ações_intercorrentes, Δt_canônico)
fome(Δt) = saturar(fome₀ + r_fome·Δt − Σ efeitos_de_comida),  r_fome ≈ 100/30h
digestão(t) = linear por refeição registrada (food_log.digested_at)
humor_base(Δt) = decaimento exponencial p/ piso do temperamento + pulso de saudade
escada(Δt)     = lookup nos limiares autonomia+24h/… (04 §7a) — sem simulação
```

- Ações intercorrentes (comida offline via freezer, carinho, sitter) viram eventos
  ordenados por `server_time` aplicados à fórmula — nunca ticks.
- **O LIF só roda em foreground.** No retorno, o cliente reaquece o cérebro com os vitais
  resolvidos (janela de ~30 s de simulação acelerada, já prevista em `03` §9) — isso anima
  o pet, não calcula o estado.
- Consequências: (a) custo de abrir o app após 72 h é constante (~ms), sem drain de bateria
  nem travamento; (b) determinismo honesto (D4 revisada): como a fórmula é fechada e o
  resultado do servidor é canônico, cliente e servidor validam o **mesmo número** sem
  prometer replay neural; (c) anti-cheat: um snapshot que implica Δt inconsistente com as
  fórmulas é detectável em O(1) (`03` §7).
- Implementação: módulo compartilhado `VitalMath.cs` (Unity) ↔ `vitals.ts` (backend), com
  tabela de coeficientes versionada em `content_version` e testes golden (seed fixa →
  valores exatos por Δt nas escadas de 6/24/72/120/240 h).

---

## 7. Deploy e ambientes

### Fase A (0–3k DAU): um VPS em São Paulo

```yaml
# docker-compose (resumo)
caddy        # TLS automático, reverse proxy
api          # node:22-slim, 1 réplica, 512 MB
worker       # mesmo binário, comando worker
postgres:16  # volume + pg_dump diário
redis:7      # sessões/rate limit
minio        # snapshots + exports (ou R2 externo)
backup       # cron pg_dump -> R2, retenção 30d
```

Custo alvo: **R$ 80–160/mês** (VPS 4 vCPU/8 GB + storage + domínio).
Backup só conta se o **restore** for testado 1×/mês.

### Fase B (>5k DAU ou receita)

- Postgres gerenciado (Neon/Supabase) na região `sa-east-1`/`gru`.
- API em Fly.io `gru` (2 máquinas) atrás de Anycast.
- Redis Upstash, storage R2 + CDN.
- Réplica de leitura para relatórios; migrações com `drizzle-kit`.

### CI/CD

| Pipeline | Conteúdo |
|---|---|
| Unity | GameCI: build Android (AAB + APK dev), testes EditMode, cache de `Library` |
| Backend | `tsc --noEmit`, testes Vitest, migração em staging, deploy por SSH ou `fly deploy` |
| Banco | migrações versionadas, `migrate --dry-run` em PR, backup antes de cada deploy |
| Segurança | `npm audit`, Dependabot, segredo em Doppler, branch protection |

### Observabilidade

- **Sentry** no app e na API (release + breadcrumbs).
- **OpenTelemetry** na API; export para Better Stack/Grafana Cloud.
- **PostHog**: funil de onboarding, D1/D7/D30, tempo de sessão, mortes, compras.
- **Uptime** sintético em `/health` e `/v1/clock` a cada 60 s, alerta em Discord/Telegram.
- **Painel de economia**: faucet/sink por dia, saldo médio, inflação (ver 04 §9).

---

## 8. Falhas e limites

| Falha | Comportamento |
|---|---|
| Rede cai no meio do sync | outbox persiste; retry exponencial; nenhuma ação duplicada |
| Jogador abre em 2 aparelhos | 1 sessão ativa; o segundo pede "assumir"; snapshot mais alto válido vence |
| Relógio do aparelho errado | ignorado; offset do servidor + monotônico |
| Snapshot corrompido | CRC + versão; rebaixa do servidor, sem perda de progressão |
| Servidor fora | app continua offline até 72 h; depois entra em modo "descanso" (não morre) |
| Migração local falha | banco antigo preservado, cópia `.bak`, tela de recuperação |
| Conta deletada com pet vivo | 30 dias de carência, export JSON, depois anonimização |

**Modo "descanso"** merece destaque: se o servidor ficar indisponível, nenhum pet deve morrer
por causa disso. A morte só é avaliada com tempo canônico do servidor. Offline do jogador
conta; offline da infraestrutura, não.

---

## 9. O que quebra primeiro (escala)

1. **Postgres writes** — a simulação preguiçosa concentra escritas no login (pico de 19h).
   Mitigação: pool, `statement_timeout`, fila de sync; réplica só leitura.
2. **Snapshot storage** — 10k pets × 20 snapshots/dia × 20 KB = 4 GB/dia se guardar tudo.
   Mitigação: guardar só o último + 1/dia; deltas em vez de full.
3. **Validação profunda** — se rodar síncrona no request, vira gargalo. Mitigação: fila.
4. **Fila de notificações** — FCM tem limites; agrupar por usuário e por janela.
5. **Parque em tempo real (P5)** — aí sim precisa de servidor de salas (Colyseus) e
   sharding por região; é o único componente que não cabe no monólito.

---

## 10. Decisões em aberto

| # | Questão | Recomendação |
|---|---|---|
| A1 | Colyseus desde já ou só na P5? | Só na P5; não adicionar dependência antes do parque |
| A2 | R2 ou MinIO na Fase A? | MinIO no VPS até 5k DAU; R2 depois (custo e durabilidade) |
| A3 | OTP por e-mail ou login Google? | Guest + e-mail OTP; Google só como *link* opcional |
| A4 | Feature flags caseiras ou LaunchDarkly? | Tabela `feature_flag` + cache de 5 min; sem SaaS |
| A5 | Unity Cloud Build ou GameCI? | GameCI (custo zero, controle do cache) |
