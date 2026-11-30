"""Migração SQLite idempotente. Execute antes de iniciar a versão nova."""
from sqlalchemy import inspect, text
from database.connection import engine
from init_db import inicializar


def migrar_mapa(db_engine):
    """Acrescenta a coluna em bancos antigos, sem alterar registros existentes."""
    with db_engine.begin() as conn:
        inspector = inspect(conn)
        if inspector.has_table('ocorrencias') and 'publicar_mapa' not in {
            c['name'] for c in inspector.get_columns('ocorrencias')
        }:
            conn.execute(text('ALTER TABLE ocorrencias ADD COLUMN publicar_mapa BOOLEAN NOT NULL DEFAULT 0'))
            return True
    return False


if __name__ == '__main__':
    if migrar_mapa(engine):
        print('Coluna publicar_mapa criada. Ocorrências anteriores permanecem privadas.')
    inicializar()
