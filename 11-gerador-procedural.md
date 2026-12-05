# 11 — Gerador Procedural de Criaturas

**Pergunta:** dá para adicionar asas, orelhas, pernas/braços, 4 ou 8 patas, marcas e olhos
diferentes — com variedade grande e qualidade — sem ficar visivelmente bugado? Dá para ter
**muitos bichos** sem pagar por muitos desenhos?

**Resposta curta:** sim, mas o caminho não é sortear formas. É **rig de peças com sockets +
regras de encaixe + paleta quantizada + validação**. A prova de conceito está rodando:
`tools/creature_forge/forge.py` gera as imagens abaixo.

**Decisão do criador (2026-12-05):** a estética dos sprites atuais foi considerada fraca
("feinho") e o gerador procedural foi aprovado como via principal. O plano adotado é o
**híbrido do §2.9**: começar com **renderizador paramétrico melhorado** (zero dependência de
artista, ganho visual imediato) e migrar para **atlas autoral montado pelo mesmo gerador**
quando houver arte. A geração é por **seed única por jogador** — cada pet nasce "único".

**Decisão do criador (2026-12-05, complementos):** (a) **partículas procedurais por raridade**
aprovadas como camada D4½ (§2.7): estrelas, halos, faíscas e fumacinha leve, escalonadas pela
raridade e nunca compráveis; (b) **ovos comercializáveis** entre jogadores aprovados como
direção de monetização social (§2.8), com árvore genealógica pesando no temperamento herdado
(pais, avós, bisavós) — contrato de dados em `02-modelo-de-dados.md` §6 e regras em
`04-jogo-balanceamento.md` §10–§11.

![Folha com 24 criaturas geradas](assets/creature-forge-sheet.png)

![Cinco planos de corpo em detalhe 8×](assets/creature-forge-hero.png)

---

## 1. O que a prova de conceito já faz

| Recurso | Estado no POC |
|---|---|
| Planos de corpo | **5**: bípede, quadrúpede, hexápode, octópode, ave |
| Membros | bípede: 2 pernas + 2 braços; quadrúpede: 4 patas; hexápode: 6; octópode: 8 tentáculos |
| Asas | morcego, pena, inseto, nadadeira (com membrana, nervuras e garras) |
| Orelhas | pontuda, redonda, longa, barbatana, antena |
| Chifres | reto, curvo, cristal, carneiro |
| Caudas | tufo, leque, espinho, nadadeira, longa |
| Padrões | pintas, listras, barriga, meias, máscara, gradiente |
| Olhos | redondo, fenda, sonolento, brilho, heterocromia, grande |
| Paletas | 10 curadas, 6 tons cada |
| Crescimento | **ainda não** — o POC mostra o adulto; §5 define os estágios |
| Partículas por raridade | **aprovado como D4½ (§2.7)** — portar para o POC: halo/estrelas/faíscas/fumaça leve conforme raridade |
| Validação | bbox, pés no chão, ordem de camadas, sem overflow |

**Números:** 5 planos × 6 orelhas × 5 chifres × 5 asas × 6 caudas × 7 padrões × 6 olhos ×
10 paletas ≈ **1,9 milhão** de combinações nominais no POC; com 4 estágios, ~7,6 milhões.
Nem todas são boas — por isso existe o filtro de compatibilidade (`sanitize`) e a validação.

---

## 2. Como a qualidade foi obtida (a parte técnica)

O erro do protótipo era desenhar retângulos de 3 px sobre um corpo fixo. A v1 desta prova
fez exatamente isso e o resultado foi "fofo, mas bruto". A v3 mudou três coisas:

### 2.1 Supersampling 4× + quantização

```text
desenha em 256×256 (4×)  →  reduz para 64×64 (LANCZOS)
→  quantiza cada pixel para a paleta da criatura  →  contorno 1 px
```

