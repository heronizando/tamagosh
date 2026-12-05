# 09 — Análise Técnica do Protótipo

**O que foi analisado:** leitura integral dos 14 scripts do projeto (~3.500 linhas, ≈2.900 de
runtime), a cena `TamagoshPreview.unity` (1,68 MB, 37 GameObjects), `ProjectSettings`,
`QualitySettings`, `Packages/manifest.json`, os assets de arte (dimensões reais dos PNG),
o `build.log` (618 KB) e o histórico Git (13 commits). **Não** executei o build; a análise é
estática, cruzada com o log de build existente.

**Data:** 2026-12-05 · **Repositório:** `D:\Projetos\ANDROID\tamagosh\TamagoshUnity`

---

## 1. Veredito

> **É um protótipo visual convincente e uma demonstração de pipeline — mas ainda não é um
> jogo.** A parte difícil (parecer um jogo) está resolvida; a parte chata (ser um jogo) não
> começou.

O projeto entrega, em ~22 horas de iteração, um pátio 2D com casa, dois pets animados em 4
direções, cérebro LIF simplificado, sensores com opt-in, HUD completa, grade de edição e
build Windows jogável. Isso é **acima da média** para um protótipo.

O que ele **não** tem: build Android, persistência, fome, saúde, idade, morte, save,
conteúdo (comida/item), economia, testes, e uma cena que sobreviva a um build. O "pet" é um
autômato visual: os números que parecem vitais (energia, tédio, social) drenam em minutos e
não são exibidos; o estágio de vida é a string `"Adulto"` para sempre.

### Nota por dimensão

| Dimensão | Nota | Por quê |
|---|---|---|
| Direção visual / arte | **B** | Paleta coesa, composição bonita; **mas** 4 densidades de pixel misturadas |
| Pipeline de produção | **B–** | Gerador de cena e sprites é engenhoso; é também o maior risco |
| Arquitetura de software | **D+** | Tudo em `Assembly-CSharp`, estado em campos, dependências circulares |
| Gameplay / sistemas | **D** | Sem fome, saúde, idade, morte, save; freezer e moedas infinitos |
| Prontidão mobile | **F** | UI de retrato em jogo paisagem, sem build Android, sem safe area |
| Performance | **C** | Funciona no desktop; GC por frame, vazamentos, render scale 0.8 |
| Testes / processo | **F** | 0 testes, 0 asmdef, 0 prefab, 0 CI; HEAD ≠ working tree |
| Documentação | **C–** | GDD e `hud.md` bons, mas divergem do código atual |

---

## 2. Como foi feito

### 2.1 Linha do tempo real (Git)

| Data/hora | Commit | O que entrou |
|---|---|---|
| 02/12 16:54 | `ec3bed3` | Preview Unity 6.3, cena 3D Toon |
| 03/12 06:49–07:25 | `745ce42` → `513f964` | Input System, migração para 2D pixel art, DNA modular |
| 03/12 09:21 | `c67d16f` | Zonas quintal/casa + grade RPG Maker |
| 03/12 12:47–13:18 | `acb3e2b` → `846f443` | Arte 16-bit nova, câmera ampla, Sprout Lands/Tilemap |
| 03/12 14:00–14:48 | `bf7173e` → `54230b4` | Interior de 2 cômodos, seletor de temas, câmera 18, colisões |

**13 commits em ~22 horas**, todos de um único autor, cada um reescrevendo a cena inteira
(um commit move 65.638 linhas de YAML). O padrão é claro: **iteração visual rápida, um
feature por commit, sem refatoração entre eles**.

### 2.2 O método: "tudo é código, quase nada é asset"

