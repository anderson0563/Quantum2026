from __future__ import annotations

import argparse
import json
import mimetypes
from pathlib import Path
from wsgiref.simple_server import make_server

from .keyspace import DICTIONARY_SOURCE, KEYSPACE_BITS, KEYSPACE_SIZE
from .simulation import run_demonstration


PROJECT_ROOT = Path(__file__).resolve().parent.parent
STATIC_DIR = PROJECT_ROOT / "static"


def json_response(start_response, payload: dict[str, object], status: str = "200 OK"):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = [
        ("Content-Type", "application/json; charset=utf-8"),
        ("Content-Length", str(len(body))),
        ("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0"),
        ("Pragma", "no-cache"),
        ("Expires", "0"),
    ]
    start_response(status, headers)
    return [body]


def file_response(start_response, file_path: Path, status: str = "200 OK"):
    if not file_path.exists() or not file_path.is_file():
        return json_response(start_response, {"error": "Arquivo nao encontrado."}, "404 Not Found")

    content = file_path.read_bytes()
    content_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
    headers = [
        ("Content-Type", f"{content_type}; charset=utf-8" if content_type.startswith("text/") else content_type),
        ("Content-Length", str(len(content))),
        ("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0"),
        ("Pragma", "no-cache"),
        ("Expires", "0"),
    ]
    start_response(status, headers)
    return [content]


def resolve_static_path(relative_name: str) -> Path | None:
    candidate = (STATIC_DIR / relative_name).resolve()
    try:
        candidate.relative_to(STATIC_DIR.resolve())
    except ValueError:
        return None
    return candidate


def read_json_body(environ) -> dict[str, object]:
    content_length = int(environ.get("CONTENT_LENGTH") or 0)
    raw_body = environ["wsgi.input"].read(content_length) if content_length else b"{}"
    return json.loads(raw_body.decode("utf-8"))


def app(environ, start_response):
    method = environ.get("REQUEST_METHOD", "GET")
    path = environ.get("PATH_INFO", "/")

    if method == "GET" and path == "/":
        return file_response(start_response, STATIC_DIR / "index.html")

    if method == "GET" and path.startswith("/static/"):
        relative_name = path.removeprefix("/static/")
        target = resolve_static_path(relative_name)
        if target is None:
            return json_response(start_response, {"error": "Caminho estatico invalido."}, "400 Bad Request")
        return file_response(start_response, target)

    if method == "GET" and path == "/api/reference":
        return json_response(
            start_response,
            {
                "project": "GroverCripto",
                "cipher": "AES educacional",
                "dictionary_size": KEYSPACE_SIZE,
                "key_size_bits": KEYSPACE_BITS,
                "dictionary_source": DICTIONARY_SOURCE,
                "randomized_order": True,
            },
        )

    if method == "POST" and path == "/api/simulate":
        try:
            payload = read_json_body(environ)
            phrase = str(payload.get("phrase", ""))
            keyword = str(payload.get("keyword", ""))
            result = run_demonstration(phrase, keyword)
            return json_response(start_response, result)
        except json.JSONDecodeError:
            return json_response(
                start_response,
                {"error": "O corpo da requisicao precisa estar em JSON valido."},
                "400 Bad Request",
            )
        except ValueError as error:
            return json_response(start_response, {"error": str(error)}, "400 Bad Request")

    return json_response(start_response, {"error": "Rota nao encontrada."}, "404 Not Found")


def run_server(host: str = "127.0.0.1", port: int = 8000) -> None:
    parser = argparse.ArgumentParser(description="Servidor web da demonstracao GroverCripto.")
    parser.add_argument("--host", default=host, help="Host para bind do servidor.")
    parser.add_argument("--port", type=int, default=port, help="Porta HTTP do servidor.")
    args = parser.parse_args()

    with make_server(args.host, args.port, app) as server:
        print(f"GroverCripto disponivel em http://{args.host}:{args.port}")
        server.serve_forever()
