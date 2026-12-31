from datetime import date, datetime, timedelta
from calendar import monthrange
from decimal import Decimal, InvalidOperation
from functools import wraps
from hmac import compare_digest
import json
import math
import os
import re
from threading import BoundedSemaphore, Lock
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo

import certifi
from flask import Flask, abort, g, jsonify, redirect, render_template, request, send_from_directory, session, url_for
from psycopg import Error as ErroPostgres, connect
from psycopg.conninfo import make_conninfo
from psycopg.types.json import Jsonb
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
producao = bool(os.environ.get("VERCEL"))
if producao and (not os.environ.get("SECRET_KEY") or not os.environ.get("DATABASE_URL")):
    raise RuntimeError("Configure SECRET_KEY e DATABASE_URL na Vercel.")
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY") or os.urandom(32),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=producao,
    PERMANENT_SESSION_LIFETIME=timedelta(days=30),
    MAX_CONTENT_LENGTH=128 * 1024,
)
limite_requisicoes = BoundedSemaphore(8)


@app.before_request
def limitar_concorrencia():
    if request.endpoint in (None, "static"):
        return
    if request.method not in {"GET", "HEAD", "OPTIONS"} and request.headers.get("Sec-Fetch-Site") == "cross-site":
        abort(403)
    if not limite_requisicoes.acquire(blocking=False):
        return jsonify(erro="Servidor ocupado. Tente novamente em instantes."), 503, {"Retry-After": "2"}
    g.requisicao_admitida = True


@app.teardown_request
def liberar_requisicao(_erro):
    if g.pop("requisicao_admitida", False):
        limite_requisicoes.release()


ARQUIVO_INICIAL = Path(__file__).with_name("depositos.json")


def caminho_dados(ambiente=None):
    """Escolhe um caminho gravável sem quebrar a execução local."""
    ambiente = ambiente or os.environ
    if ambiente.get("CALENDARIO_DATA_FILE"):
        return Path(ambiente["CALENDARIO_DATA_FILE"])
    if ambiente.get("VERCEL"):
        return Path("/tmp/calendario-invest-depositos.json")
    return ARQUIVO_INICIAL


DATA_FILE = caminho_dados()
DATABASE_URL = os.environ.get("DATABASE_URL")
if producao:
    DATABASE_URL = make_conninfo(DATABASE_URL, sslmode="verify-full", sslrootcert=certifi.where())
VERSAO_AVISO = "2026-12-31"
app.jinja_env.globals["versao_aviso"] = VERSAO_AVISO
VERSAO_TERMOS = "2026-12-04"
_banco_preparado = False
_bloqueio_preparo_banco = Lock()
META_PADRAO = 23450
CATEGORIAS_META = (
    "Compras", "Dívidas", "Estudos", "Investimentos", "Lazer", "Moradia",
    "Reserva de emergência", "Saúde", "Veículos", "Viagens", "Outros",
)
METODOS_VALIDOS = {"Pix", "Depósito bancário", "TED/Transferência", "Simulação"}

def novo_id(prefixo):
    return f"{prefixo}_{uuid4().hex[:12]}"


def dados_iniciais():
    meta_id = novo_id("meta")
    return {"versao": 2, "meta_ativa_id": meta_id, "metas": [
        {"id": meta_id, "nome": "Meta 1", "valor": META_PADRAO, "depositos": {}}
    ], "bancos": []}


def migrar_dados(dados):
    if isinstance(dados, dict) and dados.get("versao") == 2:
        dados.setdefault("bancos", [])
        dados.setdefault("metas", [])
        for meta in dados["metas"]:
            for deposito in meta.get("depositos", {}).values():
                deposito.pop("detalhes", None)
        if dados["metas"] and not dados.get("meta_ativa_id"):
            dados["meta_ativa_id"] = dados["metas"][0]["id"]
        return dados
    if not isinstance(dados, dict):
        return dados_iniciais()
    # A versão 1 tem uma única meta por conta. Preserve o ID entre a leitura
    # e a primeira edição, que é quando o documento migrado será gravado.
    meta_id = "meta_legada"
    depositos_antigos = dados.get("depositos", dados)
    bancos_por_nome, bancos, depositos = {}, [], {}
    if isinstance(depositos_antigos, dict):
        for numero, item in depositos_antigos.items():
            if not isinstance(item, dict):
                continue
            banco_nome = str(item.get("banco", "")).strip()
            banco_id = None
            if banco_nome:
                chave = banco_nome.casefold()
                if chave not in bancos_por_nome:
                    banco_id = novo_id("banco")
                    bancos_por_nome[chave] = banco_id
                    bancos.append({"id": banco_id, "nome": banco_nome})
                banco_id = bancos_por_nome[chave]
            novo_item = dict(item)
            novo_item["banco_id"] = banco_id
            novo_item.pop("banco", None)
            novo_item.pop("detalhes", None)
            depositos[str(numero)] = novo_item
    return {"versao": 2, "meta_ativa_id": meta_id, "metas": [{
        "id": meta_id, "nome": "Meta 1",
        "valor": float(dados.get("meta", META_PADRAO)), "depositos": depositos,
    }], "bancos": bancos}


