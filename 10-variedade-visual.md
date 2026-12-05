# 10 — Variedade Visual dos Pets

**Pergunta:** o bicho cresce, tem perna, asa, orelha, marcas no corpo, olhos diferentes?
**Resposta curta:** hoje, **peças** variam (asa, orelha, chifre, cauda, cor); **corpo e rosto
não**. Não existe crescimento, perna, marca ou olho diferente. São ~21.600 combinações
nominais, mas **duas silhuetas base e um único rosto**.

---

## 1. O que o DNA tem × o que aparece na tela

| Campo do DNA | Valores | Vira sprite? | Como |
|---|---|---|---|
| `speciesName` | texto livre | **não** | só o nome na HUD |
| `archetype` | dragon, bird, quadruped, aquatic | **parcial** | 2 corpos (quad vs. não-quad); `bird` muda altura e cor do pé; `aquatic` não nada |
| `snout` | muzzle, beak, round | **sim** | 3 focinhos de 2–4 px |
| `headAddon` | horns, crest, foxEars, gills, crystal | **sim** | 5 adornos desenhados por retângulos |
| `wings` | none, bat, feathered | **sim** | 2 estilos de retângulo; sobem 2 px no frame alternado |
| `tail` | spiked, fan, bushy, fin | **sim** | 4 caudas de 3–5 px |
| `hover` | true/false | **quase não** | só **suprime os pés** em quadruped/aquatic |
| `fx` | fire, sparkles, bubbles, none | **não** | só o builder 3D morto usa |
| `rarity` | Comum…Lendário | **não** | só o rótulo `[Épico]` na HUD |
| `physique` | Equilibrado, Atlético, Fofinho | **2 px** | largura do corpo ±2 px |
| 5 cores hex | body, dark, light, accent, belly | **sim** | troca de paleta real |

**O que isso significa:** a "variedade" é uma **camada de adereços** sobre um corpo fixo de
32×32. O esqueleto visual é sempre o mesmo:

```text
        [chifre/orelha/crista]        <- 5 opções, 2–5 px
             +--------+
             | o    o |              <- SEMPRE 2×2 preto + 1 branco
             |   <>   |              <- 3 focinhos
             +--------+
            /          \
         [pé]          [pé]          <- pés, não pernas (2–3 px)
```

---

## 2. Cobertura dos exemplos que você citou

| O que você quer | Existe? | Observação |
|---|---|---|
| **Crescer** (filhote → adulto) | **Não** | o sprite é sempre 32×32; `LifeStage` é a string `"Adulto"` para sempre |
| **Pernas** | **Não** | só pés; não há fêmur, braço, pata articulada |
| **Asas** | **Sim, limitado** | 2 estilos (morcego/pena) como retângulos; sobem 2 px no frame alternado |
| **Orelhas** | **Sim** | `foxEars` (mais chifres, crista, brânquias, cristal) |
| **Marcas no corpo** | **Não** | nenhum campo de padrão/mancha/listra |
| **Olhos diferentes** | **Não** | todos os pets têm o mesmo olho 2×2 + brilho 1 px |
| **Corpo diferente** | **2 planos** | quadrúpede/aquático vs. dragão/ave; `aquatic` é um quadrúpede pintado |
| **Tamanho diferente** | **2 px** | `Fofinho` alarga 2 px; não há escala por idade |
| **Cores** | **Sim** | 5 paletas no gerador (ou hex arbitrário nos presets) |
| **Raridade visível** | **Não** | só texto; nenhum efeito, aura ou detalhe |

Na captura atual (`shot_pet_scale.png`) dá para ver exatamente isso: o vermelho tem chifres e
asas, o roxo tem orelhas e cauda — mas o corpo, a cara e os olhos são o mesmo molde.

---

## 3. Matemática da variedade (por que parece pouco)

| Medida | Hoje |
|---|---|
| Combinações nominais | 4 arquétipos × 3 focinhos × 5 adornos × 3 asas × 4 caudas × 2 hover × 3 físicos × 5 paletas ≈ **21.600** |
| Silhuetas realmente distintas | ~**600** (o corpo só tem 2 planos) |
| Rostos distintos | **1** |
| Estágios de vida | **1** |
| Frames de animação | 2 por direção + sono/treino estáticos |
| Hereditariedade | **0** (geração aleatória uniforme, sem pais) |

