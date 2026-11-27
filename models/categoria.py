from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database.connection import Base
from models.secretaria import Secretaria

class Categoria(Base):
    __tablename__ = "categorias"
    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(80), unique=True)
    descricao: Mapped[str | None] = mapped_column(String(255))
    secretaria_id: Mapped[int] = mapped_column(ForeignKey("secretarias.id", ondelete="RESTRICT"))
    secretaria: Mapped[Secretaria] = relationship()