def preparar_banco(conexao):
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS calendario_estado (
            id SMALLINT PRIMARY KEY CHECK (id = 1),
            dados JSONB NOT NULL,
            atualizado_em TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
    """)
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id UUID PRIMARY KEY,
            nome VARCHAR(80) NOT NULL,
            email VARCHAR(254) NOT NULL UNIQUE,
            senha_hash TEXT NOT NULL,
            criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
    """)
    conexao.execute("ALTER TABLE usuarios ADD COLUMN IF NOT EXISTS papel VARCHAR(20) NOT NULL DEFAULT 'usuario'")
    conexao.execute("ALTER TABLE usuarios ADD COLUMN IF NOT EXISTS ativo BOOLEAN NOT NULL DEFAULT TRUE")
    conexao.execute("""
        ALTER TABLE usuarios
        ADD COLUMN IF NOT EXISTS termos_versao TEXT,
        ADD COLUMN IF NOT EXISTS termos_aceitos_em TIMESTAMPTZ,
        ADD COLUMN IF NOT EXISTS aviso_versao TEXT,
        ADD COLUMN IF NOT EXISTS aviso_lido_em TIMESTAMPTZ
    """)
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS acessos_conta (
            usuario_id UUID NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
            ator_id UUID REFERENCES usuarios(id) ON DELETE SET NULL,
            evento TEXT NOT NULL,
            ocorrido_em TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
    """)
    conexao.execute("""
        CREATE INDEX IF NOT EXISTS acessos_por_conta ON acessos_conta (usuario_id, ocorrido_em DESC)
    """)
    conexao.execute("""
        CREATE INDEX IF NOT EXISTS acessos_por_data ON acessos_conta (ocorrido_em)
    """)
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS calendario_estado_usuario (
            usuario_id UUID PRIMARY KEY REFERENCES usuarios(id) ON DELETE CASCADE,
            dados JSONB NOT NULL,
            atualizado_em TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
    """)
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS despesas_admin (
            id UUID PRIMARY KEY,
            usuario_id UUID NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
            chave VARCHAR(60) NOT NULL,
            nome VARCHAR(100) NOT NULL,
            tipo VARCHAR(20) NOT NULL CHECK (tipo IN ('mensal', 'quitacao', 'avulsa')),
            valor NUMERIC(12, 2),
            pago BOOLEAN NOT NULL DEFAULT FALSE,
            atualizado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            UNIQUE (usuario_id, chave)
        )
    """)


    conexao.execute("""
        CREATE TABLE IF NOT EXISTS calendario_abertura_natal (
            id SMALLINT PRIMARY KEY CHECK (id = 1),
            ativa BOOLEAN NOT NULL
        )
    """)


def garantir_banco_preparado(conexao):
    """Executa o DDL somente uma vez por instância serverless."""
    global _banco_preparado
    if _banco_preparado:
        return
    with _bloqueio_preparo_banco:
        if _banco_preparado:
            return
        preparar_banco(conexao)
        conexao.commit()
        _banco_preparado = True


def dados_semente():
    if ARQUIVO_INICIAL.exists():
        try:
            return migrar_dados(json.loads(ARQUIVO_INICIAL.read_text(encoding="utf-8")))
        except (json.JSONDecodeError, OSError):
            pass
    return dados_iniciais()


def carregar_dados_postgres():
    usuario_id = session.get("usuario_id")
    if not usuario_id:
        raise PermissionError("Autenticação necessária.")
    with connect(DATABASE_URL, connect_timeout=10) as conexao:
        garantir_banco_preparado(conexao)
        linha = conexao.execute(
            "SELECT dados FROM calendario_estado_usuario WHERE usuario_id = %s",
            (usuario_id,),
        ).fetchone()
        if linha:
            return migrar_dados(linha[0])
        dados = dados_iniciais()
        conexao.execute(
            "INSERT INTO calendario_estado_usuario (usuario_id, dados) VALUES (%s, %s)",
            (usuario_id, Jsonb(dados)),
        )
        return dados


def salvar_dados_postgres(dados):
    usuario_id = session.get("usuario_id")
    if not usuario_id:
        raise PermissionError("Autenticação necessária.")
    with connect(DATABASE_URL, connect_timeout=10) as conexao:
        garantir_banco_preparado(conexao)
        conexao.execute("""
            INSERT INTO calendario_estado_usuario (usuario_id, dados, atualizado_em)
            VALUES (%s, %s, NOW())
            ON CONFLICT (usuario_id) DO UPDATE
            SET dados = EXCLUDED.dados, atualizado_em = NOW()
        """, (usuario_id, Jsonb(dados)))


def carregar_dados():
    if DATABASE_URL:
        return carregar_dados_postgres()
    if not DATA_FILE.exists():
        if DATA_FILE != ARQUIVO_INICIAL and ARQUIVO_INICIAL.exists():
            try:
                dados = migrar_dados(json.loads(ARQUIVO_INICIAL.read_text(encoding="utf-8")))
                salvar_dados(dados)
                return dados
            except (json.JSONDecodeError, OSError):
                pass
        return dados_iniciais()
    try:
        return migrar_dados(json.loads(DATA_FILE.read_text(encoding="utf-8")))
    except (json.JSONDecodeError, OSError):
        return dados_iniciais()


def salvar_dados(dados):
    if DATABASE_URL:
        salvar_dados_postgres(dados)
        return
    conteudo = json.dumps(dados, ensure_ascii=False, indent=2)
    with NamedTemporaryFile("w", encoding="utf-8", dir=DATA_FILE.parent, delete=False) as arquivo:
        arquivo.write(conteudo)
        temporario = Path(arquivo.name)
    os.replace(temporario, DATA_FILE)


def calcular_quantidade(meta):
    """Retorna o menor n em que 1 + 2 + ... + n alcança a meta."""
    return math.ceil((math.sqrt(1 + 8 * meta) - 1) / 2)


def buscar_meta(dados, meta_id):
    return next((meta for meta in dados["metas"] if meta["id"] == meta_id), None)


def situacao_meta(total, valor_meta):
    if total >= valor_meta:
        return "Concluída"
    return "Em andamento" if total > 0 else "Não iniciada"


def criar_resumo(meta, bancos=None):
    """Sem a lista de bancos, retorna apenas os campos da consulta administrativa."""
    valor_meta = float(meta["valor"])
    quantidade = calcular_quantidade(valor_meta)
    visiveis = {chave: item for chave, item in meta.get("depositos", {}).items()
                if chave.isdigit() and int(chave) <= quantidade}
    total = round(sum(float(item.get("valor", 0)) for item in visiveis.values()), 2)
    resumo = {
        "nome": meta["nome"], "categoria": meta.get("categoria", ""),
        "situacao": situacao_meta(total, valor_meta), "meta": valor_meta, "total": total,
        "restante": round(max(0, valor_meta - total), 2),
        "concluido": len(visiveis), "quantidade": quantidade,
    }
    if bancos is None:
        return resumo

    bancos_por_id = {banco["id"]: banco["nome"] for banco in bancos}
    depositos_visiveis = {}
    for chave, item in visiveis.items():
        deposito = dict(item)
        deposito.pop("detalhes", None)
        deposito["banco"] = bancos_por_id.get(deposito.get("banco_id"), "Banco removido")
        depositos_visiveis[chave] = deposito
    return {**resumo, "id": meta["id"],
            "soma_sugerida": quantidade * (quantidade + 1) / 2,
            "depositos": depositos_visiveis}


def resposta_completa(dados, meta_id=None):
    meta = buscar_meta(dados, meta_id or dados.get("meta_ativa_id"))
    meta = meta or (dados["metas"][0] if dados["metas"] else None)
    return {"meta_ativa": criar_resumo(meta, dados["bancos"]) if meta else None,
            "metas": [criar_resumo(item, dados["bancos"]) for item in dados["metas"]],
            "bancos": dados["bancos"]}


def ler_valor_meta(corpo):
    try:
        valor = round(float(corpo.get("valor", corpo.get("meta"))), 2)
    except (TypeError, ValueError, OverflowError):
        return None
    return valor if math.isfinite(valor) and valor > 0 else None


def campos_meta(corpo, categoria_atual=""):
    if not isinstance(corpo, dict):
        raise ValueError("Informe os dados da meta.")
    nome = corpo.get("nome")
    if not isinstance(nome, str) or not nome.strip():
        raise ValueError("Informe o nome da meta.")
    valor = ler_valor_meta(corpo)
    if valor is None:
        raise ValueError("Informe um valor de meta maior que zero.")
    categoria = corpo.get("categoria", categoria_atual)
    if categoria != "" and categoria not in CATEGORIAS_META:
        raise ValueError("Escolha uma categoria válida.")
    return {"nome": nome.strip(), "valor": valor, "categoria": categoria}


DESTINOS_ADMIN = {"administrar_usuarios", "despesas_administrador"}


def login_obrigatorio(funcao):
    @wraps(funcao)
    def protegida(*args, **kwargs):
        if not session.get("usuario_id"):
            if request.method == "GET" and request.endpoint in DESTINOS_ADMIN:
                return redirect(url_for("entrar", destino=request.endpoint))
            return redirect(url_for("entrar"))
        return funcao(*args, **kwargs)
    return protegida


@app.before_request
def proteger_api():
    if not request.path.startswith("/api/"):
        return
    usuario_id = session.get("usuario_id")
    if usuario_id and DATABASE_URL:
        usuario = buscar_usuario_por_id(usuario_id)
        if not usuario or not usuario[4]:
            session.clear()
            usuario_id = None
    if not usuario_id:
        return jsonify({"erro": "Faça login para continuar."}), 401
    if request.method in {"POST", "PUT", "PATCH"} and request.get_data():
        if not request.is_json or not isinstance(request.get_json(silent=True), dict):
            return jsonify(erro="Envie um objeto JSON válido."), 400


@app.errorhandler(ErroPostgres)
def falha_banco(_erro):
    app.logger.error("Falha de banco na operação %s", request.endpoint)
    mensagem = "Não foi possível concluir a operação. Tente novamente mais tarde."
    if request.path.startswith("/api/"):
        return jsonify(erro=mensagem), 503
    return mensagem, 503


@app.after_request
def proteger_respostas(resposta):
    resposta.headers["Referrer-Policy"] = "same-origin"
    resposta.headers["X-Content-Type-Options"] = "nosniff"
    resposta.headers["X-Frame-Options"] = "SAMEORIGIN"
    resposta.headers["Content-Security-Policy"] = (
        "base-uri 'self'; object-src 'none'; form-action 'self'; frame-ancestors 'self'"
    )
    if producao:
        resposta.headers["Strict-Transport-Security"] = "max-age=31536000"
    privada = request.path.startswith("/api/") or request.endpoint in ("entrar", "cadastro", "sair", "meus_dados")
    if privada or (resposta.mimetype == "text/html" and session.get("usuario_id")):
        resposta.headers["Cache-Control"] = "private, no-store"
    return resposta


def buscar_usuario_por_email(email):
    with connect(DATABASE_URL, connect_timeout=10) as conexao:
        garantir_banco_preparado(conexao)
        return conexao.execute(
            "SELECT id, nome, email, senha_hash, ativo, papel FROM usuarios WHERE email = %s",
            (email,),
        ).fetchone()


def buscar_usuario_por_id(usuario_id):
    with connect(DATABASE_URL, connect_timeout=10) as conexao:
        garantir_banco_preparado(conexao)
        return conexao.execute(
            "SELECT id, nome, email, papel, ativo FROM usuarios WHERE id = %s",
            (usuario_id,),
        ).fetchone()


@app.cli.command("expurgar-acessos")
def expurgar_acessos():
    """Remova os eventos vencidos mesmo em períodos sem uso."""
    if not DATABASE_URL:
        raise RuntimeError("Configure DATABASE_URL.")
    with connect(DATABASE_URL, connect_timeout=10) as conexao:
        garantir_banco_preparado(conexao)
        resultado = conexao.execute("DELETE FROM acessos_conta WHERE ocorrido_em < NOW() - INTERVAL '90 days'")
        print(f"Eventos vencidos removidos: {resultado.rowcount}")


def registrar_acesso(conexao, usuario_id, evento, ator_id=None):
    conexao.execute("""
        INSERT INTO acessos_conta (usuario_id, ator_id, evento)
        VALUES (%s, %s, %s)
    """, (usuario_id, ator_id or usuario_id, evento))


def cadastrar_usuario(nome, email, senha):
    usuario_id = str(uuid4())
    with connect(DATABASE_URL, connect_timeout=10) as conexao:
        garantir_banco_preparado(conexao)
        if conexao.execute("SELECT 1 FROM usuarios WHERE email = %s", (email,)).fetchone():
            return None
        dados = dados_iniciais()
        conexao.execute(
            """INSERT INTO usuarios (id, nome, email, senha_hash, termos_versao, termos_aceitos_em,
                                    aviso_versao, aviso_lido_em)
               VALUES (%s, %s, %s, %s, %s, NOW(), %s, NOW())""",
            (usuario_id, nome, email, generate_password_hash(senha), VERSAO_TERMOS, VERSAO_AVISO),
        )
        conexao.execute(
            "INSERT INTO calendario_estado_usuario (usuario_id, dados) VALUES (%s, %s)",
            (usuario_id, Jsonb(dados)),
        )
        registrar_acesso(conexao, usuario_id, "Cadastro")
    return usuario_id


def admin_obrigatorio(funcao):
    @wraps(funcao)
    def protegida(*args, **kwargs):
        usuario = buscar_usuario_por_id(session.get("usuario_id")) if session.get("usuario_id") else None
        if not usuario or usuario[3] != "admin" or not usuario[4]:
            return redirect(url_for("index"))
        if request.endpoint in {"editar_usuario", "alternar_usuario", "excluir_usuario"}:
            esperado = session.get("usuarios_csrf")
            if not esperado or not compare_digest(esperado.encode(), request.form.get("csrf", "").encode()):
                abort(403)
        return funcao(*args, **kwargs)
    return protegida


def destino_autenticacao():
    destino = request.args.get("destino")
    if destino in DESTINOS_ADMIN:
        return url_for(destino)
    acao = request.args.get("acao")
    if acao in {"salvar", "imprimir"}:
        return url_for("simular", acao=acao)
    return url_for("index")


@app.route("/entrar", methods=["GET", "POST"])
def entrar():
    if session.get("usuario_id"):
        return redirect(destino_autenticacao())
    erro = None
    if request.method == "POST":
        email = str(request.form.get("email", "")).strip().casefold()
        senha = str(request.form.get("senha", ""))
        if not DATABASE_URL:
            erro = "O banco de dados não está configurado."
        else:
            usuario = buscar_usuario_por_email(email)
            if not usuario or not usuario[4] or not check_password_hash(usuario[3], senha):
                app.logger.warning("Falha de autenticação")
                erro = "E-mail ou senha incorretos."
            else:
                with connect(DATABASE_URL, connect_timeout=10) as conexao:
                    garantir_banco_preparado(conexao)
                    registrar_acesso(conexao, usuario[0], "Entrada")
                session.clear()
                session["usuario_id"] = str(usuario[0])
                session.permanent = True
                return redirect(destino_autenticacao())
    return render_template("auth.html", modo="entrar", erro=erro)


@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if session.get("usuario_id"):
        return redirect(destino_autenticacao())
    erro = None
    if request.method == "POST":
        nome = str(request.form.get("nome", "")).strip()
        email = str(request.form.get("email", "")).strip().casefold()
        senha = str(request.form.get("senha", ""))
        if not nome or len(nome) > 80:
            erro = "Informe um nome com até 80 caracteres."
        elif "@" not in email or len(email) > 254:
            erro = "Informe um e-mail válido."
        elif len(senha) < 8:
            erro = "A senha deve ter pelo menos 8 caracteres."
        elif request.form.get("aceite_termos") != VERSAO_TERMOS:
            erro = "Leia e aceite os Termos de uso para criar sua conta."
        elif request.form.get("ciencia_privacidade") != VERSAO_AVISO:
            erro = "Confirme que está ciente do aviso de privacidade."
        elif not DATABASE_URL:
            erro = "O banco de dados não está configurado."
        else:
            usuario_id = cadastrar_usuario(nome, email, senha)
            if not usuario_id:
                erro = "Já existe uma conta com este e-mail."
            else:
                session.clear()
                session["usuario_id"] = usuario_id
                session.permanent = True
                return redirect(destino_autenticacao())
    return render_template("auth.html", modo="cadastro", erro=erro, versao_termos=VERSAO_TERMOS)


@app.route("/meus-dados", methods=["GET", "POST"])
@login_obrigatorio
def meus_dados():
    if not DATABASE_URL:
        abort(503)
    usuario_id = session["usuario_id"]
    erro = None
    if request.method == "POST":
        token = session.get("conta_csrf")
        if not token or not compare_digest(token.encode(), request.form.get("csrf", "").encode()):
            abort(403)
    with connect(DATABASE_URL, connect_timeout=10) as conexao:
        garantir_banco_preparado(conexao)
        if request.method == "POST":
            conta = conexao.execute("""
                SELECT nome, email, papel, termos_versao, termos_aceitos_em, aviso_versao,
                       aviso_lido_em, senha_hash
                FROM usuarios WHERE id = %s AND ativo FOR UPDATE
            """, (usuario_id,)).fetchone()
        else:
            conta = conexao.execute("""
                SELECT nome, email, papel, termos_versao, termos_aceitos_em, aviso_versao, aviso_lido_em
                FROM usuarios WHERE id = %s AND ativo
            """, (usuario_id,)).fetchone()
        if not conta:
            session.clear()
            return redirect(url_for("entrar"))
        if request.method == "POST":
            acao = request.form.get("acao")
            nome = request.form.get("nome", "").strip()
            if not check_password_hash(conta[7], request.form.get("senha", "")):
                app.logger.warning("Falha na confirmação da conta")
                erro = "Confira sua senha atual."
            elif acao == "corrigir":
                if not nome or len(nome) > 80:
                    erro = "Informe um nome com até 80 caracteres."
                else:
                    conexao.execute("UPDATE usuarios SET nome = %s WHERE id = %s", (nome, usuario_id))
                    registrar_acesso(conexao, usuario_id, "Correção do nome")
                    return redirect(url_for("meus_dados", atualizado="1"), code=303)
            elif acao == "excluir" and conta[2] != "admin" and request.form.get("confirmar") == "1":
                conexao.execute("DELETE FROM usuarios WHERE id = %s", (usuario_id,))
                session.clear()
                return redirect(url_for("entrar"), code=303)
            else:
                abort(400)
        acessos = conexao.execute("""
            SELECT evento, ocorrido_em AT TIME ZONE 'America/Sao_Paulo'
            FROM acessos_conta WHERE usuario_id = %s AND ocorrido_em >= NOW() - INTERVAL '90 days'
            ORDER BY ocorrido_em DESC LIMIT 20
        """, (usuario_id,)).fetchall()
    if "conta_csrf" not in session:
        session["conta_csrf"] = uuid4().hex
    return render_template("meus_dados.html", conta=conta[:7], acessos=acessos, erro=erro)


@app.post("/sair")
def sair():
    usuario_id = session.get("usuario_id")
    session.clear()
    if usuario_id and DATABASE_URL:
        try:
            with connect(DATABASE_URL, connect_timeout=10) as conexao:
                garantir_banco_preparado(conexao)
                registrar_acesso(conexao, usuario_id, "Saída")
        except ErroPostgres:
            app.logger.warning("Falha ao registrar saída")
    return redirect(url_for("entrar"))


@app.get("/admin/usuarios")
@login_obrigatorio
@admin_obrigatorio
def administrar_usuarios():
    with connect(DATABASE_URL, connect_timeout=10) as conexao:
        garantir_banco_preparado(conexao)
        usuarios = conexao.execute("""
            SELECT id, nome, email, papel, ativo, criado_em
            FROM usuarios ORDER BY criado_em
        """).fetchall()
        temporada_natal = ano_da_temporada_natal()
        natal_ativo = natal_habilitado(conexao) if temporada_natal else False
    if "usuarios_csrf" not in session:
        session["usuarios_csrf"] = uuid4().hex
    if temporada_natal and "natal_csrf" not in session:
        session["natal_csrf"] = uuid4().hex
    return render_template("admin_usuarios.html", usuarios=usuarios,
                           usuario_id=session["usuario_id"], erro=request.args.get("erro"),
                           temporada_natal=temporada_natal, natal_ativo=natal_ativo)


@app.get("/admin/usuarios/<uuid:usuario_id>/metas")
@login_obrigatorio
@admin_obrigatorio
def consultar_metas_usuario(usuario_id):
    with connect(DATABASE_URL, connect_timeout=10) as conexao:
        garantir_banco_preparado(conexao)
        linha = conexao.execute("""
            SELECT u.nome, e.dados
            FROM usuarios u LEFT JOIN calendario_estado_usuario e ON e.usuario_id = u.id
            WHERE u.id = %s
        """, (usuario_id,)).fetchone()
        if linha:
            registrar_acesso(conexao, usuario_id, "Consulta administrativa de metas", session["usuario_id"])
    if not linha:
        abort(404)

    nome, estado = linha
    metas = migrar_dados(estado)["metas"] if estado else []
    resumos = [criar_resumo(meta) for meta in metas]
    resposta = app.make_response(render_template("admin_metas.html", nome=nome, metas=resumos))
    resposta.headers["Cache-Control"] = "private, no-store"
    return resposta


@app.get("/admin/usuarios/<uuid:usuario_id>/painel")
@login_obrigatorio
@admin_obrigatorio
def visualizar_painel_usuario(usuario_id):
    with connect(DATABASE_URL, connect_timeout=10) as conexao:
        garantir_banco_preparado(conexao)
        linha = conexao.execute("""
            SELECT u.nome, u.papel, u.ativo, e.dados
            FROM usuarios u LEFT JOIN calendario_estado_usuario e ON e.usuario_id = u.id
            WHERE u.id = %s
        """, (usuario_id,)).fetchone()
        if linha and linha[2]:
            registrar_acesso(conexao, usuario_id, "Prévia administrativa do painel", session["usuario_id"])
    if not linha:
        abort(404)

    nome, papel, ativo, estado = linha
    previa = None
    if ativo:
        dados = migrar_dados(estado)
        metas = []
        ativa = None
        for i, meta in enumerate(dados["metas"], 1):
            resumo = criar_resumo(meta)
            resumo["id"] = str(i)
            resumo["depositos"] = {str(n): True for n in range(1, resumo["concluido"] + 1)}
            metas.append(resumo)
            if meta["id"] == dados.get("meta_ativa_id"):
                ativa = resumo
        bancos = [{"id": str(i), "nome": f"Banco {i}"}
                  for i, _ in enumerate(dados["bancos"], 1)]
        previa = {"metas": metas, "bancos": bancos, "meta_ativa": ativa or (metas[0] if metas else None)}
    resposta = app.make_response(render_template(
        "index.html", usuario=(usuario_id, nome, None, papel), categorias_meta=CATEGORIAS_META,
        previa=previa, conta_inativa=not ativo,
    ))
    resposta.headers["Cache-Control"] = "private, no-store"
    return resposta


def ano_da_temporada_natal():
    agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
    return agora.year if agora.month == 12 else None


def natal_habilitado(conexao):
    linha = conexao.execute("SELECT ativa FROM calendario_abertura_natal WHERE id = 1").fetchone()
    return bool(linha and linha[0])


@app.post("/admin/natal")
@login_obrigatorio
@admin_obrigatorio
def configurar_natal():
    if not ano_da_temporada_natal():
        abort(404)
    esperado = session.get("natal_csrf")
    recebido = request.form.get("csrf", "")
    ativo = request.form.get("ativo")
    if not esperado or not recebido.isascii() or not compare_digest(esperado, recebido) or ativo not in {"0", "1"}:
        abort(400)
    with connect(DATABASE_URL, connect_timeout=10) as conexao:
        garantir_banco_preparado(conexao)
        conexao.execute("""
            INSERT INTO calendario_abertura_natal (id, ativa) VALUES (1, %s)
            ON CONFLICT (id) DO UPDATE SET ativa = EXCLUDED.ativa
        """, (ativo == "1",))
    return redirect(url_for("administrar_usuarios"), code=303)


@app.get("/admin/despesas")
@login_obrigatorio
@admin_obrigatorio
def despesas_administrador():
    usuario_id = session["usuario_id"]
    if "despesa_csrf" not in session:
        session["despesa_csrf"] = uuid4().hex
    atual = mes_atual_despesas()
    mes = mes_despesas(request.args.get("mes"), atual)
    with connect(DATABASE_URL, connect_timeout=10) as conexao:
        preparar_despesas_mensais(conexao)
        linhas = conexao.execute("""
            SELECT d.id, d.nome, d.tipo, d.valor,
                   d.pago AND date_trunc('month', d.atualizado_em AT TIME ZONE 'America/Sao_Paulo')::date = %s,
                   m.mes, m.dados, d.chave
            FROM despesas_admin d
            LEFT JOIN LATERAL (
                SELECT mes, dados FROM despesas_admin_mes
                WHERE despesa_id = d.id AND mes <= %s
                  AND (mes = %s OR NOT (dados @> '{"excluida": true}') OR dados ? 'valor')
                ORDER BY mes DESC LIMIT 1
            ) m ON TRUE
            WHERE d.usuario_id = %s
            ORDER BY d.nome
        """, (mes, mes, mes, usuario_id)).fetchall()
    despesas = []
    itens_categorias = {}
    legados_imovel = {}
    for id_, nome, tipo, valor, pago, mes_registro, dados, chave in linhas:
        if mes_registro == mes and dados and dados.get("excluida"):
            continue
        if chave.startswith(("veiculo-", "imovel-")):
            if dados is not None:
                if mes_registro == mes:
                    itens_categorias[chave] = dict(dados, id=id_)
                elif chave == "imovel-carne" and mes_registro and mes_registro < mes:
                    itens_categorias[chave] = dict(
                        {campo: dados[campo] for campo in ("nome", "descricao", "fixa", "valor")}, id=id_
                    )
            continue
        if dados is None:
            if chave.startswith("caderno-"):
                continue
            dados = dict(nome=nome, fixa=tipo == "mensal",
                         valor=str(valor) if valor is not None else "",
                         valor_pago=str(valor) if pago and valor is not None else "")
        elif mes_registro != mes:
            if not dados["fixa"]:
                continue
            dados = {campo: dados[campo] for campo in ("nome", "descricao", "fixa", "valor", "categoria_estudo",
                         "categoria_lazer", "categoria_pendentes", "valor_diario", "banco_sobra")
                     if campo in dados}
        if dados.get("valor_diario"):
            dados = dict(dados, valor=str(Decimal(dados["valor_diario"]) * monthrange(mes.year, mes.month)[1]))
        item = dict(dados, id=id_, situacao=situacao_despesa(dados),
                    valor_exibido=moeda_despesa(Decimal(dados["valor"])) if dados["valor"] else "Valor a informar")
        if chave in CHAVES_LEGADAS_IMOVEL.values():
            legados_imovel[chave] = (item, mes_registro == mes)
        else:
            if not item.get("categoria_estudo") and not item.get("categoria_lazer"):
                item.setdefault("categoria_pendentes", item["nome"].strip().casefold() in NOMES_PENDENTES)
            despesas.append(item)
    extras_imovel = []
    for categoria, chave in CHAVES_LEGADAS_IMOVEL.items():
        if chave not in legados_imovel:
            continue
        item, tem_lancamento = legados_imovel[chave]
        chave_atual = chave_categoria_despesa("imovel", categoria)
        if chave_atual not in itens_categorias:
            itens_categorias[chave_atual] = item
        elif tem_lancamento:
            extras_imovel.append(dict(item, nome=f"{item['nome']} (lançamento anterior)"))
    grupos = {}
    for grupo in (*VEICULOS_DESPESAS, "imovel"):
        itens = []
        categorias = CATEGORIAS_IMOVEL if grupo == "imovel" else CATEGORIAS_VEICULARES
        for categoria, nome in categorias.items():
            dados = itens_categorias.get(chave_categoria_despesa(grupo, categoria), {"valor": ""})
            itens.append(dict(dados, nome=dados.get("nome") or nome, grupo=grupo, categoria=categoria,
                              dia_vencimento=10 if (grupo, categoria) == ("imovel", "carne") else None,
                              situacao=situacao_despesa(dados),
                              valor_exibido=moeda_despesa(Decimal(dados["valor"])) if dados["valor"] else "Valor a informar"))
        grupos[grupo] = itens
    veiculos = {titulo: grupos[grupo] for grupo, titulo in VEICULOS_DESPESAS.items()}
    grupos["imovel"].extend(extras_imovel)
    despesas_registradas = despesas + list(itens_categorias.values()) + extras_imovel
    estudos = [item for item in despesas if item.get("categoria_estudo") in CATEGORIAS_ESTUDO]
    lazer = [item for item in despesas if item.get("categoria_lazer")]
    pendentes = [item for item in despesas if item.get("categoria_pendentes")]
    gerais = [item for item in despesas if item.get("categoria_estudo") not in CATEGORIAS_ESTUDO
              and not item.get("categoria_lazer") and not item.get("categoria_pendentes")]
    return render_template("admin_despesas.html", despesas=gerais, veiculos=veiculos, imovel=grupos["imovel"],
                           estudos=estudos, categorias_estudo=CATEGORIAS_ESTUDO,
                           lazer=lazer, resumo_lazer=resumo_despesas(lazer),
                           pendentes=pendentes, resumo_pendentes=resumo_despesas(pendentes),
                           navegacao_mes=navegacao_mensal(mes, atual),
                           resumo=resumo_despesas(despesas_registradas),
                           mes=mes, campos_valor=CAMPOS_VALOR, erro=request.args.get("erro"))


VEICULOS_DESPESAS = {"carro": "Carro", "moto": "Moto"}
CATEGORIAS_VEICULARES = {
    "ipva": "IPVA", "licenciamento": "Licenciamento", "gasolina": "Gasolina", "pneus": "Pneus",
    "oleo": "Óleo", "pecas": "Peças", "remendo": "Remendo", "outros": "Outros",
}
CATEGORIAS_IMOVEL = {
    "agua": "Água", "luz": "Luz", "internet": "Internet", "gas": "Gás",
    "carne": "Carnê mensal da casa",
    "iptu": "IPTU", "condominio": "Condomínio", "manutencao": "Manutenção",
    "poda": "Poda de grama", "materiais": "Parafusos e materiais", "outros": "Outros",
}
CHAVES_LEGADAS_IMOVEL = {"agua": "agua", "luz": "luz", "internet": "internet-celular", "gas": "gas"}
CATEGORIAS_ESTUDO = {
    "ia": "IA e ferramentas", "faculdade": "Faculdade", "cursos": "Cursos",
    "pos": "Pós-graduação", "materiais": "Livros e materiais", "outros": "Outros estudos",
}
NOMES_PENDENTES = {
    "cartão de crédito", "empréstimo shopee", "inter", "itaú", "mercado pago",
    "neon", "nubank", "pagbank", "picpay",
}


def chave_categoria_despesa(grupo, categoria):
    prefixo = "imovel" if grupo == "imovel" else f"veiculo-{grupo}"
    return f"{prefixo}-{categoria}"

CAMPOS_VALOR = (
    ("valor", "Valor previsto"), ("valor_pago", "Valor pago"),
    ("valor_atrasado", "Valor atrasado"), ("valor_antecipado", "Valor antecipado"),
    ("desconto", "Desconto"),
)


def moeda_despesa(valor):
    return "R$ " + f"{valor:,.2f}".translate(str.maketrans(",.", ".,"))


def saldo_despesa(dados):
    previsto = Decimal(dados["valor"] or "0")
    pago = Decimal(dados.get("valor_pago") or "0")
    desconto = Decimal(dados.get("desconto") or "0")
    return max(Decimal(0), previsto - pago - desconto)


def situacao_despesa(dados):
    if not dados["valor"]:
        return "sem-valor"
    if saldo_despesa(dados) == 0:
        return "paga"
    if Decimal(dados.get("valor_atrasado") or "0") > 0:
        return "atrasada"
    if Decimal(dados.get("valor_pago") or "0") > 0:
        return "parcial"
    return "a-pagar"


def resumo_despesas(despesas):
    def total(campo):
        return moeda_despesa(sum(Decimal(item.get(campo) or "0") for item in despesas))

    return dict(previsto=total("valor"), pago=total("valor_pago"),
                restante=moeda_despesa(sum(saldo_despesa(item) for item in despesas if item["valor"])),
                pendentes=sum(not item["valor"] for item in despesas),
                atrasado=total("valor_atrasado"), antecipado=total("valor_antecipado"),
                desconto=total("desconto"))


def mes_atual_despesas():
    return datetime.now(ZoneInfo("America/Sao_Paulo")).date().replace(day=1)


def mes_despesas(texto, atual=None):
    try:
        return date.fromisoformat(f"{texto}-01")
    except ValueError:
        return atual or mes_atual_despesas()


def navegacao_mensal(mes, atual):
    nomes = ("Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
             "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro")
    anterior = (mes - timedelta(days=1)).replace(day=1) if mes > date.min else None
    seguinte = (mes + timedelta(days=32)).replace(day=1) if mes < date(9999, 12, 1) else None

    def periodo(data):
        if data is None:
            return None
        return {"valor": data.isoformat()[:7], "titulo": f"{nomes[data.month - 1]} de {data.year}"}

    return {"selecionado": periodo(mes), "atual": periodo(atual),
            "anterior": periodo(anterior), "seguinte": periodo(seguinte)}


def preparar_despesas_mensais(conexao):
    garantir_banco_preparado(conexao)
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS despesas_admin_mes (
            despesa_id UUID NOT NULL REFERENCES despesas_admin(id) ON DELETE CASCADE,
            mes DATE NOT NULL CHECK (EXTRACT(DAY FROM mes) = 1),
            dados JSONB NOT NULL,
            PRIMARY KEY (despesa_id, mes)
        )
    """)


