# 02 — Modelo de Dados

**Banco:** PostgreSQL 16 · **ORM:** Drizzle (migrações versionadas, forward-only)
**Convenções:** `uuid` v7 gerado na aplicação · `timestamptz` sempre UTC · moeda em `bigint`
(moeda inteira, sem centavos) · `jsonb` para payloads flexíveis · nenhum dado pessoal em
texto claro.

---

## 1. Mapa das tabelas

```text
app_user ──┬── auth_identity
           ├── device ── session
           ├── consent
           ├── wallet ── ledger_entry ── wallet_txn
           ├── house ── house_item ── house_tile
           │             ├── bed
           │             ├── freezer ── freezer_slot
           │             ├── incubator ── incubator_rent
           │             └── yard (quintal, 02 §5.1)
           ├── pet ── genome ── lineage
           │    ├── brain_snapshot
           │    ├── pet_location (dentro/fora — escolha do pet)
           │    ├── pet_feeling_log (sentimentos, 04 §15)
           │    ├── pet_illness (doenças, 04 §8.7)
           │    ├── pet_event
           │    ├── diet_log
           │    ├── friendship (pet↔pet)
           │    └── egg ── incubator_rent
           ├── memorial
           └── notification
content: item_def, food_def, feeling_def, illness_def (04 §8.7), food_instance, weather_cache, feature_flag
```

---

## 2. Conta, consentimento e sessão

```sql
create table app_user (
  id              uuid primary key,
  status          text not null default 'active'
                  check (status in ('active','suspended','deleted')),
  country         char(2),
  locale          text not null default 'pt-BR',
  age_gate_passed boolean not null default false,
  created_at      timestamptz not null default now(),
  deleted_at      timestamptz
);

create table auth_identity (
  id           uuid primary key,
  user_id      uuid not null references app_user(id) on delete cascade,
  provider     text not null check (provider in ('guest','email','google_play')),
  subject      text not null,
  email_cipher bytea,                      -- cifrado na aplicação; nunca plaintext
  verified_at  timestamptz,
  created_at   timestamptz not null default now(),
  unique (provider, subject)
);

create table device (
  id                  uuid primary key,
  user_id             uuid not null references app_user(id) on delete cascade,
  platform            text not null,
  model               text,
  os_version          text,
  app_version         text,
  push_token          text,
  integrity_verdict   text,                -- PLAY_RECOGNIZED | UNEVALUATED | ...
  integrity_checked_at timestamptz,
  last_seen_at        timestamptz,
  created_at          timestamptz not null default now()
);

create table consent (
  id             uuid primary key,
  user_id        uuid not null references app_user(id) on delete cascade,
  kind           text not null check (kind in
                 ('sensors','location_coarse','location_fine',
                  'notifications','analytics','cloud_vision')),
  granted        boolean not null,
  policy_version text not null,
  granted_at     timestamptz not null default now(),
  revoked_at     timestamptz,
  ip_hash        text
);
create unique index consent_active_uniq
  on consent (user_id, kind) where revoked_at is null;

create table session (
  id           uuid primary key,
  user_id      uuid not null references app_user(id) on delete cascade,
  device_id    uuid not null references device(id) on delete cascade,
  refresh_hash text not null,
  expires_at   timestamptz not null,
  revoked_at   timestamptz,
  created_at   timestamptz not null default now()
);
create index session_user on session (user_id) where revoked_at is null;
```

**Regra:** `email_cipher` usa AES-GCM com chave em KMS/segredo do servidor; o e-mail só é
decifrado para enviar OTP. Nenhuma rota devolve e-mail.

---

## 3. Pet, genoma e cérebro

