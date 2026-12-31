import json
from pathlib import Path
import unittest
from unittest.mock import MagicMock, patch
from uuid import UUID, uuid4

import app as modulo


class CalendarioInvestTestCase(unittest.TestCase):
    def setUp(self):
        self.arquivo_original = modulo.DATA_FILE
        self.database_url_original = modulo.DATABASE_URL
        modulo.DATABASE_URL = None
        modulo.DATA_FILE = Path(__file__).parent / f".depositos-teste-{uuid4().hex}.json"
        modulo.DATA_FILE.write_text(
            json.dumps({"meta": 23450, "depositos": {}}), encoding="utf-8"
        )
        self.client = modulo.app.test_client()
        with self.client.session_transaction() as sessao:
            sessao["usuario_id"] = "00000000-0000-0000-0000-000000000001"

    def tearDown(self):
        modulo.DATA_FILE.unlink(missing_ok=True)
        modulo.DATA_FILE = self.arquivo_original
        modulo.DATABASE_URL = self.database_url_original

    def dados(self):
        return self.client.get("/api/dados").get_json()

    def test_home_publica_exibe_oito_capturas(self):
        visitante = modulo.app.test_client()
        pagina = visitante.get("/")
        self.assertEqual(pagina.data.count(b'aria-haspopup="dialog"'), 8)
        for arquivo, _, _ in modulo.TUTORIAL:
            with visitante.get(f"/tutorial/capturas/{arquivo}") as captura:
                self.assertEqual(captura.status_code, 200)
                self.assertEqual(captura.mimetype, "image/png")
        self.assertEqual(visitante.get("/tutorial/capturas/outro.png").status_code, 404)

    def test_paginas_legais_publicas(self):
        visitante = modulo.app.test_client()
        for caminho, titulo in (("/termos", "Termos de uso"), ("/privacidade", "Privacidade e LGPD")):
            with self.subTest(caminho=caminho):
                resposta = visitante.get(caminho)
                self.assertEqual(resposta.status_code, 200)
                self.assertIn(titulo.encode(), resposta.data)

    def test_meus_dados_restringe_a_conta_e_exige_senha_e_confirmacao(self):
        rota = "/meus-dados"
        self.assertEqual(modulo.app.test_client().get(rota).status_code, 302)
        dono = str(UUID(int=1))
        senha_hash = modulo.generate_password_hash("senha fictícia")
        conta = ("Pessoa", "p@example.org", "usuario", None, None, None, None, senha_hash)
        with patch.object(modulo, "DATABASE_URL", "postgresql://exemplo"), \
             patch.object(modulo, "garantir_banco_preparado"), patch.object(modulo, "connect") as conectar:
            db = conectar.return_value.__enter__.return_value
            linha = db.execute.return_value.fetchone
            linha.return_value = conta
            self.assertEqual(self.client.post(rota).status_code, 403)
            conectar.assert_not_called()
            resposta = self.client.get(rota)
            self.assertIn(b"p@example.org", resposta.data)
            self.assertNotIn(senha_hash.encode(), resposta.data)
            self.assertNotIn("senha_hash", db.execute.call_args_list[0].args[0])
            self.assertEqual(resposta.headers["Cache-Control"], "private, no-store")
            self.assertEqual(db.execute.call_args.args[1], (dono,))
            with self.client.session_transaction() as sessao:
                csrf = sessao["conta_csrf"]
            dados = dict(csrf=csrf, senha="senha fictícia", acao="excluir", usuario_id=str(uuid4()))
            self.assertEqual(self.client.post(rota, data=dados).status_code, 400)
            self.assertIn(b"Confira sua senha", self.client.post(rota, data=dict(dados, senha="erro", confirmar="1")).data)
            linha.return_value = (*conta[:2], "admin", *conta[3:])
            self.assertEqual(self.client.post(rota, data=dict(dados, confirmar="1")).status_code, 400)
            self.assertFalse(any("DELETE FROM usuarios" in c.args[0] for c in db.execute.call_args_list))
            linha.return_value = conta
            edicao = self.client.post(rota, data=dict(dados, acao="corrigir", nome=" Nome novo "))
            self.assertEqual(edicao.status_code, 303)
            self.assertEqual(db.execute.call_args_list[-2].args[1], ("Nome novo", dono))
            self.assertIn("FOR UPDATE", db.execute.call_args_list[-3].args[0])
            self.assertEqual(self.client.post(rota, data=dict(dados, confirmar="1")).status_code, 303)
            self.assertIn("DELETE FROM usuarios WHERE id = %s", db.execute.call_args.args[0])
            self.assertEqual(db.execute.call_args.args[1], (dono,))
            self.assertEqual(self.client.get(rota).status_code, 302)

    def test_aviso_publico_e_cadastro_exibem_a_mesma_versao(self):
        cliente = modulo.app.test_client()
        for rota in ["/cadastro", "/privacidade"]:
            resposta = cliente.get(rota)
            self.assertIn(modulo.VERSAO_AVISO.encode(), resposta.data)
            self.assertIn(b"mailto:", resposta.data)
            self.assertIn(b"/meus-dados", resposta.data)
        self.assertIn(b"Meus dados", self.client.get("/painel").data)

    def test_conta_desativada_encerra_sessao_sem_expor_historico(self):
        with patch.object(modulo, "DATABASE_URL", "postgresql://exemplo"), \
             patch.object(modulo, "garantir_banco_preparado"), patch.object(modulo, "connect") as conectar:
            db = conectar.return_value.__enter__.return_value
            db.execute.return_value.fetchone.return_value = None
            resposta = self.client.get("/meus-dados")
            self.assertTrue(resposta.location.endswith("/entrar"))
            self.assertIn("WHERE id = %s AND ativo", db.execute.call_args.args[0])
            db.execute.assert_called_once()
            self.assertEqual(self.client.get("/api/dados").status_code, 401)

    def test_cadastro_registra_versao_do_aviso_sem_gravar_senha_em_texto(self):
        with patch.object(modulo, "garantir_banco_preparado"), patch.object(modulo, "connect") as conectar:
            db = conectar.return_value.__enter__.return_value
            db.execute.return_value.fetchone.return_value = None
            alvo = modulo.cadastrar_usuario("Teste", "p@example.org", "senha fictícia")
            sql, parametros = db.execute.call_args_list[1].args
            self.assertIn("aviso_lido_em", sql)
            self.assertEqual(parametros[-1], modulo.VERSAO_AVISO)
            self.assertTrue(modulo.check_password_hash(parametros[3], "senha fictícia"))
            self.assertNotIn("senha fictícia", str(db.execute.call_args_list))
            self.assertEqual(db.execute.call_args.args[1], (alvo, alvo, "Cadastro"))

    def test_restauracao_de_copia_json_em_diretorio_isolado(self):
        from shutil import copyfile
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as pasta:
            copia = Path(pasta) / "copia.json"
            restaurado = Path(pasta) / "restaurado.json"
            dados = modulo.dados_iniciais()
            dados["metas"][0]["depositos"] = {"1": {"valor": 5, "detalhes": "legado privado"}}
            modulo.salvar_dados(dados)
            copyfile(modulo.DATA_FILE, copia)
            copyfile(copia, restaurado)
            with patch.object(modulo, "DATA_FILE", restaurado):
                recuperado = modulo.carregar_dados()
                self.assertEqual(recuperado["meta_ativa_id"], dados["meta_ativa_id"])
                self.assertEqual(recuperado["metas"][0]["depositos"], {"1": {"valor": 5}})
                modulo.salvar_dados(recuperado)
                self.assertNotIn("legado privado", restaurado.read_text(encoding="utf-8"))
                self.assertIn("legado privado", copia.read_text(encoding="utf-8"))

    def test_expurgo_limita_descarte_a_eventos_vencidos(self):
        with patch.object(modulo, "DATABASE_URL", "postgresql://exemplo"), \
             patch.object(modulo, "garantir_banco_preparado"), patch.object(modulo, "connect") as conectar:
            resultado = modulo.app.test_cli_runner().invoke(args=["expurgar-acessos"])
            self.assertEqual(resultado.exit_code, 0)
            db = conectar.return_value.__enter__.return_value
            self.assertIn("DELETE FROM acessos_conta WHERE ocorrido_em < NOW() - INTERVAL '90 days'",
                          db.execute.call_args.args[0])

    def test_abertura_natal_so_serve_recursos_em_dezembro(self):
        with patch.object(modulo, "ano_da_temporada_natal", return_value=None):
            self.assertEqual(self.client.get("/natal/abertura.js").status_code, 404)
            self.assertNotIn(b"data-abertura-natal", self.client.get("/").data)
        with patch.object(modulo, "ano_da_temporada_natal", return_value=2026):
            with self.client.get("/natal/abertura.js") as resposta:
                self.assertEqual(resposta.status_code, 200)
                self.assertEqual(resposta.headers["Cache-Control"], "no-store")
            self.assertEqual(self.client.get("/natal/outro.js").status_code, 404)
            self.assertNotIn(b"data-abertura-natal", self.client.get("/").data)
            with patch.object(modulo, "DATABASE_URL", "postgresql://exemplo"), \
                 patch.object(modulo, "connect"), patch.object(modulo, "garantir_banco_preparado"), \
                 patch.object(modulo, "natal_habilitado", return_value=True):
                self.assertIn(b'data-abertura-natal="2026"', self.client.get("/").data)

    def test_configuracao_natal_exige_admin_token_e_dezembro(self):
        with self.client.session_transaction() as sessao:
            sessao["natal_csrf"] = "token-de-teste"
        formulario = {"ativo": "1", "csrf": "token-de-teste"}
        with patch.object(modulo, "ano_da_temporada_natal", return_value=2026), \
             patch.object(modulo, "buscar_usuario_por_id") as buscar, \
             patch.object(modulo, "connect") as conectar, patch.object(modulo, "garantir_banco_preparado"):
            buscar.return_value = ("id", "Pessoa", "", "usuario", True)
            self.assertTrue(self.client.post("/admin/natal", data=formulario).location.endswith("/painel"))
            buscar.return_value = ("id", "Admin", "", "admin", True)
            self.assertEqual(self.client.post("/admin/natal", data={"ativo": "1"}).status_code, 400)
            conectar.assert_not_called()
            conexao = conectar.return_value.__enter__.return_value
            for ativo, esperado in (("1", True), ("0", False)):
                self.assertEqual(self.client.post("/admin/natal", data=dict(formulario, ativo=ativo)).status_code, 303)
                self.assertEqual(conexao.execute.call_args.args[1], (esperado,))
            with patch.object(modulo, "ano_da_temporada_natal", return_value=None):
                self.assertEqual(self.client.post("/admin/natal", data=formulario).status_code, 404)

    def test_busca_de_email_mantem_o_valor_separado_do_sql(self):
        with patch.object(modulo, "garantir_banco_preparado"), patch.object(modulo, "connect") as conectar:
            db = conectar.return_value.__enter__.return_value
            consultas = []
            for email in ("conta@example.org", "d'agua@example.org"):
                modulo.buscar_usuario_por_email(email)
                texto, valores = db.execute.call_args.args
                self.assertEqual(valores, (email,))
                self.assertNotIn(email, texto)
                consultas.append(texto)
            self.assertEqual(consultas[0], consultas[1])

    def test_rejeita_gravacao_de_outro_site_antes_de_acessar_o_banco(self):
        with patch.object(modulo, "connect") as conectar:
            for rota in ("/entrar", "/cadastro", "/meus-dados", "/api/bancos"):
                resposta = self.client.post(rota, headers={"Sec-Fetch-Site": "cross-site"})
                self.assertEqual(resposta.status_code, 403)
            conectar.assert_not_called()
        self.assertEqual(self.client.get("/privacidade", headers={"Sec-Fetch-Site": "cross-site"}).status_code, 200)

    def test_api_recusa_corpos_invalidos_sem_alterar_o_estado(self):
        with patch.object(modulo, "salvar_dados") as salvar:
            for corpo in ([], [1], "texto", {"nome": ["nome"]}, {"nome": "Z" * 61}):
                self.assertEqual(self.client.post("/api/bancos", json=corpo).status_code, 400)
            resposta = self.client.post("/api/bancos", data="campo=valor", content_type="text/plain")
            self.assertEqual(resposta.status_code, 400)
            salvar.assert_not_called()

    def test_deposito_rejeita_valores_nao_finitos(self):
        dados = self.client.post("/api/bancos", json={"nome": "Banco teste"}).get_json()
        meta = dados["meta_ativa"]["id"]
        rota = f"/api/metas/{meta}/depositos/1"
        with patch.object(modulo, "salvar_dados") as salvar:
            for valor in ("NaN", "Infinity", "1e500"):
                corpo = dict(banco_id=dados["bancos"][0]["id"], metodo="Pix", valor=valor)
                self.assertEqual(self.client.post(rota, json=corpo).status_code, 400)
            salvar.assert_not_called()

    def test_falha_de_banco_preserva_detalhes_internos(self):
        with patch.object(modulo, "carregar_dados", side_effect=modulo.ErroPostgres("detalhe interno fictício")), \
             self.assertLogs(modulo.app.logger, level="ERROR") as logs:
            resposta = self.client.get("/api/dados")
            self.assertEqual(resposta.status_code, 503)
            self.assertIn("erro", resposta.get_json())
            self.assertIn("form-action 'self'", resposta.headers["Content-Security-Policy"])
            self.assertNotIn("detalhe interno", resposta.get_data(as_text=True))
            self.assertNotIn("detalhe interno", str(logs.output))

    def test_api_rejeita_sessao_de_conta_desativada(self):
        with patch.object(modulo, "DATABASE_URL", "postgresql://exemplo"), patch.object(
            modulo, "buscar_usuario_por_id", return_value=("id", "Pessoa", "p@example.com", "usuario", False)
        ):
            self.assertEqual(self.client.get("/api/dados").status_code, 401)

    def test_exige_login_na_pagina_e_na_api(self):
        with self.client.session_transaction() as sessao:
            sessao.clear()
        inicio = self.client.get("/")
        self.assertEqual(inicio.status_code, 200)
        self.assertIn(b"Como funciona", inicio.data)
        pagina = self.client.get("/painel")
        self.assertEqual(pagina.status_code, 302)
        self.assertTrue(pagina.headers["Location"].endswith("/entrar"))
        api = self.client.get("/api/dados")
        self.assertEqual(api.status_code, 401)

    def test_valida_senha_minima_no_cadastro(self):
        with self.client.session_transaction() as sessao:
            sessao.clear()
        resposta = self.client.post("/cadastro", data={
            "nome": "Pessoa", "email": "pessoa@example.com", "senha": "curta",
        })
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("pelo menos 8 caracteres".encode(), resposta.data)

    def test_cadastro_exibe_documentos_e_exige_aceite_da_versao_atual(self):
        visitante = modulo.app.test_client()
        pagina = visitante.get("/cadastro")
        self.assertIn(b'href="/termos"', pagina.data)
        self.assertIn(b'href="/privacidade"', pagina.data)
        self.assertIn(b'id="documento-privacidade"', pagina.data)
        self.assertIn(b'id="documento-termos"', pagina.data)
        self.assertNotIn(b'href="/privacidade"', visitante.get("/").data)
        dados = dict(nome="Pessoa", email="pessoa@example.com", senha="exemplo123")
        with patch.object(modulo, "DATABASE_URL", "postgresql://exemplo"), \
             patch.object(modulo, "cadastrar_usuario", return_value="id") as cadastrar:
            for versao in ("", "2000-01-01"):
                resposta = visitante.post("/cadastro", data=dict(dados, aceite_termos=versao))
                self.assertIn(b"Leia e aceite os Termos de uso", resposta.data)
            resposta = visitante.post("/cadastro", data=dict(dados, aceite_termos=modulo.VERSAO_TERMOS))
            self.assertIn(b"aviso de privacidade", resposta.data)
            cadastrar.assert_not_called()
            antigo = dict(dados, aceite_termos=modulo.VERSAO_TERMOS, ciencia_privacidade="1")
            self.assertIn(b"aviso de privacidade", visitante.post("/cadastro", data=antigo).data)
            cadastrar.assert_not_called()
            resposta = visitante.post("/cadastro", data=dict(
                dados, aceite_termos=modulo.VERSAO_TERMOS, ciencia_privacidade=modulo.VERSAO_AVISO,
            ))
            self.assertEqual(resposta.status_code, 302)
            cadastrar.assert_called_once_with("Pessoa", "pessoa@example.com", "exemplo123")

    def test_login_retorna_a_secao_administrativa_solicitada(self):
        conta = ("id", "Admin", "admin@example.com", modulo.generate_password_hash("exemplo123"), True, "admin")
        with patch.object(modulo, "DATABASE_URL", "postgresql://exemplo"), \
             patch.object(modulo, "buscar_usuario_por_email", return_value=conta), \
             patch.object(modulo, "connect"), patch.object(modulo, "garantir_banco_preparado"):
            for rota in ("/admin/usuarios", "/admin/despesas"):
                visitante = modulo.app.test_client()
                login = visitante.get(rota).location
                self.assertTrue(login.startswith("/entrar?destino="))
                resposta = visitante.post(login, data=dict(email=conta[2], senha="exemplo123"))
                self.assertEqual(resposta.location, rota)
                self.assertEqual(visitante.get("/entrar?destino=https://example.com").location, "/painel")

    def test_usuario_comum_nao_acessa_administracao(self):
        with patch.object(modulo, "buscar_usuario_por_id", return_value=(
            "00000000-0000-0000-0000-000000000001", "Pessoa", "pessoa@example.com", "usuario", True
        )):
            resposta = self.client.get("/admin/usuarios")
        self.assertEqual(resposta.status_code, 302)
        self.assertTrue(resposta.headers["Location"].endswith("/painel"))

    def test_consulta_de_metas_exige_sessao_e_admin_ativo(self):
        rota = f"/admin/usuarios/{uuid4()}/metas"
        visitante = modulo.app.test_client()
        self.assertTrue(visitante.get(rota).location.endswith("/entrar"))
        with patch.object(modulo, "buscar_usuario_por_id") as buscar, \
             patch.object(modulo, "connect") as conectar:
            for papel, ativo in (("usuario", True), ("admin", False)):
                buscar.return_value = ("id", "Conta", "", papel, ativo)
                self.assertTrue(self.client.get(rota).location.endswith("/painel"))
            conectar.assert_not_called()

    def test_previa_do_painel_preserva_sessao_e_oculta_detalhes(self):
        alvo = uuid4()
        rota = f"/admin/usuarios/{alvo}/painel"
        dados = modulo.dados_iniciais()
        dados["bancos"] = [{"id": "privado", "nome": "Banco secreto"}]
        dados["metas"][0]["depositos"] = {"7": {"valor": 20, "metodo": "TED secreta"}}
        with patch.object(modulo, "buscar_usuario_por_id") as buscar, \
             patch.object(modulo, "garantir_banco_preparado"), patch.object(modulo, "connect") as conectar:
            buscar.return_value = ("id", "Pessoa", "", "usuario", True)
            self.assertEqual(self.client.get(rota).status_code, 302)
            conectar.assert_not_called()
            buscar.return_value = ("id", "Admin", "", "admin", True)
            conexao = conectar.return_value.__enter__.return_value
            linha = conexao.execute.return_value.fetchone
            linha.return_value = ("Teste", "usuario", True, dados)
            resposta = self.client.get(rota)
            self.assertEqual(resposta.headers["Cache-Control"], "private, no-store")
            pagina = resposta.get_data(as_text=True)
            self.assertIn("Somente leitura", pagina)
            self.assertIn("Banco 1", pagina)
            for privado in ("Banco secreto", "TED secreta", dados["meta_ativa_id"], "/sair"):
                self.assertNotIn(privado, pagina)
            self.assertEqual(conexao.execute.call_args_list[0].args[1], (alvo,))
            self.assertIn("INSERT INTO acessos_conta", conexao.execute.call_args.args[0])
            self.assertEqual(conexao.execute.call_args.args[1][0], alvo)
            with self.client.session_transaction() as sessao:
                self.assertEqual(sessao["usuario_id"], "00000000-0000-0000-0000-000000000001")
            linha.return_value = ("Teste", "usuario", False, dados)
            bloqueio = self.client.get(rota).get_data(as_text=True)
            self.assertIn("Acesso bloqueado", bloqueio)
            self.assertNotIn("previaUsuario", bloqueio)
            linha.return_value = None
            self.assertEqual(self.client.get(rota).status_code, 404)

    def test_admin_consulta_so_resumos_da_conta_indicada_sem_trocar_sessao(self):
        alvo = uuid4()
        rota = f"/admin/usuarios/{alvo}/metas"
        dados = modulo.dados_iniciais()
        dados["bancos"] = [{"id": "banco_privado", "nome": "Banco privado"}]
        dados["metas"][0].update(nome="Curso", categoria="Estudos", valor=100, depositos={
            "1": {"valor": 32.5, "banco_id": "banco_privado", "metodo": "Pix", "data": "2026-02-04"},
            "15": {"valor": 1000},
        })
        with patch.object(modulo, "buscar_usuario_por_id", return_value=("id", "Admin", "", "admin", True)), \
             patch.object(modulo, "garantir_banco_preparado"), patch.object(modulo, "connect") as conectar:
            conexao = conectar.return_value.__enter__.return_value
            conexao.execute.return_value.fetchone.return_value = ("Pessoa de teste", dados)
            resposta = self.client.get(rota)
            self.assertEqual(resposta.status_code, 200)
            self.assertEqual(resposta.headers["Cache-Control"], "private, no-store")
            pagina = resposta.get_data(as_text=True)
            self.assertIn("Metas de Pessoa de teste", pagina)
            self.assertIn("Somente leitura", pagina)
            for privado in ("Banco privado", "banco_privado", "Pix", "2026-02-04", dados["meta_ativa_id"]):
                self.assertNotIn(privado, pagina)
            resumos = pagina.split('id="resumosMetas" type="application/json">')[1].split("</script>")[0]
            self.assertEqual(json.loads(resumos), [dict(nome="Curso", categoria="Estudos",
                situacao="Em andamento", meta=100, total=32.5, restante=67.5, concluido=1, quantidade=14)])
            self.assertEqual(self.client.post(rota).status_code, 405)
            consulta, registro = conexao.execute.call_args_list
            self.assertIn("INSERT INTO acessos_conta", registro.args[0])
            self.assertEqual(registro.args[1][0], alvo)
            sql, parametros = consulta.args
            self.assertIn("WHERE u.id = %s", sql)
            self.assertEqual(parametros, (alvo,))
            with self.client.session_transaction() as sessao:
                self.assertEqual(UUID(sessao["usuario_id"]), UUID(int=1))

    def test_consulta_distingue_usuario_sem_metas_de_usuario_inexistente(self):
        rota = f"/admin/usuarios/{uuid4()}/metas"
        with patch.object(modulo, "buscar_usuario_por_id", return_value=("id", "Admin", "", "admin", True)), \
             patch.object(modulo, "garantir_banco_preparado"), patch.object(modulo, "connect") as conectar:
            conexao = conectar.return_value.__enter__.return_value
            conexao.execute.return_value.fetchone.side_effect = [None, ("Conta", None)]
            self.assertEqual(self.client.get(rota).status_code, 404)
            self.assertIn("ainda não tem metas", self.client.get(rota).get_data(as_text=True))
            self.assertEqual(conexao.execute.call_count, 3)

    def test_modelo_de_despesas_fica_vinculado_ao_administrador(self):
        class ConexaoFalsa:
            def __init__(self):
                self.comandos = []

            def execute(self, comando):
                self.comandos.append(comando)

        conexao = ConexaoFalsa()
        modulo.preparar_banco(conexao)
        esquema = " ".join(conexao.comandos)
        self.assertIn("CREATE TABLE IF NOT EXISTS despesas_admin", esquema)
        self.assertIn("usuario_id UUID NOT NULL REFERENCES usuarios(id)", esquema)
        self.assertIn("valor NUMERIC(12, 2)", esquema)
        self.assertIn("pago BOOLEAN NOT NULL DEFAULT FALSE", esquema)

        with patch.object(modulo, "buscar_usuario_por_id", return_value=(
            "00000000-0000-0000-0000-000000000001", "Pessoa", "pessoa@example.com", "usuario", True
        )):
            resposta = self.client.get("/admin/despesas")
        self.assertEqual(resposta.status_code, 302)
        self.assertTrue(resposta.headers["Location"].endswith("/painel"))

    def test_prepara_esquema_apenas_uma_vez_por_instancia(self):
        conexao = MagicMock()
        estado_original = modulo._banco_preparado
        try:
            modulo._banco_preparado = False
            modulo.garantir_banco_preparado(conexao)
            quantidade = conexao.execute.call_count
            modulo.garantir_banco_preparado(conexao)
            self.assertGreater(quantidade, 0)
            self.assertEqual(conexao.execute.call_count, quantidade)
            conexao.commit.assert_called_once_with()
        finally:
            modulo._banco_preparado = estado_original

    def test_calcula_quantidade_arredondando_para_cima(self):
        self.assertEqual(modulo.calcular_quantidade(23436), 216)
        self.assertEqual(modulo.calcular_quantidade(23437), 217)
        self.assertEqual(modulo.calcular_quantidade(23653.01), 218)

    def test_resumo_caderno_separa_desconto_pagamento_parcial_e_valor_desconhecido(self):
        despesas = [
            dict(valor="5200.00", valor_pago="100.00", desconto="50.00"),
            dict(valor="", valor_pago="20.00"),
            dict(valor="0.00", valor_pago=""),
            dict(valor="100.00", valor_atrasado="100.00"),
        ]
        self.assertEqual([modulo.situacao_despesa(item) for item in despesas],
                         ["parcial", "sem-valor", "paga", "atrasada"])
        resumo = modulo.resumo_despesas(despesas)
        self.assertEqual((resumo["previsto"], resumo["pago"], resumo["restante"], resumo["pendentes"]),
                         ("R$ 5.300,00", "R$ 120,00", "R$ 5.150,00", 1))
        self.assertEqual(modulo.ler_valor_despesa("5.200,00"), "5200.00")

    def test_caderno_exibe_mes_e_carrega_apenas_dados_previstos_das_fixas(self):
        from datetime import date

        conexao = MagicMock()
        conexao.execute.return_value.fetchall.return_value = [
            ("fixa", "Nome antigo", "mensal", None, False, date(2026, 11, 1),
             dict(nome="Aula de música", descricao="", fixa=True, valor="5200.00",
                  valor_pago="180.00", desconto="25.00"), "fixa"),
            ("unica", "Compra única", "avulsa", None, False, date(2026, 11, 1),
             dict(nome="Compra única", descricao="", fixa=False, valor="100.00"), "caderno-unica"),
        ]
        with patch.object(modulo, "buscar_usuario_por_id", return_value=("id", "Admin", "", "admin", True)), \
             patch.object(modulo, "connect") as conectar:
            conectar.return_value.__enter__.return_value = conexao
            resposta = self.client.get("/admin/despesas?mes=2026-12")
        pagina = resposta.get_data(as_text=True)
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("Dezembro de 2026", pagina)
        self.assertIn("Aula de música", pagina)
        self.assertIn("R$ 5.200,00", pagina)
        self.assertNotIn("Compra única", pagina)
        self.assertNotIn("180,00", pagina)
        self.assertNotIn("25,00", pagina)

    def test_caderno_cadastra_e_edita_no_mes_vinculado_ao_admin(self):
        conexao = MagicMock()
        conexao.execute.return_value.rowcount = 1
        existente = str(uuid4())
        formulario = dict(mes="2026-12", nome="Feira", recorrencia="esporadica",
                          valor="1.200,00", valor_pago="100,00", desconto="25,00")
        with patch.object(modulo, "buscar_usuario_por_id", return_value=("id", "Admin", "", "admin", True)), \
             patch.object(modulo, "connect") as conectar:
            conectar.return_value.__enter__.return_value = conexao
            for rota in ("/admin/despesas/nova", f"/admin/despesas/{existente}/editar"):
                self.assertTrue(self.client.post(rota, data=formulario).location.endswith("?mes=2026-12"))
        comandos = conexao.execute.call_args_list
        self.assertEqual(sum("INSERT INTO despesas_admin (" in c.args[0] for c in comandos), 1)
        gravacoes = [c.args[1] for c in comandos if "INSERT INTO despesas_admin_mes" in c.args[0]]
        self.assertEqual(len(gravacoes), 2)
        self.assertEqual(gravacoes[-1][2:], (existente, "00000000-0000-0000-0000-000000000001"))
        self.assertEqual(gravacoes[-1][1].obj["valor_pago"], "100.00")
        self.assertEqual(gravacoes[-1][1].obj["desconto"], "25.00")
        self.assertFalse(gravacoes[-1][1].obj["fixa"])

    def test_excluir_despesa_exige_csrf_e_restringe_ao_mes_e_dono(self):
        conexao = MagicMock()
        rota = "/admin/despesas/00000000-0000-0000-0000-000000000001/excluir"
        with self.client.session_transaction() as sessao:
            sessao["despesa_csrf"] = "confirmacao"
        with patch.object(modulo, "buscar_usuario_por_id", return_value=("id", "Admin", "", "admin", True)), \
             patch.object(modulo, "connect") as conectar:
            conectar.return_value.__enter__.return_value = conexao
            self.assertEqual(self.client.post(rota, data={"mes": "2026-12"}).status_code, 403)
            conectar.assert_not_called()
            conexao.execute.return_value.rowcount = 0
            dados = {"mes": "2026-12", "csrf": "confirmacao"}
            self.assertEqual(self.client.post(rota, data=dados).status_code, 404)
            conexao.execute.return_value.rowcount = 1
            self.assertEqual(self.client.post(rota, data=dados).status_code, 303)
            consulta, parametros = conexao.execute.call_args.args
            self.assertIn("id = %s AND usuario_id = %s", consulta)
            self.assertEqual(parametros[0].isoformat(), "2026-12-01")
            self.assertEqual(parametros[1].obj, {"excluida": True})

    def test_veiculos_preservam_categorias_e_separam_valores_por_mes(self):
        from datetime import date

        conexao = MagicMock()
        conexao.execute.return_value.rowcount = 1
        conexao.execute.return_value.fetchall.return_value = [
            ("carro", "IPVA", "avulsa", None, False, date(2026, 12, 1),
             dict(nome="IPVA", fixa=False, valor="240.00"), "veiculo-carro-ipva"),
            ("moto", "Óleo", "avulsa", None, False, date(2026, 11, 1),
             dict(nome="Óleo", fixa=False, valor="87.00"), "veiculo-moto-oleo"),
        ]
        with patch.object(modulo, "buscar_usuario_por_id", return_value=("id", "Admin", "", "admin", True)), \
             patch.object(modulo, "connect") as conectar:
            conectar.return_value.__enter__.return_value = conexao
            pagina = self.client.get("/admin/despesas?mes=2026-12").get_data(as_text=True)
            self.assertEqual(pagina.count("4,53 UFERMS"), 2)
            self.assertIn("R$ 240,00", pagina)
            self.assertNotIn("R$ 87,00", pagina)
            self.assertIn("/admin/despesas/veiculos/moto/oleo", pagina)
            self.assertIn("/admin/despesas/veiculos/carro/gasolina", pagina)
            self.assertIn("/admin/despesas/veiculos/moto/gasolina", pagina)
            rota = "/admin/despesas/veiculos/moto/oleo"
            resposta = self.client.post(rota, data={"mes": "2026-12", "valor": "50", "recorrencia": "fixa"})
            self.assertEqual(resposta.status_code, 303)
            self.assertIn("veiculo=moto", resposta.location)
            argumentos = conexao.execute.call_args.args[1]
            self.assertEqual(argumentos[2:], ("00000000-0000-0000-0000-000000000001", "veiculo-moto-oleo"))
            self.assertFalse(argumentos[1].obj["fixa"])
            self.assertEqual(self.client.post("/admin/despesas/veiculos/outro/oleo").status_code, 404)

    def test_imovel_reutiliza_lancamento_mensal_com_chave_propria(self):
        conexao = MagicMock()
        conexao.execute.return_value.rowcount = 1
        conexao.execute.return_value.fetchone.return_value = None
        with patch.object(modulo, "buscar_usuario_por_id", return_value=("id", "Admin", "", "admin", True)), \
             patch.object(modulo, "connect") as conectar:
            conectar.return_value.__enter__.return_value = conexao
            pagina = self.client.get("/admin/despesas?mes=2026-12").get_data(as_text=True)
            self.assertIn("Despesas do imóvel", pagina)
            self.assertIn("Parafusos e materiais", pagina)
            rota = "/admin/despesas/imovel/agua"
            self.assertIn(rota, pagina)
            resposta = self.client.post(rota, data={"mes": "2026-12", "valor": "92,50"})
            self.assertEqual(resposta.status_code, 303)
            self.assertTrue(resposta.location.endswith("imovel=1#titulo-imovel"))
            argumentos = conexao.execute.call_args.args[1]
            self.assertEqual(argumentos[-1], "imovel-agua")
            self.assertEqual(argumentos[1].obj["valor"], "92.50")

    def test_imovel_exibe_e_edita_conta_legada_sem_nova_chave(self):
        from datetime import date

        db = MagicMock()
        db.execute.return_value.rowcount = 1
        db.execute.return_value.fetchone.return_value = ("internet-celular", "Internet e celular")
        db.execute.return_value.fetchall.return_value = [
            ("id", "Internet e celular", "mensal", 90, False, date(2026, 12, 1),
             dict(nome="Internet e celular", valor="95.00", valor_pago="90.00", desconto="5.00", fixa=False),
             "internet-celular")
        ]
        with patch.object(modulo, "buscar_usuario_por_id", return_value=("id", "Admin", "", "admin", True)), \
             patch.object(modulo, "connect") as conectar:
            conectar.return_value.__enter__.return_value = db
            pagina = self.client.get("/admin/despesas?mes=2026-12").get_data(as_text=True)
            imovel, gerais = pagina.split('id="titulo-imovel"', 1)[1].split('caderno-itens-gerais', 1)
            self.assertIn("Internet e celular", imovel)
            self.assertNotIn("Internet e celular", gerais)
            self.assertIn('id="mostrar-pagas"', gerais)
            resposta = self.client.post("/admin/despesas/imovel/internet", data={"mes": "2026-12", "valor": "98"})
            self.assertEqual(resposta.status_code, 303)
            self.assertEqual(db.execute.call_args.args[1][-1], "internet-celular")

    def test_caderno_salva_categoria_de_estudos(self):
        conexao = MagicMock()
        conexao.execute.return_value.rowcount = 1
        with patch.object(modulo, "buscar_usuario_por_id", return_value=("id", "Admin", "", "admin", True)), \
             patch.object(modulo, "connect") as conectar:
            conectar.return_value.__enter__.return_value = conexao
            resposta = self.client.post("/admin/despesas/nova", data={
                "mes": "2026-12", "nome": "Curso de exemplo", "categoria_estudo": "cursos",
            })
            self.assertEqual(resposta.status_code, 303)
            self.assertTrue(resposta.location.endswith("estudos=1#titulo-estudos"))
            dados = conexao.execute.call_args.args[1][1].obj
            self.assertEqual(dados["categoria_estudo"], "cursos")
            self.assertEqual(dados["valor"], "")

    def test_caderno_agrupa_dividas_sem_duplicar_e_aceita_excecao(self):
        from datetime import date

        conexao = MagicMock()
        conexao.execute.return_value.fetchall.return_value = [
            ("banco", "Nubank", "mensal", None, False, None, None, "nubank"),
            ("cartao", "Cartão de crédito", "avulsa", None, False, date(2026, 12, 1),
             dict(nome="Cartão de crédito", valor="120.00", valor_pago="30.00"), "caderno-cartao"),
            ("neon", "Neon", "avulsa", None, False, date(2026, 12, 1),
             dict(nome="Neon", valor="", categoria_pendentes=False), "caderno-neon"),
        ]
        with patch.object(modulo, "buscar_usuario_por_id", return_value=("id", "Admin", "", "admin", True)), \
             patch.object(modulo, "connect") as conectar:
            conectar.return_value.__enter__.return_value = conexao
            pagina = self.client.get("/admin/despesas?mes=2026-12").get_data(as_text=True)
        pendentes, gerais = pagina.split("Despesas gerais", 1)
        self.assertIn("Saldo a pagar: R$ 90,00", pendentes)
        self.assertIn("Nubank", pendentes)
        self.assertNotIn("Cartão de crédito", gerais)
        self.assertNotIn("Nubank", gerais)
        self.assertIn("Neon", gerais)

    def test_crud_lazer_calcula_reserva_mensal_e_preserva_banco(self):
        from datetime import date

        conexao = MagicMock()
        conexao.execute.return_value.rowcount = 1
        id_ = "00000000-0000-0000-0000-000000000002"
        with patch.object(modulo, "buscar_usuario_por_id", return_value=("id", "Admin", "", "admin", True)), \
             patch.object(modulo, "connect") as conectar:
            conectar.return_value.__enter__.return_value = conexao
            form = {"nome": "Reserva de exemplo", "mes": "2026-12", "categoria_lazer": "1",
                    "valor_diario": "2,00", "recorrencia": "fixa", "banco_sobra": "Banco de exemplo"}
            resposta = self.client.post("/admin/despesas/nova", data=form)
            self.assertEqual(resposta.status_code, 303)
            registro = conexao.execute.call_args.args[1][1].obj
            self.assertEqual(registro["valor"], "62.00")
            conexao.execute.return_value.fetchall.return_value = [
                (id_, form["nome"], "avulsa", None, False, date(2026, 12, 1), registro, "caderno-teste")
            ]
            for mes, valor in (("2027-02", "56,00"), ("2028-02", "58,00"), ("2027-04", "60,00")):
                pagina = self.client.get(f"/admin/despesas?mes={mes}").get_data(as_text=True)
                self.assertIn(f"Total previsto: R$ {valor}", pagina)
                self.assertIn("Reserva em Banco de exemplo", pagina)
            form.update(mes="2027-02", valor_diario="3,00", banco_sobra="Outro banco")
            self.assertEqual(self.client.post(f"/admin/despesas/{id_}/editar", data=form).status_code, 303)
            editado = conexao.execute.call_args.args[1][1].obj
            self.assertEqual((editado["valor"], editado["banco_sobra"]), ("84.00", "Outro banco"))

    def test_crud_de_usuarios_rejeita_ids_invalidos_e_inexistentes(self):
        db = MagicMock()
        db.execute.return_value.fetchone.return_value = None
        db.execute.return_value.rowcount = 0
        with patch.object(modulo, "buscar_usuario_por_id", return_value=("id", "Admin", "", "admin", True)), \
             patch.object(modulo, "connect") as conectar:
            conectar.return_value.__enter__.return_value = db
            for acao in ("editar", "alternar", "excluir"):
                self.assertEqual(self.client.post(f"/admin/usuarios/invalido/{acao}").status_code, 404)
            conectar.assert_not_called()
            with self.client.session_transaction() as sessao:
                sessao["usuarios_csrf"] = "teste"
            for acao in ("editar", "alternar", "excluir"):
                rota = f"/admin/usuarios/00000000-0000-0000-0000-000000000002/{acao}"
                self.assertEqual(self.client.post(rota).status_code, 403)
                dados = {"csrf": "teste", "nome": "Exemplo", "email": "teste@example.com"}
                self.assertEqual(self.client.post(rota, data=dados).status_code, 404)

    def test_carne_repete_previsto_sem_repetir_pagamento_ou_desconto(self):
        from datetime import date

        conexao = MagicMock()
        conexao.execute.return_value.fetchall.return_value = [
            ("carne", "Carnê", "avulsa", None, False, date(2026, 12, 1),
             dict(nome="Carnê", descricao="", fixa=True, valor="150.00",
                  valor_pago="130.00", desconto="20.00"), "imovel-carne"),
        ]
        with patch.object(modulo, "buscar_usuario_por_id", return_value=("id", "Admin", "", "admin", True)), \
             patch.object(modulo, "connect") as conectar:
            conectar.return_value.__enter__.return_value = conexao
            anterior = self.client.get("/admin/despesas?mes=2026-11").get_data(as_text=True)
            seguinte = self.client.get("/admin/despesas?mes=2027-01").get_data(as_text=True)
        self.assertNotIn("R$ 150,00", anterior)
        self.assertIn("Vence dia 10", seguinte)
        self.assertIn("R$ 150,00", seguinte)
        self.assertNotIn("130,00", seguinte)
        self.assertNotIn("20,00", seguinte)

    def test_usa_diretorio_temporario_na_vercel(self):
        caminho = modulo.caminho_dados({"VERCEL": "1"})
        self.assertEqual(caminho, Path("/tmp/calendario-invest-depositos.json"))

    def test_variavel_de_ambiente_define_arquivo_persistente(self):
        caminho = modulo.caminho_dados({"CALENDARIO_DATA_FILE": "dados/teste.json"})
        self.assertEqual(caminho, Path("dados/teste.json"))

    def test_direciona_leitura_e_escrita_para_postgres(self):
        modulo.DATABASE_URL = "postgresql://exemplo"
        with patch.object(modulo, "carregar_dados_postgres", return_value={"metas": []}) as ler:
            self.assertEqual(modulo.carregar_dados(), {"metas": []})
            ler.assert_called_once_with()
        with patch.object(modulo, "salvar_dados_postgres") as salvar:
            modulo.salvar_dados({"metas": []})
            salvar.assert_called_once_with({"metas": []})

    def test_migra_formato_antigo_preservando_deposito_e_banco(self):
        modulo.DATA_FILE.write_text(json.dumps({
            "meta": 100,
            "depositos": {"1": {"numero": 1, "valor": 1, "banco": "Banco Azul",
                                    "metodo": "Pix", "detalhes": "", "data": "2026-11-18"}},
        }), encoding="utf-8")
        dados = self.dados()
        self.assertEqual(dados["meta_ativa"]["nome"], "Meta 1")
        self.assertEqual(dados["meta_ativa"]["depositos"]["1"]["banco"], "Banco Azul")
        self.assertEqual(dados["bancos"][0]["nome"], "Banco Azul")

    def test_classifica_meta_da_versao_um_na_primeira_edicao(self):
        legado = {"meta": 300, "depositos": {"1": {"valor": 25, "banco": "Exemplo"}}}
        modulo.DATA_FILE.write_text(json.dumps(legado), encoding="utf-8")
        original = self.dados()["meta_ativa"]
        self.assertEqual(original["categoria"], "")
        self.assertEqual(json.loads(modulo.DATA_FILE.read_text(encoding="utf-8")), legado)
        resposta = self.client.put(f"/api/metas/{original['id']}", json={
            "nome": "Reforma", "valor": 300, "categoria": "Moradia",
        })
        self.assertEqual(resposta.status_code, 200)
        atual = self.dados()["meta_ativa"]
        self.assertEqual(atual["id"], original["id"])
        self.assertEqual(atual["categoria"], "Moradia")
        self.assertEqual(atual["depositos"]["1"]["banco"], "Exemplo")
        self.assertEqual(atual["total"], 25)

    def test_categoria_opcional_preserva_depositos(self):
        self.assertEqual(self.dados()["meta_ativa"]["categoria"], "")
        banco = self.client.post("/api/bancos", json={"nome": "Teste"}).get_json()["bancos"][0]
        campos = dict(nome="Curso", valor=100)
        meta = self.client.post("/api/metas", json=dict(campos, categoria="Estudos")).get_json()["meta_ativa"]
        self.assertEqual(meta["categoria"], "Estudos")
        self.assertEqual(meta["situacao"], "Não iniciada")
        rota = f"/api/metas/{meta['id']}"
        self.client.post(f"{rota}/depositos/1", json=dict(banco_id=banco["id"], metodo="Pix", valor=99.99))
        self.assertEqual(self.dados()["meta_ativa"]["situacao"], "Em andamento")
        for categoria in (None, "Outros", ""):
            corpo = campos if categoria is None else dict(campos, categoria=categoria)
            self.assertEqual(self.client.put(rota, json=corpo).status_code, 200)
            atual = self.dados()["meta_ativa"]
            self.assertEqual(atual["categoria"], "Estudos" if categoria is None else categoria)
            self.assertEqual(atual["total"], 99.99)
            self.assertEqual(atual["depositos"]["1"]["banco_id"], banco["id"])
        self.client.post(f"{rota}/depositos/2", json=dict(banco_id=banco["id"], metodo="Pix", valor=1))
        self.assertEqual(self.dados()["meta_ativa"]["situacao"], "Concluída")

    def test_categoria_invalida_nao_grava_nem_altera_a_meta(self):
        meta = self.client.post("/api/metas", json=dict(nome="Casa", valor=500, categoria="Moradia"))
        rota = "/api/metas/" + meta.get_json()["meta_ativa"]["id"]
        antes = self.dados()
        for invalida in ("Inexistente", None, [], 1):
            corpo = dict(nome="Outra", valor=10, categoria=invalida)
            self.assertEqual(self.client.post("/api/metas", json=corpo).status_code, 400)
            self.assertEqual(self.client.put(rota, json=corpo).status_code, 400)
        self.assertEqual(self.dados(), antes)

    def test_cria_varias_metas_com_depositos_independentes(self):
        banco = self.client.post("/api/bancos", json={"nome": "Nubank"}).get_json()["bancos"][0]
        nova = self.client.post("/api/metas", json={"nome": "Viagem", "valor": 300})
        self.assertEqual(nova.status_code, 201)
        meta = nova.get_json()["meta_ativa"]
        deposito = self.client.post(f"/api/metas/{meta['id']}/depositos/1", json={
            "valor": 1, "banco_id": banco["id"], "metodo": "Pix", "data": "2026-11-18",
        })
        self.assertEqual(deposito.status_code, 200)
        self.assertEqual(deposito.get_json()["meta_ativa"]["concluido"], 1)
        self.assertEqual(len(deposito.get_json()["metas"]), 2)
        primeira = deposito.get_json()["metas"][0]
        self.assertEqual(primeira["concluido"], 0)

    def test_cria_e_atualiza_meta_recalculando_quantidade(self):
        nova = self.client.post("/api/metas", json={"nome": "Notebook", "valor": 100})
        self.assertEqual(nova.status_code, 201)
        meta = nova.get_json()["meta_ativa"]
        self.assertEqual(meta["quantidade"], 14)
        self.assertEqual(meta["soma_sugerida"], 105)

        atualizada = self.client.put(
            f"/api/metas/{meta['id']}", json={"nome": "Notebook", "valor": 106}
        )
        self.assertEqual(atualizada.status_code, 200)
        resumo = atualizada.get_json()["meta_ativa"]
        self.assertEqual(resumo["quantidade"], 15)
        self.assertEqual(resumo["soma_sugerida"], 120)

    def test_rejeita_banco_duplicado_e_banco_em_uso(self):
        primeira = self.client.post("/api/bancos", json={"nome": "Inter"})
        banco = primeira.get_json()["bancos"][0]
        duplicado = self.client.post("/api/bancos", json={"nome": "inter"})
        self.assertEqual(duplicado.status_code, 409)
        meta = self.dados()["meta_ativa"]
        self.client.post(f"/api/metas/{meta['id']}/depositos/1", json={
            "valor": 1, "banco_id": banco["id"], "metodo": "Pix", "data": "2026-11-18",
        })
        remocao = self.client.delete(f"/api/bancos/{banco['id']}")
        self.assertEqual(remocao.status_code, 409)

    def test_renomeia_banco_e_mantem_vinculo_com_deposito(self):
        banco = self.client.post("/api/bancos", json={"nome": "Nome antigo"}).get_json()["bancos"][0]
        meta = self.dados()["meta_ativa"]
        self.client.post(f"/api/metas/{meta['id']}/depositos/1", json={
            "valor": 1, "banco_id": banco["id"], "metodo": "Pix", "data": "2026-11-24",
        })
        resposta = self.client.put(f"/api/bancos/{banco['id']}", json={"nome": "Nome novo"})
        self.assertEqual(resposta.status_code, 200)
        dados = resposta.get_json()
        self.assertEqual(dados["bancos"][0]["nome"], "Nome novo")
        self.assertEqual(dados["meta_ativa"]["depositos"]["1"]["banco"], "Nome novo")

    def test_valida_meta_e_mantem_ao_menos_uma(self):
        invalida = self.client.post("/api/metas", json={"nome": "Inválida", "valor": 0})
        self.assertEqual(invalida.status_code, 400)
        meta_id = self.dados()["meta_ativa"]["id"]
        remocao = self.client.delete(f"/api/metas/{meta_id}")
        self.assertEqual(remocao.status_code, 400)

    def test_renderiza_pagina_principal(self):
        resposta = self.client.get("/painel")
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("Calendário Invest".encode(), resposta.data)

    def test_simulacao_publica_e_importacao_privada(self):
        visitante = modulo.app.test_client()
        self.assertIn(b"Experimentar sem conta", visitante.get("/").data)
        login = visitante.get("/entrar")
        self.assertIn(b'href="/simular"', login.data)
        self.assertIn(b"Entrar sem conta", login.data)
        self.assertIn("Aqui você acessa sem salvar suas metas.".encode(), login.data)
        pagina = visitante.get("/simular")
        self.assertEqual(pagina.status_code, 200)
        self.assertIn(b"simulacao visitante", pagina.data)
        self.assertEqual(visitante.post("/api/simulacoes", json={}).status_code, 401)

    def test_login_e_cadastro_retornam_para_a_acao_escolhida(self):
        linha = ("id", "Pessoa", "pessoa@example.com", modulo.generate_password_hash("exemplo123"), True)
        dados = dict(nome="Pessoa", email=linha[2], senha="exemplo123",
                     aceite_termos=modulo.VERSAO_TERMOS, ciencia_privacidade=modulo.VERSAO_AVISO)
        with patch.object(modulo, "DATABASE_URL", "postgresql://exemplo"), \
             patch.object(modulo, "buscar_usuario_por_email", return_value=linha), \
             patch.object(modulo, "connect") as conectar, patch.object(modulo, "garantir_banco_preparado"), \
             patch.object(modulo, "cadastrar_usuario", return_value="id"):
            for rota, acao in (("entrar", "imprimir"), ("cadastro", "salvar")):
                visitante = modulo.app.test_client()
                resposta = visitante.post(f"/{rota}?acao={acao}", data=dados)
                self.assertEqual(resposta.location, f"/simular?acao={acao}")
                if rota == "entrar":
                    conexao = conectar.return_value.__enter__.return_value
                    self.assertEqual(conexao.execute.call_args.args[1], ("id", "id", "Entrada"))

    def test_importa_simulacao_uma_vez_e_preserva_meta_existente(self):
        dados = modulo.dados_iniciais()
        conexao = MagicMock()
        conexao.execute.return_value.fetchone.return_value = (dados,)
        corpo = dict(id=str(uuid4()), nome="Reserva de teste", valor=100, marcados=[1, 3])
        with patch.object(modulo, "DATABASE_URL", "postgresql://exemplo"), \
             patch.object(modulo, "buscar_usuario_por_id", return_value=("id", "Pessoa", "", "usuario", True)), \
             patch.object(modulo, "connect") as conectar:
            conectar.return_value.__enter__.return_value = conexao
            for _ in range(2):
                self.assertEqual(self.client.post("/api/simulacoes", json=corpo).status_code, 200)
            self.assertEqual(self.client.post("/api/simulacoes", json=dict(corpo, marcados=[99])).status_code, 400)
        self.assertEqual(len(dados["metas"]), 2)
        self.assertEqual(dados["metas"][0]["nome"], "Meta 1")
        self.assertEqual(list(dados["metas"][1]["depositos"]), ["1", "3"])
        self.assertEqual(sum("UPDATE calendario_estado_usuario" in c.args[0]
                             for c in conexao.execute.call_args_list), 1)


if __name__ == "__main__":
    unittest.main()