def ler_valor_despesa(texto):
    texto = texto.strip()
    if not texto:
        return ""
    if re.fullmatch(r"[0-9]{1,3}(?:\.[0-9]{3}){1,3}(?:,[0-9]{1,2})?", texto):
        texto = texto.replace(".", "")
    if not re.fullmatch(r"[0-9]{1,10}(?:[,.][0-9]{1,2})?", texto):
        raise ValueError
    return str(Decimal(texto.replace(",", ".")).quantize(Decimal("0.01")))


@app.post("/admin/despesas/nova", defaults={"despesa_id": None})
@app.post("/admin/despesas/<despesa_id>/editar")
@app.post("/admin/despesas/veiculos/<veiculo>/<categoria>", defaults={"despesa_id": None})
@app.post("/admin/despesas/imovel/<categoria>", defaults={"despesa_id": None, "veiculo": "imovel"})
@login_obrigatorio
@admin_obrigatorio
def editar_despesa_administrador(despesa_id, veiculo=None, categoria=None):
    mes = mes_despesas(request.form.get("mes"))
    destino = dict(mes=mes.strftime("%Y-%m"))
    try:
        editar = despesa_id is not None
        despesa_id = str(UUID(despesa_id)) if editar else str(uuid4())
    except ValueError:
        return redirect(url_for("despesas_administrador", **destino, erro="Despesa não encontrada."))
    dados = {campo: request.form.get(campo, "").strip()
             for campo in ("nome", "descricao", "banco_pagamento", "banco_sobra")}
    if veiculo is not None:
        categorias = CATEGORIAS_IMOVEL if veiculo == "imovel" else CATEGORIAS_VEICULARES
        if veiculo not in (*VEICULOS_DESPESAS, "imovel") or categoria not in categorias:
            abort(404)
        dados["nome"] = categorias[categoria]
    if not dados["nome"] or any(len(dados[campo]) > limite for campo, limite in
                               (("nome", 100), ("descricao", 500), ("banco_pagamento", 100), ("banco_sobra", 100))):
        return redirect(url_for("despesas_administrador", **destino, erro="Confira o nome e o tamanho dos textos."))
    dados["fixa"] = (veiculo, categoria) == ("imovel", "carne") or (
        veiculo is None and request.form.get("recorrencia") == "fixa"
    )
    categoria_estudo = request.form.get("categoria_estudo", "") if veiculo is None else ""
    categoria_lazer = veiculo is None and request.form.get("categoria_lazer") == "1"
    pendentes = request.form.get("categoria_pendentes") if veiculo is None else None
    if sum(map(bool, (categoria_lazer, categoria_estudo, pendentes == "1"))) > 1:
        return redirect(url_for("despesas_administrador", **destino, erro="Escolha apenas uma categoria."))
    if pendentes in {"0", "1"}:
        dados["categoria_pendentes"] = pendentes == "1"
    if categoria_lazer:
        dados["categoria_lazer"] = True
    if categoria_estudo:
        if categoria_estudo not in CATEGORIAS_ESTUDO:
            abort(400)
        dados["categoria_estudo"] = categoria_estudo
    try:
        dados.update({campo: ler_valor_despesa(request.form.get(campo, "")) for campo, _ in CAMPOS_VALOR})
        valor_diario = ler_valor_despesa(request.form.get("valor_diario", "")) if categoria_lazer else ""
        if valor_diario:
            dados["valor_diario"] = valor_diario
            dados["valor"] = ler_valor_despesa(str(Decimal(valor_diario) * monthrange(mes.year, mes.month)[1]))
    except (ValueError, InvalidOperation):
        return redirect(url_for("despesas_administrador", **destino, erro="Informe valores válidos com até duas casas decimais."))
    with connect(DATABASE_URL, connect_timeout=10) as conexao:
        preparar_despesas_mensais(conexao)
        if veiculo is not None:
            chave = chave_categoria_despesa(veiculo, categoria)
            legado = CHAVES_LEGADAS_IMOVEL.get(categoria) if veiculo == "imovel" else None
            if legado:
                existente = conexao.execute("""
                    SELECT d.chave, d.nome FROM despesas_admin d
                    LEFT JOIN despesas_admin_mes m ON m.despesa_id = d.id AND m.mes = %s
                    WHERE d.usuario_id = %s AND d.chave IN (%s, %s)
                    ORDER BY (m.despesa_id IS NOT NULL) DESC, (d.chave = %s) DESC LIMIT 1
                """, (mes, session["usuario_id"], chave, legado, chave)).fetchone()
                if existente:
                    chave, dados["nome"] = existente
            conexao.execute("""
                INSERT INTO despesas_admin (id, usuario_id, chave, nome, tipo)
                VALUES (%s, %s, %s, %s, 'avulsa')
                ON CONFLICT (usuario_id, chave) DO NOTHING
            """, (despesa_id, session["usuario_id"], chave, dados["nome"]))
            resultado = conexao.execute("""
                INSERT INTO despesas_admin_mes (despesa_id, mes, dados)
                SELECT id, %s, %s FROM despesas_admin
                WHERE usuario_id = %s AND chave = %s
                ON CONFLICT (despesa_id, mes) DO UPDATE SET dados = EXCLUDED.dados
            """, (mes, Jsonb(dados), session["usuario_id"], chave))
            if resultado.rowcount != 1:
                abort(404)
            if veiculo == "imovel":
                return redirect(url_for("despesas_administrador", **destino, imovel=1, _anchor="titulo-imovel"), code=303)
            return redirect(url_for("despesas_administrador", **destino, veiculo=veiculo, _anchor="titulo-veiculos"), code=303)
        if not editar:
            conexao.execute("""
                INSERT INTO despesas_admin (id, usuario_id, chave, nome, tipo)
                VALUES (%s, %s, %s, %s, 'avulsa')
            """, (despesa_id, session["usuario_id"], f"caderno-{despesa_id}", dados["nome"]))
        resultado = conexao.execute("""
            INSERT INTO despesas_admin_mes (despesa_id, mes, dados)
            SELECT id, %s, %s FROM despesas_admin
            WHERE id = %s AND usuario_id = %s
              AND left(chave, 8) <> 'veiculo-'
              AND left(chave, 7) <> 'imovel-'
            ON CONFLICT (despesa_id, mes) DO UPDATE SET dados = EXCLUDED.dados
        """, (mes, Jsonb(dados), despesa_id, session["usuario_id"]))
        if resultado.rowcount != 1:
            return redirect(url_for("despesas_administrador", **destino, erro="Despesa não encontrada."))
    if pendentes == "1":
        return redirect(url_for("despesas_administrador", **destino, pendentes=1, _anchor="titulo-pendentes"), code=303)
    if categoria_lazer:
        return redirect(url_for("despesas_administrador", **destino, lazer=1, _anchor="titulo-lazer"), code=303)
    if categoria_estudo:
        return redirect(url_for("despesas_administrador", **destino, estudos=1, _anchor="titulo-estudos"), code=303)
    return redirect(url_for("despesas_administrador", **destino))


