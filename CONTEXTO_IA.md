# Vida Sem Fumaça — Contexto do projeto para IA

> Atualizado em 01/12/2026 · Sprints 0 a 5 concluídas no código · falta: fazer o deploy (guia em `docs/deploy-aws.md`) e apresentar
>
> Para instalar e rodar o projeto, veja o `README.md`.
>
> Este arquivo é a **fonte da verdade** do projeto. Ele fica na raiz do repositório e deve ser
> entregue a qualquer IA antes de pedir código. Se algo aqui mudar, a mudança entra no mesmo
> Pull Request que mudou o código.

---

## 0. Instruções para a IA (leia antes de tudo)

Você está ajudando estudantes de GTI (Senac Santo Amaro) a construir um projeto em grupo, dividido
em três equipes: Front-end, Back-end e Banco de dados. Cada equipe usa IA separadamente, então
**a única forma de as partes se encaixarem é todas seguirem este arquivo à risca**.

Regras obrigatórias:

1. **Não renomeie nada** que esteja neste arquivo: rotas, campos de JSON, tabelas, colunas,
   valores (`fuma`/`parou`, `cigarro`/`vontade`, `conquista`/`ajuda`), pastas e arquivos.
2. **Não invente** rotas, campos, tabelas ou bibliotecas que não estejam aqui. Se a tarefa
   precisar de algo novo, **pare e avise**: "isso não está no contrato, precisa ser combinado
   com as outras equipes".
3. **Antes de escrever código**, liste o que no código atual do aluno está diferente deste arquivo.
4. Os nomes no código (variáveis, funções, campos, tabelas) são **em português e em snake_case**
   no back-end e no banco. No front, os componentes seguem o padrão já existente (PascalCase).
5. **Segurança é requisito, não detalhe:** nunca coloque senha, chave ou token no código; nunca
   devolva `senha_hash` numa resposta; o usuário logado vem **sempre do token**, nunca de um id
   enviado pelo front (seção 7).
6. Explique o código em linguagem simples. Os alunos estão aprendendo.
7. Respeite as versões da seção 2. Não sugira trocar de framework ou biblioteca.

---

## 1. O projeto

**Vida Sem Fumaça** é um PWA (site instalável no celular) que apoia quem quer parar de fumar,
com foco no primeiro mês. Projeto Integrador do curso de GTI.

Dois perfis de usuário (personas do documento do PI):

| Perfil | Valor no sistema | Persona | O que o app faz |
| --- | --- | --- | --- |
| Ainda fuma e quer parar | `fuma` | Marcos, 38 anos, fuma há 20 anos | Plano de redução: **1 cigarro a menos por dia** até zerar |
| Já parou e quer se manter | `parou` | Beatriz, 25 anos, parou há 2 semanas | Sem limite; apoio contra os gatilhos e lembretes do seu porquê |

Requisitos funcionais (documento do PI, Quadro 3):

| Código | Requisito |
| --- | --- |
| RF01 | Cadastro e login do usuário |
| RF02 | Cadastro com consumo diário, preço do maço e motivo pessoal |
| RF03 | Registrar diariamente cigarros consumidos e crises de vontade |
| RF04 | Registrar os gatilhos associados à vontade de fumar |
| RF05 | Gerar e acompanhar o plano de redução gradual (perfil `fuma`) |
| RF06 | Calcular e exibir o tempo sem fumar e o dinheiro economizado |
| RF07 | Exibir os marcos de recuperação da saúde |
| RF08 | Botão de crise (SOS) com plano de enfrentamento e motivo pessoal |
| RF09 | Indicar UBS e CAPS AD mais próximos |
| RF10 | Comunidade de apoio entre usuários |
| RF11 | Lembretes e mensagens de incentivo |
| RF12 | Armazenar os dados de forma segura (LGPD) |

Requisitos não funcionais: interface simples (RNF01), contador e SOS funcionam sem internet
(RNF02), disponibilidade (RNF03), dados de saúde protegidos e uso anônimo (RNF04), funciona em
qualquer celular (RNF05), resposta rápida (RNF06), código em camadas e módulos (RNF07).

---

## 2. Arquitetura e tecnologias

Arquitetura em 3 camadas, cliente-servidor:

```
[Celular: PWA React] --HTTPS/JSON--> [API FastAPI] --SQLAlchemy--> [Banco SQLite/PostgreSQL]
```

| Camada | Tecnologia | Versão | Equipe |
| --- | --- | --- | --- |
| Front-end | React + Vite, PWA com service worker próprio (`public/sw.js`) | React 18, Vite 6.4 (roda com Node 18+) | Henrique e Felipe |
| Back-end | Python + FastAPI + Uvicorn | Python 3.11+, FastAPI 0.162 | Yago e Oliver |
| Banco | SQLAlchemy 2 (estilo `Mapped`/`mapped_column`) | SQLAlchemy 2.1 | Daniel e Leonardo |
| Banco em desenvolvimento | SQLite (arquivo `vida_sem_fumaca.db`) | — | — |
| Banco na entrega | PostgreSQL no Amazon RDS (troca só a `DATABASE_URL` no `.env`), driver `psycopg` 3 | PostgreSQL 16 | — |
| Senha | bcrypt | 5.0 | Back |
| Token de login | JWT (PyJWT), algoritmo HS256, validade 7 dias | 2.15 | Back |
| Hospedagem (Sprint 5) | AWS us-east-2: app no Amplify Hosting; API numa EC2 (Ubuntu 24.04, serviço systemd) com HTTPS pelo CloudFront (plano Free); banco no RDS. Passo a passo: `docs/deploy-aws.md` | — | Todos |

Bibliotecas do back-end (`backend/requirements.txt`):

```
fastapi==0.162.0
uvicorn[standard]==0.54.0
SQLAlchemy==2.1.8
python-dotenv==1.2.4
bcrypt==5.0.0
PyJWT==2.15.1
email-validator==2.3.0
tzdata==2026.6
psycopg[binary]==3.3.9
```

Bibliotecas só de desenvolvimento (`backend/requirements-dev.txt`, não vão para o servidor):

```
-r requirements.txt
pytest==9.2.0
httpx2==2.16.2
```

Testes automáticos: `pytest` dentro de `backend`. Eles usam um banco **temporário** (criado pelo
`tests/conftest.py`), então nunca mexem no `vida_sem_fumaca.db` de ninguém. Toda regra nova de
negócio entra com teste.

Os mesmos testes rodam no PostgreSQL: `TESTES_DATABASE_URL=postgresql://...  pytest` (use um banco
vazio, só de testes: eles apagam as tabelas). No GitHub, o arquivo `.github/workflows/testes.yml`
roda tudo sozinho em cada Pull Request: back no SQLite e no PostgreSQL, build do front e
`npm audit`. PR com X vermelho não entra.

---

