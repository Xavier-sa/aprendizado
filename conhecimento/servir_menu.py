"""Exibe o menu e as aulas Markdown no navegador local."""

import argparse
import json
import re
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

from markdown import markdown


RAIZ = Path(__file__).resolve().parent


def ancora(titulo, separador):
    return re.sub(r"[^\w\s-]", "", titulo.lower()).replace(" ", separador)


def questoes_objetivas():
    for aula in sorted((RAIZ / "informatica").glob("[0-9]*.md")):
        texto = aula.read_text(encoding="utf-8")
        corpo, separador, gabarito = texto.partition("## Gabarito comentado")
        if not separador:
            continue
        respostas = re.findall(
            r"^\d+\. \*\*([A-D])\.\*\* (.+(?:\n +.+)*)",
            gabarito,
            re.MULTILINE,
        )
        blocos = re.findall(
            r"^### (INF-[\w-]+) — (.+)\n+([\s\S]+?)(?=^#|\Z)", corpo, re.MULTILINE
        )
        for (identificador, titulo, bloco), (correta, comentario) in zip(blocos, respostas, strict=True):
            partes = re.split(r"\b([A-D])\)\s+", " ".join(bloco.split()))
            opcoes = dict(zip(partes[1::2], (p.strip() for p in partes[2::2])))
            yield {
                "id": identificador,
                "titulo": titulo,
                "enunciado": partes[0].strip(),
                "opcoes": opcoes,
                "correta": correta,
                "comentario": " ".join(comentario.split()),
            }


class MenuHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if urlsplit(self.path).path != "/simulado-aleatorio/historico.php":
            self.send_error(404)
            return
        tamanho = self.headers.get("Content-Length", "")
        if (self.headers.get_content_type() != "application/json"
                or not tamanho.isdecimal() or not 0 < int(tamanho) <= 65536):
            self.send_error(400)
            return
        try:
            processo = subprocess.run(
                ["php", str(RAIZ / "simulado-aleatorio/historico.php")],
                input=self.rfile.read(int(tamanho)), stdout=subprocess.PIPE,
                timeout=15, check=True,
            )
            corpo = processo.stdout.decode("utf-8")
            status = 400 if "erro" in json.loads(corpo) else 200
        except (OSError, subprocess.SubprocessError, ValueError):
            corpo, status = '{"erro":"Histórico indisponível. Verifique o PHP."}', 500
        self.enviar_texto(corpo, "application/json", status)

    def do_GET(self):
        caminho = unquote(urlsplit(self.path).path)
        if caminho == "/":
            dados = json.dumps(list(questoes_objetivas()), ensure_ascii=False).replace("<", "\\u003c")
            menu = (RAIZ / "menu.html").read_text(encoding="utf-8")
            self.enviar_texto(menu.replace('type="application/json">[]', 'type="application/json">' + dados))
            return

        arquivo = (RAIZ / caminho.lstrip("/")).resolve()
        if (arquivo.parent == RAIZ / "simulado-aleatorio" / "capturas"
                and arquivo.suffix == ".png" and arquivo.is_file()):
            imagem = arquivo.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(imagem)))
            self.end_headers()
            self.wfile.write(imagem)
            return
        if caminho in {"/simulado-aleatorio/index.html", "/simulado-aleatorio/simulado.js"}:
            tipo = "text/javascript" if arquivo.suffix == ".js" else "text/html"
            self.enviar_texto(arquivo.read_text(encoding="utf-8"), tipo)
            return
        if (
            not arquivo.is_relative_to(RAIZ)
            or arquivo.suffix != ".md"
            or not arquivo.is_file()
        ):
            self.send_error(404)
            return

        if self.headers.get("Accept") == "text/markdown":
            self.enviar_texto(arquivo.read_text(encoding="utf-8"), "text/markdown")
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
  img {{ max-width: 100%; height: auto; }}
  table {{ border-collapse: collapse; }}
  th, td {{ border: 1px solid #c5ccd4; padding: .4rem .65rem; }}
</style>
<nav><a href="/QUESTOES.md">Menu de questões</a> · <a href="/README.md">Trilhas de estudo</a></nav>
<main>{conteudo}</main>
</html>"""
        self.enviar_texto(pagina)

    def enviar_texto(self, pagina, tipo="text/html", status=200):
        pagina = pagina.encode("utf-8")
        self.send_response(status)
        if tipo == "application/json":
            self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Type", tipo + "; charset=utf-8")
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