@app.post("/admin/despesas/<uuid:despesa_id>/excluir")
@login_obrigatorio
@admin_obrigatorio
def excluir_despesa_administrador(despesa_id):
    esperado = session.get("despesa_csrf")
    recebido = request.form.get("csrf", "")
    if not esperado or not compare_digest(esperado.encode(), recebido.encode()):
        abort(403)
    mes = mes_despesas(request.form.get("mes"))
    with connect(DATABASE_URL, connect_timeout=10) as conexao:
        preparar_despesas_mensais(conexao)
        resultado = conexao.execute("""
            INSERT INTO despesas_admin_mes (despesa_id, mes, dados)
            SELECT id, %s, %s FROM despesas_admin WHERE id = %s AND usuario_id = %s
            ON CONFLICT (despesa_id, mes) DO UPDATE
            SET dados = despesas_admin_mes.dados || EXCLUDED.dados
        """, (mes, Jsonb({"excluida": True}), despesa_id, session["usuario_id"]))
        if resultado.rowcount != 1:
            abort(404)
    return redirect(url_for("despesas_administrador", mes=mes.strftime("%Y-%m")), code=303)


@app.post("/admin/usuarios/<uuid:usuario_id>/editar")
@login_obrigatorio
@admin_obrigatorio
def editar_usuario(usuario_id):
    usuario_id = str(usuario_id)
    nome = str(request.form.get("nome", "")).strip()
    email = str(request.form.get("email", "")).strip().casefold()
    papel = str(request.form.get("papel", "usuario"))
    if not nome or len(nome) > 80 or "@" not in email or papel not in {"usuario", "admin"}:
        return redirect(url_for("administrar_usuarios", erro="Dados inválidos."))
    if usuario_id == session["usuario_id"]:
        papel = "admin"
    with connect(DATABASE_URL, connect_timeout=10) as conexao:
        garantir_banco_preparado(conexao)
        duplicado = conexao.execute(
            "SELECT 1 FROM usuarios WHERE email = %s AND id <> %s", (email, usuario_id)
        ).fetchone()
        if duplicado:
            return redirect(url_for("administrar_usuarios", erro="E-mail já cadastrado."))
        resultado = conexao.execute(
            "UPDATE usuarios SET nome = %s, email = %s, papel = %s WHERE id = %s",
            (nome, email, papel, usuario_id),
        )
        if resultado.rowcount != 1:
            abort(404)
        registrar_acesso(conexao, usuario_id, "Edição administrativa", session["usuario_id"])
    return redirect(url_for("administrar_usuarios"))