## 3. Estrutura de pastas

```
projeto/
├── CONTEXTO_IA.md            ← este arquivo
├── README.md                 ← como instalar e rodar (Windows e Linux)
├── amplify.yml               ← build do app no AWS Amplify (Sprint 5)
├── .github/workflows/testes.yml ← testes automáticos em todo PR (Sprint 5)
├── deploy/                   ← arquivos do servidor: preparar_servidor.sh, atualizar_servidor.sh, serviço systemd
├── .gitignore                ← ignora .env, .venv, *.db, node_modules, dist, .pytest_cache
├── docs/
│   ├── projeto-logico.md     ← modelo lógico, DER e dicionário de dados (equipe Banco)
│   ├── der.png               ← figura do DER para o documento do PI
│   └── deploy-aws.md         ← passo a passo do deploy na AWS (Sprint 5)
├── backend/
│   ├── requirements.txt      ← bibliotecas da API
│   ├── requirements-dev.txt  ← + pytest e httpx2 (só para quem desenvolve)
│   ├── pytest.ini            ← configuração dos testes
│   ├── .env.example          ← modelo do .env (sem segredos)
│   ├── .env                  ← NUNCA vai para o GitHub
│   ├── criar_banco.py        ← 1º: cria as tabelas e acrescenta colunas novas opcionais (migração simples)
│   ├── dados_iniciais.py     ← 2º: grava marcos e unidades (pode rodar de novo: não duplica, atualiza)
│   ├── dados/
│   │   ├── unidades_saude.csv← 479 UBS e 35 CAPS AD de São Paulo (dados públicos)
│   │   └── FONTES.md         ← de onde veio cada dado e o que falta conferir
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py           ← cria a API, CORS, inclui os routers, rota /health
│   │   ├── database.py       ← engine, SessionLocal, Base, get_db (FKs no SQLite; PostgreSQL com psycopg)
│   │   ├── limite_login.py   ← 5 senhas erradas em 15 min bloqueiam o e-mail por 15 min (Sprint 5)
│   │   ├── models.py         ← as 15 tabelas (equipe Banco)
│   │   ├── schemas.py        ← formatos de entrada/saída (Pydantic)
│   │   ├── seguranca.py      ← hash de senha, token JWT, usuario_atual, usuario_opcional
│   │   ├── regras.py         ← data_alvo, meta ativa, montar a resposta Usuario
│   │   ├── calculos.py       ← fórmulas puras da seção 4 (não acessa o banco; testadas)
│   │   ├── datas.py          ← UTC do banco ↔ dia de São Paulo
│   │   └── routers/
│   │       ├── auth.py       ← /auth/cadastro, /auth/login            (S1) ✅
│   │       ├── usuarios.py   ← /usuarios/me (S1) ✅ · /usuarios/{id}/seguir (S4) ✅
│   │       ├── registros.py  ← /registros                             (S2) ✅
│   │       ├── progresso.py  ← /progresso, /plano/hoje, /conquistas   (S2) ✅
│   │       ├── crises.py     ← /crises                                (S3) ✅
│   │       ├── unidades.py   ← /unidades                              (S3) ✅
│   │       ├── publicacoes.py← /publicacoes, apoio e comentários      (S4) ✅
│   │       └── conteudos.py  ← /conteudos                             (S4) ✅
│   └── tests/
│       ├── conftest.py       ← banco temporário só para os testes
│       ├── test_calculos.py  ← fórmulas da seção 4
│       ├── test_rotas_s2.py  ← rotas da Sprint 2 de ponta a ponta
│       ├── test_rotas_s3.py  ← crises, unidades e distância
│       ├── test_rotas_s4.py  ← comunidade, seguir e conteúdos
│       ├── test_producao.py  ← limite de login e CORS (Sprint 5)
│       └── test_banco.py     ← endereço do banco (PostgreSQL)
│       └── test_dados_iniciais.py ← CSV das unidades e o script de dados iniciais
└── frontend/
    ├── index.html
    ├── package.json
    ├── vite.config.js        ← sem "host: true" (ver seção 7)
    ├── .env.example          ← VITE_API_URL=http://127.0.0.1:8000
    ├── .env                  ← cópia do .env.example (NUNCA vai para o GitHub)
    ├── public/
    │   ├── manifest.webmanifest
    │   ├── icon.svg, icon-192.png, icon-512.png
    │   └── sw.js             ← service worker (offline)
    └── src/
        ├── main.jsx
        ├── App.jsx           ← troca de telas; mostra "Carregando..." enquanto confere o token
        ├── api.js            ← ÚNICO lugar com fetch: token, erros, de-para do usuário
        ├── state.jsx         ← dados do app: chama o api.js (ou o localStorage, onde ainda não há rota)
        ├── utils.js          ← formatação, datas locais, newId, listas de gatilhos e metas
        ├── styles.css
        ├── components/       ← Icons, Avatar, BottomNav, Modal, ReasonCard
        └── screens/          ← Login, Cadastro, Home, Comunidade, Sos, Progresso, Perfil, Unidades, Conteudos
```

Regras do front:
- **As telas nunca chamam `fetch`.** Caminho obrigatório: tela → função do `state.jsx` → `api()` do `api.js`.
- Os nomes da API (snake_case) só são traduzidos no `api.js` e no `state.jsx` (seção 8).
- Cálculos de progresso **não** são feitos no front: os números vêm prontos da API. O front só
  faz o contador "andar" entre uma consulta e outra (`tempoSemFumar`).
- Enquanto uma rota não existir, a função correspondente continua usando o localStorage.

---

## 4. Regras de negócio

### 4.1 Cadastro e login
- Login por **e-mail** e senha. O e-mail é guardado em minúsculas e é único.
- O **apelido** é o nome exibido no app e na comunidade (o app pode ser usado de forma anônima).
- Senha: de 8 a 72 caracteres, guardada **só como hash bcrypt**.
- O cadastro envia as 4 etapas de uma vez (perfil, consumo, gatilhos, porquê) e já devolve o token.

### 4.2 Datas e fuso horário
- O banco guarda datas e horas em **UTC**.
- Tudo que depende de "hoje" (limite do dia, fumados hoje, gráfico da semana) é calculado no
  fuso **America/Sao_Paulo**. Nunca use `toISOString()` no front para descobrir "hoje": isso usa
  UTC e faz o dia virar às 21h.
- As respostas da API trazem datas em ISO 8601 com fuso: `2026-11-13T10:00:00-03:00`.
- No back, use sempre as funções do `app/datas.py`: `agora_utc()` para gravar, `para_sp()` para
  responder, `hoje_sp()` para "hoje" e `inicio_do_dia_em_utc(dia)` para filtrar registros de um dia.
- No front, "hoje" é `dateKey()`/`todayKey()` do `utils.js` (data local do aparelho).

