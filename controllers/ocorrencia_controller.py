from datetime import datetime, timedelta, timezone
from flask import request
from flask_restx import Namespace, Resource, fields, abort
from sqlalchemy import select, func
from database.connection import SessionLocal
from models import Ocorrencia, Categoria, Secretaria, Historico
from controllers.common import actor, body, text_field, id_field, choice, get_row, commit, STATUS, PRIORIDADES
from views.api_schemas import request_json, history_json
import math

ocorrencias=Namespace('ocorrencias',description='Registro, acompanhamento e atendimento de ocorrências')
STAFF=('gestor','servidor')
entrada=ocorrencias.model('OcorrenciaEntrada',{'descricao':fields.String(required=True,example='Buraco na rua de teste.'),'endereco':fields.String(required=True,example='Rua Exemplo, 123'),'categoria_id':fields.Integer(required=True,example=2),'bairro':fields.String,'latitude':fields.Float,'longitude':fields.Float,'origem':fields.String(enum=['App','Site','API'],example='API')})
atendimento=ocorrencias.model('Atendimento',{'status':fields.String(required=True,enum=list(STATUS),example='Em atendimento'),'prioridade':fields.String(enum=list(PRIORIDADES)),'secretaria_id':fields.Integer,'categoria_id':fields.Integer,'observacoes':fields.String})

def allowed(s,id):
    u=actor(s); r=get_row(s,Ocorrencia,id)
    if u.perfil not in STAFF and r.usuario_id!=u.id: abort(403,'Acesso não autorizado.')
    return u,r

def coordinate(d,key,limit):
    v=d.get(key)
    if v is None: return None
    if type(v) not in (int,float) or not math.isfinite(v) or not -limit<=v<=limit: abort(400,f'{key} inválida.')
    return v

def fill(s,r,d):
    r.descricao=text_field(d,'descricao',4000)
    r.endereco=text_field(d,'endereco',255)
    r.bairro=text_field(d,'bairro',100,False)
    r.latitude=coordinate(d,'latitude',90); r.longitude=coordinate(d,'longitude',180)
    c=get_row(s,Categoria,id_field(d,'categoria_id'))
    r.categoria_id=c.id; r.secretaria_id=c.secretaria_id
    r.origem=choice(d,'origem',('App','Site','API')) if 'origem' in d else 'API'

def history(s,r,u,note):
    s.add(Historico(ocorrencia=r,usuario_id=u.id if u else None,status=r.status,observacao=note))

@ocorrencias.route('/ocorrencias')
class Requests(Resource):
    @ocorrencias.doc(security='Bearer',params={'status':'Filtrar status','categoria_id':'Filtrar categoria','bairro':'Filtrar bairro','prioridade':'Filtrar prioridade'},responses={200:'OK',400:'Filtro inválido',401:'Não autenticado'})
    def get(self):
        with SessionLocal() as s:
            u=actor(s); q=select(Ocorrencia)
            if u.perfil not in STAFF: q=q.where(Ocorrencia.usuario_id==u.id)
            for key,choices in [('status',STATUS),('prioridade',PRIORIDADES)]:
                v=request.args.get(key)
                if v:
                    if v not in choices: abort(400,f'{key} inválido.')
                    q=q.where(getattr(Ocorrencia,key)==v)
            if request.args.get('categoria_id'):
                cid=request.args.get('categoria_id',type=int)
                if not cid or cid<1: abort(400,'Categoria inválida.')
                q=q.where(Ocorrencia.categoria_id==cid)
            if request.args.get('bairro'): q=q.where(Ocorrencia.bairro.contains(request.args['bairro'],autoescape=True))
            return [request_json(r) for r in s.scalars(q.order_by(Ocorrencia.id.desc()))]
    @ocorrencias.expect(entrada)
    @ocorrencias.doc(security='Bearer',responses={201:'Criado',400:'Dados inválidos',401:'Token inválido',404:'Categoria não encontrada'})
    def post(self):
        d=body()
        with SessionLocal() as s:
            u=actor(s,optional=True)
            r=Ocorrencia(usuario_id=u.id if u else None,status='Aberta',prioridade='Média')
            fill(s,r,d); s.add(r); history(s,r,u,'Ocorrência registrada.'); commit(s)
            return request_json(r),201

@ocorrencias.route('/ocorrencias/<int:id>')
class RequestItem(Resource):
    @ocorrencias.doc(security='Bearer',responses={200:'OK',401:'Não autenticado',403:'Proibido',404:'Não encontrado'})
    def get(self,id):
        with SessionLocal() as s:
            u,r=allowed(s,id); return request_json(r)
    @ocorrencias.expect(entrada)
    @ocorrencias.doc(security='Bearer',responses={200:'OK',400:'Dados inválidos',401:'Não autenticado',403:'Proibido',404:'Não encontrado',409:'Já em atendimento'})
    def put(self,id):
        d=body()
        with SessionLocal() as s:
            u,r=allowed(s,id)
            if u.perfil not in STAFF and r.status!='Aberta': abort(409,'Só é possível editar ocorrências abertas.')
            fill(s,r,d); history(s,r,u,'Dados da ocorrência editados.'); commit(s)
            return request_json(r)
    @ocorrencias.doc(security='Bearer',responses={204:'Excluído',401:'Não autenticado',403:'Proibido',404:'Não encontrado',409:'Já em atendimento'})
    def delete(self,id):
        with SessionLocal() as s:
            u,r=allowed(s,id)
            if u.perfil not in STAFF and r.status!='Aberta': abort(409,'Só é possível excluir ocorrências abertas.')
            if u.perfil=='servidor': abort(403,'Somente gestores ou o cidadão responsável podem excluir.')
            s.delete(r); commit(s); return '',204

