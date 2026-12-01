#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "ERRO: Python 3 não foi encontrado. Instale com: sudo apt install python3 python3-venv python3-pip"
  exit 1
fi

if ! python3 -m venv --help >/dev/null 2>&1; then
  echo "Instalando suporte a ambientes virtuais..."
  sudo apt update
  sudo apt install -y python3-venv python3-pip
fi

python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt

if [ ! -f backend/.env ]; then
  cp backend/.env.example backend/.env
  echo
  echo "Arquivo backend/.env criado. Abra-o e cole sua chave da NewsAPI."
fi

echo
echo "Instalação concluída. Agora execute: ./iniciar.sh"
