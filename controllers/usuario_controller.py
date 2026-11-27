from hashlib import sha256
from flask_restx import Namespace, Resource, fields, abort
from flask_jwt_extended import create_access_token
from sqlalchemy import select
from werkzeug.security import generate_password_hash, check_password_hash
from database.connection import SessionLocal
from models import Usuario
from controllers.common import actor, body, text_field, get_row, commit
from views.api_schemas import user_json

usuarios = Namespace('usuarios', description='Cadastro, autenticação e administração de usuários')
register = usuarios.model('CadastroUsuario', {'nome':fields.String(required=True, example='Pessoa Teste'), 'email':fields.String(required=True, example='cidadao@example.com'), 'senha':fields.String(required=True, example='Teste@12345')})
login = usuarios.model('Login', {'email':fields.String(required=True, example='cidadao@example.com'), 'senha':fields.String(required=True, example='Teste@12345')})
edit = usuarios.model('EditarUsuario', {'nome':fields.String, 'email':fields.String, 'senha':fields.String})

def email_field(data):
    e=text_field(data,'email',254).lower()
    if e.count('@') != 1 or not all(e.split('@')) or any(c.isspace() for c in e):
        abort(400,'E-mail inválido.')
    return e

def password_field(data):
    p=data.get('senha')
    if not isinstance(p,str) or not 8 <= len(p) <= 128:
        abort(400,'A senha deve ter de 8 a 128 caracteres.')
    return p

@usuarios.route('/usuarios')
class Users(Resource):
    @usuarios.doc(security='Bearer', responses={200:'OK',401:'Não autenticado',403:'Proibido'})
    def get(self):
        with SessionLocal() as s:
            actor(s,roles=('gestor',))
            return [user_json(u) for u in s.scalars(select(Usuario).order_by(Usuario.id))]
    @usuarios.expect(register)
    @usuarios.doc(responses={201:'Criado',400:'Dados inválidos',409:'E-mail duplicado'})
    def post(self):
        d=body()
        with SessionLocal() as s:
            u=Usuario(nome=text_field(d,'nome',120),email=email_field(d),senha_hash=generate_password_hash(password_field(d)),perfil='cidadao')
            s.add(u); commit(s)
            return user_json(u),201

@usuarios.route('/login')
class Login(Resource):
    @usuarios.expect(login)
    @usuarios.doc(responses={200:'OK',400:'Dados inválidos',401:'Credenciais inválidas'})
    def post(self):
        d=body(); e=email_field(d); p=d.get('senha')
        if not isinstance(p,str) or len(p)>128: abort(400,'Senha inválida.')
        with SessionLocal() as s:
            u=s.scalar(select(Usuario).where(Usuario.email==e))
            if not u or not check_password_hash(u.senha_hash,p): abort(401,'Credenciais inválidas.')
            return {'access_token':create_access_token(identity=str(u.id),additional_claims={'credential':sha256(u.senha_hash.encode()).hexdigest()}), 'usuario':user_json(u)}

@usuarios.route('/usuarios/me')
class Me(Resource):
    @usuarios.doc(security='Bearer')
    def get(self):
        with SessionLocal() as s: return user_json(actor(s))

@usuarios.route('/usuarios/<int:id>')
class User(Resource):
    def _target(self,s,id):
        a=actor(s)
        if a.id!=id and a.perfil!='gestor': abort(403,'Acesso não autorizado.')
        return get_row(s,Usuario,id)
    @usuarios.doc(security='Bearer',responses={200:'OK',401:'Não autenticado',403:'Proibido',404:'Não encontrado'})
    def get(self,id):
        with SessionLocal() as s: return user_json(self._target(s,id))
    @usuarios.expect(edit)
    @usuarios.doc(security='Bearer',responses={200:'OK',400:'Dados inválidos',401:'Não autenticado',403:'Proibido',404:'Não encontrado',409:'Conflito'})
    def put(self,id):
        d=body()
        with SessionLocal() as s:
            u=self._target(s,id)
            if 'nome' in d: u.nome=text_field(d,'nome',120)
            if 'email' in d: u.email=email_field(d)
            if 'senha' in d: u.senha_hash=generate_password_hash(password_field(d))
            commit(s); return user_json(u)
    @usuarios.doc(security='Bearer',responses={204:'Excluído',401:'Não autenticado',403:'Proibido',404:'Não encontrado',409:'Possui registros relacionados'})
    def delete(self,id):
        with SessionLocal() as s:
            a=actor(s,roles=('gestor',))
            if a.id==id: abort(409,'Não exclua a própria conta de gestor.')
            s.delete(get_row(s,Usuario,id)); commit(s); return '',204