```text
[Editor] TamagoshSceneBuilder (622 linhas)
   ├─ cria câmera, volume, tilemaps, luz, casa, móveis
   ├─ recorta tiles 16×16 do Sprout Lands e grava PNGs
   ├─ desenha à mão (por código) cama/freezer/academia/incubadora
   ├─ instancia pets, HUD, grade, sensores
   └─ salva a cena inteira em TamagoshPreview.unity

[Build]  TamagoshBuild (30 linhas)
   └─ chama BuildPreviewScene() e compila Windows

[Runtime] HUD (508 linhas) constrói toda a uGUI por código
          PixelSpriteAssembler (349 linhas) desenha o pet pixel a pixel
          PetController anima, anda e reage ao brain
```

Consequências diretas desse método:

| Ganho | Custo |
|---|---|
| Iterar visual em minutos, sem arrastar prefab | A cena é **artefato de build**, sobrescrita a cada build |
| Paleta e arte centralizadas em código | Designer não consegue editar nada sem programar |
| Zero dependência de prefabs/asset store de UI | Sem `asmdef`, sem testes, sem injeção |
| Sprites do pet gerados de DNA | Toda troca de espécie aloca texturas novas (ver §6.9) |
| Build reprodutível *em tese* | **Na prática não é:** ver §5.5 |

### 2.3 Métricas objetivas

| Métrica | Valor |
|---|---|
| Scripts / linhas | 15 arquivos / ~3.500 linhas (2.900 runtime + 587 editor) |
| Cena | 1,68 MB, **37 GameObjects**, 0 prefabs |
| Build Windows | **101,5 MB** (`build.log`, linha 5930) |
| Arquivos versionados | 417 (188 binários/assets) |
| Testes / asmdef / CI | **0 / 0 / 0** |
| Arte externa | 3,17 MB (quintal) + 0,97 MB (interior) |
| Não commitado | **4,15 MB** (toda a arte nova + build script) |
| Commits | 13, em 22 h |

---

## 3. Arquitetura real

```text
TamagoshHUD ──────────────► Brain, PetController, HouseGridManager,
     │                       MobileSensorBridge, TilesetThemeSwitcher
     │                        (tudo via FindFirstObjectByType no Start)
     ▼
PetController ◄──────────► HouseGridManager
     │  (pet conhece a casa)   (casa conhece os pets)  ← dependência circular
     ▼
TamagoshBrain ◄── MobileSensorBridge
     ▲
PixelSpriteAssembler / CreatureDNA (estáticos)

Tudo no mesmo Assembly-CSharp.
Estado: campos públicos/privados em MonoBehaviour.
Persistência: nenhuma.
```

- **Sem camadas.** `Core`, `Brain`, `World`, `UI` são apenas pastas/namespaces; não há
  assemblies, interfaces ou contratos. Qualquer script pode chamar qualquer outro.
- **Sem modelo de dados.** Comida é uma classe aninhada em `TamagoshBrain`; item não existe;
  casa é um `Dictionary<Vector2Int, PlacedItem>`; não há ids, catálogo, ScriptableObject.
- **Sem autoridade única.** O brain guarda freezer, moedas e dieta; a casa guarda camas; o
  HUD lê e escreve nos dois; ninguém valida nada.
- **Ciclo de vida do app ignorado.** `OnApplicationPause`, `OnApplicationQuit`, save,
  `Application.targetFrameRate`: nenhum.

Esse desenho é aceitável para uma **demo de 1 dia**; é incompatível com o GDD (save,
servidor, genética, economia).

---

## 4. O que está genuinamente bom

1. **O gerador de cena** (622 linhas) é uma ferramenta poderosa: cria pátio, casa, tilemaps,
   recorta tiles, desenha móveis e monta a HUD em um comando. Para prototipagem, é ouro.
2. **O montador de sprites** (349 linhas) gera pets 32×32 com 4 direções, asas, cauda,
   chifres, sono e treino a partir de DNA — resultado visual coerente e fofo.
3. **A paleta única** (`Palette.cs`) evita o clichê de cores aleatórias; o conjunto
   verde/creme/rosa funciona.
4. **A HUD em código** resolve o problema de "UI que não existe" sem depender de prefabs;
   os drawers de freezer/sensores/edição são funcionais.
