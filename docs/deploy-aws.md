# Deploy na AWS — Vida Sem Fumaça

> Sprint 5 · Conta AWS no plano grátis (créditos), região **us-east-2 (Ohio)**.
> Siga as etapas **na ordem**. Cada uma termina com um "Pronto quando", para conferir antes de seguir.

## Como vai ficar

```
 Celular / navegador
        │  HTTPS
        ├──────────────► Amplify Hosting ............ o app (React): https://main.xxxx.amplifyapp.com
        │  HTTPS
        └──────────────► CloudFront (plano Free) .... HTTPS da API: https://dxxxx.cloudfront.net
                               │  HTTP, porta 8000 (só o CloudFront entra)
                               ▼
                         EC2 Ubuntu 24.04 ........... a API (FastAPI) rodando como serviço
                               │  porta 5432 (só a EC2 entra)
                               ▼
                         RDS PostgreSQL 16 .......... o banco (sem acesso pela internet)
```

Três portas, três "porteiros" (Security Groups):
- **Internet → CloudFront:** só HTTPS.
- **CloudFront → EC2:** só a porta 8000, e só os endereços do CloudFront.
- **EC2 → RDS:** só a porta 5432, e só a EC2.

Ninguém de fora fala direto com a EC2 nem com o banco. Isso é **defesa em camadas**.

**Custo:** todos os serviços consomem os **créditos** do plano grátis (estimativa: na casa de 1
dólar por dia, somando EC2, RDS e IP público; o CloudFront fica no plano Free, de 0 dólar). Confira
o saldo semanalmente em **Credits**. Depois da apresentação, siga a etapa 11 para desligar tudo.

**Regra de ouro dos segredos:** a senha do banco e a `SECRET_KEY` só existem em dois lugares: no
gerenciador de senhas de quem fez o deploy e no `.env` do servidor. Nunca no GitHub, no chat, no
Trello ou no WhatsApp.

---

## Etapa 1 — Gerar os segredos (no seu computador)