Curvas, asas e elipses ficam suaves na alta; a redução + quantização devolve o pixel art
com contorno limpo. É o mesmo princípio de "pixel art HD" usado na arte do quintal.

### 2.2 Sockets e ordem de camadas

Cada peça tem âncora relativa ao corpo e uma ordem fixa:

```text
cauda/asas (atrás) → patas traseiras → corpo → padrão → barriga
→ patas dianteiras → braços → cabeça → orelhas → chifres → rosto
```

Isso elimina o bug clássico de "asa saindo do rosto" ou "perna na frente do tronco".

### 2.3 Regras de silhueta

- **1 px de contorno** em tudo, luz sempre do canto superior esquerdo.
- **3 tons**: base, sombra (arco inferior), luz (arco superior) + 1 brilho especular.
- **Paleta de 6 cores** por criatura; nada de hex aleatório.
- **Pés na linha do chão**; cabeça acima do tronco; cauda/asas dentro da tela.
- **Compatibilidade**: ave não recebe chifre; octópode não recebe cauda; hexápode usa antena.

O resultado não é "aleatório": é **montagem** de peças boas em posições válidas.

### 2.4 Por que isso responde "dá para criar MUITOS bichos?"

**Sim — e o custo marginal por bicho é zero.** A contagem não vem de desenhar mais sprites,
vem do produto de genes sobre um kit pequeno:

| Fonte de variedade | Multiplicador | Custo incremental |
|---|---|---|
| 5 planos de corpo (bípede, quadrúpede, hexápode, octópode, ave) + aquático | ×6 | 0 (mesmas regras) |
| 6 orelhas × 5 chifres × 5 asas × 6 caudas | ×900 | 0 (peças paramétricas) |
| 7 padrões × 6 olhos × 10 paletas | ×420 | 0 (máscaras/troca de cor) |
| Proporção contínua (`size`, cabeça, pernas ±15%) | ×∞ (percepção ~10²) | 0 (escala por parte) |
| 4–5 estágios de vida | ×5 | arte dos estágios depois |

Nominal: **~1,9 milhão** já no POC; com estágios, **~7,6 milhões**. Perceptível: dezenas de
milhares de silhuetas distintas. Cada jogador recebe uma **seed única** → o pet é
determinístico, reproduzível e "único" sem armazenar sprite algum (armazena-se só o genoma;
ver `02-modelo-de-dados.md`).

### 2.5 Escada de qualidade visual (por onde começar)

A pergunta "o gráfico é feinho, tem como melhorar sem artista?" tem resposta em degraus —
cada degrau é cumulativo e nenhum exige desenho manual:

| Degrau | O que muda | Esforço (código) | Ganho percebido |
|---|---|---|---|
| **D1 — Acabamento do renderizador** | contorno 1 px em tudo, luz fake-3D (sombra no arco inferior, luz no superior), antialiasing por supersampling 4× + LANCZOS, brilho especular nos olhos | 1–2 dias | ★★★☆ (tira o visual "retângulos") |
| **D2 — Geometria curva** | elipses/béziers no lugar de caixas: corpo, cabeça, asas membranáceas com nervuras, patas com 2 segmentos | 2–4 dias | ★★★★ |
| **D3 — Padrões como máscara** | pintas/listras/barriga/máscara recortadas pelo alpha do corpo, gradientes dithered | 2–3 dias | ★★★ |
| **D4 — Rosto expressivo** | 6 estilos de olho (redondo, fenda, sonolento, estrela, heterocromia, grande) + boca/sobrancelha por humor | 2–3 dias | ★★★★ (é o que "encanta") |
| **D4½ — Partículas por raridade** | estrelas, halo, faíscas, fumacinha leve e bolhas, escalonadas pela raridade (§2.7) | 1–2 dias | ★★★☆ (ler raridade sem texto) |
| **D5 — Rig de animação** | pernas giram em pivôs, asas batem 2 frames, cauda balança 3; 4 direções com espelho | 1 semana | ★★★★★ (vida ao bicho) |
| **D6 — Atlas autoral** | mesmas sockets/genes, peças desenhadas por humano/IA curada (§4.2) | semanas (arte) | máximo |