5. **O opt-in de sensores já existe** com disponibilidade real e liga/desliga individual —
   exatamente o requisito de transparência do GDD.
6. **O modo de edição de casa** já reserva porta e limite de camas, e valida sobreposição
   básica.
7. **O build funciona** e o log mostra sucesso, sem erros de compilação, em 101,5 MB.

---

## 5. Achados P0 — bloqueiam qualquer beta

### P0.1 Não existe build Android

O único build é `BuildTarget.StandaloneWindows64` (`TamagoshBuild.cs:21`). O projeto declara
`AndroidMinSdkVersion 25`, `AndroidTargetSdkVersion 0` (automático), bundle id de template
`com.UnityTechnologies...` (`ProjectSettings:172–175`) e nenhuma keystore/assinatura.
**Não há APK/AAB, não há teste em aparelho, não há CI.**

### P0.2 A UI é de retrato, o jogo é paisagem

`CanvasScaler.referenceResolution = 1080×1920`, `matchWidthOrHeight = 0.5`
(`TamagoshHUD.cs:79–80`) enquanto a câmera é ortográfica paisagem e
`defaultScreenOrientation: 4` permite retrato (`ProjectSettings:11`, `62–65`).

Efeito medido no próprio `hud.md` (§3): em 2400×1080 o texto de 18 unidades cai para
**~1,30 mm** — abaixo do mínimo legível. Em 1280×720, cai para ~1,1 mm. O `hud.md` recomenda
`1280×720`, `match = 1`; o código não segue.

### P0.3 Não há persistência

Fechar o app reseta tudo: pets, casa, moedas, dieta, humor. Não há SQLite, JSON, PlayerPrefs,
`OnApplicationPause` nem save. O GDD inteiro (idade, digestão, ausência, morte) depende de
estado persistido por timestamp.

### P0.4 O pet não tem fome, saúde, idade nem morte

`TamagoshBrain` expõe `Energy`, `SocialNeed`, `Boredom`, `Dopamine`, `Cortisol` — **não
existe `Hunger` nem `Health`**. `LifeStage` é inicializado `"Adulto"` e nunca muda
(`TamagoshBrain.cs:98`). Comer apenas soma `Energy` e pontos de dieta; não sacia nada. Não
há envelhecimento, doença, negligência, morte ou memorial.

Além disso, os "vitais" drenam em **minutos**, não horas:

```text
Boredom  +0,008/s  → cheio em ~2 min
Social   +0,006/s  → cheio em ~2,8 min
Energy   −0,003/s  → vazio em ~4,7 min
Digestão −0,08 h/s → 12 h de comida em 2,5 min  (HUD exibe "12h")
```

O comentário admite "escala de preview" (`TamagoshBrain.cs:255`), mas a HUD apresenta os
números como se fossem horas reais. É uma demo temporal, não uma simulação.

### P0.5 A cena é sobrescrita no build — e o HEAD não é o que está na tela

`TamagoshBuild.BuildWindows()` chama `TamagoshSceneBuilder.BuildPreviewScene()`
(`TamagoshBuild.cs:14`) antes de compilar. Ou seja: **toda edição manual da cena é destruída
a cada build**. O diff de um único commit chegou a 65 mil linhas de YAML.

Pior: o estado atual **não está no Git**. O `git status` mostra 5 arquivos modificados e
**4,15 MB não commitados**, incluindo:

- `Assets/Sprites/Exterior/` (3,17 MB — a arte do quintal que a cena usa)
- `Assets/Sprites/Interior/` (0,97 MB)
- `Assets/Editor/TamagoshBuild.cs` (o build script)
- `House_Body.png`, `House_Roof.png`, `Yard_GrassTile.asset`

O HEAD ainda tem **câmera 18, escala 0.75 e nenhuma referência à arte nova**. Um clone
limpo constrói uma versão **diferente e mais antiga**. Não há LFS, tag ou release: o build de
101,5 MB é irreprodutível fora desta máquina.

