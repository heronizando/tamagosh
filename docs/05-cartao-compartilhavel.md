# 05 — Cartão compartilhável (v1.2 P0.6)

Versão 1.0 · 2026-12-07. ~1 semana de trabalho, reusa o PixelSpriteAssembler e a lógica de
contact sheet do forge/Unity (docs 10/11). Entra no **P3** (06 §P3): em beta fechado não há
plateia, então compartilhar antes é esforço morto.

## Por que esta feature existe

06 §5.4 declara que o modelo de negócio só fecha com conversão 0,8–1,2% **+ aquisição
orgânica barata**, mas nenhum doc definia o que produz essa aquisição. O cartão é esse elo:
palco do cosmético e do pet único sem social em tempo real (guardrail "solo antes de
social" permanece intacto — é assíncrono, um-arquivo, sem servidor novo).

## Especificação

- **Formato:** PNG 1080×1350 (4:5 — recorte seguro em feed/story), fundo = bioma/clima
  atual da casa (reuso do tileset + gradiente dia/noite; nada de render offscreen novo).
- **Conteúdo:** sprite pose idle atual (com partículas de raridade D4½ se aplicável), nome,
  linhagem resumida ("filho de X × Y · 3ª geração"), raridade **após chocar** (nunca antes —
  regra 04 §10.2), idade em dias, selo Mirim + QR/shortlink opcional (desligável em
  configurações por LGPD/perfil — o link identifica conta? Não: deep link genérico de loja).
- **Zero dados pessoais:** sem avatar do dono, sem nick, sem localização. Revisar contra
  05-seguranca PRIVACY.md antes do launch.
- **Pipeline:** `RenderTexture` na mesma cena → `ReadPixels` → encode PNG em thread de
  background → `AndroidNativeShare`. Nunca bloquear a main thread (regra de cold start
  01 §3.5 vale também aqui).
- **Privacidade:** opt-in por geração (primeira vez pergunta); pets com memorial aparecem no
  cartão só com confirmação explícita.

## Aceite

1. Geração < 1 s em Moto G 2022 (p95);
2. Legível a 360 px de largura (teste em thumbnail do WhatsApp);
3. Compartilhável em ≥ 3 apps (WhatsApp, Instagram, X) via share sheet nativo;
4. Métrica de produto: ≥ 5% dos ativos geram/compartilham na 1ª semana pós-launch; painel
   ao lado do funil de legibilidade (04 §18.2).

## Riscos

- Moderação: cartão pode vazar nome ofensivo de pet → filtro de profanidade roda ANTES de
  compor o PNG (04 §22.1); nome barrado aparece como apelido sugerido no cartão.
- ASO canibalizado: shortlink/QR só para a página da loja; medir CTR antes de investir em
  convites com recompensa (isso seria referral — fora de escopo v1).
