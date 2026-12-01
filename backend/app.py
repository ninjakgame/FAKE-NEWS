"""Aplicação Flask do Checa.Fato.

Executar a partir da pasta raiz do projeto:
    python backend/app.py
"""
from pathlib import Path
import os
import sys

from dotenv import load_dotenv
from flask import Flask, jsonify, send_from_directory

BASE_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"

# Carrega a chave guardada em backend/.env; nunca a envia ao navegador.
load_dotenv(BACKEND_DIR / ".env")

# Permite importar o blueprint que está na mesma pasta deste arquivo.
sys.path.insert(0, str(BACKEND_DIR))
from newsapi_proxy import newsapi_bp  # noqa: E402

app = Flask(__name__)
app.register_blueprint(newsapi_bp)


@app.get("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.get("/health")
def health():
    return jsonify({
        "status": "ok",
        "service": "Checa.Fato",
        "newsapi_configured": bool(os.getenv("NEWSAPI_API_KEY", "").strip()),
    })


@app.errorhandler(404)
def not_found(_error):
    return jsonify({"error": "Rota não encontrada."}), 404


if __name__ == "__main__":
    debug = os.getenv("FLASK_DEBUG", "0").lower() in {"1", "true", "yes"}
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=debug)