Gere a senha do banco (só letras, números, `-` e `_`, para não quebrar o endereço do banco):

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(24))"
```

Guarde essa senha no seu gerenciador de senhas com o nome "RDS vida-sem-fumaca".
A `SECRET_KEY` será gerada **no próprio servidor**, na etapa 5.

**Pronto quando:** a senha do banco está guardada.

---

## Etapa 2 — Servidor da API (EC2)

Console → pesquise **EC2** → **Launch instance** (Executar instância):

| Campo | Valor |
| --- | --- |
| Name | `vsf-api` |
| AMI | **Ubuntu Server 24.04 LTS** (64-bit x86) |
| Instance type | `t3.micro` |
| Key pair | **Proceed without a key pair** (vamos entrar pelo navegador, com o EC2 Instance Connect) |
| Network settings → **Edit** | Auto-assign public IP: **Enable** |
| Firewall | **Create security group**, nome `vsf-api-sg` |
| Storage | 10 GiB, gp3 |

Regras de entrada (inbound) do `vsf-api-sg` (apague a regra de SSH "Anywhere" que o console sugere):

| Tipo | Porta | Origem (Source) | Para quê |
| --- | --- | --- | --- |
| SSH | 22 | Prefix list `com.amazonaws.us-east-2.ec2-instance-connect` | Terminal pelo navegador (EC2 Instance Connect) |
| Custom TCP | 8000 | Prefix list `com.amazonaws.global.cloudfront.origin-facing` | Só o CloudFront chega na API |

Clique em **Launch instance**.

Depois, deixe o endereço fixo: **EC2 → Elastic IPs → Allocate Elastic IP address → Allocate**, e
em seguida **Actions → Associate Elastic IP address → Instance: vsf-api → Associate**. Sem isso, o
endereço da EC2 muda toda vez que ela reinicia, e o CloudFront perde o caminho.

**Pronto quando:** a instância `vsf-api` está **Running**, com um Elastic IP. Anote o
**Public IPv4 DNS** dela (algo como `ec2-3-xx-xx-xx.us-east-2.compute.amazonaws.com`).

---

## Etapa 3 — Banco (RDS PostgreSQL)

Console → pesquise **RDS** → **Create database**:

| Campo | Valor |
| --- | --- |
| Creation method | **Standard create** |
| Engine | **PostgreSQL**, versão 16 |
| Templates | **Free tier** (ou **Sandbox**, se for o que aparecer) |
| DB instance identifier | `vsf-banco` |
| Master username | `vsf_admin` |
| Credentials management | **Self managed**, cole a senha da etapa 1 |
| Instance class | `db.t4g.micro` |
| Storage | 20 GiB, gp3, **desmarque** "Enable storage autoscaling" |
| Availability | **Single-AZ** |
| Connectivity | **Connect to an EC2 compute resource** → escolha `vsf-api` |
| Public access | **No** |
| Additional configuration → Initial database name | `vida_sem_fumaca` |
| Backup retention | 1 dia |
| Encryption | deixe **ligada** (padrão) |

Ao escolher "Connect to an EC2 compute resource", o próprio RDS cria os Security Groups para que
**só a `vsf-api`** consiga falar com o banco.

Clique em **Create database** e espere uns 10 minutos.

**Pronto quando:** o `vsf-banco` está **Available**. Anote o **Endpoint** dele (aba
Connectivity & security), algo como `vsf-banco.xxxxxxxx.us-east-2.rds.amazonaws.com`.

---

## Etapa 4 — Preparar o servidor

EC2 → selecione `vsf-api` → **Connect** → aba **EC2 Instance Connect** → **Connect**.
Abre um terminal no navegador. Nele:

```bash
curl -fsSLO https://raw.githubusercontent.com/henriquefrancisco821-spec/projeto-vida-sem-fuma-a/main/deploy/preparar_servidor.sh
less preparar_servidor.sh        # LEIA antes de rodar (q para sair)
sudo bash preparar_servidor.sh
```

> **Segurança:** nunca rode `curl ... | sudo bash` direto. Baixe, leia e só então rode: um script
> com `sudo` pode fazer qualquer coisa no servidor.

O script instala Python e Git, cria o usuário `vsf` (que roda a API, sem poderes de administrador),
baixa o código em `/opt/vida-sem-fumaca` e instala o serviço da API.

**Pronto quando:** aparece `Pronto. Próximo passo: criar /opt/vida-sem-fumaca/backend/.env`.

---

## Etapa 5 — O `.env` do servidor

Ainda no terminal da EC2, gere a `SECRET_KEY` **nova** (nunca reaproveite a do seu computador):

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Crie o arquivo, que só o usuário `vsf` consegue ler:

```bash
sudo -u vsf nano /opt/vida-sem-fumaca/backend/.env
```

Conteúdo (troque o que está em MAIÚSCULAS):

```
DATABASE_URL=postgresql://vsf_admin:SENHA-DA-ETAPA-1@ENDPOINT-DO-RDS:5432/vida_sem_fumaca
SECRET_KEY=A-CHAVE-QUE-VOCE-ACABOU-DE-GERAR
CORS_ORIGINS=http://localhost:5173
MOSTRAR_DOCS=true
```

Salve (`Ctrl + O`, Enter, `Ctrl + X`) e proteja:

```bash
sudo chmod 600 /opt/vida-sem-fumaca/backend/.env
```

`CORS_ORIGINS` será trocado pelo endereço do Amplify na etapa 9.

**Pronto quando:** `sudo ls -l /opt/vida-sem-fumaca/backend/.env` mostra `-rw------- 1 vsf vsf`.

---

## Etapa 6 — Ligar a API

```bash
sudo bash /opt/vida-sem-fumaca/deploy/atualizar_servidor.sh
```

Ele cria as tabelas no RDS, grava os dados iniciais (marcos, 514 unidades, 5 conteúdos) e liga a API.

**Pronto quando:** o final da saída mostra `{"status":"ok","banco":"conectado"}` e `API no ar.`

Se der erro, o motivo aparece com:

```bash
sudo journalctl -u vida-sem-fumaca-api -n 50
```

Erros comuns: senha ou endpoint errados no `DATABASE_URL`, ou o RDS ainda não está "Available".

---

## Etapa 7 — HTTPS da API (CloudFront)

Console → pesquise **CloudFront** → **Create distribution**:

| Campo | Valor |
| --- | --- |
| Pricing plan | **Free** (0 dólar por mês, já inclui firewall) |
| Distribution name | `vsf-api` |
| Origin type | **Other** (origem personalizada) |
| Origin domain | o **Public IPv4 DNS** da EC2 (etapa 2) |
| Protocol | **HTTP only**, porta **8000** |
| Viewer protocol policy | **Redirect HTTP to HTTPS** |
| Allowed HTTP methods | **GET, HEAD, OPTIONS, PUT, POST, PATCH, DELETE** |
| Cache policy | **CachingDisabled** (a API nunca pode ser guardada em cache) |
| Origin request policy | **AllViewerExceptHostHeader** (repassa o cabeçalho `Authorization`, onde vai o login) |

Crie e espere o status sair de "Deploying" (alguns minutos). Anote o **Distribution domain name**
(algo como `dxxxxxxxxxxxxx.cloudfront.net`).

> Se o console pedir as opções em outra ordem ou com outros nomes, o que importa é: origem = EC2
> na porta 8000 por HTTP; cache desligado; repassar todos os cabeçalhos, menos o Host; todos os métodos.

**Pronto quando:** `https://dxxxxxxxxxxxxx.cloudfront.net/health` abre no navegador e mostra
`{"status":"ok","banco":"conectado"}`. E o teste de segurança:
`http://IP-DA-EC2:8000/health` **não** abre (só o CloudFront entra).

