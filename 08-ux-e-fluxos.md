# 08 — UX, Telas e Fluxos

**Relação com o `hud.md`:** aquele documento define **medidas** (canvas 1280×720, moldura,
top strip de 96 u, visor, drawers). Este define **jornada, hierarquia e estados**. Onde
houver conflito de número, vale o `hud.md`; onde houver conflito de fluxo, vale este.

---

## 1. Princípios

1. **O pet nunca sai da tela.** Cuidar é tocar no bicho, não navegar em menu.
2. **Dois toques para o essencial:** carinho, comida, dormir. O resto é opcional.
3. **Nada de tela vermelha de culpa.** Fome e tristeza são expressas pelo pet, não por alerta.
4. **Uma mão, em pé, no ônibus.** Ações principais na metade inferior; nada de precisão.
5. **O jogo funciona sem permissão.** Sensor negado = canal desligado, não bloqueio.

---

## 2. Anatomia (herdada do `hud.md`)

```text
+--------------------------------------------------------------+
| TOP STRIP (96 u)   nome · estágio · humor · moedas · ajustes  |
+--------------------------------------------------------------+
|                                                              |
|                    VISOR DO MUNDO (câmera)                   |
|              pet, casa, partículas, balão de humor           |
|                                                              |
+--------------------------------------------------------------+
| BOTTOM BAR  [Carinho] [Comida] [Brincar] [Dormir] [Casa] ... |
+--------------------------------------------------------------+
```

- **Top strip:** informação, nunca ação destrutiva. Toque no nome abre o perfil.
- **Visor:** ocupa o centro; HUD não invade a área de caminhada (erro do protótipo atual).
- **Bottom bar:** 4–6 ações contextuais; muda com o estado (dormindo → "acordar").
- **Drawers:** freezer, dieta e casa sobem da base e fecham com um toque fora.
- **Safe area:** notch/cutout respeitados; nunca colocar botão sob o gesto do sistema.

---

## 3. Mapa de telas

| Tela | Acesso | Conteúdo | Princípio |
|---|---|---|---|
| **Pet (home)** | app abre | pet, humor, ações | 90% do tempo aqui |
| **Perfil** | toque no nome | estágio, 3 camadas, eixos, genealogia, memorial | leitura, sem edição; renomear (filtro de conteúdo, 04 §22.1) é a única ação editável aqui |
| **Casa / Editar** | botão Casa | grade, móveis, troca de tema | modo explícito, com "concluir" |
| **Alimentar** | botão Comida | freezer (7), catálogo, câmera | 3 abas, sem scroll infinito |
| **Dieta** | perfil | pontos por categoria, físico | transparência |
| **Social** (P4) | top strip | amigos, visitas, ovos (vitrine com árvore de 3 gerações + "anunciar ovo" / "comprar") | assíncrono; escrow invisível ao usuário |
| **Loja** | top strip | cosméticos, casas, QoL | preço sempre visível |
| **Ajustes** | top strip | som, idioma, sensores, privacidade, conta | LGPD de 1 toque |
| **Memorial** | perfil | pet falecido, histórico | sem CTA de compra |

Sem tab bar de 5 ícones: o jogo é uma tela só com drawers. Menos menu, mais bicho.

---

## 4. Onboarding (primeiros 5 minutos)

**Spec canônica tela a tela: `docs/03-ftue.md`** (plano v1.1, item 1 — meta hatch → name →
feed < 3 min; o ritual do nome é o momento mais barato de apego). Este quadro é o resumo:

| Passo | Tempo | O que acontece |
|---|---|---|
| 1 | 0–20 s | ovo choca; o jogador escolhe o nome (sugestão pronta) |
| 2 | 20–60 s | tutorial *in-place*: "toque no pet" → carinho → humor muda |
| 3 | 1–2 min | primeira fome: freezer já tem 3 comidas; "arraste para a boca" |
| 4 | 2–3 min | casa: cama e freezer já posicionados; breve "editar" opcional |
| 5 | 3–5 min | permissões *just-in-time*: luz (para dormir), passos (após primeira caminhada) |
| 6 | 5 min | missão diária aparece; notificação de retorno agendada |

- **Sem cadastro** para começar (guest). Conta só quando quiser backup/trocar de aparelho.
- **Sem tela de consentimento em massa**: cada sensor é pedido quando faz sentido, com
  explicação de uma linha; recusar não bloqueia.