**Recomendação:** D1–D4 em ~1–2 semanas de código entregam "muitos bichos bonitinhos" sem
artista. D5 liga a locomotória lateral (frente/lado enquanto anda). D6 fica para quando houver
orçamento de arte — o gerador não muda, só a origem da peça.

### 2.7 Partículas procedurais por raridade (aprovado 2026-12-05)

Raridade precisa ser **lida visualmente**, não só no rótulo. A camada de VFX é derivada do
genoma (mesma seed), então é determinística, barata e não exige arte nova:

| Raridade | Efeito | Parâmetros | Orçamento |
|---|---|---|---|
| Comum | nenhum | — | 0 |
| Incomum | 1 partícula ambiente ocasional (bolha/faísca) | 1×/5–8 s, vida 1,5 s | ≤ 1 sprite |
| Raro | faíscas periódicas + brilho especular mais forte | 3–4 partículas, cadência 3 s | ≤ 4 sprites |
| Épico | faíscas contínuas leves + rastro ao andar | 6–8 partículas, emissão 12/s | ≤ 8 sprites |
| Lendário | **halo** (areola) lento + estrelas orbitando 2–3 | halo 1 sprite + 3 estrelas | ≤ 6 sprites |
| Mítico | halo + estrelas + fumacinha sutil na base | fumaça α ≤ 35%, 4 puff/min | ≤ 10 sprites |

**Regras anti-poluição (inegociáveis):**

1. **Nunca em pets de fundo**: só o pet ativo/foco recebe VFX completo; os demais a 2 Hz e
   sem VFX (regra já existente em `01-arquitetura.md` §6).
2. **Fumaça é enevoação, não coluna**: alpha ≤ 35%, sobe ≤ 12 px e some; nada de tapar a
   silhueta ou o rosto.
3. **Halo nunca cobre os olhos**: raio ≥ 1,4× a cabeça; se colidir, vira anel elíptico atrás.
4. **Paleta da partícula vem da paleta do pet** (accent/light) — nada de cor fora do kit.
5. **Respeito a acessibilidade**: toggle "reduzir movimento" desliga partículas e mantém só
   o halo estático; modo daltônico troca forma (estrela vs. círculo) em vez de só cor.
6. **Sem vantagem oculta**: VFX é 100% cosmético; nenhum efeito altera stats ou rolagens.

Implementação: no POC (`forge.py`) são camadas pintadas no mesmo canvas (para a contact sheet
mostrar); no Unity são `ParticleSystem` mínimos (1–2 emissores/pet, max 10 particles) +
sprite de halo, ativados por `genome.rarity`. O campo `fx` do DNA (fire/sparkles/bubbles)
escolhe o *tipo*; a raridade escolhe a *intensidade*. Custo: desprezível (< 1 ms/frame).

**Integração com casa/quintal e clima (decisão 2026-12-05 — 04 §16, 03 §3.0a):** as
partículas do pet convivem com partículas ambientais da cena, com prioridades fixas para não
virar poluição visual:

| Camada | Exemplos | Regra |
|---|---|---|
| Ambiente-clima | chuva, neve, neblina, folhas ao vento | só **fora de casa**; dentro = janela embaçada/som abafado, sem partículas sobre o pet |
| Ambiente-hora | vaga-lumes (noite), poeira iluminada (entardecer) | quintal à noite; máx. 6 sprites; desliga com "reduzir movimento" |
| Pet-raridade (§2.7) | faíscas, halo, estrelas, fumacinha | sempre visível, mas **some atrás do parallax interno** se o pet está dentro e a câmera está no quintal (nunca renderiza através de parede) |

