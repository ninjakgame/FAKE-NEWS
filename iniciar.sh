#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  echo "Ambiente virtual não encontrado. Execute primeiro: ./instalar.sh"
  exit 1
fi
if [ ! -f backend/.env ]; then
  cp backend/.env.example backend/.env
  echo "Criei backend/.env. Configure NEWSAPI_API_KEY e execute novamente."
  exit 1
fi
exec .venv/bin/python backend/app.py