- **Sem cutscene longa**: no máximo 3s de choca + 1 diálogo.

---

## 5. Fluxos-chave

### 5.1 Alimentar pelo freezer

```text
[Comida] → drawer com 7 slots → toque no item → prévia (categoria, digestão)
        → "Dar" → animação de comer → barra de digestão no topo
```

### 5.2 Alimentar por foto

```text
[Comida] → aba Câmera → permissão (1ª vez) → foto → classificação on-device (~100 ms)
        → resultado: "Peixe grelhado (87%)" [Aceitar] [Trocar rótulo] [Cancelar]
        → guardar no freezer ou dar na hora
```

- Se a confiança < 60%: "Comida misteriosa" (cômico, sem bônus).
- A foto não é enviada; aviso curto: "a imagem fica no seu aparelho".
- Limite diário visível ("3 de 5 fotos hoje") — sem frustração surpresa.

### 5.3 Ovo: incubar, anunciar, comprar (backlog 04 §10.2)

```text
Incubar: [Ninho] → ovo pulsa + diário ("eco" do dia, dias restantes) → choca → nomeação
Analisar antes de criar: painel "custo deste ovo" (ração ≈ X, camas/dia = Y, cooldown restante)
Vender:  [Social → Meus ovos] → "anunciar" → card automático: casca procedural + pedigree
         (3 gerações, arquétipos) + rating do vendedor → preço (piso sugerido) → escrow invisível
Comprar: [vitrine] → toca no ovo → gira a casca (visual), lê a árvore → "comprar" →
         confirmação simples → notificação só quando chocar (sem spam de progresso)
```

- A casca procedural é o "unboxing honesto": dá personalidade sem prometer raridade (04 §11.2).
- Nunca mostrar percentual de raridade na vitrine; no máximo selos qualitativos da família
  ("linhagem Zen", "puxou o bisavô").
- Leilões (Fase 2): contagem visível + extensão anti-sniping com aviso "tempo extra!".

### 5.4 Editar a casa

```text
[Casa] → "Editar" → grade aparece → escolher móvel → arrastar → encaixe magnético
       → conflito em vermelho (sobreposição, porta bloqueada, cama > limite)
       → "Concluir" → validação → salvar (layout_version++)
```

- Undo de 5 passos; "cancelar" restaura o layout anterior.
- Item novo comprado entra no inventário da casa, não direto no chão.
- Visitante vê o layout, não edita.
- **Quintal** (02 §5.1): aba própria no editor ("Casa | Quintal"); o portão nunca pode ser
  bloqueado — o validador mostra o caminho porta→quintal em tracejado durante a edição.

### 5.4a Dentro/fora e câmera (decisão do criador — 2026-12-05)

O pet escolhe ficar dentro ou fora (cérebro decide, 03 §1); o jogador só assiste ou abre a
porta. UI mínima para não virar menu:

```text
[home] pet fora → badge sutil na moldura ("no quintal 🌙") + toque = desliza a cena p/ quintal
[home] pet dentro → cena padrão; deslizar p/ direita → janela/porta → quintal
[bottom bar] botão único [🏠/🌳] alterna dentro ↔ onde o pet está agora
```

Regras de UX:

- Nunca mover o pet à força; "chamar" vira ação `whistle` (empurra `want_outside`, não
  teleporta). Se ele estiver ocupado (comendo/dormindo), ignora com animação de "hã?".
- Dia/noite real (03 §3.0a) tinge a cena continuamente; ao abrir o app o jogador vê a hora
  que é de verdade lá fora — sem "acordar sempre às 9h".
- Clima visível dos dois lados: chuva dentro = som abafado + janela embaçada; fora = poças,
  pet volta sozinho se tempestade (momento fofo, nunca punição).
- Notificações citam o lugar: "ele ficou olhando a chuva da janela", não "status: -5 humor".

### 5.4b Ícones de sentimento (decisão do criador — 2026-12-05)

Catálogo e gatilhos em §15 de `04`; aqui só a camada de UX:

```text
pet ativo → máx. 2 ícones animados sobre a cabeça (fila por prioridade, fade 2 s)
toque no ícone → micro-card ("com frio · um cobertor ajuda") → CTA suave, nunca barra numérica
segurar no pet → drawer "como ele está" com os demais sentimentos + vitais
visita a casa alheia → só sentimentos owner_only=false (04 §15.1)
```