```sql
create table genome (
  id               uuid primary key,
  seed             bigint not null,        -- semente do LIF (determinismo)
  rarity           text not null check (rarity in
                   ('comum','incomum','raro','epico','lendario','mitico')),
  traits           jsonb not null default '{}'::jsonb,
  dna              jsonb not null,         -- CreatureDNA: corpo, cores, asas...
  parent_a         uuid references genome(id),
  parent_b         uuid references genome(id),
  generation       smallint not null default 0,
  inbreeding_coef  numeric(6,4) not null default 0,
  created_at       timestamptz not null default now()
);

create table pet (
  id                uuid primary key,
  owner_id          uuid not null references app_user(id) on delete cascade,
  name              text not null check (char_length(name) between 1 and 24),
  genome_id         uuid not null references genome(id),
  house_id          uuid,
  bed_id            uuid,
  stage             text not null check (stage in ('egg','baby','young','adult','senior')),
  stage_started_at  timestamptz not null,
  born_at           timestamptz not null,
  hunger            numeric(5,2) not null default 80,
  energy            numeric(5,2) not null default 80,
  stress            numeric(5,2) not null default 10,
  health            numeric(5,2) not null default 100,
  friendship_owner  smallint not null default 20,
  is_alive          boolean not null default true,
  life_state        text not null default 'saudavel',   -- saudavel | debilitado | critico | despedida | fugiu | falecido | custodia (04 §8.1, §7a)
  died_at           timestamptz,
  death_cause       text,            -- inania | descuridio | intemperie | agressao | passagem (nunca idade/offline; 04 §8.2)
  resolved_through  timestamptz not null,
  version           integer not null default 0,
  created_at        timestamptz not null default now(),
  check (hunger between 0 and 100),
  check (energy between 0 and 100),
  check (stress between 0 and 100),
  check (health between 0 and 100),
  check (friendship_owner between 0 and 100),
  check ((is_alive and died_at is null) or (not is_alive and died_at is not null))
);
create index pet_owner_alive on pet (owner_id) where is_alive;

create table brain_snapshot (
  id            uuid primary key,
  pet_id        uuid not null references pet(id) on delete cascade,
  seq           bigint not null,
  tick          bigint not null,
  captured_at   timestamptz not null,
  received_at   timestamptz not null default now(),
  object_key    text not null,            -- snapshots/{pet}/{seq}.pb.gz
  size_bytes    integer not null,
  weights_hash  bytea not null,           -- sha256 dos pesos
  homeostasis   jsonb not null,           -- dopamina, serotonina, cortisol, energia
  axes          jsonb not null,           -- energia, sociabilidade, estabilidade, curiosidade
  verdict       text not null default 'accepted'
                check (verdict in ('accepted','clamped','rejected','quarantined')),
  reason        text,
  unique (pet_id, seq)
);
create index brain_pet_recent on brain_snapshot (pet_id, received_at desc);

create table pet_event (
  id          uuid primary key,
  pet_id      uuid not null references pet(id) on delete cascade,
  client_id   uuid,                       -- idempotência vinda do cliente
  type        text not null,              -- feed | pet | play | sleep | workout | death
  payload     jsonb not null default '{}'::jsonb,
  occurred_at timestamptz not null,
  created_at  timestamptz not null default now(),
  unique (pet_id, client_id)
);
create index pet_event_time on pet_event (pet_id, occurred_at desc);
```

**Por que `genome` é separado de `pet`:** o genoma é imutável e compartilhado entre ovo,
pet e descendentes. O pet guarda o ciclo de vida; o genoma guarda a árvore.

### 3.1 Genealogia (closure table)

```sql
create table lineage (
  ancestor_id   uuid not null references genome(id) on delete cascade,
  descendant_id uuid not null references genome(id) on delete cascade,
  depth         smallint not null check (depth between 1 and 12),
  primary key (ancestor_id, descendant_id)
);
create index lineage_desc on lineage (descendant_id);
```

Ao criar um genoma filho, insere `depth = 1` para os pais e `depth+1` para todos os
ancestrais deles. Custo de escrita pequeno (árvore rasa) e leitura de "quem são os avós"
em uma consulta.

```sql
-- coeficiente de endogamia simples (ignora F dos ancestrais, suficiente para o jogo)
with a as (select ancestor_id, depth from lineage where descendant_id = $1),
     b as (select ancestor_id, depth from lineage where descendant_id = $2)
select coalesce(sum(power(0.5, a.depth + b.depth + 1)), 0) as coef
from a join b using (ancestor_id);

-- árvore de 4 gerações para a tela
select g.id, g.rarity, g.dna, l.depth
from lineage l join genome g on g.id = l.ancestor_id
where l.descendant_id = $1 and l.depth <= 4
order by l.depth;
```

