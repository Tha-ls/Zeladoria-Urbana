from datetime import datetime, timezone
from sqlalchemy import String, Text, ForeignKey, DateTime, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database.connection import Base
from models.usuario import Usuario
from models.ocorrencia import Ocorrencia

class Historico(Base):
    __tablename__ = "historicos"
    __table_args__ = (CheckConstraint("status IN ('Aberta', 'Em análise', 'Em atendimento', 'Resolvida')", name="ck_historico_status"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    ocorrencia_id: Mapped[int] = mapped_column(ForeignKey("ocorrencias.id", ondelete="CASCADE"), index=True)
    usuario_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id", ondelete="RESTRICT"))
    status: Mapped[str] = mapped_column(String(30))
    observacao: Mapped[str | None] = mapped_column(Text)
    criado_em: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))
    ocorrencia: Mapped[Ocorrencia] = relationship()
    usuario: Mapped[Usuario | None] = relationship()
