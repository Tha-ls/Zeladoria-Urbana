import os
import secrets
from pathlib import Path
from flask import Flask, send_from_directory, redirect, url_for
from flask_restx import Api, Resource
from flask_jwt_extended import JWTManager
from sqlalchemy import text
from database.connection import engine
from controllers.catalogo_controller import catalogo
from controllers.usuario_controller import usuarios
from controllers.ocorrencia_controller import ocorrencias
from init_db import inicializar

app=Flask(__name__)
app.config['RESTX_MASK_SWAGGER']=False
# Chave local, fora do Git. Em produção use variável de ambiente.
secret=os.environ.get('JWT_SECRET_KEY')
if not secret:
    path=Path(__file__).resolve().with_name('.jwt_secret')
    if not path.exists(): path.write_text(secrets.token_hex(32),encoding='utf-8')
    secret=path.read_text(encoding='utf-8').strip()
app.config['JWT_SECRET_KEY']=secret
jwt=JWTManager(app)

# Registre a página inicial antes de Api, que também registra '/'.
@app.get('/')
def inicio():
    return redirect(url_for('prototipo'))

api=Api(app,title='Zeladoria Urbana API',version='0.2',description='Projeto acadêmico: API RESTful de zeladoria urbana',doc='/docs',authorizations={'Bearer':{'type':'apiKey','in':'header','name':'Authorization','description':'Digite Bearer seguido de um espaço e do access_token.'}})
for ns in (catalogo,usuarios,ocorrencias): api.add_namespace(ns,path='/api')

@api.route('/api/health')
class Health(Resource):
    def get(self):
        with engine.connect() as conn: conn.execute(text('SELECT 1'))
        return {'api':'ok','banco':'ok'},200

@app.route('/prototipo')
def prototipo(): return send_from_directory(app.template_folder,'index.html')

if __name__=='__main__':
    inicializar(); app.run(host='127.0.0.1',port=5000,debug=False)