@app.post("/admin/usuarios/<uuid:usuario_id>/alternar")
@login_obrigatorio
@admin_obrigatorio
def alternar_usuario(usuario_id):
    usuario_id = str(usuario_id)
    if usuario_id == session["usuario_id"]:
        return redirect(url_for("administrar_usuarios", erro="Você não pode desativar sua própria conta."))
    with connect(DATABASE_URL, connect_timeout=10) as conexao:
        garantir_banco_preparado(conexao)
        resultado = conexao.execute("UPDATE usuarios SET ativo = NOT ativo WHERE id = %s", (usuario_id,))
        if resultado.rowcount != 1:
            abort(404)
        registrar_acesso(conexao, usuario_id, "Alteração administrativa de acesso", session["usuario_id"])
    return redirect(url_for("administrar_usuarios"))


@app.post("/admin/usuarios/<uuid:usuario_id>/excluir")
@login_obrigatorio
@admin_obrigatorio
def excluir_usuario(usuario_id):
    usuario_id = str(usuario_id)
    if usuario_id == session["usuario_id"]:
        return redirect(url_for("administrar_usuarios", erro="Você não pode excluir sua própria conta."))
    with connect(DATABASE_URL, connect_timeout=10) as conexao:
        garantir_banco_preparado(conexao)
        resultado = conexao.execute("DELETE FROM usuarios WHERE id = %s", (usuario_id,))
        if resultado.rowcount != 1:
            abort(404)
        registrar_acesso(conexao, session["usuario_id"], "Exclusão administrativa de conta")
    return redirect(url_for("administrar_usuarios"))


