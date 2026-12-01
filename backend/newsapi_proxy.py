"""Proxy seguro para a NewsAPI: a chave permanece somente no servidor."""
import json
import os
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from flask import Blueprint, jsonify, request

newsapi_bp = Blueprint("newsapi", __name__)
NEWSAPI_ENDPOINT = "https://newsapi.org/v2/everything"


@newsapi_bp.get("/api/news/search")
def search_news():
    api_key = os.getenv("NEWSAPI_API_KEY", "").strip()
    if not api_key or api_key == "COLE_SUA_CHAVE_DA_NEWSAPI_AQUI":
        return jsonify({
            "error": "A chave da NewsAPI ainda não foi configurada. Adicione NEWSAPI_API_KEY no arquivo backend/.env e reinicie o servidor."
        }), 503

    query = re.sub(r"\s+", " ", (request.args.get("q") or "").strip())
    if len(query) < 3:
        return jsonify({"error": "Informe pelo menos 3 caracteres para pesquisar."}), 400
    if len(query) > 180:
        query = query[:180]

    params = urlencode({
        "q": query,
        "language": "pt",
        "sortBy": "relevancy",
        "pageSize": 10,
    })
    req = Request(
        f"{NEWSAPI_ENDPOINT}?{params}",
        headers={
            "X-Api-Key": api_key,
            "Accept": "application/json",
            "User-Agent": "ChecaFato/1.0",
        },
        method="GET",
    )

    try:
        with urlopen(req, timeout=20) as response:
            payload = json.loads(response.read().decode("utf-8"))
        if payload.get("status") != "ok":
            return jsonify({"error": payload.get("message", "A NewsAPI retornou um erro.")}), 502

        # Retorna apenas os campos utilizados pela interface.
        articles = []
        for item in payload.get("articles", []):
            source = item.get("source") or {}
            articles.append({
                "title": item.get("title"),
                "description": item.get("description"),
                "content": item.get("content"),
                "url": item.get("url"),
                "publishedAt": item.get("publishedAt"),
                "source": {"name": source.get("name")},
            })
        return jsonify({"totalResults": payload.get("totalResults", 0), "articles": articles})

    except HTTPError as exc:
        try:
            error_payload = json.loads(exc.read().decode("utf-8"))
            message = error_payload.get("message") or error_payload.get("code") or str(exc)
        except Exception:
            message = str(exc)
        return jsonify({"error": f"NewsAPI ({exc.code}): {message}"}), 502
    except (URLError, TimeoutError) as exc:
        return jsonify({"error": f"Não foi possível acessar a NewsAPI: {exc}"}), 502
    except (json.JSONDecodeError, UnicodeDecodeError):
        return jsonify({"error": "A NewsAPI retornou uma resposta que não pôde ser interpretada."}), 502
    except Exception:
        return jsonify({"error": "Erro interno ao consultar a NewsAPI."}), 500
