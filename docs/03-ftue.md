# docs/03 — FTUE: primeiros 5 minutos (plano v1.1, item 1)

**Status:** decisão do criador — 2026-12-06. Complementa `docs/01-core-loop.md` (o loop
momento a momento) e substitui o esboço de onboarding de `08` §4 como spec canônica tela a
tela. Em pet game, **D1 se decide nos primeiros 5 minutos** — este doc trata isso como
entrega de produto, não como "tutorial".

**Tese:** o momento mais barato de apego é **dar nome ao bicho**. Quem nomeia, cuida
(efeito de dotação). Todo o FTUE existe para chegar a esse momento em < 1 min e convertê-lo
em primeira ação de cuidado em < 3 min.

---

## 1. Meta única

```text
hatch → name → feed  <  3 minutos   (medido desde o primeiro frame tocável)
```

Sem cadastro, sem cutscene > 3 s, sem permissão antes de necessidade. O jogador nunca vê
"permissões": vê "superpoderes".

## 2. Roteiro tela a tela

| # | Tela / beat | Tempo | O que acontece | Regras |
|---|---|---|---|---|
| F0 | Splash + ovo na mão | 0–10 s | Ovo pixel com casca procedural (E1) pulsa levemente; tocar = rachadura | Sem botão "start"; o ovo **é** o botão. Nome interno do processo já é Mirim (`com.heronizando.mirim`, D15) |
| F1 | Choca | 10–25 s | 2–3 toques → nasce. Vocalização de nascimento gerada pela seed (3.3 do plano: voz por genoma) | Nunca mostrar stats/DNA aqui. Sprite do filhote no estágio 1 (escala 0,55, cabeça 1,3× — doc 10 §7) |
| F2 | **Dar nome** | 25–60 s | Pet olha para o dedo; campo de nome com sugestão pronta (gerada da seed, editável). Confirmar = ele reage ao nome (balança + som) | Máx. 16 chars; filtro de profanidade (04 §22); pular usa a sugestão — **nunca bloqueia**. A partir daqui todo texto do jogo usa o nome |
| F3 | Vínculo imediato | 1–1,5 min | BehaviorDirector dispara "cumprimenta o dono" (doc 02-behavior-director): aceno + háptica leve | Primeiro uso do contrato ≤ 2 s. Se o LIF estiver agitado, o diretor adia, não contradiz |
| F4 | Primeira comida | 1,5–3 min | Freezer inicial tem 3 comidas; arrastar para a boca, animação de comer, humor sobe, +2 moedas | Tutorial in-place (sem tooltips modais). É também o evento `first_feed` do funil (§4) |
| F5 | Superpoderes (opt-in) | 3–5 min | Cards sequenciais, um por vez: **Luz** ("ele sabe quando é noite pra você") · **Movimento** ("sente quando você o leva passeio") · **Passos** ("fica feliz quando você anda muito hoje"). Cada recusa = fallback neutro, zero punição | Age gate **antes** de qualquer coleta: declaração 13+ na primeira execução, antes do F0 terminar (LGPD art. 14; ver 05 §10.4). Nunca pedir permissão no install; só just-in-time aqui ou no contexto real (08 §4 mantém a regra) |
| F6 | Casa + gancho | 5 min | Câmera mostra a casa pequena (tier inicial, D24); missão diária visível; agendar notificação de retorno (copy do §6 de notificações) | Sitter/backup/conta NÃO aparecem no FTUE. Conta só quando o jogador quiser backup (guest-first) |

**Falha aceitável:** qualquer passo pode ser pulado por inatividade de 20 s (o diretor
assume e continua) — o FTUE nunca vira muro.

## 3. Anti-padrões (proibidos explicitamente)

- Pedir notificação/permissão no primeiro frame (Android 13+: `POST_NOTIFICATIONS` só no F6
  ou depois, nunca antes de valor demonstrado).
- Mostrar barras de fome/energia durante F0–F4 (HUD emocional aparece após o first_feed).
- Qualquer menção a morte/negligência no FTUE (a escada de §7a/§8 só existe fora dele).
- Cutscene > 3 s, tutorial modal, "arraste o dedo" genérico.

## 4. Telemetria do funil (amarra com 07 §8.7 e docs/06-analytics)

Eventos canônicos: `ftue_start` → `hatch` → `name_set` (flag `used_suggestion`) →
`first_feed` → `powerup_optin_{light,motion,steps}` → `ftue_complete`.

| Métrica | Meta |
|---|---|
| hatch → name | < 45 s (p50) |
| hatch → feed | < 3 min (p75) |
| Conclusão do FTUE | > 85% (meta já registrada em 08 §9) |
| Opt-in luz / movimento | ≥ 70% / ≥ 40% |
| D1 de quem concluiu vs. abandonou no F2 | diferença esperada ≥ 15 pp (valida a tese do nome) |

## 5. Casos extremos

- **App fechado no meio do FTUE:** ovo volta intacto (nada foi persistido até `name_set`;
  `name_set` grava guest save local imediatamente).
- **Instalação em aparelho fraco:** sem mudança de fluxo; diretor degrada partículas, não beats.
- **Reinstalação sem conta:** retorna ao F0 com aviso discreto "seu bicho antigo espera no
  servidor" + link de recuperação (nunca força login).

## 6. Implementação (Sprint B)

- Unity: `FTUEFlow.cs` (máquina de estados dos beats F0–F6, dados por ScriptableObject
  `ftue_v1.json` — versionável via content pipeline, 04 §25/`content-publish`).
- Backend: eventos caem no mesmo batch de analytics (05 §10.1); nenhum dado de sensor é
  coletado antes do opt-in correspondente.
- Localização: todos os strings via tabela de localização (D17), pt-BR canônico.