TUTORIAL = (
    ("01-login.png", "Entre na sua conta", "Clique em Entrar e informe seu e-mail e sua senha. Se for a primeira visita, escolha Criar conta."),
    ("02-cadastro.png", "Crie sua conta", "Preencha seu nome, e-mail e senha. Suas metas ficam separadas das de outras pessoas."),
    ("03-painel-inicial.png", "Conheça seu painel", "No resumo você acompanha quanto guardou, quanto falta e quantos passos já concluiu."),
    ("04-banco-cadastrado.png", "Organize onde vai guardar", "Abra Bancos e cadastre um nome para identificar onde você guarda o dinheiro."),
    ("05-nova-meta.png", "Dê nome e valor à sua meta", "Clique em Nova meta. Informe o objetivo e quanto quer guardar. Escolha uma categoria para encontrar a meta mais facilmente. Confira a prévia e salve."),
    ("06-meta-transformada-em-passos.png", "Escolha um passo possível", "Cada quadrado representa um valor. Comece por um que caiba no seu orçamento."),
    ("07-registrar-deposito.png", "Registre o que guardou", "Depois de guardar no seu banco, abra o quadrado, confira valor, banco, método e data e salve."),
    ("08-progresso-real.png", "Veja seu progresso", "O quadrado fica marcado como concluído. Confira o novo total guardado e escolha seu próximo passo."),
)