### P0.6 Freezer e moedas são infinitos

`FeedFromFreezer` lê `FreezerSlots[slot]`, mas **nunca remove o item** (`TamagoshBrain.cs:198–215`).
O mesmo peixe pode ser servido para sempre. `GiveCaress` dá **+3 moedas** e `TriggerWorkout`
**+5**, sem limite diário (`:186`, `:223`). O freezer começa com **4 itens** embora a UI diga
"7 slots" (`:121–128`).

### P0.7 Pipeline de pixel quebrado fora de 1080p

A câmera em `orthographicSize = 8` só fecha 1:1 com a arte de 67,5 px/unidade quando a tela
tem **1080 px de altura** (16 × 67,5). Em 720p a arte é reduzida em 0,67×; em 1440p,
ampliada em 1,33× — sempre com filtro Point e sem Pixel Perfect Camera. Some-se a isso
`m_RenderScale: 0.8` e `m_SupportsHDR: 1` no `Mobile_RPAsset` (`:26–30`): o pixel art é
renderizado a 80% e reescalado, ficando borrado/irregular. Não há `Application.targetFrameRate`
nem `vSyncCount` configurado (`QualitySettings` = 0): em mobile, frame rate solto = calor e
bateria.

---

## 6. Achados P1 — a dívida que vai doer

### 6.1 Quatro densidades de pixel no mesmo quadro

| Camada | PPU | Evidência |
|---|---|---|
| Arte do quintal | **67,5** | `TamagoshSceneBuilder.cs:183` |
| Arte do interior | **62,06** (1024/16,5) | `:308` |
| Tile de grama de preenchimento | **48** | `:199` |
| Móveis, tiles, pet | **16** | `:403`, `:438`, `PixelSpriteAssembler.cs:204` |

O pet tem 32 px a 16 PPU → 2 unidades; com escala 1,5 → 3 unidades → **202 px de altura**
em 1080p. Cada pixel do pet mede **4,2 px de tela**, enquanto o fundo tem 1 px = 1 px. O
resultado é uma colagem: o bicho e os móveis são "chunky" sobre um cenário de pixel fino.

Pior: o interior recebe `localScale = (1, 0.8, 1)` (`:325`), **achatando 20% na vertical** —
pixels retangulares, o pecado capital de pixel art.

### 6.2 Grade 1×1 para móveis 1×2/2×2, colisão circular e sem y-sort

- A cama é recortada 1×2 tiles e o freezer 1,25×1,625 unidades, mas a ocupação é **uma
  célula** (`HouseGridManager.cs:283–317`). Não existe footprint, rotação nem `2×1`/`2×2` do
  GDD.
- A colisão é um **círculo de raio 0,81** em volta do centro do sprite (`:143`, `:164`) —
  menor que o móvel. O pet atravessa parte do freezer/cama antes de parar.
- Os `BoxCollider2D`/`TilemapCollider2D` adicionados (`SceneBuilder:239`, `244`, `287`,
  `310`, `358`…) **não são usados** por nenhuma consulta física; a colisão real é a distância
  manual. Componentes decorativos que enganam quem for dar manutenção.
- Não há ordenação por Y: o pet tem `sortingOrder = 5` fixo (`PetController.cs:73`) e os
  móveis `1` (`HouseGridManager.cs:308`). O pet aparece **na frente** da cama mesmo quando
  está atrás dela.
- Não há remoção nem movimentação de móvel; só adicionar. `BedCount` só incrementa, nunca
  decrementa (`:319–322`).

### 6.3 Móveis iniciais meio-tile fora da grade

