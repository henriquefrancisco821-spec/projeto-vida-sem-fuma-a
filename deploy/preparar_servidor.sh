#!/usr/bin/env bash
# Prepara um servidor Ubuntu 24.04 (EC2) para rodar a API. Rodar UMA vez, como administrador:
#   sudo bash preparar_servidor.sh
# Pode rodar de novo sem estragar nada. NÃO cria o .env: ele tem segredos e é feito à mão
# (passo a passo em docs/deploy-aws.md).
set -euo pipefail

REPO="https://github.com/henriquefrancisco821-spec/projeto-vida-sem-fuma-a.git"
PASTA="/opt/vida-sem-fumaca"

echo "== 1/5 Atualizando o sistema e instalando Python e Git"
apt-get update -q
apt-get install -y -q python3-venv python3-pip git curl

echo "== 2/5 Criando o usuário 'vsf' (sem senha e sem login): a API roda com ele"
id vsf >/dev/null 2>&1 || useradd --system --home "$PASTA" --shell /usr/sbin/nologin vsf

echo "== 3/5 Baixando o código"
if [ -d "$PASTA/.git" ]; then
  git -C "$PASTA" pull --ff-only
else
  git clone "$REPO" "$PASTA"
fi
chown -R vsf:vsf "$PASTA"

echo "== 4/5 Criando o ambiente virtual e instalando as bibliotecas"
sudo -u vsf python3 -m venv "$PASTA/backend/.venv"
sudo -u vsf "$PASTA/backend/.venv/bin/pip" install -q -r "$PASTA/backend/requirements.txt"

echo "== 5/5 Instalando o serviço da API (ainda desligado)"
cp "$PASTA/deploy/vida-sem-fumaca-api.service" /etc/systemd/system/
systemctl daemon-reload
systemctl enable vida-sem-fumaca-api >/dev/null

echo
echo "Pronto. Próximo passo: criar $PASTA/backend/.env (veja docs/deploy-aws.md, etapa 5)."
