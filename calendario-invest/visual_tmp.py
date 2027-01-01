import app as m
import json
from pathlib import Path
from datetime import datetime
from unittest.mock import patch
from flask import render_template,session
m.DATABASE_URL=None
m.app.testing=True
c=m.app.test_client()
db=m.dados_iniciais()
db["bancos"]=[{"nome":"Conta de teste","id":"banco_teste"}]
for i,(nome,valor,marcas,cat) in enumerate([
    ("Viagem de férias",5000,[1,3,7,10,14,15,19,23,27,29,34,39,41,48,52,59,62,66,71,74,75,81,90,98],"Viagens"),
    ("Praia no verão",850,[1,9,18,21],"Viagens"),("Minha reserva",12000,[1,2,7,8,9,11,18,20],"Reserva de emergência"),
    ("Curso de inglês",1100,[8,10,22],"Estudos")
]):
    meta={"id":"meta_"+str(i),"nome":nome,"valor":valor,"categoria":cat,"depositos":{str(x):dict(valor=x,metodo="Pix",banco_id="banco_teste",data="2026-07-13") for x in marcas}}
    if i==0:
        db["metas"]=[meta]
        db["meta_ativa_id"]=meta["id"]
    else:db["metas"].append(meta)
pasta=Path("visual_tmp")
pasta.mkdir(exist_ok=True)
(pasta/"dados.json").write_text(json.dumps(m.resposta_completa(db)),encoding="utf8")
for arquivo,rota in [("inicio","/"),("entrar","/entrar"),("cadastro","/cadastro"),("simular","/simular"),("privacidade","/privacidade")]:
    r=c.get(rota)
    assert r.status_code==200
    (pasta/(arquivo+".html")).write_bytes(r.data)
for nome,papel in [("painel","usuario"),("admin","admin")]:
    with m.app.test_request_context("/painel"):
        session["usuario_id"]="1"
        pagina=render_template("index.html",usuario=("1","Pessoa de teste","","usuario" if nome=="painel" else papel,True),categorias_meta=m.CATEGORIAS_META)
        (pasta/(nome+".html")).write_text(pagina,encoding="utf8")
