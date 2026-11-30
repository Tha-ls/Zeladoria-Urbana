import unittest
from sqlalchemy import create_engine, event, select, text, inspect
from pathlib import Path
from tempfile import TemporaryDirectory
from migrar_mapa import migrar_mapa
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

    def test_migracao_mapa_preserva_registros(self):
        # Banco em arquivo, simulando a estrutura anterior à coluna do mapa.
        with TemporaryDirectory() as folder:
            path = Path(folder) / "legado.db"
            url = f"sqlite:///{path.as_posix()}"
            legado = create_engine(url)
            try:
                with legado.begin() as conn:
                    conn.execute(text("CREATE TABLE ocorrencias (id INTEGER PRIMARY KEY, descricao TEXT NOT NULL)"))
                    conn.execute(text("INSERT INTO ocorrencias (id, descricao) VALUES (1, 'Registro anterior')"))
                self.assertTrue(migrar_mapa(legado))
                self.assertFalse(migrar_mapa(legado))
            finally:
                legado.dispose()

            reaberto = create_engine(url)
            try:
                self.assertIn("publicar_mapa", {c["name"] for c in inspect(reaberto).get_columns("ocorrencias")})
                with reaberto.connect() as conn:
                    row = conn.execute(text("SELECT id, descricao, publicar_mapa FROM ocorrencias")).one()
                    self.assertEqual(tuple(row), (1, "Registro anterior", 0))
            finally:
                reaberto.dispose()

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
