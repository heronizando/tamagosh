# 05 — Segurança, Anti-Cheat e LGPD

**Premissa:** o Tamagosh guarda pouca coisa sensível — não há chat aberto, não há fotos
armazenadas, não há histórico fino de localização. A segurança é desenhada para **não
precisar** desses dados. Onde o GDD pede ("proteção rigorosa contra roubo"), a resposta é
arquitetural: posse imutável + ledger + tempo do servidor.

---

## 1. Modelo de ameaças

| Ativo | Ameaça | Controle primário | Controle secundário |
|---|---|---|---|
| Save local | edição de vitais/moedas | servidor autoritativo; cliente nunca envia saldo | assinatura do snapshot + Keystore |
| Moeda | duplicação, replay | ledger dupla entrada + `idempotency_key` | trava por conta + reconciliação diária |
| Itens/casa | roubo em visita | `owner_id` imutável; visitante só lê | sem API de transferência no v1 |
| Ovos | clone/roubo | `unique(egg_id)`, escrow, `owner_id` nunca muda | constraint no banco, não no código |
| Raridade | forja | rolada no servidor com seed secreta | auditoria de distribuição |
| Cérebro | pesos forjados | validação de bounds + delta (03 §7) | quarentena estatística |
| GPS/parque | spoof | Play Integrity + mock-location + velocidade | tokens assinados de entrada |
| Câmera | foto de tela | classificador on-device + limite de recompensa | pHash + rate limit |
| Conta | takeover | OTP + rotação de refresh + 1 sessão ativa | revogação remota |
| API | scraping/abuso | auth + rate limit + WAF | detecção comportamental |
| Admin | insider | SSO + auditoria + 2 pessoas para ações sensíveis | backups |

**Fora de escopo do v1:** RMT organizado, bots sofisticados, ataque físico ao aparelho.
Mitigação proporcional, não paranoia.

---

## 2. Autenticação e sessão

- **Guest first:** `POST /auth/guest` cria conta anônima com device id; o jogador joga sem
  cadastro. Upgrade para e-mail/OTP preserva o progresso.
- **OTP:** código de 6 dígitos, 10 min, 5 tentativas, hash com Argon2id; e-mail cifrado.
- **JWT:** 15 min, `sub`, `sid`, `ver`; refresh 60 dias **rotativo** com detecção de reuso
  (reuso → revoga a família inteira).
- **1 sessão ativa:** a nova sessão pede "assumir"; a antiga recebe 401 na próxima chamada.
- **Device binding:** `device_id` assinado; troca de aparelho exige confirmação por e-mail
  (ou perde o acesso ao pet — não é transferível).
- **Admin:** SSO (Google Workspace) + 2FA obrigatório; nenhuma rota admin no mesmo host
  público (subdomínio separado, IP allowlist).

---

## 3. Integridade do estado

### 3.1 Cliente

- SQLite com WAL; sem dados sensíveis (só ids e estado de jogo).
- Brain cifrado com AES-GCM, chave no **Android Keystore** (não exportável).
- `allowBackup=false`: o save não vai para o backup do Google; o servidor é a cópia.
- Detecção de root **não** é requisito: o jogo funciona em aparelho modificado; só perde
  garantia de snapshot (validação cai para "clamp").

### 3.2 Servidor

- Toda mutação em transação; `SELECT ... FOR UPDATE` por pet/conta.
- `version` otimista nas respostas; conflito → 409 com estado atual.
- Nenhum endpoint aceita "saldo" ou "raridade" do cliente.
- Snapshots em bucket privado; URL pré-assinada de 5 min.
- Play Integrity API em toda sessão e no sync; veredito em cache de 1 h.

### 3.3 Play Integrity

| Situação | Comportamento |
|---|---|
| `PLAY_RECOGNIZED` | normal |
| `UNEVALUATED` (sem Play Services) | jogo funciona; sem recompensas de evento e sem parque |
| `LICENSE_VERDICT` falhou | bloqueia compras; mantém o pet |
| Falha repetida + padrão de abuso | revisão manual |