@app.get("/tutorial/capturas/<arquivo>")
def captura_tutorial(arquivo):
    if arquivo not in {etapa[0] for etapa in TUTORIAL}:
        abort(404)
    return send_from_directory(Path(app.root_path) / "docs/VIDEO-TUTORIAL/capturas", arquivo)


@app.get("/")
def inicio():
    natal_ano = ano_da_temporada_natal()
    if natal_ano and DATABASE_URL:
        try:
            with connect(DATABASE_URL, connect_timeout=3) as conexao:
                garantir_banco_preparado(conexao)
                if not natal_habilitado(conexao):
                    natal_ano = None
        except ErroPostgres:
            app.logger.warning("A abertura de Natal está temporariamente indisponível.")
            natal_ano = None
    else:
        natal_ano = None
    resposta = app.make_response(render_template("inicio.html", tutorial=TUTORIAL, natal_ano=natal_ano))
    resposta.headers["Cache-Control"] = "private, no-store"
    return resposta


@app.get("/natal/<arquivo>")
def recurso_natal(arquivo):
    if not ano_da_temporada_natal() or arquivo not in {"abertura.css", "abertura.js"}:
        abort(404)
    resposta = send_from_directory(Path(app.root_path) / "natal", arquivo)
    resposta.headers["Cache-Control"] = "no-store"
    return resposta


@app.get("/termos")
@app.get("/privacidade")
def informacoes_legais():
    return render_template("legal.html", privacidade=request.path == "/privacidade")


@app.get("/painel")
@login_obrigatorio
def index():
    usuario = buscar_usuario_por_id(session["usuario_id"]) if DATABASE_URL else None
    if DATABASE_URL and (not usuario or not usuario[4]):
        session.clear()
        return redirect(url_for("entrar"))
    return render_template("index.html", usuario=usuario, categorias_meta=CATEGORIAS_META)


@app.get("/simular")
def simular():
    usuario_id = session.get("usuario_id")
    usuario = buscar_usuario_por_id(usuario_id) if usuario_id and DATABASE_URL else None
    autenticado = bool(usuario and usuario[4])
    if usuario_id and DATABASE_URL and not autenticado:
        session.clear()
    resposta = app.make_response(render_template("index.html", simulacao=True, autenticado=autenticado))
    resposta.headers["Cache-Control"] = "private, no-store"
    return resposta


def validar_simulacao(corpo):
    if not isinstance(corpo, dict):
        raise ValueError
    id_ = "sim_" + UUID(corpo.get("id", "")).hex
    nome = corpo.get("nome")
    if type(corpo.get("valor")) not in (int, float):
        raise ValueError
    valor = ler_valor_meta(corpo)
    if not isinstance(nome, str) or not 0 < len(nome.strip()) <= 60 or not valor or valor > 1000000:
        raise ValueError
    marcados = corpo.get("marcados")
    if not isinstance(marcados, list) or len(marcados) > calcular_quantidade(valor):
        raise ValueError
    if any(type(numero) is not int or not 1 <= numero <= calcular_quantidade(valor) for numero in marcados):
        raise ValueError
    return id_, nome.strip(), valor, sorted(set(marcados))


@app.post("/api/simulacoes")
def importar_simulacao():
    try:
        id_, nome, valor, marcados = validar_simulacao(request.get_json(silent=True))
    except (ValueError, TypeError, AttributeError, OverflowError):
        return jsonify(erro="Revise a meta e os depósitos da simulação."), 400
    if not DATABASE_URL:
        return jsonify(erro="O banco de dados não está configurado."), 503
    usuario_id = session["usuario_id"]
    with connect(DATABASE_URL, connect_timeout=10) as conexao:
        garantir_banco_preparado(conexao)
        linha = conexao.execute("""
            SELECT dados FROM calendario_estado_usuario WHERE usuario_id = %s FOR UPDATE
        """, (usuario_id,)).fetchone()
        if not linha:
            return jsonify(erro="Abra Minhas metas e tente novamente."), 409
        dados = migrar_dados(linha[0])
        importadas = dados.setdefault("simulacoes_importadas", [])
        if id_ not in importadas and not buscar_meta(dados, id_):
            banco_id = None
            if marcados:
                banco = next((b for b in dados["bancos"] if b["nome"] == "Simulação"), None)
                if banco is None:
                    banco = {"id": novo_id("banco"), "nome": "Simulação"}
                    dados["bancos"].append(banco)
                banco_id = banco["id"]
            depositos = {str(n): {"numero": n, "valor": n, "banco_id": banco_id,
                                  "metodo": "Simulação", "data": date.today().isoformat()} for n in marcados}
            dados["metas"].append({"id": id_, "nome": nome, "valor": valor, "depositos": depositos})
            importadas.append(id_)
            dados["meta_ativa_id"] = id_
            conexao.execute("""
                UPDATE calendario_estado_usuario SET dados = %s, atualizado_em = NOW()
                WHERE usuario_id = %s
            """, (Jsonb(dados), usuario_id))
    return jsonify(ok=True)


