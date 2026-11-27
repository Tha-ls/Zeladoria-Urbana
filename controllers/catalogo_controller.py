from flask_restx import Namespace, Resource, fields
from sqlalchemy import select
from database.connection import SessionLocal
from models import Categoria, Secretaria
from controllers.common import actor, body, text_field, id_field, get_row, commit
from views.api_schemas import catalog_json

catalogo=Namespace('catalogo',description='Categorias e setores de atendimento')
setor_in=catalogo.model('SecretariaEntrada',{'nome':fields.String(required=True),'descricao':fields.String})
cat_in=catalogo.model('CategoriaEntrada',{'nome':fields.String(required=True),'descricao':fields.String,'secretaria_id':fields.Integer(required=True)})

def list_rows(cls):
    with SessionLocal() as s: return [catalog_json(x) for x in s.scalars(select(cls).order_by(cls.id))]
def save_row(cls,id=None):
    d=body()
    with SessionLocal() as s:
        actor(s,roles=('gestor',))
        row=cls() if id is None else get_row(s,cls,id)
        row.nome=text_field(d,'nome',80 if cls is Categoria else 100)
        row.descricao=text_field(d,'descricao',255,False)
        if cls is Categoria:
            row.secretaria_id=get_row(s,Secretaria,id_field(d,'secretaria_id')).id
        if id is None: s.add(row)
        commit(s); return catalog_json(row),201 if id is None else 200

def detail(cls,id):
    with SessionLocal() as s: return catalog_json(get_row(s,cls,id))
def delete_row(cls,id):
    with SessionLocal() as s:
        actor(s,roles=('gestor',)); s.delete(get_row(s,cls,id)); commit(s); return '',204

@catalogo.route('/categorias')
class Categories(Resource):
    def get(self): return list_rows(Categoria)
    @catalogo.expect(cat_in)
    @catalogo.doc(security='Bearer',responses={201:'Criado',400:'Dados inválidos',401:'Não autenticado',403:'Proibido',404:'Secretaria inexistente',409:'Conflito'})
    def post(self): return save_row(Categoria)
@catalogo.route('/categorias/<int:id>')
class Category(Resource):
    @catalogo.doc(responses={200:'OK',404:'Não encontrado'})
    def get(self,id): return detail(Categoria,id)
    @catalogo.expect(cat_in)
    @catalogo.doc(security='Bearer',responses={200:'OK',400:'Dados inválidos',401:'Não autenticado',403:'Proibido',404:'Não encontrado',409:'Conflito'})
    def put(self,id): return save_row(Categoria,id)
    @catalogo.doc(security='Bearer',responses={204:'Excluído',401:'Não autenticado',403:'Proibido',404:'Não encontrado',409:'Possui registros relacionados'})
    def delete(self,id): return delete_row(Categoria,id)
@catalogo.route('/secretarias')
class Departments(Resource):
    def get(self): return list_rows(Secretaria)
    @catalogo.expect(setor_in)
    @catalogo.doc(security='Bearer',responses={201:'Criado',400:'Dados inválidos',401:'Não autenticado',403:'Proibido',409:'Conflito'})
    def post(self): return save_row(Secretaria)
@catalogo.route('/secretarias/<int:id>')
class Department(Resource):
    @catalogo.doc(responses={200:'OK',404:'Não encontrado'})
    def get(self,id): return detail(Secretaria,id)
    @catalogo.expect(setor_in)
    @catalogo.doc(security='Bearer',responses={200:'OK',400:'Dados inválidos',401:'Não autenticado',403:'Proibido',404:'Não encontrado',409:'Conflito'})
    def put(self,id): return save_row(Secretaria,id)
    @catalogo.doc(security='Bearer',responses={204:'Excluído',401:'Não autenticado',403:'Proibido',404:'Não encontrado',409:'Possui registros relacionados'})
    def delete(self,id): return delete_row(Secretaria,id)
