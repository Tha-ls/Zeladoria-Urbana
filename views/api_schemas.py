from flask_restx import fields

def user_json(u):
    return dict(id=u.id, nome=u.nome, email=u.email, perfil=u.perfil)

def request_json(r):
    return dict(id=r.id, protocolo=r.protocolo, descricao=r.descricao, endereco=r.endereco,
                bairro=r.bairro, latitude=r.latitude, longitude=r.longitude, status=r.status, publicar_mapa=r.publicar_mapa,
                prioridade=r.prioridade, origem=r.origem, observacoes=r.observacoes,
                criado_em=r.criado_em.isoformat()+'Z', usuario_id=r.usuario_id,
                categoria_id=r.categoria_id, categoria=r.categoria.nome,
                secretaria_id=r.secretaria_id, secretaria=r.secretaria.nome if r.secretaria else None)

def history_json(h):
    return dict(id=h.id, ocorrencia_id=h.ocorrencia_id, usuario_id=h.usuario_id,
                status=h.status, observacao=h.observacao, criado_em=h.criado_em.isoformat()+'Z')

def catalog_json(r):
    data = dict(id=r.id, nome=r.nome, descricao=r.descricao)
    if hasattr(r, 'secretaria_id'):
        data['secretaria_id'] = r.secretaria_id
    return data