No builder, freezer fica em `(14,5; 2,5)` e cama em `(25,5; 2,5)` (`SceneBuilder:372–374`);
`RegisterItemAtInstance` registra `Mathf.RoundToInt` (`:155–159`). Como `Mathf.RoundToInt`
arredonda .5 para o **par**, o freezer cai em `(14,2)` e a cama em `(26,2)` — meia célula de
deslocamento em relação ao sprite. Colocar um móvel em `(14,2)` é bloqueado (célula
"ocupada"), mas o freezer visual está entre `(14,2)` e `(15,3)`. A grade e a arte não
coincidem nem na cena inicial.

### 6.4 Paredes e lago sem colisão

O interior só tem **três pontos** de obstáculo na parede superior (`y = 3,1`, x 19,8/20,8/
21,8; `HouseGridManager.cs:119–127`). O pet caminha pelo resto da parede e pela área do
telhado. No quintal, o lago e as árvores da arte **não têm colisão**; o pet anda sobre a
água. O commit "add 2D wall and furniture collision" entrega colisão parcial, não a prometida.

### 6.5 Sensores: 6 exibidos, 1 alimenta o cérebro

`MobileSensorBridge` lê acelerômetro, giroscópio, barômetro, luz, bússola e bateria
(`:96–114`), mas **só o acelerômetro** chama `_brain.Stimulate(SensorMotion)` (`:101`).
Barômetro e luz apenas atualizam texto. Não há passos, GPS, proximidade, horário nem clima.
Ou seja: "os sensores moldam o humor" é verdade para **1 de 6**.

### 6.6 O cérebro é um autômato, não a rede do Pestinha

- **144 neurônios** (7×12 + 6×10), não 470; **12 canais**, não 30.
- Sem período refratário, sem adaptação de limiar, sem Rescorla–Wagner, sem bandit
  contextual, apesar do docstring prometer (`TamagoshBrain.cs:8–13`).
- Plasticidade só no carinho (`:187–196`); não há punição.
- `new System.Random(42)` por instância: os dois pets, se tivessem brain, teriam o mesmo
  ruído.
- O companion **não tem brain** (`SceneBuilder:100–102`): é um prop que vagueia. A "interação
  social automática" depende de `PlaySocial > 4,5`, um motor que só sobe depois de estímulo
  — sem carinho, os interneurônios não disparam e o motor fica em zero.

### 6.7 Vazamentos por troca de espécie e alocações por frame

`SetSpecies`/`GenerateHybrid` chamam `Initialize` → `BuildSpriteSet`, que cria **8
`Texture2D` + 8 `Sprite`** (`PixelSpriteAssembler.cs:51`, `:204`) e um `Material` novo
(`PetController.cs:70–73`) **sem destruir os anteriores**. Cada clique em "Espécie"/"DNA IA"
vaza ~32 KB de textura + material.

A HUD monta strings com interpolação **todo frame** para header, perfil, neural e digestão
(`TamagoshHUD.cs:402–409`) — ~4 alocações/frame, GC periódico. O `TextMesh` do balão tem
`.text` reescrito todo frame (`PetController.cs:309–318`), forçando rebuild de malha.

### 6.8 HUD: fonte Arial, sem safe area, sem barras de necessidade

- Fonte `LegacyRuntime.ttf` (`TamagoshHUD.cs:70`) num jogo de pixel art.
- Sem `Screen.safeArea`: notch/cutout cobre o canto superior direito (barra de câmera) e o
  dock inferior.
- **Não há barras de fome/energia/felicidade**; o jogador vê humor, temperatura, físico e
  taxas em Hz — informação de debug, não de jogo.
- O rodapé mostra o **JSON cru do DNA** (`:387`), não um painel de jogo.
- `Button` sem estados visuais (hover/press), sem `Navigation`; alvos pequenos em 720p.

### 6.9 Sem áudio, sem animação de comer, sem ciclo de dia/noite

Nenhum `AudioSource`, nenhum clipe, nenhuma música. Comer não tem animação (só um bounce).
Dormir troca para um sprite estático. Não há sombra no chão, partículas, clima ou passagem
de tempo visual.