---

## 4. Dieta, comida e freezer

```sql
create table food_def (                     -- catálogo versionado (conteúdo)
  id               text primary key,       -- 'peixe_grelhado'
  name             text not null,
  category         text not null check (category in
                   ('carnivoro','onivoro','vegetariano','doce','estranho')),
  nutrition        jsonb not null,         -- {satiety, mood, energy, water}
  digestion_hours  numeric(4,1) not null,
  rarity           text not null default 'comum',
  content_version  integer not null
);

create table food_instance (               -- item possuído pelo jogador
  id            uuid primary key,
  owner_id      uuid not null references app_user(id) on delete cascade,
  def_id        text references food_def(id),
  category      text not null,
  ai_label      text,                      -- rótulo do modelo on-device
  ai_confidence numeric(4,3),
  photo_phash   text,                      -- hash perceptual; a foto NÃO é armazenada
  source        text not null check (source in ('catalog','photo','event')),
  created_at    timestamptz not null default now(),
  consumed_at   timestamptz
);

create table diet_log (
  id        bigserial primary key,
  pet_id    uuid not null references pet(id) on delete cascade,
  food_id   uuid,
  category  text not null,
  points    smallint not null default 1,
  eaten_at  timestamptz not null
);
create index diet_pet_time on diet_log (pet_id, eaten_at desc);

create table freezer (
  id         uuid primary key,
  house_id   uuid not null,
  item_id    uuid not null unique,
  slots      smallint not null default 7 check (slots between 1 and 21)
);

create table freezer_slot (
  freezer_id       uuid not null references freezer(id) on delete cascade,
  idx              smallint not null check (idx >= 0),
  food_instance_id uuid references food_instance(id) on delete set null,
  primary key (freezer_id, idx)
);
create unique index freezer_one_food
  on freezer_slot (food_instance_id) where food_instance_id is not null;
```

Comida **nunca** é duplicada por foto: a foto gera um `food_instance` com `photo_phash`;
o servidor faz dedupe por hash + janela de 24 h e limita a 5 fotos/dia (anti-abuso).

---

## 5. Casa, móveis e ocupação

