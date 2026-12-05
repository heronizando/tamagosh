# 07 — Respostas da Auditoria (GDD §12)

Respostas curtas, com números e o *trade-off* de cada uma. Onde a resposta depende de
calibração, o número é ponto de partida do simulador (04 §17), não dogma.

---

## 1. Reprodução automática sem superpopulação

**Recomendação:** automatizar o *desejo*, não o *resultado*. O casal se aproxima sozinho;
o ovo só existe se houver **capacidade** — e a capacidade é sempre do jogador.

Camadas de controle:

| Camada | Regra | Efeito |
|---|---|---|
| Consentimento | `celibato` por pet + "modo sossego" global | o jogador desliga sem culpa |
| Ritmo | cooldown de 7 dias por pet, 1 ovo por casal a cada 14 dias | máximo ~2 ovos/mês/casa |
| Espaço | `pets vivos ≤ camas × 2`; ovo não precisa de cama para nascer | nunca morre por falta de cama |
| Aviso | "eles estão se aproximando" → "segurar" | evita ovo indesejado |
| Fila | máx. 2 ovos "prontos" por conta | evita estoque infinito |
| Berçário | 1 slot temporário por casa | absorve picos |

**Números:** com 2 adultos e 2 camas, o teto natural é 1 ovo/2 semanas; a casa enche em
~2 meses, o que dá tempo de comprar cama/casa nova — exatamente a progressão desejada.
Se o jogador não quer filhotes, o `celibato` resolve em 1 toque. **Nada de ovo surpresa
irreversível.**

---

## 2. Calibração justa da morte por negligência

**Recomendação:** a morte é **real, mas rara, gradual, avisada e reversível até o fim**.
Ela nunca é a primeira consequência — é a quinta.

| Tempo | Estado | Comunicação |
|---|---|---|
| 24 h | saudade (humor −) | notificação afetuosa |
| 48 h | fome, estresse | "estou com fome" |
| 72 h | saúde cai **se** a casa for ruim | "não estou bem" |
| 120 h | risco | "por favor, volte" |
| autonomia + 24 h | **despedida** (resgatável por guardião por 24 h) → só então morte | despedida + memorial |

*(Atualizado 2026-12-06: a condição antiga — "ausência > autonomia+24 h **com saúde 0 por
12 h**" — era logicamente inalcançável para jogadores presentes e injusta para ausentes.
A regra canônica agora é a máquina de estados de 04 §8: ausência drena recursos, nunca mata
diretamente; morte exige causa ativa contínua + janela esgotada + sem guardião.)*

A autonomia varia **36 h (carente) a 120 h (independente)** e sobe com conforto, amigos na
casa e freezer cheio. Ou seja: um pet independente numa casa boa resiste ~6 dias; um carente
isolado, ~2 dias.

Proteções: pet sitter (7 dias, 1 grátis/estação), modo viagem, e **nunca** morrer por
servidor fora, fuso ou bug (o cálculo só usa tempo canônico). Doenças (04 §8.7) seguem a
mesma filosofia: sempre com fase prodrômica avisada, cura gratuita lenta existente e óbito
apenas via máquina de estados — nunca morte súbita por "rolagem de dado".

**Meta:** < 0,5% dos casuais e < 2% dos regulares perdem um pet por mês. Se passar, o
sistema está punindo, não ensinando. A morte deve gerar **história**, não raiva.

---

## 3. Anti-monopólio no Parque Nacional Unificado

**Recomendação:** separar **visibilidade** de **posse**. Todo mundo tem acesso; ninguém
monopoliza a vitrine.

- Instância de 40 jogadores por região (shard), 12 vagas comerciais.
- **30% das vagas reservadas** a jogadores com < 10 estruturas ou conta < 30 dias.
- Rodízio semanal: estrutura ativa 14 dias, folga de 7, re-leilão com teto.
- Máx. **2 estruturas por jogador por parque**; preço com teto (academia ≤ 500/mês).
- Taxa do parque de 10% (some da economia, controla inflação).
- Ranking de vitrine por **utilidade** (quantos alunos ativos), não por quanto pagou.
- Instâncias "bairro" para iniciantes, com academias mais baratas e NPCs de serviço.

