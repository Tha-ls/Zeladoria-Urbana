from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import String, Text, ForeignKey, DateTime, Float, Boolean, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database.connection import Base
from models.usuario import Usuario
from models.categoria import Categoria
from models.secretaria import Secretaria

class Ocorrencia(Base):
    __tablename__ = "ocorrencias"
    __table_args__ = (
        CheckConstraint("status IN ('Aberta', 'Em análise', 'Em atendimento', 'Resolvida')", name="ck_status"),
        CheckConstraint("prioridade IN ('Baixa', 'Média', 'Alta', 'Urgente')", name="ck_prioridade"),
        CheckConstraint("origem IN ('App', 'Site', 'API')", name="ck_origem"),
        CheckConstraint("latitude IS NULL OR latitude BETWEEN -90 AND 90", name="ck_latitude"),
        CheckConstraint("longitude IS NULL OR longitude BETWEEN -180 AND 180", name="ck_longitude"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    protocolo: Mapped[str] = mapped_column(String(40), unique=True, default=lambda: uuid4().hex)
    descricao: Mapped[str] = mapped_column(Text)
    endereco: Mapped[str] = mapped_column(String(255))
    bairro: Mapped[str | None] = mapped_column(String(100))
    latitude: Mapped[float | None] = mapped_column(Float)
    longitude: Mapped[float | None] = mapped_column(Float)
    publicar_mapa: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0", nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="Aberta", index=True)
    prioridade: Mapped[str] = mapped_column(String(20), default="Média")
    origem: Mapped[str] = mapped_column(String(10), default="API")
    observacoes: Mapped[str | None] = mapped_column(Text)
    criado_em: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))
    usuario_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id", ondelete="RESTRICT"), index=True)
    categoria_id: Mapped[int] = mapped_column(ForeignKey("categorias.id", ondelete="RESTRICT"), index=True)
    secretaria_id: Mapped[int | None] = mapped_column(ForeignKey("secretarias.id", ondelete="RESTRICT"))
    usuario: Mapped[Usuario | None] = relationship()
    categoria: Mapped[Categoria] = relationship()
    secretaria: Mapped[Secretaria | None] = relationship()