### 4.3 Data de início
- Perfil `fuma`: a data de início é o momento do cadastro.
- Perfil `parou`: `data_inicio = agora − dias_sem_fumar`.
- Ao trocar de perfil (`PATCH /usuarios/me`), a data de início vira o momento da troca.

### 4.4 Plano de redução (perfil `fuma`)
- `dia_plano = (dias inteiros desde a data de início, no fuso de SP) + 1`
- `limite_hoje = máximo(0, cigarros_por_dia − dia_plano)`
- Exemplo com 20 por dia: dia 1 → 19, dia 7 → 13, dia 20 → 0.
- `data_alvo = data_inicio + (cigarros_por_dia − 1) dias` (dia em que o limite chega a 0),
  calculada no cadastro e salva em `meta.data_alvo`.
- Mensagem do dia: `"Hoje o limite é 16. Amanhã, 15."`; com limite 1: `"... Amanhã, zero."`;
  com limite 0: `"Hoje é o seu dia de parar! Você chegou até aqui."`
- Quando o limite chega a 0, o front sugere trocar para o perfil `parou`.

### 4.5 Apoio (perfil `parou`)
- Sem limite diário (`limite_hoje = null`).
- `GET /plano/hoje` devolve os gatilhos, o motivo e **uma dica por dia**, alternando entre os
  gatilhos do usuário: `gatilho do dia = gatilhos[hoje.toordinal() % quantidade_de_gatilhos]`.
- As dicas ficam em `DICAS_POR_GATILHO` (`calculos.py`). Gatilho sem dica pronta recebe a mensagem
  padrão `"<gatilho> é um dos seus gatilhos. Quando ele aparecer, lembre do seu porquê."`
- Sem gatilhos: `"Lembre do seu porquê: <motivo>"`.

### 4.6 Cálculos do progresso (os dois perfis)
- `segundos_sem_fumar` = agora − último registro de `cigarro` (sem nenhum: desde a data de início).
- `dias_decorridos` = (agora − data de início) em dias, com fração.
- `cigarros_evitados = máximo(0, arredondar(cigarros_por_dia × dias_decorridos − cigarros_fumados_desde_o_início))`
- `arredondar` = .5 sempre para cima (`math.floor(x + 0.5)`), igual ao `Math.round` do JS.
  **Não use `round()` do Python**: ele arredonda 2.5 para 2 e front e back mostrariam números diferentes.
- `economia = cigarros_evitados × preco_maco ÷ cigarros_por_maco` (2 casas decimais).
- `vontades_vencidas` = quantidade de registros do tipo `vontade` desde a data de início.
- `fumados_hoje` = soma de `quantidade` dos registros `cigarro` desde a meia-noite de São Paulo.
- Todas essas fórmulas estão em `backend/app/calculos.py`, com testes em `tests/test_calculos.py`.
- Marcos de saúde (gravados na tabela `conquista` pelo `dados_iniciais.py`), atingidos por `segundos_sem_fumar`:

| Marco | Tempo | Texto |
| --- | --- | --- |
| 1 | 20 minutos | Batimentos e pressão começam a voltar ao normal |
| 2 | 12 horas | O monóxido de carbono no sangue volta ao normal |
| 3 | 2 dias | Olfato e paladar começam a melhorar |
| 4 | 2 semanas | A circulação melhora e caminhar fica mais fácil |
| 5 | 3 meses | A função dos pulmões aumenta |
| 6 | 1 ano | O risco de doença do coração cai pela metade |

- `data_obtida` de um marco = início da sequência atual sem fumar + tempo do marco. É **calculada**
  no `GET /conquistas`; no MVP a tabela `usuario_conquista` ainda não é preenchida.
- Fumou de novo? A sequência recomeça, e os marcos voltam a "não atingido". Isso é intencional.

### 4.7 Comunidade
- Categorias: `conquista` ou `ajuda`. O autor aparece só pelo apelido.
- Apoiar e seguir são **alternâncias**: chamar de novo desfaz.
- Ninguém segue a si mesmo. Só o autor apaga a própria publicação (apoios e comentários saem junto).
- Feed: mais recente primeiro, 20 por página. Filtros: categoria (`conquista`/`ajuda`) ou
  `seguindo=true` (só de quem a pessoa segue).
- `autor.dias_sem_fumar` = dias inteiros de `segundos_sem_fumar` do autor (mesma regra do `/progresso`).
- O feed **nunca** expõe e-mail: só `id_usuario`, `apelido`, `foto_perfil` e `dias_sem_fumar` (RNF04).
- Textos de publicação (até 500) e comentário (até 300) têm os espaços das pontas removidos; texto
  só com espaços é recusado (422).
- O front mostra a regra da comunidade ("não compartilhe telefone, endereço...") e, num pedido de
  ajuda, um atalho para o SOS.

### 4.7.1 Conteúdos educativos
- 5 textos curtos escritos pela equipe a partir de fontes oficiais (INCA e Prefeitura de SP), cada
  um com `fonte` e `link`. Ficam no `CONTEUDOS` do `dados_iniciais.py`.
- Categorias: `fissura`, `saude`, `abstinencia`, `tratamento`, `mitos`.
- O front guarda a última lista no aparelho (`vsf:conteudos`) para ler sem internet; sair da conta apaga.

### 4.8 SOS e funcionamento sem internet (RNF02)
- O SOS grava a crise (`POST /crises`) **e** um registro (`POST /registros`): `vontade` com
  `nivel_vontade = intensidade` se venceu; `cigarro` se fumou.
- Sem internet, esses dois envios entram numa **fila no aparelho** (`vsf:pendentes`) e são enviados
  quando a conexão volta (evento `online`) ou quando o app abre de novo. A Home mostra quantos
  estão esperando. A data e hora gravadas são as do envio (a API sempre define a hora).
- O app guarda a última cópia do perfil e do painel (`vsf:copia`). Assim, abre e mostra o contador
  e o "meu porquê" mesmo sem internet. Sair da conta apaga a cópia e a fila daquela conta.
- O token só é apagado quando a API responde **401**. Falta de internet nunca desloga ninguém.

### 4.9 Unidades de saúde (RF09)
- `distancia_km` = distância **em linha reta** (fórmula de Haversine, `calculos.distancia_km`),
  com 1 casa decimal. Serve para ordenar; o caminho real vem do botão "Como chegar" (Google Maps
  pelo endereço).
- O front arredonda a localização para **3 casas decimais** (uns 100 m) antes de enviar, e a API
  não grava a posição de ninguém (minimização de dados, LGPD).
- Posição dos CAPS AD é **aproximada** (1 a 3 km), e algumas UBS precisam ser conferidas: ver
  `backend/dados/FONTES.md`.
- A localização do navegador só funciona em `localhost` ou HTTPS. No celular pela rede
  (`npm run dev -- --host`, endereço `http://192.168...`) o navegador bloqueia; no deploy da
  Sprint 5 (HTTPS) funciona.

