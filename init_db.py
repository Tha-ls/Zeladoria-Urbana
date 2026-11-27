from sqlalchemy import select, inspect
from database.connection import Base, engine, SessionLocal, DB_PATH
from models import Usuario, Secretaria, Categoria, Ocorrencia, Historico

# Setores ficticios para demonstracao academica; nao representam a prefeitura.
CATALOGO = {
    "Iluminação": "Iluminação",
    "Buraco": "Manutenção",
    "Lixo": "Limpeza",
    "Poda": "Poda",
    "Sinalização": "Sinalização",
    "Acessibilidade": "Acessibilidade",
    "Outro": "Manutenção",
}

def inicializar():
    novo_banco = not inspect(engine).has_table("categorias")
    Base.metadata.create_all(engine)
    if not novo_banco:
        print(f"Banco inicializado: {DB_PATH}")
        print("Tabelas: " + ", ".join(inspect(engine).get_table_names()))
        return
    with SessionLocal.begin() as session:
        for categoria, setor in CATALOGO.items():
            secretaria = session.scalar(select(Secretaria).where(Secretaria.nome == setor))
            if secretaria is None:
                secretaria = Secretaria(nome=setor)
                session.add(secretaria)
                session.flush()
            if session.scalar(select(Categoria).where(Categoria.nome == categoria)) is None:
                session.add(Categoria(nome=categoria, secretaria_id=secretaria.id))
    print(f"Banco inicializado: {DB_PATH}")
    print("Tabelas: " + ", ".join(inspect(engine).get_table_names()))

if __name__ == "__main__":
    inicializar()