Regra geral: em qualquer frame há **ou** clima ativo **ou** VFX de pet completo — durante
tempestade, os efeitos de raridade caem para metade da cadência (a tempestade é o espetáculo).
Orçamento total de partículas da cena: ≤ 40 sprites simultâneos no Moto G 2022.

### 2.8 Ovos comercializáveis × gerador (aprovado 2026-12-05)

O gerador fecha o ciclo econômico dos ovos: **ovo = genoma empacotado**, não sprite. Quem
compra um ovo recebe `{seed, dna_version, pais}` e o renderiza localmente — o vendedor não
transfere imagem nenhuma, e o comprador choca com o mesmo resultado determinístico. Isso dá à
loja de ovos três produtos naturais:

| Produto | O que é | Por que funciona com procedural |
|---|---|---|
| **Ovo de linhagem** | genoma filho de dois pets reais (genealogia visível na casca) | árvore genealógica vira vitrine: "filho de X, neto de Y" |
| **Ovo misterioso** | seed selada pelo servidor; fenótipo só revela ao chocar | rarity rolada no servidor na eclosão (`03-cerebro-sync.md`: cliente nunca sorteia raridade) |
| **Ovo de plano raro** | gerador restrito a um body plan/população (ex.: octópode abissal) | variedade é parâmetro do gerador, não item de arte |

Casca do ovo também é procedural: padrão/máscaras herdam 1–2 traços dominantes dos pais
(pintas da mãe, listra do pai), então **a vitrine mostra a genética antes de nascer**.

Limites que protegem o jogo (detalhados em `04-jogo-balanceamento.md` §10.1): sem venda de
raridade pronta, cooldowns mantidos, taxa da casa 10% via ledger, e o teto de camas continua
valendo para quem compra (não dá para virar "fazenda de ovos").

### 2.9 Caminhos escolhíveis (trade-offs)

| Opção | Variedade | Estética | Custo | Risco |
|---|---|---|---|---|
| **A — Renderizador paramétrico melhorado** (D1–D5) | total (seeds infinitas) | "pixel art HD" programática, boa mas não autoral | só código | estilo pode não encantar |
| **B — Atlas modular + gerador montando** (§4) | alta (produto das peças) | alta (traço humano consistente) | 4–6 semanas de artista | dependência de arte |
| **C — Sprites gerados por IA + curadoria** | média (lote fixo) | alta se bem dirigida | prompts + curadoria | inconsistência de estilo entre lotes |
| **Híbrido adotado** | A agora, B depois | crescente | faseado | baixo |

No híbrido, o contrato é o **fenótipo JSON** (§4.1): ele alimenta tanto o desenho paramétrico
(opção A) quanto a seleção de peças do atlas (opção B). Trocar de opção não toca genética,
dados nem gameplay.

---

## 3. O teto desta abordagem (honestidade)

As imagens acima são **programmer art bem-feita**, não arte final. As asas de morcego e as
penas ainda são geométricas; um artista faria membranas com dobras, penas com sobreposição
e clareza de leitura em 32 px.

**A boa notícia:** o gerador não precisa desenhar as peças. Em produção, ele **seleciona e
monta sprites autorais**. A arquitetura é a mesma; o que muda é a origem da peça:

| Hoje (POC) | Produção |
|---|---|
| asa desenhada por polígono | atlas de 8 asas desenhadas à mão, 4 direções |
| orelha por triângulo/elipse | atlas de 10 orelhas |
| corpo por elipse | 5 corpos × 4 estágios × 3 direções |
| paleta trocada por quantização | mesma, com swatches indexados |

Ou seja: **variedade vem do gerador; beleza vem do atlas**. Os dois se somam.

---

## 4. Arquitetura de produção

```text
GENOMA (alelos) ──► FENÓTIPO (traços) ──► SELEÇÃO DE PEÇAS ──► MONTAGEM ──► VALIDAÇÃO
      │                    │                     │                  │            │
  servidor            regras/raridade       atlas autoral      sockets      contato visual
```