### 4.10 Fora da API no MVP
- A checklist "Metas de hoje" da home continua só no aparelho (localStorage).
- Recuperação de senha por e-mail e notificações push ficam para depois da entrega.

---

## 5. Banco de dados (modelo lógico final)

15 tabelas. Tipos no padrão SQLAlchemy. `PK` = chave primária, `FK` = chave estrangeira.

| Tabela | Colunas |
| --- | --- |
| `usuario` | `id_usuario` PK · `email` String(120) único · `senha_hash` String(255) · `apelido` String(40) · `perfil` String(10) (`fuma`/`parou`) · `data_inicio` DateTime (UTC) · `data_cadastro` DateTime · `motivo` Text · `foto_motivo` Text nulo · `foto_perfil` Text nulo · `lembretes` Boolean padrão falso |
| `meta` | `id_meta` PK · `id_usuario` FK · `tipo` String(20) (`reducao`/`manutencao`) · `consumo_inicial` Integer · `meta_diaria` Integer nulo · `preco_maco` Numeric(6,2) · `cigarros_por_maco` Integer padrão 20 · `data_alvo` Date nulo · `status` String(20) (`ativa`/`encerrada`) |
| `gatilho_usuario` | `id_gatilho_usuario` PK · `id_usuario` FK · `gatilho` String(40) |
| `registro_consumo` | `id_registro` PK · `id_usuario` FK · `tipo` String(10) (`cigarro`/`vontade`) · `data_hora` DateTime · `quantidade` Integer (cigarro ≥ 1, vontade = 0) · `gatilho` String(40) nulo · `nivel_vontade` Integer 1–5 nulo |
| `registro_crise` | `id_crise` PK · `id_usuario` FK · `data_hora` DateTime · `intensidade` Integer 1–5 · `estrategia` String(60) · `resultado` String(30) (`venceu`/`fumou`) |
| `conquista` | `id_conquista` PK · `titulo` String(80) · `descricao` Text · `tipo` String(20) (`saude`) · `criterio` String(80) (segundos sem fumar, ex.: `1200`) |
| `usuario_conquista` | `id_usuario` PK/FK · `id_conquista` PK/FK · `data_obtida` DateTime |
| `publicacao` | `id_publicacao` PK · `id_usuario` FK · `texto` String(500) · `data_hora` DateTime · `categoria` String(20) (`conquista`/`ajuda`) · `foto` Text nulo |
| `comentario` | `id_comentario` PK · `id_publicacao` FK · `id_usuario` FK · `texto` String(300) · `data_hora` DateTime |
| `apoio` | `id_usuario` PK/FK · `id_publicacao` PK/FK |
| `seguidor` | `id_seguidor` PK/FK → usuario · `id_seguido` PK/FK → usuario |
| `unidade_saude` | `id_unidade` PK · `nome` String(120) · `tipo` String(10) (`UBS`/`CAPS AD`) · `endereco` String(200) · `telefone` String(20) nulo · `latitude` Float · `longitude` Float |
| `usuario_unidade` | `id_usuario` PK/FK · `id_unidade` PK/FK |
| `conteudo` | `id_conteudo` PK · `titulo` String(120) · `categoria` String(40) · `resumo` Text · `data_publicacao` Date nulo · `fonte` String(120) nulo · `link` String(300) nulo (Sprint 4) |
| `usuario_conteudo` | `id_usuario` PK/FK · `id_conteudo` PK/FK |

Observações:
- A quantidade de apoios **não é uma coluna**: é a contagem (`COUNT`) da tabela `apoio`.
- A quantidade de comentários também é contagem.
- Toda FK para `usuario` usa `ondelete="CASCADE"`: apagar a conta apaga os dados da pessoa (LGPD).
  No SQLite isso só funciona porque o `database.py` liga `PRAGMA foreign_keys=ON`.
- Os valores permitidos (`fuma`/`parou`, notas 1–5 etc.) também são `CheckConstraint` no banco:
  defesa em profundidade, caso alguma validação do back falhe.
- Dados iniciais (seed) ficam no `backend/dados_iniciais.py`, que não duplica o que já existe:
  - ✅ os 6 marcos da seção 4.6 em `conquista` (Sprint 2);
  - ✅ 479 UBS e 35 CAPS AD de São Paulo em `unidade_saude`, lidos de
    `backend/dados/unidades_saude.csv` (Sprint 3). Unidade com mesmo `nome` e `tipo` é atualizada;
  - ✅ 5 conteúdos educativos em `conteudo`, com fonte oficial (Sprint 4). Mesmo `titulo` é atualizado.
- Coluna nova **opcional** no `models.py`: o `criar_banco.py` acrescenta sozinho (`ALTER TABLE ... ADD COLUMN`).
  Coluna obrigatória, renomeada ou apagada: apague o `.db` e crie de novo.
- Nunca guardar dados reais de pessoas em testes. Só dados inventados. (Unidades de saúde são
  serviços públicos, não pessoas: podem ser reais.)
- Projeto lógico completo, DER e dicionário de dados: `docs/projeto-logico.md`.

---

## 6. Contrato da API

### 6.1 Regras gerais
- Endereço em desenvolvimento: `http://127.0.0.1:8000`. Testes em `http://127.0.0.1:8000/docs`.
- JSON em português, snake_case. Dinheiro como número (`12.50`). Datas em ISO 8601 com fuso.
- Rotas com **Token** exigem o cabeçalho `Authorization: Bearer <access_token>`.
- Erros sempre como `{"detail": "mensagem"}`.

| Código | Quando |
| --- | --- |
| 200 / 201 / 204 | Sucesso (201 = criado, 204 = apagado, sem corpo) |
| 400 | Pedido impossível (ex.: seguir a si mesmo) |
| 401 | Sem token, token inválido ou vencido → front volta para o login |
| 403 | Tentando mexer no que não é seu |
| 404 | Não existe |
| 409 | Conflito (e-mail já cadastrado) |
| 422 | Campo inválido (o FastAPI responde sozinho) |

### 6.2 Validações

| Campo | Regra |
| --- | --- |
| `email` | E-mail válido, único |
| `senha` | 8 a 72 caracteres |
| `apelido` | 2 a 40 caracteres |
| `perfil` | `fuma` ou `parou` |
| `cigarros_por_dia` | 1 a 100 |
| `preco_maco` | 1 a 100, até 2 casas decimais |
| `cigarros_por_maco` | 1 a 40, padrão 20 |
| `dias_sem_fumar` | 0 a 3650 (só no perfil `parou`) |
| `gatilhos` | Até 15 textos de até 40 caracteres |
| `motivo` | 3 a 140 caracteres |
| `nivel_vontade`, `intensidade` | 1 a 5 |
| `texto` da publicação / do comentário | 1 a 500 / 1 a 300 caracteres |
| Fotos | Data URL de imagem já reduzida pelo front, até 700.000 caracteres (~500 KB) |