**Trade-off:** o jogador rico ainda tem vantagem de escala, mas não de exclusão. O novato
sempre encontra uma vaga e um preço acessível.

---

## 4. Anti-cheat na sincronização local do cérebro

**Recomendação:** **tirar o poder econômico do cérebro**. Se o pior que um cérebro forjado
faz é um pet esquisito, o problema deixa de ser crítico.

- O snapshot só afeta humor, comportamento e um escore de prontidão (0–1).
- Moeda, ovo, raridade e idade **nunca** vêm do snapshot.
- Validação: bounds (`[-2,2]`), delta por snapshot (`≤ 0,05·N`), homeostase coerente com a
  fome canônica, `seq` monotônico, HMAC do device, Play Integrity, limite de 30/h.
- Detecção estatística em fila (z-score de pesos, variância ~0, replay) → quarentena.
- Rejeição nunca perde progresso: cliente baixa o último snapshot válido e reconcilia.

**Trade-off:** um cheat pode deixar o pet "feliz" artificialmente. É dano cosmético,
não econômico — e é o preço justo por rodar o cérebro offline.

---

## 5. Personalidade: regras vs. IA

**Recomendação:** **regras decidem, IA narra**. A IA nunca é fonte de verdade.

- As regras produzem: 4 eixos (0–100), arquétipo (centróide + histerese), top-3 hábitos,
  dieta dominante, clima vivido, amizades.
- A IA recebe **apenas** esse *fact sheet* e escreve 1 frase (título + descrição curta).
- Guarda-corpo: lista de fatos permitidos; se a saída citar algo fora, cai no template.
- Cache 7 dias; custo ~US$ 0,002/pet/mês; moderação de linguagem.
- O comportamento **nunca** lê o texto da IA — lê os eixos. Logo, texto e comportamento não
  podem se contradizer por construção.

**Trade-off:** menos "surpresa poética" que um LLM solto, mas zero contradição e custo
previsível. A poesia vem da combinação de fatos, não da alucinação.

---

## 6. Custo de IA de visão e clima

**Visão:** **on-device no v1**. ML Kit Image Labeling ou MobileNet/EfficientNet-Lite
quantizado (≈ 4 MB) classificam em < 100 ms, offline, custo **zero**. O servidor só recebe
`label + confiança + pHash`; a foto **não sai do aparelho**. Fallback em nuvem apenas para
reclassificação opt-in de baixa confiança, com cap de 20/mês/usuário (US$ 0,001–0,003/foto).

**Clima:** **Open-Meteo** (gratuito para uso não comercial; verificar licença comercial antes
do lançamento) com cache por célula **geohash-5** (~4,9 km) e TTL de 3 h. O Brasil tem
~50 células ativas em um dia típico → ~400 chamadas/dia. Custo ~US$ 0–20/mês. O barômetro
local, quando existe, refina sem custo.

**Trade-off:** menos precisão por quarteirão (irrelevante para humor de pet) em troca de
privacidade e custo quase nulo. Se a licença comercial do Open-Meteo mudar, alternativas:
Meteoblue, OpenWeather ou dados do INMET (domínio público, com atraso).

---

## 7. Câmera/GPS: abuso e LGPD

**Câmera:**
- A foto é processada **no aparelho** e descartada; só rótulo + pHash ficam.
- Baixa confiança vira "comida misteriosa", sem bônus — abusar não compensa.
- Limite 5/dia, dedupe por pHash 24 h, cooldown 30 s.
- Sem upload por padrão = sem risco de vazamento de imagem íntima/doméstica. Se o jogador
  optar por nuvem, consentimento explícito + exclusão em 24 h + EXIF removido.

**GPS:**
- Entrada no parque exige 3 provas: polígono + velocidade plausível + permanência de 2 min,
  com token assinado pelo servidor.
- `isMockLocation`, Play Integrity, passos > 0 em trajeto a pé, device não pode estar em dois
  parques em < 10 min.
- O servidor guarda **célula** e id do parque, não a trilha; check-ins expiram em 30 dias.
- Negar localização não bloqueia o jogo: só o parque (e o clima fica no default sazonal).

**LGPD:** DPIA para geolocalização/sensores, base legal por finalidade, consentimento
granular e revogável, idade mínima 13+, export/delete em 15 dias, encarregado publicado.
Detalhes em `05-seguranca-lgpd.md` §10.