Nunca punir automaticamente por veredito isolado: emuladores e aparelhos modificados são
legítimos para acessibilidade.

### 3.4 Anti-cheat de tempo — rollback de relógio (plano v1.1, item 3)

Servidor autoritativo + lease de 30 min **não** impedem o jogador adiantar/atrasar o
relógio do aparelho (chocar ovo instantâneo, "resetar" saudade, burlar cooldown). Regras:

- O cliente ancora tempo em **`SystemClock.elapsedRealtime()`** (monotônico, imune a ajuste
  de data/hora do usuário), nunca em `DateTime.Now`/wall clock, para medir Δt entre syncs.
- A verdade de Δt é sempre `server_time - resolved_through` (`GET /v1/clock` já devolve
  `server_time`; cada resposta de API reancora `offset = server_time − elapsedRealtime`).
- **Detecção:** se `|elapsedRealtime_delta − server_delta| > 10 min` ou o wall clock local
  retrocede entre sessões → marca `time_suspect` no dispositivo/conta. Nunca zera fome nem
  aplica punição automática: o estado canônico continua vindo do servidor (rollback local é
  inócuo por construção); a flag só eleva a amostragem de validação e vale para ações que
  dependem de prova de tempo offline (resgate de ovo, ações na fila offline com cap de 72 h).
- Suspeita repetida + padrão multi-conta → revisão manual (mesma política de §8). Aparelho
  sem rede por longos períodos não é suspeito: é apenas offline (lease expira, fila age).
- Teste de QA: alterar a data do aparelho ±3 dias entre sessões não pode mudar nenhum vital
  nem liberar ação antes da hora (golden test no `VitalMath`, 01 §5a).

---

## 4. Economia

| Controle | Implementação |
|---|---|
| Dupla entrada | todo `wallet_txn` tem `Σ delta = 0` |
| Idempotência | `idempotency_key` única; retry devolve o mesmo resultado |
| Saldo não negativo | `check (balance >= 0)` + condição no `update` |
| Ordem | trava por `user_id`; nunca duas transações concorrentes na mesma carteira |
| Reconciliação | job diário compara `wallet.balance` com `Σ ledger` e alerta |
| Limites | compras ≤ 10/min, ≤ 500/dia; transferências P2P livres desabilitadas — única via permitida é a venda de ovo via `egg_sale` com escrow (04 §10.1), nunca repasse direto de moeda |
| Auditoria | `admin_audit` para toda correção manual; nenhum "grant" sem registro |

**Correção de fraude:** nunca deletar linhas do ledger. Estorno = nova transação
`kind='refund'` referenciando a original.

---

## 5. Itens, casas e visitas

- `house_item` pertence à casa; a casa pertence ao usuário. Não existe endpoint para mover
  item de uma casa para outra sem passar pela loja/inventário (v1 não tem inventário global).
- Visita: `GET /houses/{id}` devolve layout **sanitizado** (sem estado de freezer/incubadora)
  e somente se `is_public` ou amizade.
- Nenhuma rota de visita escreve no estado do dono. Reações de visita são eventos do
  visitante.
- Validação de layout no servidor (§02 §5) impede "móvel em tile ocupado" e casa inválida.

---

## 6. GPS e parques

Check-in em parque exige **três provas**:

1. **Localização** dentro do polígono do parque (permissão `FINE`).
2. **Movimento plausível:** velocidade entre check-ins < 200 km/h; sem "teleporte"; passos
   > 0 quando o trajeto é a pé.
3. **Permanência:** 2 min no local + token assinado pelo servidor (nonce, expira em 15 min).

Sinais de fraude: `isMockLocation`, `PLAY_RECOGNIZED` ausente, mesmo device em dois parques
em < 10 min, passos 0 com deslocamento, emulador com GPS. Ação: invalida o check-in (sem
banimento automático); reincidência → revisão.