### 6.3 Rotas (22)

**Todas as 22 rotas estão prontas** (Sprints 0 a 4).

| Sprint | Método e rota | Acesso | Resposta |
| --- | --- | --- | --- |
| 0 | `GET /health` | Pública | `{"status": "ok", "banco": "conectado"}` |
| 1 | `POST /auth/cadastro` | Pública | 201 `Token` |
| 1 | `POST /auth/login` | Pública | 200 `Token` |
| 1 | `GET /usuarios/me` | Token | 200 `Usuario` |
| 1 | `PATCH /usuarios/me` | Token | 200 `Usuario` |
| 2 | `GET /progresso` | Token | 200 `Progresso` |
| 2 | `GET /plano/hoje` | Token | 200 `Plano` |
| 2 | `POST /registros` | Token | 201 `Registro` |
| 2 | `GET /registros?dias=7` | Token | 200 lista de `Registro` (1 a 90 dias, mais novo primeiro) |
| 2 | `GET /conquistas` | Token | 200 lista de `Conquista` |
| 3 | `POST /crises` | Token | 201 `Crise` |
| 3 | `GET /unidades?lat=&lng=&tipo=&limite=10&salvas=false` | Pública (token opcional) | 200 lista de `Unidade` (mais perto primeiro) |
| 3 | `POST /unidades/{id}/salvar` | Token | 200 `{"salva": true}` (alterna) |
| 4 | `GET /publicacoes?categoria=&seguindo=false&pagina=1` | Token | 200 `Feed` (20 por página) |
| 4 | `POST /publicacoes` | Token | 201 `Publicacao` |
| 4 | `DELETE /publicacoes/{id}` | Token | 204 (403 se não for o autor) |
| 4 | `POST /publicacoes/{id}/apoio` | Token | 200 `{"apoiado": true, "qtd_apoios": 25}` (alterna) |
| 4 | `GET /publicacoes/{id}/comentarios` | Token | 200 lista de `Comentario` (mais antigo primeiro) |
| 4 | `POST /publicacoes/{id}/comentarios` | Token | 201 `Comentario` |
| 4 | `POST /usuarios/{id}/seguir` | Token | 200 `{"seguindo": true}` (alterna; 400 se for você mesmo) |
| 4 | `GET /conteudos?categoria=&salvos=false` | Pública (token opcional) | 200 lista de `Conteudo` |
| 4 | `POST /conteudos/{id}/salvar` | Token | 200 `{"salvo": true}` (alterna) |

### 6.4 Formatos (JSON)

**Entrada de `POST /auth/cadastro`**
```json
{
  "email": "marcos@exemplo.com",
  "senha": "minhasenha123",
  "apelido": "Marcos",
  "perfil": "fuma",
  "cigarros_por_dia": 20,
  "preco_maco": 12.50,
  "cigarros_por_maco": 20,
  "dias_sem_fumar": null,
  "gatilhos": ["Café", "Estresse"],
  "motivo": "Pela minha filha e pela minha saúde",
  "foto_motivo": null
}
```

**Entrada de `POST /auth/login`**
```json
{ "email": "marcos@exemplo.com", "senha": "minhasenha123" }
```
Erro de login: sempre `401 {"detail": "E-mail ou senha incorretos."}`, exista ou não o e-mail.

**`Token`** (resposta de cadastro e login)
```json
{ "access_token": "eyJhbGciOi...", "token_type": "bearer", "usuario": { "...": "formato Usuario" } }
```

**`Usuario`**
```json
{
  "id_usuario": 1,
  "email": "marcos@exemplo.com",
  "apelido": "Marcos",
  "perfil": "fuma",
  "data_inicio": "2026-11-13T10:00:00-03:00",
  "cigarros_por_dia": 20,
  "preco_maco": 12.5,
  "cigarros_por_maco": 20,
  "data_alvo": "2026-12-02",
  "gatilhos": ["Café", "Estresse"],
  "motivo": "Pela minha filha e pela minha saúde",
  "foto_motivo": null,
  "foto_perfil": null,
  "lembretes": false
}
```

**Entrada de `PATCH /usuarios/me`** (só os campos que mudaram; todos opcionais)
```json
{ "apelido": "Marcão", "motivo": "Para correr com meu filho", "foto_motivo": null,
  "foto_perfil": null, "lembretes": true, "perfil": "parou" }
```
`apelido`, `motivo`, `lembretes` e `perfil` não aceitam `null`.

**`Progresso`**
```json
{
  "perfil": "fuma",
  "data_inicio": "2026-11-13T10:00:00-03:00",
  "dia_jornada": 4,
  "segundos_sem_fumar": 7200,
  "cigarros_evitados": 12,
  "economia": 7.50,
  "marcos_atingidos": 1,
  "limite_hoje": 16,
  "fumados_hoje": 3,
  "vontades_vencidas": 5
}
```

**`Plano`** — perfil `fuma`:
```json
{ "perfil": "fuma", "dia_plano": 4, "limite_hoje": 16, "fumados_hoje": 3,
  "reduzidos_ate_hoje": 4, "data_alvo": "2026-12-02", "mensagem": "Hoje o limite é 16. Amanhã, 15." }
```
Perfil `parou`:
```json
{ "perfil": "parou", "gatilhos": ["Festas", "Ansiedade"], "motivo": "Pela minha saúde",
  "mensagem": "Festas são um dos seus gatilhos. Tenha um plano antes de sair." }
```

**Entrada de `POST /registros`**
```json
{ "tipo": "cigarro", "gatilho": "Estresse", "quantidade": 1 }
```
```json
{ "tipo": "vontade", "gatilho": "Café", "nivel_vontade": 4 }
```
`quantidade`: no `cigarro` é de 1 a 40 (se não vier, vale 1); na `vontade` a API sempre grava 0.
`gatilho` é opcional (até 40 caracteres). A data e hora são definidas pela API, nunca pelo front.

**`Registro`**
```json
{ "id_registro": 31, "tipo": "cigarro", "gatilho": "Estresse", "quantidade": 1,
  "nivel_vontade": null, "data_hora": "2026-11-16T08:12:00-03:00" }
```

**`Conquista`**
```json
{ "id_conquista": 1, "titulo": "20 minutos", "descricao": "Batimentos e pressão começam a voltar ao normal",
  "segundos_necessarios": 1200, "atingida": true, "data_obtida": "2026-11-13T10:20:00-03:00" }
```

