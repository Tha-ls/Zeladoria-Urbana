from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from database.connection import Base

class Secretaria(Base):
    __tablename__ = "secretarias"
    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100), unique=True)
    descricao: Mapped[str | None] = mapped_column(String(255))
