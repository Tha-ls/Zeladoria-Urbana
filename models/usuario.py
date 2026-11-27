from sqlalchemy import String, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column
from database.connection import Base

class Usuario(Base):
    __tablename__ = "usuarios"
    __table_args__ = (CheckConstraint("perfil IN ('cidadao', 'servidor', 'gestor')", name="ck_usuario_perfil"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(254), unique=True)
    senha_hash: Mapped[str] = mapped_column(String(255))
    perfil: Mapped[str] = mapped_column(String(20), default="cidadao")