### 6.10 Código e assets mortos (herança 3D)

| Item | Estado |
|---|---|
| `ProceduralCreatureBuilder.cs` (313 linhas) + shader `Tamagosh/ToonCel` | não referenciado por nada |
| `PixelateCameraRig.cs` (82 linhas) | não referenciado |
| `TorchFlicker.cs` (36 linhas) | não referenciado |
| `ComposeSprite`, `DrawDisc` no builder | não usados |
| `Assets/Materials/Mat_*.mat` (3D), `TamagoshSkybox.mat` | sobras |
| `SampleScene.unity`, `TutorialInfo/` | sobras do template URP |
| Sprites gerados não usados (`Spr_Pine`, `Spr_Torch`, `Spr_Cabin`, …) | ~10 arquivos |
| Packages: Visual Scripting, Timeline, AI Navigation, Cinemachine | não usados no jogo atual |

O build de 101,5 MB carrega boa parte disso.

### 6.11 "Temas de tileset" são filtros de cor

`TilesetThemeSwitcher` tem 5 "temas", mas todos aplicam **tint** nos mesmos sprites
(`:97–144`), não trocam atlas/tileset. A UI diz "Sprout Lands / Serene Village / Modern
Interiors / Mystic Woods / Tiny Town" — três deles nem existem como asset. É uma feature de
marketing que o código não entrega.

### 6.12 Zero testes, zero assemblies, zero CI

Não há `Tests` nem `asmdef`: tudo compila em `Assembly-CSharp`, com tempo de compilação
alto e acoplamento total. Não há teste de determinismo do cérebro, de save, de grade ou de
economia. O único "teste" é abrir o jogo.

---

## 7. Achados P2 — polish

- **Documentação divergente:** o `README` do projeto diz câmera 18/faixa 14–18; o `hud.md`
  recomenda 8/2–8; o código de trabalho está em 8; o HEAD está em 18. Três verdades.
- **"IA" para random:** "DNA IA", "gerador procedural" — é `System.Random`, não IA.
- **Nomes e strings hardcoded em português** dentro do código, sem tabela de localização.
- **Sem analytics, crash reporting, consentimento, política de privacidade** — nada de
  produção.
- **Acessibilidade zero:** sem escala de texto, contraste configurável, leitor de tela,
  remapeamento.
- **Log/build sem versionamento:** `build.log` no disco, sem release/tag; não há como saber
  qual commit gerou o executável.

---

## 8. O que isso significa para o GDD

| Promessa do GDD | Realidade medida | Distância |
|---|---|---|
| Cérebro 470 neurônios / 15.939 sinapses | 144 neurônios, 12 canais | ~3× menor, regras ausentes |
| 9 sensores influenciando humor | 6 exibidos, **1** influencia | 1/9 |
| Fome, saúde, morte por negligência | Sem fome, sem saúde, estágio fixo | sistema inexistente |
| Digestão lenta (12 h) | 12 h em 2,5 min de preview | escala errada |
| Freezer 7 slots | 4 itens, infinitos | protótipo |
| Casa em grade livre 2×1/2×2 | 1×1, sem rotação/remoção | mínimo |
| Foto com IA / catálogo | 4 comidas hardcoded | inexistente |
| Amizade 3 eixos | 1 inteiro (dono↔pet) | inexistente |
| Reprodução, ovos, genealogia | nada | inexistente |
| Parques, GPS, economia, backend | nada | inexistente |
| Pixel art coerente | 4 PPUs + escala 0,8 + squash 20% | incoerente |
| Android | build Windows | inexistente |

O GDD não é "o que falta implementar": é um produto **3–4× maior** do que o protótipo
sugere. O protótipo prova **direção de arte e viabilidade visual**, não os sistemas.

---

## 9. Correção prioritária (2 sprints)

### Sprint A — "tornar jogável e reproduzível" (2 semanas)

