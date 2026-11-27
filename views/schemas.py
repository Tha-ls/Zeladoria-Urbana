from flask_restx import fields

def catalogo_schemas(api):
    secretaria = api.model("Secretaria", {"id": fields.Integer, "nome": fields.String, "descricao": fields.String})
    categoria = api.model("Categoria", {"id": fields.Integer, "nome": fields.String, "descricao": fields.String, "secretaria_id": fields.Integer})
    return secretaria, categoria