O número grande engana: 21.600 é o produto de adereços que ocupam 2–5 px sobre a mesma
silhueta. A percepção humana lê **silhueta + rosto + movimento** primeiro; é aí que a
variedade precisa existir.

---

## 4. O que seria preciso para ter variedade de verdade

### 4.1 Gene → traço → camada

| Grupo | Valores sugeridos | Onde desenha |
|---|---|---|
| Plano de corpo | bípede, quadrúpede, ave, aquático, insetiforme | corpo base (por estágio/direção) |
| Proporção | cabeça grande, pernas longas, chunky | escala por parte |
| Locomoção | 2 pernas, 4 patas, 6 patas, nadadeiras, flutua | membros |
| Cabeça | redonda, alongada, angular | cabeça |
| Orelhas | nenhuma, redonda, pontuda, longa, barbatana, antena | socket da cabeça |
| Chifres | nenhum, curto, longo, curvo, cristal | socket da cabeça |
| Asas | nenhuma, morcego, pena, inseto, nadadeira | socket das costas |
| Cauda | nenhuma, curta, longa, peluda, leque, espinho, nadadeira | socket traseiro |
| Padrão | liso, pintas, listras, barriga, meias, máscara, gradiente | overlay do corpo |
| Olhos | redondo, fenda, sonolento, estrela, heterocromia | camada de rosto |
| Paleta | 8 paletas curadas de 5 cores | troca indexada |
| Acessório | lenço, coleira, óculos, chapéu | camada final |

### 4.2 Crescimento visível

Não é só escala: é **proporção**.

| Estágio | Escala | Proporção | Partes novas |
|---|---|---|---|
| Ovo | 0,6 | oval | casca, rachaduras |
| Filhote | 0,55 | cabeça 1,3×, pernas curtas, orelhas grandes | olhos grandes, cauda curta |
| Jovem | 0,8 | cabeça 1,15×, membros crescendo | padrão aparecendo |
| Adulto | 1,0 | base | asas/chifres completos |
| Sênior | 1,0 | postura curvada, 10% dessaturado | pelo grisalho, olhos sonolentos |

Escalar só o sprite inteiro (0,55 → 1,0) já resolve 60% da leitura de "cresceu". Mudar a
proporção cabeça/corpo resolve os outros 40%.

### 4.3 Montagem em camadas (ordem de desenho)

```text
cauda/asas (atrás) → membros traseiros → corpo → padrão → barriga
→ membros dianteiros → cabeça → orelhas/chifres → rosto (olhos/boca)
→ acessório
```

Cada camada tem **socket** (posição relativa ao corpo) e é desenhada nas 4 direções (3
desenhadas + espelho). 2–3 frames por animação: idle, andar, dormir, comer, brincar.

### 4.4 Disciplina de paleta

Nada de hex aleatório em gameplay: 8 paletas curadas × 5 swatches (body, dark, light, accent,
belly). Padrões usam `accent`; olhos usam 1–2 cores da paleta. Isso mantém a coesão que o
protótipo já tem.

### 4.5 Genética (liga com o dossiê)

- Cada traço é um **par de alelos** (dominante/recessivo), herdado dos pais.
- Mutação de 5% por traço, ±1 nível.
- Raridade **derivada** da combinação + diversidade da linhagem + cuidado — não sorteio
  uniforme (hoje todos os 4 rarities têm 25%).
- Nenhum traço comprável.

---

## 5. Quanto custa

| Entrega | Arte | Código | Resultado percebido |
|---|---|---|---|
| **MVP de variedade** | 40–60 frames | 3–5 dias | 3 olhos, 4 padrões, 2 planos de corpo, pernas, escala por estágio → **~10×** mais variado |
| **Sistema completo** | 300–400 frames | 2–3 semanas | 5 planos, 5 estágios, 20 peças, 8 paletas, genética → milhares de silhuetas |

O MVP cabe em **2 semanas** e é o que eu faria antes de qualquer genética: sem variedade
visual, a árvore genealógica não emociona.

---