### 4.1 Genoma → fenótipo

Cada traço é um par de alelos (dominante/recessivo). O filho herda dos pais com mutação de
5% por traço. O **fenótipo** é o que o atlas consulta:

```json
{
  "body": "quadruped", "stage": "young",
  "ears": "long", "horns": "none", "wings": "feather",
  "tail": "fan", "limbs": 4, "pattern": "spots",
  "eyes": "hetero", "palette": "moss", "size": 0.92
}
```

### 4.2 Atlas de peças (o que o artista entrega)

| Módulo | Peças | Frames (4 dir. × 2) | Observação |
|---|---|---|---|
| Corpos | 5 planos × 4 estágios | 40 | filhote com cabeça maior, pernas curtas |
| Cabeças | 5 planos × 3 formas | 30 | encaixe no pescoço |
| Orelhas | 10 | 60 | socket superior |
| Chifres | 8 | 48 | socket frontal |
| Asas | 8 | 96 | morcego, pena, inseto, nadadeira × 2 tamanhos |
| Caudas | 8 | 48 | socket traseiro, 3 quadros de balanço |
| Olhos | 6 | 24 | camada de rosto |
| Padrões | 8 máscaras | 8 | recortadas pelo corpo |
| **Total** | | **~350 frames** | 32×32 ou 48×48 por frame |

Com 350 frames, um pixel artist entrega em **4–6 semanas**; um júnior, 8–10.

> **Decisão de arte — lead time (2026-12-06, plano v1.1 Bloco 0.8):** a contratação do atlas
> deve acontecer **agora**, em paralelo aos blocos de código — é o único item do plano com
> lead time externo (~R$ 2–4k dentro do orçamento inicial, ou asset pack adaptado como
> fallback). Sem o atlas aprovado, os degraus D5/D6 da escada §2.5 ficam bloqueados e o port
> para Unity herda a estética reprovada. O gerador monta; a beleza vem do atlas. Contrato de
> entrega: sockets e ordem de camadas deste doc + fenótipo JSON estável (contrato A/B/C §2.9).

### 4.3 Crescimento (o que faltava no protótipo)

Não é escala: é **proporção**.

| Estágio | Escala | Cabeça | Pernas | Detalhes |
|---|---|---|---|---|
| Ovo | 0,60 | — | — | casca, rachaduras |
| Filhote | 0,55 | 1,30× | 0,70× | olhos grandes, asas pequenas, sem chifre |
| Jovem | 0,80 | 1,12× | 0,90× | padrão aparecendo, chifre curto |
| Adulto | 1,00 | 1,00× | 1,00× | completo |
| Sênior | 1,00 | 0,98× | 0,95× | 10% dessaturado, postura, olho sonolento |

O sprite do filhote **não** é o adulto reduzido: é um corpo menor com cabeça proporcionalmente
maior. Isso é o que faz o jogador sentir que o bicho cresceu.

### 4.4 Animação

- 2–3 frames por estado: idle (respira), andar (pernas alternam), dormir, comer, brincar.
- Asas: 2 frames de batida; cauda: 3 frames de balanço.
- 4 direções: frente, costas, lado + espelho.
- **Rig de transforms**, não frames por peça: pernas giram nos pivôs, asas abrem/fecham.
- Custo: 350 frames de atlas + 12 ossos por pet. Sem animação por vértice.

### 4.5 Unity

| Decisão | Escolha |
|---|---|
| Montagem | `GameObject` por peça + `SpriteRenderer`, ordenado por socket |
| Atlas | `SpriteAtlas` 2048×2048, point filter, sem compressão no editor; ASTC no build |
| Cache | `Dictionary<hash do fenótipo, rig>`; 1 rig por combinação, instâncias compartilham sprites |
| Determinismo | seed + versão do atlas + paleta; nunca `Random` em runtime |
| LOD | pet de fundo usa 1 frame e metade das peças |
| Custo | ~20 peças/pet, 4 pets = 80 draw calls; SRP Batcher derruba para ~10 |