```sql
create table house (
  id              uuid primary key,
  owner_id        uuid not null references app_user(id) on delete cascade,
  template_id     text not null,           -- 'casa_inicial' | 'apartamento' | ...
  name            text not null default 'Minha Casa',
  layout          jsonb not null default '{"version":1,"items":[]}'::jsonb,
  layout_version  integer not null default 1,
  max_beds        smallint not null default 2,
  max_items       smallint not null default 40,
  comfort         smallint not null default 0,   -- derivado: cama, clima, decoração
  is_public       boolean not null default false,
  created_at      timestamptz not null default now()
);

create table item_def (                    -- catálogo (conteúdo)
  id              text primary key,        -- 'bed_basic', 'freezer_7', 'gym_1'
  kind            text not null check (kind in
                  ('bed','freezer','gym','computer','incubator','decor','comfort')),
  w               smallint not null default 1 check (w between 1 and 4),
  h               smallint not null default 1 check (h between 1 and 4),
  tags            text[] not null default '{}',
  max_per_house   smallint,
  comfort_bonus   smallint not null default 0,
  content_version integer not null
);

create table house_item (
  id       uuid primary key,
  house_id uuid not null references house(id) on delete cascade,
  def_id   text not null references item_def(id),
  x        smallint not null,
  y        smallint not null,
  rot      smallint not null default 0 check (rot between 0 and 3),
  state    jsonb not null default '{}'::jsonb
);
create index house_item_house on house_item (house_id);

-- ocupação por tile: PK impede sobreposição no banco, não só no código
create table house_tile (
  house_id uuid not null references house(id) on delete cascade,
  x        smallint not null,
  y        smallint not null,
  item_id  uuid not null references house_item(id) on delete cascade,
  primary key (house_id, x, y)
);
create index house_tile_item on house_tile (item_id);

create table bed (
  id       uuid primary key,
  house_id uuid not null references house(id) on delete cascade,
  item_id  uuid not null unique references house_item(id) on delete cascade,
  pet_id   uuid unique references pet(id) on delete set null
);

create table incubator (
  id       uuid primary key,
  house_id uuid not null references house(id) on delete cascade,
  item_id  uuid not null unique references house_item(id) on delete cascade,
  slots    smallint not null default 1 check (slots between 1 and 3),
  speed    numeric(3,2) not null default 1.00 check (speed between 0.5 and 3)
);

-- Sentimentos derivados (04 §15): gatilho é reavaliado no tick de ausência; o ícone é
-- animação local do cliente. Máx. 2 ativos por pet na cena (prioridade = intensidade×urgência).
create table feeling_def (
  id              text primary key,        -- 'hungry','scared','cold','lonely',... (~18, 04 §15.2)
  family          text not null check (family in ('vital','climate','social','health','mood')),
  trigger_sql     text not null,           -- expressão sobre vitais/LIF: 'satiety < 30'
  min_duration_s  integer not null default 600,   -- debounce: só aparece após 10 min contínuos
  priority        smallint not null,
  owner_only      boolean not null default false, -- estresse/saudade/dor não vazam em visita
  temper_mod      jsonb not null default '{}'::jsonb, -- {'medroso':{'threshold':-10}} — 03 §5
  content_version integer not null
);

-- Últimos eventos por pet (reconciliação de ausência + telemetria; não é estado quente)
create table pet_feeling_log (
  pet_id     uuid not null references pet(id) on delete cascade,
  feeling_id text not null references feeling_def(id),
  started_at timestamptz not null,
  ended_at   timestamptz,                 -- null = ainda ativo
  intensity  smallint check (intensity between 0 and 100),
  primary key (pet_id, feeling_id, started_at)
);
create index pet_feeling_active on pet_feeling_log (pet_id) where ended_at is null;

-- quintal: extensão da casa (decisão do criador — 2026-12-05). A casa tem 1 quintal;
-- o tamanho vem do template (casa_pequeno=8 tiles, medio=16, mansao=32 de largura).
create table yard (
  house_id     uuid primary key references house(id) on delete cascade,
  width        smallint not null check (width between 8 and 40),
  unlocked_at  timestamptz,                        -- null = ainda não descoberto pelo pet
  items        jsonb not null default '[]'::jsonb   -- cercas, brinquedos externos (mesmo validador)
);

-- Onde cada pet está AGORA: dentro | fora | dormindo (na cama). Persistido só quando muda;
-- a decisão é do cérebro do pet (03 §4), o jogador nunca move o pet à força.
create table pet_location (
  pet_id      uuid primary key references pet(id) on delete cascade,
  zone        text not null check (zone in ('inside','outside')),
  state       text not null default 'awake' check (state in ('awake','sleeping')),
  changed_at  timestamptz not null default now()
);
```

### 5.1 Casa, quintal e escolha do pet (decisão do criador — 2026-12-05)

- **Tiers de casa**: `casa_inicial` (2 camas, quintal 8), `casa_media` (4 camas, quintal 16),
  `mansao` (6–8 camas, quintal 32 + 2º cômodo). Upgrade é compra na loja (`kind='house'`,
  D14 — dinheiro real pode entrar aqui); move os `house_item` para o novo layout com o mesmo
  validador de tiles.
- **Slots são derivados de móveis, não colunas soltas**: camas = `bed` na casa; ovos
  comercializáveis = `incubator.slots`; comida = capacidade do `freezer`. Sem incubadora,
  o ovo só existe na fila (máx. 2, §10 de `04`) e **não pode ser anunciado** — a vitrine
  exige slot físico, o que amarra a economia P2P ao espaço da casa.
- **Dentro/fora é escolha do pet**: o LIF emite `want_outside` (curiosidade, energia, clima,
  dia/noite — §11 de `03`). O jogador só **observa** (toggle de câmera dentro↔janela↔quintal)
  ou abre a porta (ação `door_toggle`, custo zero). Se chover forte e o pet estiver fora, ele
  volta sozinho — visível na tela, nunca teleportado.