| # | Ação | Aceite |
|---|---|---|
| A1 | Commitar tudo + Git LFS para PNG > 1 MB; tag `v0.1-visual` | clone limpo reproduz a cena e o build |
| A2 | Tirar `BuildPreviewScene()` do build; gerar cena só por menu | build não altera `Assets/` |
| A3 | Travar paisagem, canvas `1280×720` match 1, safe area | UI legível em 3 aparelhos |
| A4 | Build Android (IL2CPP/ARM64, target 35, keystore, bundle id) | APK instalado e jogável |
| A5 | Frame rate **adaptativo** 60 (interagindo) / 30 (idle) / 10 (dormindo), renderScale 1.0, MSAA off, HDR off (plano v1.1 item 5; substitui "60 fixo") | sem blur pixel 1:1; mAh/sessão medido e < 4%/h em idle |
| A6 | Destruir texturas/sprites/materiais antigos na troca de espécie | memória estável em 50 trocas |
| A7 | Remover código/assets 3D e packages não usados | build < 70 MB |
| A8 | 1 teste EditMode: determinismo do brain com seed fixa | CI verde |

### Sprint B — "virar jogo" (2–3 semanas)

| # | Ação | Aceite |
|---|---|---|
| B1 | Modelo de dados: `PetState` (fome, energia, saúde, idade, humor) + save JSON | fechar/abrir preserva tudo |
| B2 | Relógio autoritativo e taxas reais (fome 30 h, digestão 12 h) | HUD deixa de mentir |
| B3 | Remover/limitar freezer e moedas; catálogo de 10 comidas | sem exploit; 10 comidas |
| B4 | Grade com footprint 1×1/2×2, snap, remoção, rotação | móveis alinhados e removíveis |
| B5 | Colisão por AABB/tilemap e y-sort | pet não atravessa parede/cama |
| B6 | HUD com barras de fome/energia/felicidade, sem JSON | jogador entende o pet sem debug |
| B7 | Unificar PPU (ex.: 32 px/unidade) e remover squash do interior | pixel quadrado e coerente |
| B8 | Sensores: luz → sono, bateria → cansaço, acelerômetro → brincar (passos opt-in) | 3 canais reais; barômetro/bússola cortados no v1 (v1.2 P0.2; topologia v2 — 03 §3†) |

**Critério de parada:** se o pet não "morrer de fome" em 30 h de jogo real e não sobreviver a
um kill/restart no mesmo estado, não é Tamagosh — é demo.

---

## 10. O que preservar

- **`Palette.cs`** e a direção de arte — o conjunto funciona.
- **`PixelSpriteAssembler` + `CreatureDNA`** — base boa para o pet modular; falta PPU e
  cache.
- **`TamagoshSceneBuilder` como ferramenta de autoria** (menu), nunca como etapa de build.
- **A HUD em código** — desde que extraída para prefabs/telas e com fonte pixel.
- **O opt-in de sensores** — é o requisito de transparência do GDD já resolvido na UI.
- **A grade de edição** — o conceito está certo; a implementação precisa de footprint.

---

## 11. Nota final

O protótipo é **bonito, funcional e rápido de iterar** — e é isso que ele se propõe a ser.
Como base para o Tamagosh real, ele vale principalmente por **arte, paleta, montador de
sprites e cena**. O resto (estado, tempo, save, mobile, economia) precisa ser **construído do
zero**, não "ajustado".

Se o projeto continuar no caminho atual (features visuais antes de estado), em 3 meses haverá
uma demo ainda mais bonita e ainda sem fome, morte ou save. Se seguir a ordem do Sprint A/B
acima, em ~5 semanas existe um **jogo solo jogável em Android** — que é a Fase 1 do dossiê.

> **Resumo em uma linha:** o protótipo prova que o Tamagosh *pode* parecer um jogo; o
> dossiê prova que ele *pode* ser um jogo. Falta ligar os dois — e a ligação começa por
> salvar o estado, não por desenhar mais um móvel.
