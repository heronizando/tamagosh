# 06a — Analytics: taxonomia de eventos e painel mínimo (revisão de consistência 2026-12-07)

**Status:** decisão do criador — 2026-12-07. Este arquivo existia antes como `docs/05-analytics`
citado por `docs/03-ftue.md` §4; foi renomeado porque `docs/05-*` já pertence ao cartão
compartilhável (v1.2 P0.6). Numeração de `docs/` é sequencial e independente da raiz.

## 1. Funil canônico (FTUE → retenção → receita)

| Evento | Propriedades mínimas | Dono |
|---|---|---|
| `egg_claimed` | source, ts_servidor | FTUE F1 |
| `hatch_completed` | genome_hash (sem seed crua), duração do ritual | FTUE F2 |
| `pet_named` | chars_len, passou_filtro (bool) | FTUE F3 — **beat de dotação** |
| `first_feed` | comida_id, Δt desde pet_named | FTUE F4 — meta hatch→name→feed < 3 min |
| `sensor_superpower_granted` | sensor, opt_in_positivo (bool) | FTUE F5 (nunca pedir antes de valor — docs/03 §6) |
| `notifications_optin_shown` / `_granted` | beat_id (F6) | 08 §7 |
| `d1_return` / `d7_return` / `d30_return` | streak_dias | gate D7 ≥ 25% (D1) |
| `purchase` | sku, moeda_virtual vs real, valor | D14 (conversão 0,8–1,2%) |
| `card_shared` | plataforma destino (se visível) | docs/05-cartao-compartilhavel (meta ≥5% semana 1) |

## 2. Métrica de legibilidade (tese central nº 1, operacionalizada)

Par canônico definido em **04 §18.2**: `pet_expressed_need{tipo}` → `player_responded{tipo, latencia_s}`.

- **Proxy de legibilidade** = % de necessidades expressas atendidas em ≤ 30 s. Meta: ≥ 75%.
- Complemento: `director_expressed{expressao, latencia_ms}` — latência > 2 s é bug P1 (docs/02 §2).
- Se a taxa cair sem mudança de conteúdo, o problema é **expressão/diretor**, não cérebro (não portar neurônios para "consertar").

## 3. Painel mínimo (PostHog no beta; migrável)

1. Funil FTUE com conversão por tela (F0→F6) e tempo mediano até `first_feed`.
2. Retenção D1/D7/D30 por coorte de versão do app.
3. Legibilidade (§2) por tipo de necessidade (fome, sono, brincar, afeto).
4. Economia: saldo p50/p90 por dia, faucet/sink ratio (04 §12.0).
5. Notificações: opt-in rate, taxa de abertura, desinstalação pós-push (08 §7).
6. Performance: fps efetivo por tier de frame rate (01 §3.5), cold start p95 (< 1,5 s), mAh/sessão amostral.

## 4. Regras de privacidade (LGPD desde o dia 1)

- Eventos são **agregados pseudonimizados**: nunca genoma bruto, coordenadas GPS reais, identificadores de terceiros ou texto de nomes alheios.
- `genome_hash` = hash salgado por conta, irreversível, usado só para joins internos.
- Kill-switch de telemetria no cliente respeita export/delete (art. 18 LGPD); coerência obrigatória com PRIVACY.md e Play Data Safety (05 §11, 06 P3).
- TTL de eventos brutos: 180 dias; depois, apenas agregados.

## 5. Gate de rollback

Qualquer regressão ≥ 10 p.p. em legibilidade (§2) ou ≥ 20% relativa em D7 entre versões congela o rollout e abre incidente P0 — métricas mandam, opinião não (04 §18.1).