---

## 5. Regras para **não** ficar bugado (checklist)

1. **Âncora fixa**: peça só existe em socket; nada de posição livre.
2. **Ordem de camada** definida por tipo, não por Y dinâmico.
3. **Máscara**: padrão nunca pinta fora do corpo; usa alpha mask.
4. **Contorno**: toda peça tem 1 px de outline; nenhuma peça "flutua" sem contorno.
5. **Chão**: pés sempre em `ground_y`; sombra elíptica no mesmo Y.
6. **Encaixe**: base da asa atrás do tronco; base da orelha atrás da cabeça.
7. **Paleta**: 6 cores por criatura; olhos e unhas usam a mesma paleta.
8. **Silhueta**: teste a 32 px; se não dá para dizer o plano de corpo, refazer.
9. **Regressão visual**: contact sheet de 100 seeds a cada mudança de atlas.
10. **Sem "quase":** peça que só funciona em um plano de corpo é removida do sorteio.

---

## 6. Variedade real × variedade nominal

| Nível | Contagem |
|---|---|
| Nominal (POC) | ~1,9 milhão |
| Com 4 estágios | ~7,6 milhões |
| Silhuetas perceptivelmente distintas | **dezenas de milhares** |
| Rostos distintos | 6 olhos × 8 padrões × 10 paletas = 480 |
| Criaturas idênticas em 100 sorteios | ~0 (colisão de seed é tratada por hash) |

O número grande não importa; o que importa é que **as combinações sorteadas sejam válidas**.
É para isso que existe o `sanitize` e o teste de contato.

---

## 7. Esforço e próximos passos

| Etapa | Tempo | Resultado |
|---|---|---|
| POC (feito) | 1 dia | validação da técnica e das imagens |
| **D1–D4: renderizador melhorado** (§2.5) | **1–2 semanas (só código)** | muitos bichos com estética "pixel art HD", sem artista |
| **D4½: partículas por raridade** (§2.7) | 1–2 dias | raridade legível sem texto; vitrine de ovos vendável |
| **D5: rig de animação + 4 direções** | 1 semana | virada lateral ao andar, batida de asa, balanço de cauda |
| Atlas de asas + orelhas + caudas (artista) | 2–3 semanas | qualidade "bonita" (opção B do §2.9) |
| Atlas de corpos + estágios | 2–3 semanas | crescimento visível |
| Integração Unity (sockets, cache, animação) | 2 semanas | runtime |
| Genética (alelos, herança, mutação) | 1–2 semanas | linhagem |
| **Total até o sistema completo** | **6–8 semanas** | variedade alta + qualidade |

**Ordem recomendada:** D1–D4 primeiro (destrava jogabilidade e teste de encantamento sem
esperar arte), depois asas no atlas (é o item mais visível), depois estágios, depois genética.
Sem asas boas, a variedade parece "chapéus diferentes".

---

## 8. Como rodar o POC

```powershell
python tools/creature_forge/forge.py --count 24 --cols 6 --scale 5 --seed 101 `
  --out tools/creature_forge/out/sheet.png
```

- `--plans biped,quadruped,octopod,avian` força planos.
- `--plan avian` gera só aves.
- Saída: PNG com fundo, sombra e legenda de traços.
- O script é offline e determinístico por seed; não depende de Unity.

**O que eu faria agora:** executar D1–D4 no renderizador (§2.5) para elevar a estética sem
esperar artista, portar o gerador para C# no Unity e só então contratar/autorar o atlas de
asas (opção B do §2.9). O POC serve como especificação viva: cada peça, socket e regra já está
implementado e pode ser traduzido para `ScriptableObject`.
