#!/usr/bin/env bash
# Atualiza a API no servidor com o que está na main do GitHub. Rodar como administrador:
#   sudo bash /opt/vida-sem-fumaca/deploy/atualizar_servidor.sh
set -euo pipefail
PASTA="/opt/vida-sem-fumaca"

if [ ! -f "$PASTA/backend/.env" ]; then
  echo "ERRO: falta o $PASTA/backend/.env (veja docs/deploy-aws.md, etapa 5)." >&2
  exit 1
fi

echo "== Baixando a versão nova"
sudo -u vsf git -C "$PASTA" pull --ff-only

echo "== Instalando bibliotecas novas (se houver)"
sudo -u vsf "$PASTA/backend/.venv/bin/pip" install -q -r "$PASTA/backend/requirements.txt"

echo "== Atualizando o banco (tabelas, colunas novas e dados iniciais)"
cd "$PASTA/backend"
sudo -u vsf .venv/bin/python criar_banco.py | tail -1
sudo -u vsf .venv/bin/python dados_iniciais.py

echo "== Reiniciando a API"
cp "$PASTA/deploy/vida-sem-fumaca-api.service" /etc/systemd/system/
systemctl daemon-reload
systemctl restart vida-sem-fumaca-api
sleep 3
if curl -fsS http://127.0.0.1:8000/health; then
  echo; echo "API no ar."
else
  echo; echo "A API não respondeu. Veja o erro com: sudo journalctl -u vida-sem-fumaca-api -n 50" >&2
  exit 1
fi