- **Regra de ouro:** o balão descreve, nunca cobra. "Com fome" leva ao botão Comida já na
  bottom bar; nenhum pop-up de alerta, nenhum contador regressivo.
- **Consistência com partículas:** sentimento forte (medo #8, apaixonado #15) pode emitir
  partícula ambiente breve (fagulha fria, coraçãozinhos), respeitando o teto visual de D4½
  (dossiê 11 §2.7) — nunca competir com as partículas de raridade.
- **Onboarding:** nos primeiros 3 dias, o primeiro aparecimento de cada família de ícone tem
  tooltip de 1 linha ("isso é tédio — ele quer o quintal"). Depois, silêncio: o jogador aprende.
- **Acessibilidade:** forma + movimento distintos por família (04 §15.1); alt-text no card;
  opção "tamanho grande" para os ícones (08 §8).

### 5.4c Doença na UI (revisão 2026-12-06 — regras em 04 §8.7)

```text
fase prodrômica → só o SINTOMA visual no sprite (nariz, penas arrepiadas), sem ícone nem push
ícone #11 Doente aparece quando vira fase ativa → micro-card "está gripado · sopa e sono ajudam"
drawer do pet → aba "diário de saúde": episódios passados, cura usada, origem ("pegou de X na visita")
doença grave (HP < 40 com doença ativa) → entra na prioridade Crítica da tabela §7 (1/dia, máx 1 total)
veterinário → mapa do parque/bairro, pin próprio; consulta mostra diagnóstico + receita (04 §8.7.3)
```

- Nunca mostrar nome clínico assustador nem barra de "progresso da doença" — só estado e dica
  acionável, coerente com a regra de ouro de §5.4b (descreve, não cobra).
- Se houver risco real de despedida por `doenca`, o fluxo é o mesmo de §5.7 (morte): chamado de
  socorro único, guardião remoto na notificação. A doença não cria caminho de pânico próprio.

---

### 5.5 Voltar depois de dias

```text
app abre → pet corre ou ignora (depende de humor) → balão "sentiu sua falta"
        → resumo: "3 dias fora · fome 42 · saúde 88 · amizade −3"
        → sugestões: dar comida, brincar, ver freezer
```

Nada de tela de "você negligenciou". O resumo é informativo e o pet expressa o resto.

### 5.6 Parque Nacional (Fase 5 — rascunho de fluxo, regras em 04 §24)

```text
mapa do parque (bioma real da região) → check-in (3 provas, 05 §6) → porta do parque
→ campo aberto com outros pets/jogadores → "soltar" habilitado só na zona segura
→ pet explora sozinho; bolhas de sentimento dos outros pets visíveis
→ encontro rende "relato": "Seu X brincou com o Y de alguém por 12 min"
→ sair: pet volta pro colo/casa; nunca punição por desconexão
```

- Sem chat livre: aceno, petisco e frase pronta (~30/idioma). Nada de texto digitado no parque.
- Sem recompensa por andar rápido/distância — notificação suave de atenção ao mundo real.
- Quem nega GPS ou está longe vê o "eco do parque" (versão assíncrona: o que aconteceu lá).

### 5.7 Morte

*(Reescrito em 2026-12-06 para casar com a máquina de estados de 04 §8 — o fluxo antigo
ia direto de "aviso" para despedida, sem os estados intermediários nem o resgate.)*

```text
crítico ("aninhado", ícone pulsante) → janela 12 h: jogador resolve a causa? ── sim → recuperação gradual
        │ não                                                            (voltas: 3 dias de "convalescença")
        ▼
despedida (porta aberta 24 h; push único "X precisa de você agora")
        ├─ guardião contratado/visita solidária → volta p/ crítico estável
        └─ expira ou jogador confirma → cena curta de despedida → memorial
             → opções: "plantar uma árvore" (cosmético grátis) · "ver linhagem" · "continuar"
```

- Sem "reviver por 99 moedas". O resgate só existe **antes** do óbito confirmado (guardião).
- Sem contagem regressiva na tela; o estado aparece como sentimento animado (§5.4b).
- Conta abandonada nunca gera morte: custódia após 60 dias (04 §8.5) — o retorno é "estiveram seguros".
- O memorial é permanente e exportável no JSON da conta; registra causa traduzida em frase.

---

## 6. Estados vazios e erros

| Estado | Mensagem | Ação |
|---|---|---|
| Sem sensor | "Este aparelho não tem este sensor" | canal desligado, resto funciona (v1: luz, bateria, acelerômetro, passos opt-in; barômetro/bússola cortados — 03 §3) |
| Permissão negada | "Sem localização, o parque fica indisponível" | link para ajustes |
| Offline | "Modo caseiro: o pet continua com você" | nada bloqueia |
| Freezer cheio | "O freezer está cheio (7/7)" | vender/descartar/comer |
| Sem cama | "Uma cama por pet" | comprar cama/casa |
| Ovo pronto sem vaga | "O ovo está esperando uma cama" | comprar/liberar; nunca morre |
| Servidor fora | "Sincronizando quando possível" | jogo local segue |

---

## 7. Notificações (superfície de produto — plano v1.1, item 6)

Notificação não é plumbing: é a voz do bicho fora do app e mede direto em reviews. Regra de
tom canônica: **"seu bicho sente sua falta" ≠ "você vai matar seu bicho"** — escada de copy
com **cuidado, nunca culpa**, coerente com a escada de negligência (04 §7a).

| Tipo | Quando | Limite | Copy (exemplo, tom) |
|---|---|---|---|
| Saudade | 24 h sem abrir | 1/dia | "[Nome] ficou olhando a porta hoje" |
| Fome | fome < 30 | 1/dia | "[Nome] ainda está com fome, quando puder" |
| Crítico | saúde < 40 | 1/dia (prioridade) | "[Nome] não está bem — dá uma olhada nele?" (sem palavra "morrer") |
| Doença ativa | ícone #11 há > 24 h sem melhora (04 §8.7) | 1 por episódio, tom de dica ("ele continua gripado") | |
| Ovo pronto | choca | 1 por evento | "O ovo se mexeu!" |
| Missão diária | horário escolhido | 1/dia | |
| Evento sazonal | início | 1/semana | |

- **Máximo 2/dia** (todas as categorias somadas), **quiet hours 22h–8h** configuráveis +
  respeito automático ao DND do sistema; fuso do jogador, não UTC.
- **Timing do `POST_NOTIFICATIONS` (Android 13+):** o pedido só aparece no beat F6 do FTUE
  (docs/03-ftue.md) ou após a primeira notificação local relevante — nunca no install, nunca
  antes de valor demonstrado. Recusar não altera nenhuma mecânica (a escada usa timestamp,
  não permissão — 04 §7a).
- Cap por janela deslizante: máx. 5/semana além de eventos de conta (ovo/memorial);
  dedupe por `notification.dedupe_key` (02 §8).
- Toda copy vem da tabela de localização (D17) e é testável sem build (JSON versionado).
- Push só para o que o jogador **não** pode ver offline; o resto é notificação local
  agendada no pause (D12). Métrica: opt-in rate ≥ 60% pós-FTUE; taxa de desinstalação na
  janela de 24 h após push crítico monitorada (proxy de "culpa demais").

---

## 8. Acessibilidade

- Toque mínimo **48 dp**; alvos nunca colados.
- Texto escalável 100–150% sem quebrar layout; fonte com bom contraste.
- Modo daltônico (3 paletas) + formas além de cor nos estados.
- "Reduzir movimento" (sem shake/partículas pesadas) e legendas para sons.
- Jogo inteiro com uma mão: ações na metade inferior; sem gestos de pinça obrigatórios.
- Sem timers em decisões; sem reflexo rápido.
- Leitor de tela: labels em todos os botões (uGUI + Accessibility plugin).

---

## 9. Ética de monetização na UI

| Permitido | Proibido |
|---|---|
| Preço claro antes do toque | moeda premium com valor ambíguo |
| Cosméticos e casas | loot box de raridade |
| "Passe" com conteúdo cosmético | energia/tempo de espera pago |
| Freezer maior, automação | "reviver" pet |
| Anúncio opcional por moeda | anúncio entre o carinho e o pet |

Regra de ouro: **nada que o jogador precise para não perder o pet pode ser comprado**.

---

## 10. Métricas de UX

| Métrica | Meta |
|---|---|
| Tempo até o primeiro carinho | < 30 s |
| Conclusão do onboarding (5 min) | > 85% |
| Sessão média | 4–8 min |
| Toques por sessão | 15–40 (não 200) |
| Abertura de notificação | > 12% |
| Erros de layout de casa | < 2% das edições |
| Reclamações de "não entendi" no suporte | < 3% dos usuários |
