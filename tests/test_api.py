import os
import unittest
from sqlalchemy import create_engine,event
from database.connection import Base, SessionLocal, engine as original_engine
from models import Usuario, Secretaria, Categoria
from werkzeug.security import generate_password_hash
os.environ.setdefault('JWT_SECRET_KEY','test-only-secret-key-at-least-32-characters')
from app import app

class ApiTest(unittest.TestCase):
    def setUp(self):
        self.engine=create_engine('sqlite:///:memory:')
        @event.listens_for(self.engine,'connect')
        def fk(conn,record): conn.execute('PRAGMA foreign_keys=ON')
        Base.metadata.create_all(self.engine); SessionLocal.configure(bind=self.engine)
        with SessionLocal.begin() as s:
            setor=Secretaria(nome='Teste'); s.add(Categoria(nome='Teste',secretaria=setor)); s.add(Usuario(nome='Gestor Teste',email='gestor@example.com',senha_hash=generate_password_hash('Teste@12345'),perfil='gestor'))
        self.c=app.test_client()
    def tearDown(self):
        SessionLocal.configure(bind=original_engine); self.engine.dispose()
    def login(self,email):
        r=self.c.post('/api/login',json={'email':email,'senha':'Teste@12345'}); self.assertEqual(r.status_code,200,r.get_data(as_text=True)); return {'Authorization':'Bearer '+r.json['access_token']}
    def register(self,email):
        r=self.c.post('/api/usuarios',json={'nome':'Pessoa Teste','email':email,'senha':'Teste@12345','perfil':'gestor'}); self.assertEqual(r.status_code,201,r.get_data(as_text=True)); self.assertEqual(r.json['perfil'],'cidadao'); return self.login(email)
    def test_fluxo_ocorrencia(self):
        citizen=self.register('cidadao@example.com'); gestor=self.login('gestor@example.com')
        r=self.c.post('/api/ocorrencias',json={'descricao':'Buraco','endereco':'Rua de teste','categoria_id':1},headers=citizen); self.assertEqual(r.status_code,201,r.get_data(as_text=True)); id=r.json['id']; protocolo=r.json['protocolo']
        p=f'/api/ocorrencias/{id}'
        self.assertEqual(self.c.patch(p+'/status',json={'status':'Resolvida'},headers=citizen).status_code,403)
        self.assertEqual(self.c.patch(p+'/status',json={'status':'Resolvida'},headers=gestor).status_code,200)
        h=self.c.get(p+'/historico',headers=citizen); self.assertEqual(h.status_code,200); self.assertEqual(len(h.json),2)
        t=self.c.get('/api/ocorrencias/protocolo/'+protocolo); self.assertEqual(t.status_code,200); self.assertEqual(t.json['status'],'Resolvida'); self.assertNotIn('endereco',t.json)
        self.assertEqual(self.c.get('/api/dashboard',headers=gestor).json['total'],1)
        other=self.register('outro@example.com'); self.assertEqual(self.c.get(p,headers=other).status_code,403)
        self.assertEqual(self.c.delete(p,headers=gestor).status_code,204); self.assertEqual(self.c.get(p,headers=gestor).status_code,404)
    def test_catalogo_crud(self):
        g=self.login('gestor@example.com'); d=self.c.post('/api/secretarias',json={'nome':'Novo'},headers=g); self.assertEqual(d.status_code,201,d.get_data(as_text=True)); sid=d.json['id']; r=self.c.post('/api/categorias',json={'nome':'Nova','secretaria_id':sid},headers=g); self.assertEqual(r.status_code,201); cid=r.json['id']
        self.assertEqual(self.c.delete(f'/api/secretarias/{sid}',headers=g).status_code,409)
        self.assertEqual(self.c.put(f'/api/categorias/{cid}',json={'nome':'Editada','secretaria_id':sid},headers=g).status_code,200)
        self.assertEqual(self.c.delete(f'/api/categorias/{cid}',headers=g).status_code,204); self.assertEqual(self.c.delete(f'/api/secretarias/{sid}',headers=g).status_code,204)
    def test_auth(self):
        self.assertEqual(self.c.get('/api/usuarios').status_code,401)
        self.assertEqual(self.c.get('/api/usuarios',headers={'Authorization':'Bearer invalido'}).status_code,401)
        c=self.register('cidadao@example.com'); self.assertEqual(self.c.get('/api/usuarios',headers=c).status_code,403)
        me=self.c.get('/api/usuarios/me',headers=c); self.assertEqual(me.status_code,200); self.assertNotIn('senha_hash',me.json)
        self.assertEqual(self.c.put('/api/usuarios/'+str(me.json['id']),json={'nome':'Nome Novo'},headers=c).status_code,200)
        self.assertEqual(self.c.post('/api/usuarios',json={'nome':'Duplicado','email':'cidadao@example.com','senha':'Teste@12345'}).status_code,409)

    def test_pagina_inicial(self):
        r=self.c.get('/')
        self.assertEqual(r.status_code,302)
        self.assertTrue(r.headers['Location'].endswith('/prototipo'))
        with self.c.get('/prototipo') as page:
            self.assertEqual(page.status_code,200)

    def test_validacao_coordenadas(self):
        citizen=self.register('geo@example.com')
        data={'descricao':'Teste','endereco':'Rua fictícia','categoria_id':1}
        for key,value in [('latitude',91),('longitude',-181),('latitude','abc'),('longitude',True)]:
            with self.subTest(key=key,value=value):
                self.assertEqual(self.c.post('/api/ocorrencias',json={**data,key:value},headers=citizen).status_code,400)
        r=self.c.post('/api/ocorrencias',json={**data,'latitude':-8.1,'longitude':-35.3},headers=citizen)
        self.assertEqual(r.status_code,201)
        self.assertEqual(r.json['latitude'],-8.1)
        self.assertEqual(r.json['longitude'],-35.3)

    def test_visitante_e_privacidade(self):
        r=self.c.post('/api/ocorrencias',json={'descricao':'Teste privado','endereco':'Rua fictícia','categoria_id':1})
        self.assertEqual(r.status_code,201)
        self.assertIsNone(r.json['usuario_id'])
        p='/api/ocorrencias/'+str(r.json['id'])
        self.assertEqual(self.c.get(p).status_code,401)
        citizen=self.register('privacidade@example.com')
        self.assertEqual(self.c.get(p,headers=citizen).status_code,403)
        t=self.c.get('/api/ocorrencias/protocolo/'+r.json['protocolo'])
        self.assertEqual(t.status_code,200)
        self.assertEqual(set(t.json),{'protocolo','status','categoria','criado_em'})
        self.assertEqual(self.c.get('/api/dashboard',headers=citizen).status_code,403)