---

## Etapa 8 — O app (Amplify Hosting)

Console → pesquise **Amplify** → **Create new app**. Há dois caminhos:

**Caminho A — ligado ao GitHub (atualiza sozinho a cada merge na main).**
O repositório é do Henrique, então **ele** precisa autorizar o Amplify no GitHub dele (ou dar a
permissão quando o Amplify pedir).
1. Escolha **GitHub**, autorize e selecione o repositório e a branch `main`.
2. Marque **My app is a monorepo** e informe a pasta `frontend`. O arquivo `amplify.yml` da raiz
   já diz como fazer o build.
3. Em **Advanced settings → Environment variables**, crie
   `VITE_API_URL` = `https://dxxxxxxxxxxxxx.cloudfront.net` (o da etapa 7).
4. **Save and deploy**.

**Caminho B — sem GitHub (envio manual de um zip).**
No seu computador, na pasta `frontend`:

```bash
VITE_API_URL=https://dxxxxxxxxxxxxx.cloudfront.net npm run build
cd dist && zip -r ../app.zip . && cd ..
```
(Se aparecer `zip: command not found`, instale com `sudo apt install zip`. O zip precisa ter os
arquivos **de dentro** da pasta `dist`, e não a pasta em si: por isso o `cd dist` antes.)

No Amplify, escolha **Deploy without Git**, dê o nome `vida-sem-fumaca` e arraste o `app.zip`.
(A cada mudança no front, gere o zip de novo e envie em **Deploy updates**.)

**Pronto quando:** o Amplify mostra um endereço `https://....amplifyapp.com` e o app abre nele
(ainda sem conseguir entrar: falta a etapa 9).

---

## Etapa 9 — Liberar o app na API (CORS)

No terminal da EC2, troque a linha `CORS_ORIGINS` pelo endereço do Amplify, **sem barra no final**:

```bash
sudo -u vsf nano /opt/vida-sem-fumaca/backend/.env
# CORS_ORIGINS=https://main.xxxxxxxx.amplifyapp.com
sudo systemctl restart vida-sem-fumaca-api
```

Só esse endereço pode chamar a API pelo navegador. Um site falso que copiasse o app não consegue
usar a API em nome dos usuários.

**Pronto quando:** dá para criar uma conta e entrar no app pelo endereço do Amplify.

---

## Etapa 10 — Teste final (roteiro da apresentação)

No celular, abra o endereço do Amplify:
1. Crie uma conta (perfil "fuma") e confira a Home com o plano do dia.
2. Registre uma vontade vencida e veja o Progresso.
3. SOS → "Resisti à vontade" → intensidade.
4. "Precisa de ajuda?" → **Usar minha localização** (com HTTPS, funciona no celular).
5. Comunidade: publique; numa segunda conta, apoie e comente.
6. "Aprenda sobre parar" → abra um conteúdo e o link da fonte.
7. No navegador do celular, **Adicionar à tela inicial**: o app vira um ícone, como um app instalado.
8. Ative o modo avião e abra o app: o contador e o SOS continuam funcionando (RNF02).

> **Antes de apresentar:** abra o app uns minutos antes para conferir que está tudo no ar.

---

## Etapa 11 — Manutenção e desligar tudo depois

**Atualizar a API** depois de um merge na `main`:

```bash
sudo bash /opt/vida-sem-fumaca/deploy/atualizar_servidor.sh
```

**Ver os erros da API:** `sudo journalctl -u vida-sem-fumaca-api -n 50`

**Depois da apresentação**, para não consumir mais créditos e não deixar dados guardados, apague
nesta ordem:
1. **Amplify:** App settings → General → Delete app.
2. **CloudFront:** cancele o plano Free da distribuição, depois Disable e, quando terminar, Delete.
3. **RDS:** `vsf-banco` → Actions → Delete (desmarque "Create final snapshot").
4. **EC2:** `vsf-api` → Instance state → Terminate. Depois, Elastic IPs → Release.
5. Confira em **Credits** que o consumo parou.
