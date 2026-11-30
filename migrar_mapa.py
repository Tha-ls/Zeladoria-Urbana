"""Migração SQLite idempotente. Execute antes de iniciar a versão nova."""
from sqlalchemy import inspect, text
from database.connection import engine
from init_db import inicializar

if __name__ == '__main__':
    with engine.begin() as conn:
        inspector=inspect(conn)
        if inspector.has_table('ocorrencias') and 'publicar_mapa' not in {c['name'] for c in inspector.get_columns('ocorrencias')}:
            conn.execute(text('ALTER TABLE ocorrencias ADD COLUMN publicar_mapa BOOLEAN NOT NULL DEFAULT 0'))
            print('Coluna publicar_mapa criada. Ocorrências anteriores permanecem privadas.')
    inicializar()