**Trade-off:** o spoof sofisticado (mock + passos simulados) ainda passa; o custo de
detecção perfeita não se paga para um recurso social. Dano limitado ao próprio jogador.

---

## 8. Perguntas que o GDD não fez (e deveria)

| # | Pergunta | Resposta curta |
|---|---|---|
| 8.1 | Retenção sem punir | Loop 4–8 min, 2–3 sessões/dia; ausência só dói depois de 24 h |
| 8.2 | Inflação | Faucet/sink 1,05–1,15, ledger diário, 10% de taxa nos serviços P2P |
| 8.3 | Escopo solo | 1.0 sem parque; 2.0 em ~19 meses; kill criteria na 04/06 |
| 8.4 | Conteúdo | 30 comidas + 20 móveis + 5 casas = 45 dias de novidade; pipeline JSON |
| 8.5 | Acessibilidade | Sem reflexos rápidos; texto escalável; daltonismo; jogo com uma mão; negar sensor não bloqueia |
| 8.6 | Nome/marca | "Tamagosh" é descritivo de Tamagotchi (risco de marca); checar INPI antes do soft launch |
| 8.7 | Métricas de sucesso | D1 ≥ 35%, D7 ≥ 15%, D30 ≥ 7%, crash-free ≥ 99,5%, morte < 2%/mês |
| 8.8 | Ética | Nada de revive pago, loot box de raridade, ou morte por inatividade sem aviso |
| 8.9 | Suporte a aparelhos antigos | Android 8+ (minSdk 26), 2 GB RAM, sem AR/GPS obrigatório |
| 8.10 | Offline total | Sim: até 72 h sem rede; depois modo descanso, sem morte |
| 8.11 | Localização do banco | São Paulo quando possível; se não, SCCs + DPIA |
| 8.12 | Equipe | Solo + freelancer de arte (~40 h) + revisão jurídica (~2 h) |

---

## 9. Mudanças que eu faria no GDD (edits concretos)

| Seção | Mudança |
|---|---|
| §1 diagrama | Acrescentar "validação de snapshot" e "tempo autoritativo" no backend |
| §2.1 | Trocar "470 neurônios" por "470 neurônios / 15.939 sinapses, topologia versionada" |
| §3.1 | Marcar passos/GPS como **plugin nativo**, não Input System |
| §3.2 | Fixar Open-Meteo + geohash-5 + TTL 3 h |
| §4.2 | Acrescentar a escada de avisos 24/48/72/120 h e o pet sitter |
| §4.2 [Em aberto] | **Fechar:** velhice não mata; sênior indefinido + Passagem opcional |
| §5.2 | "log permanente" → "log retido 12 meses + agregado permanente" (LGPD) |
| §6 | Acrescentar validação de layout no servidor (tiles, porta, camas) |
| §7.3 | Acrescentar `celibato` e "modo sossego" |
| §7.4 | Raridade rolada no servidor, **nunca** comprável |
| §8 | Parque na v1.1, não no lançamento; anti-monopólio com cotas |
| §9 | Acrescentar "o cérebro não concede economia" |
| §10 | Corrigir câmera 18/14–18 → 8/2–8 (ver `hud.md`) |
| §12 | Este documento responde; manter §12 como histórico |

---

## 10. O que o GDD acertou (para não jogar fora)

1. **Cérebro local + sync** — é o diferencial e é tecnicamente barato.
2. **Três camadas** (humor/temperamento/físico) — clareza de leitura para o jogador.
3. **Foto opcional** — acessibilidade e privacidade sem perder o charme.
4. **Ausência depende do temperamento e da casa** — morte com contexto, não com timer.
5. **Grade livre de tiles** — dá agência e monetização natural (casas maiores).
6. **Reprodução automática com condições** — evita a "fábrica de ovos" e gera histórias.
7. **Parque unificado** — resolve solidão de jogadores do interior; é o melhor item de §8.
8. **Backend autoritativo** — a decisão certa para um jogo com economia.

O GDD está acima da média em visão de produto; o que faltava era **corte de escopo,
números e ordem de construção**. É o que este dossiê tenta entregar.