@ocorrencias.route('/ocorrencias/<int:id>/status')
class Status(Resource):
    @ocorrencias.expect(atendimento)
    @ocorrencias.doc(security='Bearer',responses={200:'OK',400:'Dados inválidos',401:'Não autenticado',403:'Proibido',404:'Não encontrado'})
    def patch(self,id):
        d=body()
        with SessionLocal() as s:
            u=actor(s,roles=STAFF); r=get_row(s,Ocorrencia,id)
            r.status=choice(d,'status',STATUS)
            if 'prioridade' in d: r.prioridade=choice(d,'prioridade',PRIORIDADES)
            if 'categoria_id' in d:
                c=get_row(s,Categoria,id_field(d,'categoria_id')); r.categoria_id=c.id; r.secretaria_id=c.secretaria_id
            if 'secretaria_id' in d: r.secretaria_id=get_row(s,Secretaria,id_field(d,'secretaria_id')).id
            if 'observacoes' in d: r.observacoes=text_field(d,'observacoes',4000,False)
            history(s,r,u,r.observacoes if 'observacoes' in d else 'Atendimento atualizado.'); commit(s)
            return request_json(r)

@ocorrencias.route('/ocorrencias/<int:id>/historico')
class History(Resource):
    @ocorrencias.doc(security='Bearer',responses={200:'OK',401:'Não autenticado',403:'Proibido',404:'Não encontrado'})
    def get(self,id):
        with SessionLocal() as s:
            allowed(s,id)
            return [history_json(h) for h in s.scalars(select(Historico).where(Historico.ocorrencia_id==id).order_by(Historico.id))]

@ocorrencias.route('/ocorrencias/protocolo/<string:protocolo>')
class Tracking(Resource):
    @ocorrencias.doc(responses={200:'OK',404:'Protocolo não encontrado'})
    def get(self,protocolo):
        with SessionLocal() as s:
            r=s.scalar(select(Ocorrencia).where(Ocorrencia.protocolo==protocolo))
            if r is None: abort(404,'Protocolo não encontrado.')
            # Consulta pública por protocolo aleatório: sem endereço, descrição, e-mail ou observações internas.
            return {'protocolo':r.protocolo,'status':r.status,'categoria':r.categoria.nome,'criado_em':r.criado_em.isoformat()+'Z'}

@ocorrencias.route('/dashboard')
class Dashboard(Resource):
    @ocorrencias.doc(
        security='Bearer',
        params={
            'dias': 'Filtrar últimos N dias (7, 30 ou 365)',
            'status': 'Filtrar por status específico ou grupo (abertas, resolvidas)'
        },
        responses={200:'OK',400:'Filtro inválido',401:'Não autenticado',403:'Proibido'}
    )
    def get(self):
        with SessionLocal() as s:
            actor(s,roles=STAFF)
            filters=[]
            dias_raw=request.args.get('dias')
            if dias_raw not in (None,''):
                dias=request.args.get('dias',type=int)
                if dias not in (7,30,365):
                    abort(400,'Parâmetro dias inválido. Use 7, 30 ou 365.')
                cutoff=datetime.now(timezone.utc).replace(tzinfo=None)-timedelta(days=dias)
                filters.append(Ocorrencia.criado_em>=cutoff)

            status_raw=request.args.get('status')
            if status_raw not in (None,''):
                if status_raw=='abertas':
                    filters.append(Ocorrencia.status!='Resolvida')
                elif status_raw=='resolvidas':
                    filters.append(Ocorrencia.status=='Resolvida')
                elif status_raw in STATUS:
                    filters.append(Ocorrencia.status==status_raw)
                else:
                    abort(400,'Parâmetro status inválido.')

            q_status=select(Ocorrencia.status,func.count()).group_by(Ocorrencia.status)
            if filters:
                q_status=q_status.where(*filters)
            statuses=dict(s.execute(q_status).all())

            join_cond=(Ocorrencia.categoria_id==Categoria.id)
            for cond in filters:
                join_cond=join_cond & cond
            q_cats=select(Categoria.nome,func.count(Ocorrencia.id)).outerjoin(Ocorrencia,join_cond).group_by(Categoria.nome).order_by(Categoria.nome)
            cats=dict(s.execute(q_cats).all())

            return {
                'total':sum(statuses.values()),
                'por_status':{k:statuses.get(k,0) for k in STATUS},
                'por_categoria':cats
            }