- **Quintal é cena local, sem tabela de estado por pet**: posição exata vive no snapshot do
  cérebro; o banco guarda só `zone`/`state` para resolver ausência ("ficou 3 dias sem voltar
  para comer" → estresse, não morte instantânea).

**Layout JSON** (o mesmo que o cliente envia e o servidor valida):

```json
{
  "version": 7,
  "theme": "sprout",
  "rooms": [{ "id": "sala", "x": 0, "y": 0, "w": 12, "h": 8 }],
  "items": [
    { "id": "0191…", "def": "bed_basic", "x": 3, "y": 4, "rot": 1 },
    { "id": "0192…", "def": "freezer_7", "x": 8, "y": 1, "rot": 0 }
  ]
}
```

Validador (servidor e cliente usam a **mesma** função, em C# e TS gerados do mesmo JSON):

1. Todo `def` existe na `content_version` do cliente/servidor.
2. `w×h` após rotação cabem no cômodo e não saem da grade.
3. Nenhum tile ocupado duas vezes (`house_tile`).
4. `count(kind='bed') <= house.max_beds`; `count(*) <= max_items`.
5. Porta e cama alcançáveis por BFS a partir da porta (pet não pode nascer preso).
6. Freezer/incubadora só podem existir se o item correspondente existe.
7. `layout_version` incrementa; conflito → 409 com o layout atual.
8. **Quintal** (§5.1): itens de quintal usam a mesma validação de tiles contra `yard.width`;
   a trilha porta→quintal nunca pode ser bloqueada por item (BFS extra até o portão) —
   senão o pet que escolheu ficar fora fica preso, violando "a escolha é do pet".

---

## 6. Amizade, encontros, ovos e escrow

```sql
create table friendship (
  pet_a              uuid not null references pet(id) on delete cascade,
  pet_b              uuid not null references pet(id) on delete cascade,
  score              smallint not null default 0 check (score between 0 and 100),
  kind               text not null default 'conhecido'
                     check (kind in ('conhecido','amizade','melhores','vinculo')),
  last_interaction_at timestamptz not null,
  primary key (pet_a, pet_b),
  check (pet_a < pet_b)
);

create table encounter (
  id         uuid primary key,
  pet_a      uuid not null references pet(id),
  pet_b      uuid not null references pet(id),
  context    text not null check (context in ('house','visit','park')),
  started_at timestamptz not null,
  ended_at   timestamptz,
  outcome    text,                          -- play | comfort | ignore | fight
  delta_a    smallint,
  delta_b    smallint
);

create table egg (
  id            uuid primary key,
  genome_id     uuid not null references genome(id),
  parent_a      uuid not null references pet(id),
  parent_b      uuid not null references pet(id),
  rarity        text not null,
  laid_at       timestamptz not null,
  hatch_at      timestamptz not null,
  owner_id      uuid not null references app_user(id),
  state         text not null default 'incubating'
                check (state in ('incubating','ready','listed','escrow',
                                 'hatched','expired')),
  incubator_id  uuid,
  escrow_until  timestamptz
);

-- Comercialização P2P de ovos (decisão do criador — 2026-12-05; regras em 04 §10.1).
-- `rarity` acima passa a ser preenchida **na eclosão** pelo servidor; enquanto o ovo
-- está à venda, a vitrine mostra apenas genealogia + casca procedural (nunca o resultado).
create table egg_listing (
  id           uuid primary key,
  egg_id       uuid not null unique references egg(id),
  seller_id    uuid not null references app_user(id),
  price        bigint not null check (price >= 120),   -- piso = custo de gestação (04 §10.1)
  fee_bp       integer not null default 1000,          -- taxa da casa: 10% em basis points
  created_at   timestamptz not null default now(),
  expires_at   timestamptz not null,                   -- anúncio expira em 7 dias
  state        text not null default 'open'
               check (state in ('open','sold','cancelled','expired'))
);

-- Backlog 04 §10.2 (rascunho, não aplicado ainda):
-- E3 leilões: egg_listing.kind in ('fixed','auction') + tabela egg_bid com anti-sniping;
-- E9 garantia: egg_sale.txn_partial_refund + janela hatch_health_window (48h);
-- E1 casca: shell_visual jsonb derivado do hash do genome (não armazenar — recomputável).
-- Regra de vitrine (04 §16): só listar ovo com incubator_slot_id NOT NULL — o slot físico
-- na casa do vendedor é pré-condição do anúncio (check no serviço, não no schema).
create index listing_open on egg_listing (price) where state = 'open';

create table egg_sale (
  id             uuid primary key,
  listing_id     uuid not null unique references egg_listing(id),
  buyer_id       uuid not null references app_user(id),
  txn_escrow     uuid not null references wallet_txn(id),  -- débito do comprador (hold)
  txn_settle     uuid,                                     -- crédito vendedor − taxa (ao chocar)
  txn_refund     uuid,                                     -- estorno (expirou/anulada)
  settled_at     timestamptz,
  check (buyer_id <> (select seller_id from egg_listing where id = listing_id))
);
```

**Escrow:** `egg.owner_id` nunca muda. O `incubator_rent` só controla quem usa o slot e
quem recebe a taxa; ao chocar/cancelar/expirar, o ovo volta para `owner_id` automaticamente
(nenhuma transferência de posse é necessária).

**Venda de ovo:** na compra, `txn_escrow` debita o comprador e segura o valor; `egg.state`
vai a `escrow` e `egg.owner_id` aponta ao comprador com `escrow_until`. Ao chocar,
`txn_settle` credita o vendedor menos a taxa (`system:house` → sink); se o ovo expirar ou a
transação for anulada por fraude, `txn_refund` estorna. Os três passos são transações ACID
separadas com `idempotency_key` própria — nenhum estado intermediário duplica moeda.
A liquidação grava também o rating do vendedor (ovo chocou saudável? filhote abandonado?).

```sql
create table incubator_rent (
  id           uuid primary key,
  incubator_id uuid not null references incubator(id),
  egg_id       uuid not null unique references egg(id),
  owner_id     uuid not null,               -- dono da incubadora (recebe)
  renter_id    uuid not null,               -- dono do ovo (paga)
  fee          bigint not null check (fee >= 0),
  started_at   timestamptz not null,
  ends_at      timestamptz not null,
  state        text not null default 'active'
               check (state in ('active','hatched','cancelled','expired')),
  check (owner_id <> renter_id)
);
```

**Escrow de incubadora:** `egg.owner_id` nunca muda por causa de aluguel. O `incubator_rent`
só controla quem usa o slot e quem recebe a taxa; ao chocar/cancelar/expirar, o ovo volta
para `owner_id` automaticamente (nenhuma transferência de posse é necessária). A venda P2P
(`egg_sale`) é a única via que muda `owner_id`, sempre atrás do estado `escrow`.

---

## 7. Carteira e ledger

```sql
create table wallet (
  user_id    uuid primary key references app_user(id) on delete cascade,
  balance    bigint not null default 0 check (balance >= 0),
  version    integer not null default 0,
  updated_at timestamptz not null default now()
);

create table wallet_txn (
  id              uuid primary key,
  kind            text not null,            -- faucet | purchase | refund | rent | tax | egg_sale
  idempotency_key text not null unique,
  status          text not null default 'posted'
                  check (status in ('posted','reversed')),
  metadata        jsonb not null default '{}'::jsonb,
  created_at      timestamptz not null default now()
);

create table ledger_entry (
  id            bigserial primary key,
  txn_id        uuid not null references wallet_txn(id) on delete cascade,
  account       text not null,              -- 'user:<uuid>' | 'system:faucet' | ...
  delta         bigint not null,
  balance_after bigint,                     -- só para contas de usuário
  reason        text not null,
  ref_type      text,
  ref_id        uuid,
  created_at    timestamptz not null default now()
);
create index ledger_account on ledger_entry (account, created_at desc);
create index ledger_txn on ledger_entry (txn_id);
```

**Dupla entrada:** em toda transação, `sum(delta) = 0` entre a conta do jogador e uma conta
`system:*`. O saldo de `wallet` é cache do ledger; o `ledger-recon` diário compara os dois e
alerta se divergir.

```sql
-- exemplo: compra de comida por 25 moedas
begin;
insert into wallet_txn (id, kind, idempotency_key, metadata)
values ($txn, 'purchase', 'buy:food:peixe:' || $client_id, '{"food":"peixe"}'::jsonb);

insert into ledger_entry (txn_id, account, delta, balance_after, reason) values
  ($txn, 'user:' || $uid, -25, 975, 'food_purchase'),
  ($txn, 'system:shop',   25, null, 'food_purchase');

update wallet set balance = balance - 25, version = version + 1, updated_at = now()
where user_id = $uid and balance >= 25;
-- se 0 linhas: rollback e 422 saldo insuficiente
commit;
```

**Idempotência:** `idempotency_key` único. O cliente reenvia a mesma chave em retry; o
servidor devolve o `wallet_txn` existente sem debitar de novo.

---

## 8. Clima, notificações e memorial

```sql
create table weather_cache (
  cell       text primary key,              -- geohash-5 (~4,9 km)
  payload    jsonb not null,                -- temp, chuva, vento, condição
  fetched_at timestamptz not null,
  expires_at timestamptz not null
);

create table notification (
  id           uuid primary key,
  user_id      uuid not null references app_user(id) on delete cascade,
  kind         text not null,
  scheduled_at timestamptz not null,
  sent_at      timestamptz,
  payload      jsonb not null default '{}'::jsonb,
  dedupe_key   text not null,
  unique (user_id, dedupe_key)
);

create table memorial (
  pet_id     uuid primary key references pet(id),
  user_id    uuid not null references app_user(id) on delete cascade,
  epitaph    text,
  cause      text,                    -- espelho de pet.death_cause no momento do óbito (04 §8.2); 'passagem' p/ sênior voluntário
  cause_line text,                    -- frase traduzida exibida no memorial ("partiu numa noite fria no quintal")
  traits     jsonb,
  created_at timestamptz not null default now()
);

-- Guardião ativo do pet (pausa a janela de despedida; tipos em 04 §8.4)
create table death_guardian (
  id         uuid primary key,
  pet_id     uuid not null references pet(id) on delete cascade,
  type       text not null,           -- sitter | visita_solidaria | ninho_albergue
  granted_by uuid references app_user(id),   -- amigo que cuidou (null se pago/sistema)
  starts_at  timestamptz not null default now(),
  expires_at timestamptz not null,
  check (type in ('sitter','visita_solidaria','ninho_albergue')),
  check (expires_at > starts_at)
);
create index on death_guardian (pet_id, expires_at desc);

-- Doenças (04 §8.7). Uma linha por episódio; doença ativa = resolved_at is null.
create table pet_illness (
  id           uuid primary key,
  pet_id       uuid not null references pet(id) on delete cascade,
  illness_id   text not null,               -- FK lógica p/ content.illness_def (04 §8.7.1)
  stage        text not null default 'prodromica'
               check (stage in ('prodromica','ativa','grave','resolvida')),
  source_pet   uuid references pet(id),     -- rastreamento "pegou de X" (04 §8.7.2); nunca dono
  dreno_hp     numeric(4,2) not null default 0,   -- snapshot do def no início (balanceamento auditável)
  started_at   timestamptz not null default now(),
  treated_at   timestamptz,                 -- primeira cura/receita aplicada
  resolved_at  timestamptz,
  led_to_death boolean not null default false    -- marca a causa `doenca` (04 §8.2)
);
create index illness_active on pet_illness (pet_id) where resolved_at is null;
create index illness_source on pet_illness (source_pet) where source_pet is not null;

-- Definição versionada (fonte única como foods.json; cliente e servidor leem igual)
create table illness_def (
  id             text primary key,          -- indigestao | resfriado | pulgas | ...
  name_key       text not null,             -- l10n (D17)
  drain_per_h    numeric(4,2) not null,
  prodromic_h    numeric(5,1) not null,     -- fase de aviso antes do dreno (6–12h)
  transmissible  boolean not null default false,
  vector         text check (vector in ('contato','gotricula','superficie','incubadora','nenhum')),
  contagious_h   numeric(6,1),              -- janela contagiosa desde o sintoma
  curable_home   boolean not null default true,  -- rota gratuita lenta deve SEMPRE existir (04 §8.7.3)
  symptom_icon   text not null,             -- sprite/animação do sintoma visual (04 §15)
  content_version integer not null references content_version(version)
);

-- Parque Nacional (registro + encontros; salas em tempo real vivem no Colyseus, não aqui)
create table park (
  id         uuid primary key,
  name       text not null,
  biome      text not null,               -- cerrado|mata_atlantica|caatinga|pantanal|amazonia|pampa|restinga...
  polygon    geometry not null,           -- PostGIS: área do parque
  cell       text not null,               -- geohash-5 da sede (05 §6: nunca a trilha)
  shard_id   text not null                -- instância responsável (01 §9.5)
);

create table park_visit (
  id         uuid primary key,
  user_id    uuid not null references app_user(id) on delete cascade,
  park_id    uuid not null references park(id),
  checked_in timestamptz not null,        -- após as 3 provas de 05 §6
  checked_out timestamptz,
  expires_at timestamptz not null         -- retenção 30 dias (05 tabela LGPD)
);

create table park_encounter (
  id          uuid primary key,
  park_id     uuid not null references park(id),
  pet_a       uuid not null references pet(id),
  pet_b       uuid not null references pet(id),
  minutes     int not null check (minutes between 1 and 240),
  familiarity int not null,               -- delta aplicado à amizade (04 §24.2)
  occurred_at timestamptz not null default now(),
  unique (park_id, pet_a, pet_b, occurred_at)  -- dedupe por janela de encontro
);
```

---

## 9. Conteúdo, flags e auditoria

```sql
create table content_version (
  version     integer primary key,
  manifest    jsonb not null,
  published_at timestamptz not null default now()
);

create table feature_flag (
  key         text primary key,
  value       jsonb not null,
  rollout_pct smallint not null default 100 check (rollout_pct between 0 and 100),
  updated_at  timestamptz not null default now()
);

create table admin_audit (
  id         bigserial primary key,
  actor      text not null,
  action     text not null,
  target_id  uuid,
  payload    jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);
```

---

## 10. Índices, retenção e manutenção

| Dado | Retenção | Observação |
|---|---|---|
| `brain_snapshot` (blobs) | último + 1/dia por 30 dias | GC diário no R2 |
| `pet_event` | 12 meses | Agregados por dia em `analytics_event_daily` |
| `ledger_entry` | **permanente** | Obrigação contábil/fiscal |
| `food_instance` consumida | 90 dias | Depois vira agregado |
| `encounter` | 90 dias | Anonimizar `pet_id`? não: são ids internos |
| `weather_cache` | sobrescrito | TTL 3 h |
| `consent` | enquanto a conta existir + 5 anos (prova) | Revogação mantém histórico |
| Conta deletada | 30 dias de carência | Depois anonimiza `app_user`, apaga device/session |

**Migrações:** expand/contract (adicionar coluna nullable → backfill → not null → dropar
antiga). Nunca rodar `DROP` no mesmo deploy que remove o código. Backup `pg_dump` antes de
cada migração em produção; teste de restore mensal.

**Partitioning futuro:** `ledger_entry` e `pet_event` por mês quando passarem de ~50 M
linhas. Não fazer antes.

---

## 11. Consultas que definem o jogo

```sql
-- 1) estado do pet com cama e casa (uma ida ao banco)
select p.*, b.id as bed, h.layout
from pet p
left join bed b on b.pet_id = p.id
left join house h on h.id = p.house_id
where p.id = $1;

-- 2) fome "ao vivo" sem simular (para ranking/tela de amigos)
select id, hunger - (extract(epoch from now() - resolved_through)/3600 * 3.33) as hunger_now
from pet where owner_id = $1;

-- 3) ovos prontos para chocar
select e.* from egg e
where e.owner_id = $1 and e.state = 'incubating' and e.hatch_at <= now();

-- 4) saldo conferido contra o ledger
select w.user_id, w.balance, coalesce(sum(l.delta),0) as ledger_sum
from wallet w left join ledger_entry l on l.account = 'user:' || w.user_id
group by w.user_id, w.balance
having w.balance <> coalesce(sum(l.delta),0);
```