**Privacidade:** o servidor guarda a **célula** (geohash-5, ~4,9 km) e o id do parque, não
a trilha. Check-ins expiram em 30 dias.

---

## 7. Câmera e IA de visão

| Risco | Mitigação |
|---|---|
| Foto de tela/fake | classificador on-device com confiança; baixa confiança → "comida misteriosa" (sem bônus) |
| Spam de fotos | 5/dia, pHash dedupe 24 h, cooldown 30 s |
| Conteúdo sensível | a foto **nunca sai do aparelho** no v1; sem upload, sem armazenamento |
| Modelo enviesado | catálogo de fallback sempre disponível; jogador pode corrigir o rótulo |
| Cloud vision (opt-in) | EXIF removido, imagem apagada em 24 h, consentimento explícito, limite 20/mês |

**Decisão:** a foto é um atalho lúdico, não uma recompensa econômica. Abusar dela rende
"comida estranha", não moeda.

---

## 8. Bots e automação

- Rate limit por sessão e por IP: 60 req/min API, 10 ações/min pet.
- Detecção: intervalos perfeitos, ações 24 h/dia, mesmo padrão de toque, snapshots regulares
  demais. Ação: *shadow rate limit* (atrasa), não ban imediato.
- Sem CAPTCHA no jogo (quebra o clima); CAPTCHA só em login suspeito.
- Farm de moeda por bot é limitado pelo cap diário de ações — dano máximo ~150 moedas/dia.

---

## 9. UGC e moderação

- Nomes de pet: 1–24 caracteres, filtro de profanidade pt/en/es, sem links, sem e-mails.
- Títulos de personalidade gerados por IA: template + validação contra fact sheet (03 §5);
  nada de opinião política/religiosa.
- Sem chat livre no v1. Reações pré-definidas em visitas (5 emojis). No parque (fase 5), a
  escada de expressão é bolhas de sentimento → gestos → frase pronta (~30/idioma, curadas);
  texto digitado continua proibido até haver pipeline de moderação real (04 §24.3).
- Denúncia de nome/casa → fila de moderação; SLA 48 h; histórico em `admin_audit`.

---

## 10. LGPD

### 10.1 Inventário de dados

| Dado | Finalidade | Base legal | Retenção | Compartilhamento |
|---|---|---|---|---|
| E-mail (cifrado) | login/OTP | contrato (art. 7 V) | conta + 30 d | provedor de e-mail |
| ID de dispositivo, modelo, SO | segurança, suporte | legítimo interesse (IX) | 12 meses | nenhum |
| Localização em célula (geohash-5) | clima | consentimento (I) | 90 dias | API de clima (sem coordenada) |
| Localização do check-in (parque) | acesso ao parque | consentimento (I) | 30 dias | nenhum |
| Sensores agregados (passos, luz) | humor/personalidade | consentimento (I) | 90 dias | nenhum |
| Rótulo de foto + pHash | alimentação | consentimento (I) | 90 dias | nenhum |
| Foto | **não armazenada** | — | — | — |
| Telemetria pseudônima | produto | legítimo interesse (IX) | 12 meses | PostHog (UE/EUA) |
| Ledger/compras | obrigação fiscal | obrigação legal (II) | 5 anos | processador de pagamento |
| Tickets de suporte | atendimento | legítimo interesse (IX) | 2 anos | helpdesk |
| Consentimentos | prova | obrigação legal | conta + 5 anos | nenhum |

### 10.2 Consentimento (UX)

