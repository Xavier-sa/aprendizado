"""Exibe o menu e as aulas Markdown no navegador local."""

import argparse
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

from markdown import markdown


RAIZ = Path(__file__).resolve().parent


def ancora(titulo, separador):
    return re.sub(r"[^\w\s-]", "", titulo.lower()).replace(" ", separador)


class MenuHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        caminho = unquote(urlsplit(self.path).path)
        if caminho == "/":
            self.send_response(302)
            self.send_header("Location", "/QUESTOES.md")
            self.end_headers()
            return

        arquivo = (RAIZ / caminho.lstrip("/")).resolve()
        if (
            not arquivo.is_relative_to(RAIZ)
            or arquivo.suffix != ".md"
            or not arquivo.is_file()
        ):
            self.send_error(404)
            return

        conteudo = markdown(
            arquivo.read_text(encoding="utf-8"),
            extensions=["tables", "toc"],
            extension_configs={"toc": {"slugify": ancora}},
        )
        pagina = f"""<!doctype html>
<html lang="pt-BR">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Conhecimentos para concursos</title>
<style>
  body {{ font: 1rem/1.6 system-ui, sans-serif; margin: 2rem auto;
         max-width: 52rem; padding: 0 1rem; color: #182230; }}
  a {{ color: #124b9b; }}
  table {{ border-collapse: collapse; }}
  th, td {{ border: 1px solid #c5ccd4; padding: .4rem .65rem; }}
</style>
<nav><a href="/QUESTOES.md">Menu de questões</a> · <a href="/README.md">Trilhas de estudo</a></nav>
<main>{conteudo}</main>
</html>""".encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(pagina)))
        self.end_headers()
        self.wfile.write(pagina)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), MenuHandler) as servidor:
        print(f"Menu em http://127.0.0.1:{servidor.server_port}/", flush=True)
        servidor.serve_forever()
