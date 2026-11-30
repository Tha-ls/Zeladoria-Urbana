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
        for key,value in [('latitude',91),('longitude',-181),('latitude','abc'),('longitude',True),('latitude',10**400)]:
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

    def test_mapa_publico_compartilhamento_e_privacidade(self):
        owner=self.register('mapa@example.com')
        other=self.register('mapa_outro@example.com')
        g=self.login('gestor@example.com')
        data={'descricao':'Descrição privada','endereco':'Endereço privado','categoria_id':1,'latitude':-8.062927,'longitude':-34.873041}
        r=self.c.post('/api/ocorrencias',json=data,headers=owner)
        self.assertEqual(r.status_code,201,r.get_data(as_text=True))
        self.assertFalse(r.json['publicar_mapa'])
        url=f"/api/ocorrencias/{r.json['id']}/mapa-publico"
        public='/api/ocorrencias/mapa-publico'
        self.assertEqual(self.c.get(public).json,[])
        for h in (other,g):
            self.assertEqual(self.c.patch(url,json={'publicar':True},headers=h).status_code,403)
        self.assertEqual(self.c.patch(url,json={'publicar':True}).status_code,401)
        self.assertEqual(self.c.patch(url,json={'publicar':'true'},headers=owner).status_code,400)
        self.assertEqual(self.c.patch(url,json={'publicar':True},headers=owner).status_code,200)
        self.assertEqual(self.c.get(public,headers=owner).json,[])
        points=self.c.get(public,headers=other).json
        self.assertEqual(points,[{'latitude':-8.06,'longitude':-34.87,'status':'Aberta','categoria':'Teste','quantidade':1}])
        self.assertEqual(self.c.get(public).json,points)
        self.assertEqual(self.c.get('/api/ocorrencias',headers=other).json,[])
        self.assertEqual(self.c.patch(f"/api/ocorrencias/{r.json['id']}/status",json={'status':'Resolvida'},headers=g).status_code,200)
        self.assertEqual(self.c.get(public).json[0]['status'],'Resolvida')
        self.assertEqual(self.c.patch(url,json={'publicar':False},headers=owner).status_code,200)
        self.assertEqual(self.c.get(public).json,[])

    def test_busca_endereco_sem_chave(self):
        from unittest.mock import patch
        with patch.dict(os.environ, {'GEOAPIFY_API_KEY':''}):
            self.assertEqual(self.c.get('/api/mapa/buscar-endereco?q=ab').status_code,400)
            response=self.c.get('/api/mapa/buscar-endereco?q=Rua+Teste')
            self.assertEqual(response.status_code,503)
            self.assertIn('não configurada',response.json['message'])

    def test_dashboard_indicadores_e_filtros(self):
        gestor=self.login('gestor@example.com')
        citizen=self.register('cidadao_dash@example.com')

        # 1. Banco vazio deve retornar zeros e listar categorias cadastradas com 0
        vazio=self.c.get('/api/dashboard',headers=gestor)
        self.assertEqual(vazio.status_code,200)
        self.assertEqual(vazio.json['total'],0)
        self.assertEqual(vazio.json['por_categoria'],{'Teste':0})
        self.assertEqual(vazio.json['por_status']['Aberta'],0)

        # 2. Cidadão comum não pode acessar dashboard (403)
        self.assertEqual(self.c.get('/api/dashboard',headers=citizen).status_code,403)

        # 3. Cria segunda categoria (sem ocorrências) e duas ocorrências na primeira
        cat2=self.c.post('/api/categorias',json={'nome':'Categoria Vazia','secretaria_id':1},headers=gestor)
        self.assertEqual(cat2.status_code,201)

        r1=self.c.post('/api/ocorrencias',json={'descricao':'Ocorrência 1','endereco':'Rua A','categoria_id':1},headers=citizen).json
        r2=self.c.post('/api/ocorrencias',json={'descricao':'Ocorrência 2','endereco':'Rua B','categoria_id':1},headers=citizen).json
        self.c.patch(f"/api/ocorrencias/{r2['id']}/status",json={'status':'Resolvida'},headers=gestor)

        # 4. Confere contagens reais e categoria sem ocorrência
        dash=self.c.get('/api/dashboard',headers=gestor).json
        self.assertEqual(dash['total'],2)
        self.assertEqual(dash['por_status']['Aberta'],1)
        self.assertEqual(dash['por_status']['Resolvida'],1)
        self.assertEqual(dash['por_categoria']['Teste'],2)
        self.assertEqual(dash['por_categoria']['Categoria Vazia'],0)

        # 5. Confere filtros de status e período e rejeição de parâmetros inválidos
        abertas=self.c.get('/api/dashboard?dias=7&status=abertas',headers=gestor).json
        self.assertEqual(abertas['total'],1)
        self.assertEqual(abertas['por_status']['Aberta'],1)
        self.assertEqual(abertas['por_status']['Resolvida'],0)

        resolvidas=self.c.get('/api/dashboard?dias=30&status=resolvidas',headers=gestor).json
        self.assertEqual(resolvidas['total'],1)
        self.assertEqual(resolvidas['por_status']['Resolvida'],1)

        self.assertEqual(self.c.get('/api/dashboard?dias=99',headers=gestor).status_code,400)
        self.assertEqual(self.c.get('/api/dashboard?status=Inexistente',headers=gestor).status_code,400)

    def test_foto_upload_permissoes_e_exclusao(self):
        from io import BytesIO
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from PIL import Image
        from models import Anexo
        from sqlalchemy import select
        owner=self.register('foto@example.com')
        other=self.register('outra_foto@example.com')
        gestor=self.login('gestor@example.com')
        r=self.c.post('/api/ocorrencias',json={'descricao':'Foto teste','endereco':'Rua A','categoria_id':1},headers=owner)
        self.assertEqual(r.status_code,201)
        base=f"/api/ocorrencias/{r.json['id']}"
        url=base+'/foto'
        def imagem():
            f=BytesIO(); Image.new('RGB',(8,8),'blue').save(f,format='PNG'); f.seek(0)
            return {'foto':(f,'teste.png')}
        with TemporaryDirectory() as folder, patch('controllers.ocorrencia_controller.UPLOAD_DIR',Path(folder)):
            self.assertEqual(self.c.post(url,data=imagem()).status_code,401)
            self.assertEqual(self.c.post(url,data=imagem(),headers=other).status_code,403)
            self.assertEqual(self.c.post(url,data={'foto':(BytesIO(b'not image'),'fake.png')},headers=owner).status_code,400)
            self.assertEqual(self.c.post(url,data={'foto':(BytesIO(b'x'*(5*1024*1024+1)),'large.png')},headers=owner).status_code,400)
            self.assertEqual(self.c.get(url,headers=owner).status_code,404)
            self.assertEqual(self.c.post(url,data=imagem(),headers=owner).status_code,201)
            self.assertEqual(self.c.post(url,data=imagem(),headers=owner).status_code,409)
            self.assertEqual(self.c.get(url,headers=other).status_code,403)
            for h in (owner,gestor):
                response=self.c.get(url,headers=h)
                self.assertEqual(response.status_code,200)
                self.assertEqual(response.mimetype,'image/png')
                response.close()
            self.assertEqual(len(list(Path(folder).iterdir())),1)
            self.assertEqual(self.c.delete(base,headers=gestor).status_code,204)
            self.assertEqual(list(Path(folder).iterdir()),[])
            with SessionLocal() as session:
                self.assertIsNone(session.scalar(select(Anexo)))
