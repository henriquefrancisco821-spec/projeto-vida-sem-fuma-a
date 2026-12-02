# Vida Sem Fumaça

**App de apoio para quem quer parar de fumar, com foco no primeiro mês, o mais difícil.**
Projeto Integrador · Gestão da Tecnologia da Informação · Faculdade Senac Santo Amaro · 2026

🔗 **App no ar:** <https://vida-sem-fumaca.amplify.app>. Abra no celular e use "Adicionar à tela
inicial" para instalar.

| Equipe | Pessoas | Responsável por |
| --- | --- | --- |
| Front-end | Henrique e Felipe | O app que a pessoa usa (React) |
| Back-end | Yago e Oliver | A API: regras, cálculos e segurança (Python + FastAPI) |
| Banco de dados | Daniel e Leonardo | Modelo de dados, dados iniciais e documentação do banco |

> **Situação:** Sprints 0 a 5 concluídas. App publicado na AWS em 02/12/2026, com 22 rotas na API,
> 15 tabelas no banco e 115 testes automáticos passando.

**Sumário**
[1. O problema](#1-o-problema) ·
[2. A solução](#2-a-solução) ·
[3. Roteiro da demonstração](#3-roteiro-da-demonstração) ·
[4. Arquitetura](#4-arquitetura) ·
[5. Segurança e LGPD](#5-segurança-e-lgpd) ·
[6. Banco de dados](#6-banco-de-dados) ·
[7. Qualidade e testes](#7-qualidade-e-testes) ·
[8. Como trabalhamos](#8-como-trabalhamos) ·
[9. Limitações e próximos passos](#9-limitações-e-próximos-passos) ·
[10. Fontes](#10-fontes) ·
[11. Como rodar o projeto](#11-como-rodar-o-projeto-para-desenvolvedores)

---

## 1. O problema

Parar de fumar é difícil principalmente nos primeiros dias. A vontade vem em **crises curtas e
fortes**, quase sempre puxadas por um gatilho: café, estresse, bebida, depois de comer. Quem tenta
sozinho costuma ter três dificuldades:

- **Na hora da crise**, não tem nada à mão que ajude a atravessar os minutos mais fortes.
- **Não enxerga o próprio progresso.** O dinheiro economizado e a melhora da saúde ficam
  invisíveis, e a motivação some.
- **Não sabe onde buscar ajuda.** Muita gente não sabe que o SUS oferece tratamento gratuito
  contra o tabagismo na UBS.

## 2. A solução

Um **PWA**: um site que se instala no celular como um app, sem loja e sem ocupar espaço. Ele
atende dois perfis (as personas do documento do PI):

| Perfil | Persona | O que o app faz |
| --- | --- | --- |
| **Ainda fuma** e quer parar | Marcos, 38 anos, fuma há 20 anos | Plano de redução gradual: **1 cigarro a menos por dia** até zerar |
| **Já parou** e quer se manter | Beatriz, 25 anos, parou há 2 semanas | Apoio contra os gatilhos, com uma dica por dia e o seu "porquê" sempre à vista |

### Funcionalidades

| Requisito | Funcionalidade | Tela |
| --- | --- | --- |
| RF01, RF02, RF04 | Cadastro em 4 etapas: perfil, consumo, preço do maço, gatilhos e o **motivo pessoal** ("meu porquê") | Cadastro |
| RF03 | Registrar cigarro fumado ou vontade vencida, com gatilho e intensidade | Home |
| RF05 | Plano do dia: limite de cigarros (quem fuma) ou dica contra o gatilho (quem parou) | Home |
| RF06 | Contador de tempo sem fumar, cigarros evitados e **dinheiro economizado** | Home e Progresso |
| RF07 | 6 marcos de recuperação da saúde, de 20 minutos a 1 ano | Progresso |
| RF08 | **Botão SOS**: respiração guiada, o "meu porquê", estratégias e registro da crise. **Funciona sem internet** | SOS |
| RF09 | **UBS e CAPS AD mais próximos**, entre 479 UBS e 35 CAPS AD de São Paulo, com "Ligar" e "Como chegar" | Ajuda perto de você |
| RF10 | **Comunidade**: publicar conquistas ou pedidos de ajuda, apoiar, comentar e seguir | Comunidade |
| RF11 | Lembretes do "meu porquê" e 5 conteúdos educativos com fonte oficial | Perfil e Aprenda sobre parar |
| RF12 | Dados protegidos: senha criptografada, login por token e uso anônimo na comunidade | Todas |

Requisitos não funcionais atendidos: interface simples (RNF01), contador e SOS **sem internet**
(RNF02), no ar 24 horas na AWS (RNF03), uso anônimo pelo apelido (RNF04), funciona em qualquer
celular pelo navegador (RNF05), app leve, com 61 KB de JavaScript comprimido (RNF06), e código em
camadas e módulos (RNF07).

---

## 3. Roteiro da demonstração

Sugestão de ordem para a apresentação, uns 8 minutos. Use uma **conta de demonstração criada
antes**, com alguns dias de uso e publicações na comunidade, para as telas não abrirem vazias.

| # | Tela | O que mostrar | Por que importa |
| --- | --- | --- | --- |
| 1 | Instalação | Abrir o link no celular e "Adicionar à tela inicial" | Sem loja de apps e sem custo para o usuário |
| 2 | Cadastro | As 4 etapas, com destaque para o "meu porquê" | O motivo pessoal é o que sustenta a decisão de parar |
| 3 | Home | Contador, economia em reais, plano do dia, registrar uma vontade vencida | Progresso visível motiva |
| 4 | Progresso | Gráfico de 7 dias e marcos da saúde | Transforma o abstrato ("faz bem parar") em concreto |
| 5 | **SOS** | Respiração guiada, o porquê e a estratégia. **Ligar o modo avião e mostrar que continua funcionando** | A crise não espera ter sinal |
| 6 | Ajuda perto de você | Localização, UBS e CAPS AD mais próximos, "Como chegar" | Liga a pessoa ao tratamento gratuito do SUS |
| 7 | Aprenda sobre parar | Um conteúdo, com a fonte oficial | Informação confiável (INCA e Prefeitura de SP) |
| 8 | Comunidade | Publicar uma conquista, apoiar, comentar | Ninguém para sozinho, e todos aparecem só pelo apelido |
| 9 | Arquitetura e segurança | Seções 4 e 5 deste arquivo | Mostra que o app é seguro e está de fato em produção |

**Plano B:** se a internet da sala falhar, o SOS e o contador continuam funcionando, e isso já
demonstra o RNF02. Para as outras telas, levem prints ou um vídeo gravado antes.

---

## 4. Arquitetura

Arquitetura cliente-servidor em 3 camadas (app, API e banco), publicada na **AWS** (região
us-east-2, Ohio).

```mermaid
flowchart LR
    U["📱 Celular<br/>(app instalado)"] -->|HTTPS| A["AWS Amplify<br/>hospeda o app"]
    U -->|"HTTPS + JSON"| CF["CloudFront<br/>HTTPS + firewall (WAF)"]
    CF -->|"porta 8000<br/>(só o CloudFront entra)"| EC2["EC2<br/>API FastAPI"]
    EC2 -->|"porta 5432<br/>(só a EC2 entra)"| RDS[("RDS<br/>PostgreSQL 16")]
```

| Camada | Tecnologia | Onde roda |
| --- | --- | --- |
| App (front-end) | React 18 + Vite 6, PWA com service worker próprio | AWS Amplify Hosting |
| API (back-end) | Python 3.12, FastAPI, Uvicorn, JWT, bcrypt | AWS EC2 (Ubuntu 24.04), como serviço do sistema |
| HTTPS e firewall | CloudFront + AWS WAF | Rede global da AWS |
| Banco de dados | SQLAlchemy 2 + PostgreSQL 16 (SQLite no desenvolvimento) | AWS RDS, sem acesso público |

**Por que essa divisão?** Cada peça faz uma coisa só. O app pode ser trocado sem mexer no banco,
e o banco nunca fica exposto à internet. No desenvolvimento usamos SQLite (um arquivo, sem
instalar nada). Para ir para produção, trocamos **só uma linha de configuração**: o SQLAlchemy
fala com os dois bancos, e os 115 testes rodam nos dois.

Guia completo do deploy, passo a passo: [`docs/deploy-aws.md`](docs/deploy-aws.md).

---

## 5. Segurança e LGPD

O app guarda **dados de saúde** (consumo de cigarro, crises), que a LGPD trata como **dados
sensíveis**. Por isso, segurança foi requisito desde a Sprint 1, e não um detalhe deixado para
o fim.

**Na infraestrutura: defesa em profundidade.** São três "porteiros" em sequência, e cada um só
deixa passar quem vem do anterior:
1. **CloudFront com WAF:** só aceita HTTPS (o tráfego vai criptografado) e bloqueia ataques
   comuns antes de chegarem na API.
2. **Security group da EC2:** a porta da API só aceita o CloudFront. Testamos: acessar o servidor
   direto pelo IP **não funciona**.
3. **Security group do RDS:** o banco só aceita a EC2, e não tem endereço público.

**No servidor: privilégio mínimo.**
- A API roda com um usuário próprio (`vsf`), sem poderes de administrador.
- O arquivo de segredos (`.env`) só pode ser lido por esse usuário (`chmod 600`).
- A chave de assinatura dos tokens foi gerada no próprio servidor, e nunca passou por chat ou
  repositório.

**Na API:**
- **Senhas** guardadas só como hash **bcrypt**. Nem a equipe consegue ver a senha de ninguém.
- **Login por token JWT** com validade de 7 dias. O usuário é **sempre** identificado pelo token,
  nunca por um número enviado pelo app. Isso impede que uma pessoa veja os dados de outra (falha
  conhecida como IDOR).
- **Limite de tentativas de login:** 5 senhas erradas bloqueiam aquele e-mail por 15 minutos,
  contra quem tenta adivinhar senhas.
- **A mensagem de login errado é sempre a mesma**, exista o e-mail ou não. Assim, ninguém
  descobre quem tem conta.
- **CORS** liberado só para o endereço do app, nunca para "qualquer site".

**Nos dados (LGPD): minimização e anonimato.**
- Na comunidade, as pessoas aparecem **só pelo apelido**. O e-mail nunca sai da API.
- A localização é **arredondada no celular** (uns 100 metros) antes de ser enviada, e a API não a
  grava. Serve só para calcular a distância.
- **Apagar a conta apaga todos os dados da pessoa** (exclusão em cascata no banco).
- O repositório é público, então **não há nenhum dado real de pessoas** nele, nem nos testes.

**No código:**
- Nenhuma senha ou chave no código, e o `.env` nunca vai para o GitHub.
- O `npm audit` está zerado: nenhuma vulnerabilidade conhecida nas bibliotecas do app.
- Todo Pull Request passa por testes automáticos e revisão de outra equipe.

---

## 6. Banco de dados

**15 tabelas**, modeladas pela equipe de Banco. O modelo lógico completo, o DER e o dicionário de
dados estão em [`docs/projeto-logico.md`](docs/projeto-logico.md).

![DER do Vida Sem Fumaça](docs/der.png)

| Grupo | Tabelas |
| --- | --- |
| Pessoa e plano | `usuario`, `meta`, `gatilho_usuario` |
| Diário | `registro_consumo`, `registro_crise` |
| Saúde | `conquista`, `usuario_conquista` |
| Comunidade | `publicacao`, `comentario`, `apoio`, `seguidor` |
| Ajuda do SUS | `unidade_saude`, `usuario_unidade` |
| Conteúdos | `conteudo`, `usuario_conteudo` |

Destaques:
- **Regras também no banco:** valores permitidos (perfil `fuma`/`parou`, notas de 1 a 5) são
  `CHECK` no próprio banco. Se uma validação da API falhar, o banco ainda barra o dado errado.
- **Contagens não são colunas:** a quantidade de apoios e de comentários é calculada (`COUNT`).
  Assim, o número nunca fica desatualizado.
- **Dados iniciais carregados por script** (`dados_iniciais.py`), que pode rodar várias vezes sem
  duplicar nada: 6 marcos da saúde, 514 unidades de saúde e 5 conteúdos educativos.
- **Unidades de saúde** vêm de dados abertos do GeoSampa (Prefeitura de São Paulo), com
  coordenadas convertidas para latitude e longitude. A conferência dos dados está documentada
  em [`backend/dados/FONTES.md`](backend/dados/FONTES.md).

---

## 7. Qualidade e testes

| O quê | Como |
| --- | --- |
| **115 testes automáticos** no back-end (`pytest`) | Cobrem cálculos, regras de negócio, segurança e as 22 rotas |
| Rodam em **dois bancos** | SQLite e PostgreSQL, os mesmos testes |
| **Integração contínua** (GitHub Actions) | Em todo Pull Request: testes do back nos dois bancos, build do app e `npm audit`. Com o X vermelho, o PR não entra |
| **Revisão cruzada** | Front revisa Back, Back revisa Banco, Banco revisa Front. Ninguém envia direto para a `main` |
| **Testes de ponta a ponta** | A cada sprint, o fluxo completo: tela, API e linha nova no banco |
| **Teste em produção** | `/health` pelo HTTPS respondendo `{"status":"ok","banco":"conectado"}`; acesso direto ao servidor bloqueado; app testado no celular com dados móveis |

**Exemplo de cuidado com detalhe:** o `round()` do Python arredonda 2,5 para 2, e o `Math.round`
do JavaScript arredonda para 3. Se cada lado usasse o seu, o app e a API mostrariam números
diferentes de cigarros evitados. Os dois usam a mesma regra, e há teste garantindo isso.

---

## 8. Como trabalhamos

**Scrum com sprints de uma semana**, cards no Trello e código no GitHub.

| Sprint | Meta | Entregue |
| --- | --- | --- |
| 0 | Fundação: API no ar, banco criado, app abrindo | ✅ |
| 1 | Conta, login, cadastro e perfil | ✅ |
| 2 | Home com progresso real, diário, plano do dia, marcos de saúde | ✅ |
| 3 | SOS sem internet e unidades do SUS mais próximas | ✅ |
| 4 | Comunidade e conteúdos educativos | ✅ |
| 5 | PostgreSQL, segurança de produção e **deploy na AWS** | ✅ (no ar em 02/12) |

**Regras do time:**
- Cada card vira uma branch (ex.: `s3-back-crises`), e todo código entra por Pull Request revisado.
- O arquivo [`CONTEXTO_IA.md`](CONTEXTO_IA.md) é o **contrato entre as equipes**: rotas, campos,
  tabelas e regras. Como cada equipe usou IA separadamente, esse arquivo foi o que garantiu que as
  três partes se encaixassem. Mudou o contrato? O arquivo é atualizado no mesmo PR.
- **Definição de pronto:** funciona no celular, foi revisado, não tem senha no código, os testes
  passam e o contrato está atualizado.

---

## 9. Limitações e próximos passos

O que **sabemos** que falta, e como faríamos numa versão real:

| Limitação atual | Próximo passo |
| --- | --- |
| Lembretes aparecem dentro do app; ainda não há notificação no celular | Notificações push |
| Não há recuperação de senha | "Esqueci minha senha" por e-mail |
| A comunidade não tem denúncia nem moderação | Botão de denunciar e limite de publicações por minuto (anti-spam) |
| O token fica no `localStorage` do navegador | Cookie `HttpOnly`, que o JavaScript não consegue ler (mais proteção contra roubo de sessão) |
| A posição dos CAPS AD é aproximada (1 a 3 km) | Conferir as coordenadas exatas com a Prefeitura |
| Unidades só da cidade de São Paulo | Usar a base nacional do CNES (Ministério da Saúde) |
| O servidor é temporário (créditos da AWS) | Hospedagem permanente e domínio próprio |

---

## 10. Fontes

- **INCA (Instituto Nacional de Câncer):** base dos textos educativos, como o folheto *Você quer
  parar de fumar?*. Cada texto mostra a sua fonte e o link no próprio app.
- **Prefeitura de São Paulo:** página sobre tratamento do tabagismo, e endereços e telefones das
  UBS e dos CAPS AD.
- **GeoSampa (Prefeitura de São Paulo):** localização das UBS.
- Fontes dos conteúdos, com links: `CONTEUDOS` em
  [`backend/dados_iniciais.py`](backend/dados_iniciais.py). Fontes das unidades e o que foi
  conferido: [`backend/dados/FONTES.md`](backend/dados/FONTES.md).

> O app **não substitui** acompanhamento profissional. Ele apoia a pessoa e a encaminha ao
> tratamento gratuito do SUS. Em emergência: **192 (SAMU)**. Apoio emocional: **188 (CVV)**.
> Dúvidas sobre o SUS: **136 (Disque Saúde)**.

---

## 11. Como rodar o projeto (para desenvolvedores)

> **Vai usar IA?** Entregue primeiro o arquivo [`CONTEXTO_IA.md`](CONTEXTO_IA.md) inteiro. Ele é a
> fonte da verdade do projeto.

### 11.1 O que instalar antes (uma vez só)

| Programa | Versão | Como conferir |
| --- | --- | --- |
| Git | qualquer recente | `git --version` |
| Python | 3.11 ou mais novo | Windows: `python --version` · Linux: `python3 --version` |
| Node.js e npm | Node 18 ou mais novo | `node --version` e `npm --version` |

- **Windows:** `winget install Git.Git Python.Python.3.12 OpenJS.NodeJS.LTS` (feche e abra o terminal depois).
- **Linux (Ubuntu):** `sudo apt install git python3 python3-venv python3-pip nodejs npm`

Depois, baixe o projeto:

```bash
git clone https://github.com/henriquefrancisco821-spec/projeto-vida-sem-fuma-a.git
cd projeto-vida-sem-fuma-a
```

### 11.2 Back-end (API)

Todos os comandos desta parte são rodados **dentro da pasta `backend`**.

#### 11.2.1 Ambiente virtual e bibliotecas

**Linux**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

**Windows (PowerShell)**
```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

Deu certo quando o terminal mostra `(.venv)` no começo da linha.
O `requirements-dev.txt` instala as bibliotecas da API **e** as dos testes.

> Windows: se o PowerShell disser que "a execução de scripts foi desabilitada", rode uma vez
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` e tente de novo.

#### 11.2.2 Arquivo `.env` (configurações secretas)

Copie o modelo:

- Linux: `cp .env.example .env`
- Windows: `Copy-Item .env.example .env`

Gere uma chave secreta só sua:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Abra o `.env` no editor e troque o valor de `SECRET_KEY` pela chave gerada. Fica assim (com a sua chave):

```
DATABASE_URL=sqlite:///./vida_sem_fumaca.db
SECRET_KEY=<a chave que o comando gerou>
CORS_ORIGINS=http://localhost:5173
```

> **Segurança:** o `.env` nunca vai para o GitHub (o `.gitignore` já impede) e nunca deve ser
> colado no chat de IA, no Trello ou no WhatsApp. Quem tiver a `SECRET_KEY` consegue criar
> crachás de login falsos. Cada pessoa gera a sua.

#### 11.2.3 Criar o banco e os dados iniciais

A ordem importa: primeiro as tabelas, depois os dados.

```bash
python criar_banco.py
python dados_iniciais.py
```

Saída esperada (resumida):

```
Banco pronto com 15 tabelas: ...
Marcos de saúde: 6 criados agora, 6 no banco.
Unidades de saúde: 514 criadas e 0 atualizadas agora; 479 UBS e 35 CAPS AD no banco.
Conteúdos educativos: 5 criados e 0 atualizados agora; 5 no banco.
```

Isso cria o arquivo `vida_sem_fumaca.db`. Pode rodar o `dados_iniciais.py` de novo quando quiser:
ele não duplica nada (na segunda vez mostra `0 criados agora` e `0 criadas e 0 atualizadas`).
Se alguém corrigir um telefone no `backend/dados/unidades_saude.csv`, é só rodar de novo.

#### 11.2.4 Rodar os testes

```bash
pytest
```

Esperado: todos passando (`115 passed` no fim da Sprint 5). Os testes usam um banco temporário
próprio, então não mexem no seu `vida_sem_fumaca.db`.

#### 11.2.5 Ligar a API

```bash
uvicorn app.main:app --reload
```

- Documentação e testes manuais: <http://127.0.0.1:8000/docs>
- Saúde da API: <http://127.0.0.1:8000/health> → `{"status":"ok","banco":"conectado"}`

Deixe este terminal aberto. `Ctrl + C` desliga a API.

### 11.3 Front-end (app)

Abra **outro terminal** (a API continua ligada no primeiro) e vá para a pasta `frontend`:

```bash
cd frontend
npm install
```

Crie o `.env` do front a partir do modelo:

- Linux: `cp .env.example .env`
- Windows: `Copy-Item .env.example .env`

Ligue o app:

```bash
npm run dev
```

Abra <http://localhost:5173>. Use o modo celular do navegador (`F12` → ícone de celular) para ver
como no aparelho.

> **Testar no celular de verdade:** `npm run dev -- --host` e abra no celular o endereço
> "Network" que aparecer. Faça isso **só em Wi-Fi de confiança**: com `--host`, qualquer
> aparelho da mesma rede consegue acessar o seu servidor de desenvolvimento. Nesse modo o
> navegador do celular **não libera a localização** (só libera em `localhost` ou HTTPS), então a
> tela "Ajuda perto de você" só mostra a aba "Salvas". No computador, em `localhost`, funciona.
>
> **`npm audit`:** está zerado desde a Sprint 5. **Nunca rode `npm audit fix --force`**: ele troca
> versões sem testar e pode quebrar o app.

### 11.4 Resumo do dia a dia

Com tudo instalado, para trabalhar você só precisa de dois terminais:

| Terminal 1 (API) | Terminal 2 (app) |
| --- | --- |
| `cd backend` | `cd frontend` |
| Linux: `source .venv/bin/activate` · Windows: `.venv\Scripts\Activate.ps1` | `npm run dev` |
| `uvicorn app.main:app --reload` | abrir <http://localhost:5173> |

Depois de um `git pull` que trouxe mudanças, rode de novo, conforme o caso:
- mudou `requirements*.txt` → `pip install -r requirements-dev.txt`
- mudou `package.json` → `npm install`
- mudou `dados_iniciais.py` → `python dados_iniciais.py`
- mudou `models.py` → `python criar_banco.py` e depois `python dados_iniciais.py`. Tabela nova ou
  coluna nova **opcional**: o `criar_banco.py` cria/acrescenta sozinho e mostra
  `Colunas acrescentadas agora: ...` (foi o caso da Sprint 4). Se ele pedir, apague o
  `vida_sem_fumaca.db` e rode os dois de novo (você perde só os dados de teste da sua máquina)

### 11.5 Como contribuir (Git)

1. Atualize a `main` e crie a branch do card:
   ```bash
   git checkout main
   git pull
   git checkout -b s3-back-crises
   ```
2. Programe e teste (`pytest` no back; navegador no front).
3. Confira **o que** vai entrar no commit:
   ```bash
   git status -u
   ```
   Não podem aparecer: `.env`, `*.db`, `.venv/`, `node_modules/`, `.pytest_cache/`.
4. Adicione só os arquivos do card, faça o commit e envie:
   ```bash
   git add backend/app/routers/crises.py backend/tests/test_crises.py
   git commit -m "S3: cria rota de crises"
   git push -u origin s3-back-crises
   ```
   Os caminhos do `git add` são relativos à pasta em que o terminal está.
5. Abra o Pull Request no GitHub. Revisão cruzada: **Front revisa Back, Back revisa Banco, Banco
   revisa Front**. Ninguém envia direto para a `main`.
6. Mudou rota, campo, tabela ou regra? Atualize o `CONTEXTO_IA.md` **no mesmo PR**.

### 11.6 Problemas comuns

| Erro | Causa | Solução |
| --- | --- | --- |
| `No module named 'app'` | `uvicorn` rodado fora da pasta `backend` | `cd backend` e rode de novo |
| `No module named 'dotenv'` (ou `fastapi`, `bcrypt`...) | `.venv` não ativado, ou bibliotecas não instaladas | Ative o `.venv` e rode `pip install -r requirements-dev.txt` |
| `no such table: ...` | Banco ainda não criado ou desatualizado | `python criar_banco.py` e `python dados_iniciais.py` |
| Marcos de saúde não aparecem na tela de Progresso | Faltou o `dados_iniciais.py` | `python dados_iniciais.py` |
| "Nenhuma unidade encontrada" na tela de ajuda | Faltou o `dados_iniciais.py` depois do `git pull` da Sprint 3 | `python dados_iniciais.py` |
| "Não conseguimos a sua localização" | Permissão negada ou app aberto por `http://192.168...` | Permita a localização no navegador; no computador use `localhost` |
| App mostra "Não foi possível falar com o servidor" | API desligada | Ligue a API (seção 11.2.5) |
| Erro de CORS no console do navegador | App aberto em `127.0.0.1:5173` em vez de `localhost:5173` | Use <http://localhost:5173> (é o endereço liberado em `CORS_ORIGINS`) |
| `npm: command not found` | Node.js não instalado | Seção 11.1 |
| `pathspec ... did not match any files` no `git add` | Caminho relativo à pasta errada | Confira em que pasta o terminal está (`pwd`) |
| `ZoneInfoNotFoundError` (Windows) | Faltou o pacote `tzdata` | `pip install -r requirements-dev.txt` |
| `No module named 'psycopg'` | Faltou instalar a biblioteca nova da Sprint 5 | `pip install -r requirements-dev.txt` |
| "Muitas tentativas de login" | 5 senhas erradas seguidas no mesmo e-mail | Espere 15 minutos, ou reinicie a API no seu computador (a contagem fica na memória) |
| Tela antiga depois de atualizar o app | Cache do service worker | Recarregue com `Ctrl + Shift + R` |

### 11.7 Estrutura

```
projeto/
├── CONTEXTO_IA.md   ← fonte da verdade (contrato, regras, situação)
├── README.md        ← este arquivo
├── backend/         ← API FastAPI, modelos do banco, testes
├── frontend/        ← PWA React + Vite
├── deploy/          ← scripts e serviço do servidor da AWS
├── docs/            ← projeto lógico do banco e guia de deploy na AWS
├── amplify.yml      ← build do app no AWS Amplify
└── .github/         ← testes automáticos em todo Pull Request
```

Detalhes de cada arquivo: seção 3 do `CONTEXTO_IA.md`.

### 11.8 Atualizar a versão no ar (AWS)

O passo a passo completo do deploy está em [`docs/deploy-aws.md`](docs/deploy-aws.md). Depois que
uma mudança entra na `main`:

- **Mudou o back-end:** no terminal da EC2 (EC2 Instance Connect), rode
  `sudo bash /opt/vida-sem-fumaca/deploy/atualizar_servidor.sh`. Ele baixa o código, atualiza o
  banco e reinicia a API. Pronto quando aparecer `API no ar.`
- **Mudou o front-end:** no seu computador, dentro de `frontend`:
  ```bash
  VITE_API_URL=<endereço do CloudFront> npm run build
  cd dist && zip -r ../app.zip . && cd ..
  ```
  Depois, no console do Amplify: app `vida-sem-fumaca` → **Deploy updates** → envie o `app.zip`.
  O `app.zip` **não** vai para o Git.
- **Segredos de produção** (senha do banco, `SECRET_KEY`) ficam só no `.env` do servidor e no
  gerenciador de senhas da equipe. Nunca no repositório, no chat da IA ou no WhatsApp.