**Entrada de `POST /crises`** e **`Crise`**
```json
{ "intensidade": 4, "estrategia": "respiracao", "resultado": "venceu" }
```
```json
{ "id_crise": 8, "intensidade": 4, "estrategia": "respiracao", "resultado": "venceu",
  "data_hora": "2026-11-16T15:02:00-03:00" }
```
Valores de `estrategia`: `respiracao`, `agua`, `jogo`, `cvv`, `outra`.
Se `resultado` for `fumou`, o front também envia um `POST /registros` do tipo `cigarro`.

**`Unidade`**
```json
{ "id_unidade": 3, "nome": "UBS Santo Amaro - Dr. Sérgio Villaça Braga", "tipo": "UBS",
  "endereco": "R. Conde de Itu, 359 - Santo Amaro, 04741-000", "telefone": "(11) 5237-7068",
  "latitude": -23.647698, "longitude": -46.701792, "distancia_km": 2.4, "salva": false }
```
Parâmetros de `GET /unidades`:
- `lat` e `lng`: juntos ou nenhum (só um → 422). Com eles, ordena pela distância; sem eles,
  ordena pelo nome e `distancia_km` vem `null`.
- `tipo`: `UBS` ou `CAPS AD` (na URL: `CAPS%20AD`); sem `tipo`, traz as duas.
- `limite`: 1 a 50, padrão 10.
- `salvas=true`: só as unidades que a pessoa salvou (exige token; sem token → 401).
- Com token válido, `salva` diz se a pessoa salvou a unidade; sem token (ou token inválido), é
  sempre `false` e a rota funciona normalmente.
- `telefone` pode vir `null` (ainda não conferido).

**`Feed`** e **`Publicacao`**
```json
{
  "itens": [
    {
      "id_publicacao": 7,
      "autor": { "id_usuario": 3, "apelido": "Ana", "foto_perfil": null, "dias_sem_fumar": 7 },
      "texto": "Passei pela primeira semana limpa!",
      "categoria": "conquista",
      "foto": null,
      "data_hora": "2026-11-16T09:00:00-03:00",
      "qtd_apoios": 24,
      "qtd_comentarios": 5,
      "apoiado_por_mim": false,
      "seguindo_autor": true,
      "minha": false
    }
  ],
  "pagina": 1,
  "tem_mais": true
}
```
Entrada de `POST /publicacoes`: `{ "texto": "...", "categoria": "ajuda", "foto": null }` (`foto`: data URL de até ~500 KB, como a `foto_motivo`)
`DELETE` de quem não é o autor → 403; publicação que não existe → 404.

**`Comentario`**
```json
{ "id_comentario": 12, "autor": { "id_usuario": 5, "apelido": "João" },
  "texto": "Força! Bebe uma água e respira.", "data_hora": "2026-11-16T09:10:00-03:00" }
```
Entrada de `POST /publicacoes/{id}/comentarios`: `{ "texto": "..." }`

**`Conteudo`**
```json
{ "id_conteudo": 1, "titulo": "A vontade de fumar passa em poucos minutos", "categoria": "fissura",
  "resumo": "...", "data_publicacao": "2026-11-30",
  "fonte": "INCA – Você quer parar de fumar? (2014)", "link": "https://ninho.inca.gov.br/...",
  "salvo": false }
```
`salvos=true` exige token (sem token → 401). Sem token, `salvo` é sempre `false`.

---

## 7. Segurança (vale para todas as equipes)

1. **Anti-IDOR:** o usuário é sempre identificado pelo token (`Depends(usuario_atual)` no back).
   Rotas pessoais usam `/me`. Em rotas com `{id}`, conferir se o item pertence a quem está logado.
2. `senha_hash` nunca aparece em resposta nenhuma. A senha nunca é guardada no front.
3. A `SECRET_KEY` fica só no `.env`. Cada ambiente tem a sua. Gerar com:
   `python -c "import secrets; print(secrets.token_hex(32))"`
4. Ao validar o token, sempre informar o algoritmo (`algorithms=["HS256"]`), para recusar tokens sem assinatura.
5. CORS: só as origens listadas em `CORS_ORIGINS` no `.env`. Nunca `"*"`.
6. Nunca colar `.env`, senhas ou tokens no chat da IA, no Trello ou no WhatsApp.
7. O repositório é **público**: nada de dados reais de pessoas, nem em testes.
8. Login errado responde sempre a mesma mensagem, exista ou não o e-mail (evita descobrir quem
   tem conta).
9. Antes de todo `git add`: `git status -u`. Não podem aparecer `.env`, `*.db`, `.venv`,
   `node_modules` nem `.pytest_cache`.
10. Dependências do front: o `npm audit` está **zerado** desde a Sprint 5 (Vite 6.4.6). Nunca rode
    `npm audit fix --force` sem testar (ele troca versões e pode quebrar o app); o teste automático
    do GitHub barra PR com vulnerabilidade alta. O `vite.config.js` continua sem `host: true`.
11. Login: 5 senhas erradas para o mesmo e-mail em 15 minutos bloqueiam esse e-mail por 15 minutos
    (resposta 429, com a mensagem pronta). Conta também e-mail que não existe, para não revelar nada.
12. Produção (AWS): `SECRET_KEY` nova, gerada no servidor; `.env` com `chmod 600`, dono `vsf`; a API
    roda com o usuário `vsf` (sem poderes de administrador); só o CloudFront chega na porta 8000 e só
    a EC2 chega no banco; `CORS_ORIGINS` só com o endereço do Amplify; `MOSTRAR_DOCS=false` desliga
    o `/docs` se quiserem.

---

## 8. Ligação Front ↔ API (de-para)

O `api.js` (função `usuarioDaApi` e objeto `CAMPOS_DA_API`) e o `state.jsx` traduzem os nomes do
**usuário**. O resto do front continua com os nomes atuais. Os dados da Sprint 2 (`progresso`,
`plano`, `registros`, `conquistas`) chegam às telas **com os nomes da API**, sem tradução.