- Tela única, granular, com "tudo desligado" por padrão para sensores e localização.
- Cada sensor com explicação de **uma linha** e exemplo de efeito ("luz: o pet dorme no
  escuro").
- Revogação a qualquer momento em Ajustes → Privacidade; efeito imediato.
- Política versionada (`policy_version`); mudança material → novo consentimento.
- Sem *dark patterns*: "Aceitar tudo" não é o botão primário.

### 10.3 Direitos do titular

| Direito | Implementação | Prazo |
|---|---|---|
| Confirmação/acesso | export JSON completo (`GET /me/export`) | 15 dias |
| Correção | editar perfil/nome | imediato |
| Eliminação | `DELETE /me` com carência de 30 dias; após, anonimização | 15 dias |
| Portabilidade | JSON legível (pets, casas, ledger) | 15 dias |
| Revogação | toggles de consentimento | imediato |
| Informação sobre compartilhamento | página "Privacidade" + política | permanente |

Contato do encarregado (DPO) no app e no site; formulário simples, sem exigir justificativa.

### 10.4 Crianças e adolescentes

- **Age gate** neutro (data de nascimento), sem incentivo a mentir.
- **< 13:** bloqueado (art. 14 exige consentimento parental específico; custo/risco alto).
- **13–17:** permitido, sem ads comportamentais, sem perfilamento para marketing, linguagem
  adequada; recomendação de revisão jurídica antes do lançamento.
- Sem compras para menores sem autorização parental (controles da loja + limite no app).

### 10.5 Transferência internacional e segurança

- Banco em **São Paulo** (sa-east-1/gru) quando possível; se não, cláusulas-padrão + DPIA.
- R2/PostHog fora do Brasil: SCCs, criptografia em trânsito e repouso, minimização.
- Criptografia: TLS 1.3, AES-256 em repouso, Argon2id para OTP, segredos em cofre.
- Acesso a produção: mínimo, com MFA, logs e revisão trimestral.
- **DPIA** obrigatória para geolocalização e sensores (dados de comportamento em contexto
  doméstico). Documento de 5–8 páginas, revisado a cada mudança relevante.

### 10.6 Incidentes

1. Conter e avaliar escopo (dados afetados, titulares).
2. Notificar ANPD e titulares em **72 h** se houver risco relevante (art. 48).
3. Registrar em `incident_log`; post-mortem público se afetar muitos jogadores.
4. Comunicação sem jargão: "o que aconteceu, o que sabemos, o que você pode fazer".

---

## 11. Alinhamento com a Play Store

- **Data Safety:** declarar coleta de localização aproximada, sensores, e-mail; "dados não
  compartilhados com terceiros" exceto processadores; exclusão disponível no app **e** na web.
- **Permissões:** justificar `ACTIVITY_RECOGNITION`, `ACCESS_FINE_LOCATION` no formulário;
  negar não pode quebrar o app.
- **Famílias:** não declarar "Feito para famílias" no v1 (o conteúdo de morte e a economia
  não se encaixam); público 13+.
- **Contas:** oferecer exclusão dentro do app (requisito Play desde 2024).

---

## 12. Checklist antes do beta fechado

- [ ] Política de privacidade + termos publicados e versionados
- [ ] Tela de consentimento granular e revogável
- [ ] Export JSON e delete account funcionando
- [ ] Age gate + bloqueio < 13
- [ ] Play Integrity no sync e no login
- [ ] Rate limits em auth, ações e snapshots
- [ ] Reconciliação de ledger rodando + alerta
- [ ] Backup testado (restore real)
- [ ] `allowBackup=false`, Keystore, certificado pinning (opcional)
- [ ] Data Safety preenchido e coerente com o código
- [ ] Runbook de incidente + contato do DPO
- [ ] Revisão jurídica de LGPD/termos (1 vez, antes do soft launch)

---

## 13. Riscos residuais (aceitos)

| Risco | Por que aceitamos |
|---|---|
| Aparelho root pode ver o save | não há segredo no save; o servidor é a autoridade |
| GPS spoof sofisticado | dano limitado ao próprio jogador (entrada no parque); sem vantagem econômica |
| Foto de tela vira "comida estranha" | baixo valor; não vale engenharia de liveness no v1 |
| Bots com cap diário | farm máximo ~150 moedas/dia; economia absorve |
| IA de visão erra o rótulo | fallback e correção manual; é piada, não prejuízo |
