import unittest
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from database.connection import Base
from models import Usuario, Secretaria, Categoria, Ocorrencia, Historico

class BancoTest(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        @event.listens_for(self.engine, "connect")
        def foreign_keys(conn, record):
            conn.execute("PRAGMA foreign_keys=ON")
        Base.metadata.create_all(self.engine)

    def tearDown(self):
        self.engine.dispose()

    def test_relacionamentos_e_persistencia(self):
        with Session(self.engine) as s:
            setor = Secretaria(nome="Teste")
            cat = Categoria(nome="Teste", secretaria=setor)
            usuario = Usuario(nome="Pessoa Teste", email="teste@example.invalid", senha_hash="hash-ficticio-apenas-teste")
            ocorrencia = Ocorrencia(descricao="Problema ficticio", endereco="Rua de teste", categoria=cat, usuario=usuario, secretaria=setor)
            s.add(Historico(ocorrencia=ocorrencia, usuario=usuario, status="Aberta"))
            s.commit()
        with Session(self.engine) as s:
            r = s.scalar(select(Ocorrencia))
            self.assertEqual(r.categoria.secretaria.nome, "Teste")
            self.assertEqual(r.usuario.email, "teste@example.invalid")
            self.assertEqual(r.status, "Aberta")
            self.assertIsNotNone(r.protocolo)
            self.assertEqual(s.scalar(select(Historico)).ocorrencia_id, r.id)

    def test_chave_estrangeira(self):
        with Session(self.engine) as s:
            s.add(Categoria(nome="Invalida", secretaria_id=999))
            with self.assertRaises(IntegrityError):
                s.commit()

    def test_status_invalido(self):
        with Session(self.engine) as s:
            setor = Secretaria(nome="Teste")
            cat = Categoria(nome="Teste", secretaria=setor)
            s.add(Ocorrencia(descricao="Teste", endereco="Rua", categoria=cat, status="Invalido"))
            with self.assertRaises(IntegrityError):
                s.commit()

if __name__ == "__main__":
    unittest.main()