| Front (`state.jsx`) | API | Observação |
| --- | --- | --- |
| `email` | `email` | |
| `id` | `id_usuario` | |
| `name` | `apelido` | |
| `senha` | `senha` | Enviada só no cadastro/login; nunca guardada |
| `perfil` | `perfil` | `fuma` / `parou` |
| `cigsPerDay` | `cigarros_por_dia` | |
| `packPrice` | `preco_maco` | |
| `quitDays` | `dias_sem_fumar` | |
| `triggers` | `gatilhos` | |
| `reason` / `reasonPhoto` | `motivo` / `foto_motivo` | |
| `photo` | `foto_perfil` | |
| `reminders` | `lembretes` | |
| `startDate` (ms) | `data_inicio` (ISO) | `new Date(data_inicio).getTime()` |
| `cigsPerPack` / `targetDate` | `cigarros_por_maco` / `data_alvo` | |
| `addLog({ type, trigger, nivel })` | `POST /registros` `{tipo, gatilho, nivel_vontade}` | Depois recarrega o painel |
| `progresso`, `plano`, `registros`, `conquistas` | `GET /progresso`, `/plano/hoje`, `/registros?dias=7`, `/conquistas` | Carregados juntos por `carregarProgresso()` |
| `tempoSemFumar(agora)` | `segundos_sem_fumar` | Valor da API + tempo desde a consulta, para o contador andar |
| `carregarFeed(filtro, pagina)` | `GET /publicacoes` | filtro: `todos`, `conquista`, `ajuda`, `seguindo`. A tela usa os nomes da API (`autor.apelido`, `qtd_apoios`...) |
| `publicar({ texto, categoria, foto })` / `apagarPublicacao(id)` | `POST` / `DELETE /publicacoes` | |
| `apoiar(id)` | `POST /publicacoes/{id}/apoio` | Devolve `{ apoiado, qtd_apoios }` |
| `verComentarios(id)` / `comentar(id, texto)` | `GET` / `POST /publicacoes/{id}/comentarios` | |
| `seguir(idUsuario)` | `POST /usuarios/{id}/seguir` | Por `id_usuario`, não por nome |
| `buscarConteudos({ categoria, salvos })` / `salvarConteudo(id)` | `GET /conteudos` / `POST /conteudos/{id}/salvar` | |
Essas funções devolvem `{ ok: true, dados }` ou `{ ok: false, msg }` (função `chamar` do `state.jsx`).
| `registrarCrise({ intensidade, estrategia, resultado })` | `POST /crises` + `POST /registros` | Sem internet, vai para a fila (seção 4.8) |
| `buscarUnidades({ lat, lng, tipo, salvas })` | `GET /unidades` | Pede 15 unidades |
| `salvarUnidade(id)` | `POST /unidades/{id}/salvar` | Devolve `{ ok, salva }` |
| `pendentes` | (fila no aparelho) | Quantos envios esperam internet |

**Removidos do front** (não recriar): `computeStats()`, `dailyLimit()` e `MILESTONES` (Sprint 2;
os cálculos vêm da API), `addCrise()` (Sprint 3; trocado por `registrarCrise()`) e, na Sprint 4,
`addPost()`, `toggleSupport()`, `toggleFollow()`, os posts de exemplo (`seedPosts`) e os campos locais
`supported`/`following`.

Token: fica no `localStorage` com a chave `vsf:token` e vai em toda chamada como
`Authorization: Bearer ...`. Resposta 401 com token → o `api.js` apaga o token e dispara o evento
`vsf:sessao-expirada`; o `state.jsx` ouve esse evento e volta para o login.
Erros: o `api.js` transforma a resposta em mensagem pronta (`detail` da API, campo inválido no 422,
ou "Não foi possível falar com o servidor" sem internet). A tela só mostra `e.message`.

---

## 9. Mapa de rastreabilidade (o fluxo completo de cada função)

Use esta tabela para conferir se uma funcionalidade está ligada de ponta a ponta.

| RF | Funcionalidade | Tela (front) | Função no `state.jsx` | Rota (back) | Tabelas (banco) | Sprint | Situação |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RF01 | Login | `Login.jsx` | `login()` | `POST /auth/login` | `usuario` | 1 | ✅ |
| RF01, RF02, RF04 | Cadastro em 4 etapas | `Cadastro.jsx` | `register()` | `POST /auth/cadastro` | `usuario`, `meta`, `gatilho_usuario` | 1 | ✅ |
| RF11 | Perfil, porquê, lembretes | `Perfil.jsx` | `patchMe()` | `GET`/`PATCH /usuarios/me` | `usuario`, `meta` | 1 | ✅ |
| RF03, RF04 | Registrar cigarro ou vontade | `Home.jsx` (modal), `Sos.jsx` | `addLog()` | `POST /registros` | `registro_consumo` | 2 | ✅ |
| RF06 | Contador, economia, evitados | `Home.jsx`, `Progresso.jsx` | `progresso`, `tempoSemFumar()` | `GET /progresso` | `usuario`, `meta`, `registro_consumo`, `conquista` | 2 | ✅ |
| RF05 | Limite do dia / apoio | `Home.jsx` | `plano` | `GET /plano/hoje` | `meta`, `gatilho_usuario`, `registro_consumo` | 2 | ✅ |
| RF03 | Gráfico de 7 dias | `Progresso.jsx` | `registros` | `GET /registros?dias=7` | `registro_consumo` | 2 | ✅ |
| RF07 | Marcos de saúde | `Progresso.jsx` | `conquistas` | `GET /conquistas` | `conquista` | 2 | ✅ |
| RF08 | Botão SOS (crise) | `Sos.jsx` | `registrarCrise()` | `POST /crises` + `POST /registros` | `registro_crise`, `registro_consumo` | 3 | ✅ (funciona offline) |
| RF02, RF08 | Porquê no SOS sem internet | `Sos.jsx`, `ReasonCard.jsx` | cópia do perfil (`vsf:copia`) | `GET /usuarios/me` | `usuario` | 3 | ✅ |
| RF09 | UBS e CAPS AD próximos | `Unidades.jsx` (pelo card "Precisa de ajuda?" e pelo SOS) | `buscarUnidades()`, `salvarUnidade()` | `GET /unidades`, `POST /unidades/{id}/salvar` | `unidade_saude`, `usuario_unidade` | 3 | ✅ |
| RF10 | Feed, publicar e apagar | `Comunidade.jsx` | `carregarFeed()`, `publicar()`, `apagarPublicacao()` | `GET`/`POST`/`DELETE /publicacoes` | `publicacao` | 4 | ✅ |
| RF10 | Apoiar | `Comunidade.jsx` | `apoiar()` | `POST /publicacoes/{id}/apoio` | `apoio` | 4 | ✅ |
| RF10 | Comentar | `Comunidade.jsx` | `verComentarios()`, `comentar()` | `/publicacoes/{id}/comentarios` | `comentario` | 4 | ✅ |
| RF10 | Seguir | `Comunidade.jsx` | `seguir()` | `POST /usuarios/{id}/seguir` | `seguidor` | 4 | ✅ |
| — | Conteúdos educativos | `Conteudos.jsx` (card na Home) | `buscarConteudos()`, `salvarConteudo()` | `GET /conteudos`, `POST /conteudos/{id}/salvar` | `conteudo`, `usuario_conteudo` | 4 | ✅ |
| RF12, RNF04 | Segurança dos dados | todas | token em toda chamada (`api.js`) | `usuario_atual` | `usuario.senha_hash` | 1 | ✅ |
| — | Metas de hoje (checklist) | `Home.jsx` | `toggleGoal()` | (sem API) | (sem tabela) | — | fica no aparelho |

---

## 10. Como trabalhamos

### Sprints