@app.get("/apoio")
def apoio():
    return render_template("apoio.html", pix_copia_cola=os.getenv("PIX_COPIA_COLA", "").strip())


@app.route("/api/dados", methods=["GET"])
@app.route("/api/depositos", methods=["GET"])
def listar_dados():
    dados = carregar_dados()
    resposta = resposta_completa(dados)
    return jsonify(resposta["meta_ativa"] if request.path == "/api/depositos" else resposta)


@app.route("/api/metas", methods=["POST"])
def criar_meta():
    try:
        campos = campos_meta(request.get_json(silent=True))
    except ValueError as erro:
        return jsonify(erro=str(erro)), 400
    dados = carregar_dados()
    meta = {"id": novo_id("meta"), **campos, "depositos": {}}
    dados["metas"].append(meta)
    dados["meta_ativa_id"] = meta["id"]
    salvar_dados(dados)
    return jsonify({"ok": True, **resposta_completa(dados)}), 201


@app.route("/api/metas/<meta_id>", methods=["PUT"])
def atualizar_meta(meta_id):
    dados = carregar_dados()
    meta = buscar_meta(dados, meta_id)
    if not meta:
        return jsonify({"erro": "Meta não encontrada."}), 404
    try:
        meta.update(campos_meta(request.get_json(silent=True), meta.get("categoria", "")))
    except ValueError as erro:
        return jsonify(erro=str(erro)), 400
    salvar_dados(dados)
    return jsonify({"ok": True, **resposta_completa(dados, meta_id)})


@app.route("/api/metas/<meta_id>/selecionar", methods=["POST"])
def selecionar_meta(meta_id):
    dados = carregar_dados()
    if not buscar_meta(dados, meta_id):
        return jsonify({"erro": "Meta não encontrada."}), 404
    dados["meta_ativa_id"] = meta_id
    salvar_dados(dados)
    return jsonify({"ok": True, **resposta_completa(dados)})


@app.route("/api/metas/<meta_id>", methods=["DELETE"])
def remover_meta(meta_id):
    dados = carregar_dados()
    if len(dados["metas"]) <= 1:
        return jsonify({"erro": "Mantenha pelo menos uma meta cadastrada."}), 400
    meta = buscar_meta(dados, meta_id)
    if not meta:
        return jsonify({"erro": "Meta não encontrada."}), 404
    dados["metas"].remove(meta)
    if dados.get("meta_ativa_id") == meta_id:
        dados["meta_ativa_id"] = dados["metas"][0]["id"]
    salvar_dados(dados)
    return jsonify({"ok": True, **resposta_completa(dados)})


def nome_banco_validado(corpo):
    nome = corpo.get("nome")
    if isinstance(nome, str) and 0 < len(nome.strip()) <= 60:
        return nome.strip()
    return None


@app.route("/api/bancos", methods=["POST"])
def criar_banco():
    corpo = request.get_json(silent=True) or {}
    nome = nome_banco_validado(corpo)
    if not nome:
        return jsonify(erro="Informe o nome do banco com até 60 caracteres."), 400
    dados = carregar_dados()
    if any(banco["nome"].casefold() == nome.casefold() for banco in dados["bancos"]):
        return jsonify({"erro": "Este banco já está cadastrado."}), 409
    dados["bancos"].append({"id": novo_id("banco"), "nome": nome})
    salvar_dados(dados)
    return jsonify({"ok": True, **resposta_completa(dados)}), 201


@app.route("/api/bancos/<banco_id>", methods=["PUT"])
def atualizar_banco(banco_id):
    dados, corpo = carregar_dados(), request.get_json(silent=True) or {}
    banco = next((item for item in dados["bancos"] if item["id"] == banco_id), None)
    if not banco:
        return jsonify({"erro": "Banco não encontrado."}), 404
    nome = nome_banco_validado(corpo)
    if not nome:
        return jsonify(erro="Informe o nome do banco com até 60 caracteres."), 400
    if any(item["id"] != banco_id and item["nome"].casefold() == nome.casefold()
           for item in dados["bancos"]):
        return jsonify({"erro": "Este banco já está cadastrado."}), 409
    banco["nome"] = nome
    salvar_dados(dados)
    return jsonify({"ok": True, **resposta_completa(dados)})


@app.route("/api/bancos/<banco_id>", methods=["DELETE"])
def remover_banco(banco_id):
    dados = carregar_dados()
    banco = next((item for item in dados["bancos"] if item["id"] == banco_id), None)
    if not banco:
        return jsonify({"erro": "Banco não encontrado."}), 404
    em_uso = any(deposito.get("banco_id") == banco_id for meta in dados["metas"]
                 for deposito in meta.get("depositos", {}).values())
    if em_uso:
        return jsonify({"erro": "Este banco está vinculado a um depósito."}), 409
    dados["bancos"].remove(banco)
    salvar_dados(dados)
    return jsonify({"ok": True, **resposta_completa(dados)})


@app.route("/api/metas/<meta_id>/depositos/<int:numero>", methods=["POST"])
def registrar_deposito(meta_id, numero):
    dados, corpo = carregar_dados(), request.get_json(silent=True) or {}
    meta = buscar_meta(dados, meta_id)
    if not meta:
        return jsonify({"erro": "Meta não encontrada."}), 404
    quantidade = calcular_quantidade(float(meta["valor"]))
    if numero < 1 or numero > quantidade:
        return jsonify({"erro": f"Número fora do intervalo de 1 a {quantidade}."}), 400
    banco_id, metodo = str(corpo.get("banco_id", "")).strip(), str(corpo.get("metodo", "")).strip()
    if not any(banco["id"] == banco_id for banco in dados["bancos"]):
        return jsonify({"erro": "Selecione um banco cadastrado."}), 400
    if metodo not in METODOS_VALIDOS:
        return jsonify({"erro": "Selecione um método de depósito válido."}), 400
    try:
        valor = round(float(corpo.get("valor", numero)), 2)
    except (TypeError, ValueError, OverflowError):
        return jsonify({"erro": "Informe um valor válido."}), 400
    if not math.isfinite(valor) or valor <= 0:
        return jsonify({"erro": "O valor do depósito deve ser maior que zero."}), 400
    try:
        data_deposito = date.fromisoformat(str(corpo.get("data") or date.today())).isoformat()
    except ValueError:
        return jsonify({"erro": "Informe uma data válida."}), 400
    meta.setdefault("depositos", {})[str(numero)] = {
        "numero": numero, "valor": valor, "banco_id": banco_id, "metodo": metodo,
        "data": data_deposito,
    }
    salvar_dados(dados)
    return jsonify({"ok": True, **resposta_completa(dados, meta_id)})


@app.route("/api/metas/<meta_id>/depositos/<int:numero>", methods=["DELETE"])
def remover_deposito(meta_id, numero):
    dados = carregar_dados()
    meta = buscar_meta(dados, meta_id)
    if not meta:
        return jsonify({"erro": "Meta não encontrada."}), 404
    meta.get("depositos", {}).pop(str(numero), None)
    salvar_dados(dados)
    return jsonify({"ok": True, **resposta_completa(dados, meta_id)})


if __name__ == "__main__":
    app.run(debug=True)