## 6. Como validar (teste objetivo)

1. **Contact sheet:** 100 pets gerados, 4 direções, 4 estágios; nenhum par idêntico.
2. **Teste cego:** mostrar 20 pares e pedir "são o mesmo bicho?"; meta > 90% "diferentes".
3. **Leitura de estágio:** mostrar filhote e adulto a 50% de zoom; 9/10 pessoas devem dizer
   qual é qual.
4. **Rosto:** captura a 100%; olhos e padrão precisam ser legíveis em 32×32.
5. **Herança:** filho deve lembrar os pais em ≥ 3 traços, mas não ser clone.

---

## 7. O que fazer agora (ordem)

> **Status 2026-12-05:** a estética atual foi reprovada e o gerador procedural do dossiê 11
> virou a via principal de arte. A ordem abaixo foi reordenada para casar com a escada de
> qualidade D1–D6 do dossiê 11 §2.5: os itens 1–4 são entregues por **código** (renderizador
> paramétrico melhorado, sem artista), os itens 5+ ganham versão autoral quando o atlas ficar
> pronto. **Sim, dá para criar muitos bichos assim**: ~1,9 milhão de combinações nominais já
> no POC, com custo marginal zero por bicho (dossiê 11 §2.4).

1. **Acabar o renderizador (D1–D3 do dossiê 11):** contorno 1 px, luz fake-3D,
   supersampling, geometria curva e padrões como máscara de alpha — remove o visual
   "retângulos" antes de qualquer outra coisa.
2. **Camada de rosto (D4):** 3–6 estilos de olho + boca/sobrancelha por expressão; é o que
   faz o bicho "encantar".
3. **Adicionar estágio ao sprite** (`egg/baby/young/adult/senior`) e escala 0,55/0,8/1,0.
4. **Trocar pés por pernas** de 2 segmentos (quadrúpede e bípede) com rig em pivôs (D5), e
   **4 direções** (frente, costas, lado + espelho) para a virada lateral ao andar.
5. **Segundo plano de corpo** (bípede vs. quadrúpede) para não depender de adereço.
6. **Sockets** de orelha/chifre/asa/cauda (posição por corpo/estágio) — contrato único entre
   o desenho paramétrico e o futuro atlas autoral.
7. **Paleta indexada** em vez de hex livre.
8. Só então **genética e raridade** (dossiê 04 §11).

---

## 8. Decisões que precisam do criador

| # | Decisão | Impacto | Status (2026-12-05) |
|---|---|---|---|
| V1 | Base 16×16 ou 32×32? | 16×16 é mais rápido/barato; 32×32 permite mais detalhe (o atual) | **→ 64×64 renderizado** (supersampling 4× do POC); exibição ainda cabe em 32–48 px |
| V2 | Quantos planos de corpo no lançamento? | 3 é o mínimo para "espécies" diferentes | **→ 5+ pelo gerador** (bípede, quadrúpede, hexápode, octópode, ave, aquático) — dossiê 11 §1 |
| V3 | Crescimento só por escala ou por proporção? | proporção custa ~2× arte, entrega 5× leitura | **→ proporção paramétrica** (cabeça/membros escalados por parte); atlas de estágios depois |
| V4 | Marcas por máscara de cor ou por sprite dedicado? | máscara é barata e combina com paleta | **→ máscara** (D3 do dossiê 11 §2.5) |
| V5 | Acessórios entram no v1? | cosmético forte, mas +1 camada | adiado; gerador já cobre adornos genéticos |
| V6 | Dimorfismo sexual? | dobra a arte; só depois de validar retenção | adiado |

> **Resumo:** hoje o jogo tem **variação de adereços**, não **variedade de criaturas** — e a
> estética atual foi reprovada. A decisão do criador foi adotar o gerador procedural do
> dossiê 11 como via principal: com o renderizador melhorado (D1–D5), o jogo passa a ter
> **muitos bichos** (milhões de combinações, seed única por jogador) com custo marginal zero
> e sem depender de artista. Com isso, a sensação muda de "o mesmo bicho com chapéus
> diferentes" para "bichos diferentes", e o atlas autoral entra depois sobre o mesmo contrato
> de fenótipo.