| Sprint | Datas | Meta | Situação |
| --- | --- | --- | --- |
| 0 | 06/11 a 12/11 | Fundação: API no ar, banco criado, front abrindo | ✅ |
| 1 | 13/11 a 19/11 | Conta, login, cadastro e perfil | ✅ |
| 2 | 20/11 a 26/11 | Home com progresso real e registros | ✅ |
| 3 | 27/11 a 03/12 | SOS offline e mapa do SUS | ✅ |
| 4 | 04/12 a 10/12 | Comunidade e conteúdos | ✅ (entregue em 30/11) |
| 5 | 11/12 a 17/12 | Deploy na AWS, testes, apresentação | código ✅ (01/12) · deploy e apresentação a fazer |

### Git
- Ninguém envia direto para a `main`. Cada card do Trello vira uma branch: `s3-back-crises`,
  `s3-front-mapa`, `s3-banco-unidades`.
- Commits começam pela sprint: `S3: cria rota de crises`.
- Todo código entra por Pull Request revisado por outra equipe (Front revisa Back, Back revisa
  Banco, Banco revisa Front).
- Antes de todo `git add`: `git status -u`. O `.env` e o `.db` nunca podem aparecer.
- Antes de começar um card: `git checkout main` e `git pull`, depois `git checkout -b <branch>`.
- Os caminhos do `git add` são relativos à pasta em que o terminal está: na raiz use
  `git add backend/app/...`; dentro de `backend` use `git add app/...`.
- Card de back só vai para revisão com `pytest` passando.

### Definição de pronto (todo card)
- [ ] Funciona no celular
- [ ] Revisado por outra pessoa no Pull Request
- [ ] Nenhuma senha ou chave no código
- [ ] Testado no `/docs` (back) ou no navegador em modo celular (front)
- [ ] Back: `pytest` passando, com teste novo para a regra nova
- [ ] Nomes conferidos com este arquivo
- [ ] Este arquivo atualizado no mesmo PR, se o contrato mudou

### Checklist de integração (antes de pedir revisão)
- [ ] Os nomes de rotas, campos e tabelas são exatamente os deste arquivo
- [ ] A rota aparece no `/docs` e responde no formato da seção 6.4
- [ ] Os campos usados existem na tabela da seção 5
- [ ] O front chama a rota pelo `state.jsx` → `api.js`, com os nomes da seção 8
- [ ] Teste de ponta a ponta: ação na tela → resposta no `/docs` → linha nova no banco (SQLite Viewer)

---

## 11. Situação atual e pendências

**Feito (na `main`):**
- Sprint 0: repositório, `.gitignore`, API com `/health`, `database.py`, front abrindo.
- Sprint 1: `models.py` com as 15 tabelas, `criar_banco.py`, segurança (bcrypt, JWT,
  `usuario_atual`), cadastro, login e perfil ligados de ponta a ponta. Bugs do front corrigidos
  (`newId` no lugar de `crypto.randomUUID`, data local no `todayKey`, contraste, ícones PNG).
- Sprint 2: `calculos.py`, rotas `/registros`, `/progresso`, `/plano/hoje` e `/conquistas`,
  `dados_iniciais.py` com os marcos, testes automáticos (`pytest`), Home, Progresso e diário do
  front lendo da API (`api.js`).
- Sprint 3: `docs/projeto-logico.md` com DER e dicionário de dados; 479 UBS e 35 CAPS AD no
  `dados_iniciais.py`; rotas `/crises` e `/unidades`; SOS gravando na API com fila offline; app
  abre sem internet; tela "Ajuda perto de você".
- Sprint 4: comunidade real (publicar, apagar, apoiar, comentar, seguir, aba "Seguindo"); 5
  conteúdos educativos com fonte oficial e tela "Aprenda sobre parar"; migração simples no
  `criar_banco.py`.
- Sprint 5: PostgreSQL (driver, testes rodando nos dois bancos); limite de tentativas de login;
  `/docs` configurável; CORS sem credenciais; botão "voltar" do celular funcionando (histórico do
  navegador, endereços `#home`, `#sos`...); Vite 6.4.6 com `npm audit` zerado; testes automáticos
  no GitHub; arquivos de deploy e guia `docs/deploy-aws.md`.

**Pendências:**
- Banco: colocar o `docs/der.png` (versão da Sprint 4) no documento do PI (DER e Quadro 8);
  conferir os dados das unidades (lista em `backend/dados/FONTES.md`).
- Todos: fazer o deploy seguindo `docs/deploy-aws.md` e ensaiar o roteiro da etapa 10.
- Depois da apresentação: apagar os recursos da AWS (etapa 11 do guia).
- Ideias para depois da entrega: denunciar publicação/comentário (moderação); limite de
  publicações por minuto (anti-spam); apagar o próprio comentário.

**Decisões em aberto:**
- Token no `localStorage`: simples e suficiente para o MVP. Numa versão real, avaliar cookie
  `HttpOnly` (o JavaScript não consegue ler, o que protege contra roubo por XSS).
- O botão "voltar" foi resolvido com o histórico do navegador (sem `react-router`); se o app
  crescer, o `react-router` passa a valer a pena.

---

## 12. Modelos de pedido para a IA

Cole este arquivo inteiro e depois um destes pedidos:

**Banco**
```
Siga o CONTEXTO_IA.md acima. Este é o meu dados_iniciais.py atual: [cole].
Tarefa: [ex.: completar os telefones das UBS da região Leste no unidades_saude.csv], sem
duplicar o que já existe (as funções gravar_* atualizam pelo nome). Rode o pytest e cite a fonte
de cada dado no backend/dados/FONTES.md. Antes do código, liste o que vai
criar e alterar.
```

**Back-end**
```
Siga o CONTEXTO_IA.md acima. Estes são os arquivos atuais: [cole schemas.py, models.py e um router
pronto parecido, ex.: registros.py].
Tarefa: [ex.: permitir que o autor apague o próprio comentário], seguindo as seções 4 e 6.
Use usuario_atual para identificar o usuário e as funções do datas.py para datas.
Fórmulas vão no calculos.py. Inclua os testes em backend/tests (pytest, usando a fixture "cliente"
do conftest.py). Antes do código, liste o que vai criar e alterar.
```

**Front-end**
```
Siga o CONTEXTO_IA.md acima. Estes são os arquivos atuais: [cole api.js, state.jsx e a tela].
Tarefa: [ex.: mostrar um botão para apagar o próprio comentário] usando uma função do state.jsx
que chama a rota da seção 6 com api() do api.js, com os nomes da seção 8. Não use fetch dentro das telas.
Antes do código, liste as diferenças.
```

**Conferência de integração (qualquer equipe)**
```
Siga o CONTEXTO_IA.md acima. Confira se este código está de acordo com o contrato
(seções 5, 6 e 8). Liste cada divergência com: arquivo, o que está, o que deveria estar.
Não reescreva o código, só aponte.
```
