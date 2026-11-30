from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.connection import Base
from models.ocorrencia import Ocorrencia


class Anexo(Base):
    __tablename__ = "anexos"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome_arquivo: Mapped[str] = mapped_column(String(255), unique=True)
    tipo_mime: Mapped[str] = mapped_column(String(100))
    criado_em: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )
    ocorrencia_id: Mapped[int] = mapped_column(
        ForeignKey("ocorrencias.id", ondelete="CASCADE"),
        unique=True,
        index=True,
    )

    ocorrencia: Mapped[Ocorrencia] = relationship()