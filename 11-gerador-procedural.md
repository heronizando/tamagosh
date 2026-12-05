# 11 — Gerador Procedural de Criaturas

**Pergunta:** dá para adicionar asas, orelhas, pernas/braços, 4 ou 8 patas, marcas e olhos
diferentes — com variedade grande e qualidade — sem ficar visivelmente bugado?

**Resposta curta:** sim, mas o caminho não é sortear formas. É **rig de peças com sockets +
regras de encaixe + paleta quantizada + validação**. A prova de conceito está rodando:
`tools/creature_forge/forge.py` gera as imagens abaixo.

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
| Atlas de asas + orelhas + caudas (artista) | 2–3 semanas | qualidade "bonita" |
| Atlas de corpos + estágios | 2–3 semanas | crescimento visível |
| Integração Unity (sockets, cache, animação) | 2 semanas | runtime |
| Genética (alelos, herança, mutação) | 1–2 semanas | linhagem |
| **Total até o sistema completo** | **6–8 semanas** | variedade alta + qualidade |

**Ordem recomendada:** asas primeiro (é o item mais visível), depois estágios, depois
genética. Sem asas boas, a variedade parece "chapéus diferentes".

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

**O que eu faria agora:** aprovar o estilo (64×64, paleta de 6 cores), contratar/autorar o
atlas de asas e portar o gerador para C# no Unity. O POC serve como especificação viva: cada
peça, socket e regra já está implementado e pode ser traduzido para `ScriptableObject`.
