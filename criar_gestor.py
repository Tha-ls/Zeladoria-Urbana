from getpass import getpass
from sqlalchemy import select
from werkzeug.security import generate_password_hash
from database.connection import SessionLocal, Base, engine
from models import Usuario

def main():
    Base.metadata.create_all(engine)
    nome=input('Nome do gestor: ').strip()
    email=input('E-mail do gestor: ').strip().lower()
    if not nome or len(nome)>120 or len(email)>254 or email.count('@')!=1 or not all(email.split('@')) or any(c.isspace() for c in email):
        print('Dados inválidos.'); return
    senha=getpass('Senha (mínimo 8 caracteres): ')
    if not 8<=len(senha)<=128 or senha!=getpass('Confirme a senha: '):
        print('Senha inválida ou diferente.'); return
    with SessionLocal.begin() as s:
        if s.scalar(select(Usuario).where(Usuario.email==email)):
            print('E-mail já cadastrado. Use outro.'); return
        s.add(Usuario(nome=nome,email=email,senha_hash=generate_password_hash(senha),perfil='gestor'))
    print('Gestor cadastrado com sucesso!')
if __name__=='__main__': main()
