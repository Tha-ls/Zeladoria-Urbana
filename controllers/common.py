from hashlib import sha256
from flask import request
from flask_restx import abort
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity, get_jwt
from flask_jwt_extended.exceptions import JWTExtendedException
from jwt.exceptions import PyJWTError
from sqlalchemy.exc import IntegrityError
from models import Usuario

STATUS = ('Aberta', 'Em análise', 'Em atendimento', 'Resolvida')
PRIORIDADES = ('Baixa', 'Média', 'Alta', 'Urgente')

def actor(session, optional=False, roles=None):
    try:
        verify_jwt_in_request(optional=optional)
        identity = get_jwt_identity()
        if identity is None and optional:
            return None
        user = session.get(Usuario, int(identity))
    except (JWTExtendedException, PyJWTError, ValueError, TypeError):
        abort(401, 'Token inválido ou ausente.')
    if user is None or get_jwt().get('credential') != sha256(user.senha_hash.encode()).hexdigest():
        abort(401, 'Sessão inválida. Entre novamente.')
    if roles and user.perfil not in roles:
        abort(403, 'Acesso não autorizado.')
    return user

def body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        abort(400, 'Envie um objeto JSON.')
    return data

def text_field(data, key, limit, required=True):
    v = data.get(key)
    if v is None and not required:
        return None
    if not isinstance(v, str) or not v.strip() or len(v.strip()) > limit:
        abort(400, f'Campo {key} inválido (máximo {limit} caracteres).')
    return v.strip()

def id_field(data, key, required=True):
    v = data.get(key)
    if v is None and not required:
        return None
    if type(v) is not int or v <= 0:
        abort(400, f'Campo {key} deve ser um inteiro positivo.')
    return v

def choice(data, key, options):
    value = data.get(key)
    if value not in options:
        abort(400, f'{key} inválido.')
    return value

def get_row(session, cls, id):
    row = session.get(cls, id)
    if row is None:
        abort(404, 'Registro não encontrado.')
    return row

def commit(session):
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        abort(409, 'Conflito de dados: registro duplicado ou relacionado a outro registro.')
