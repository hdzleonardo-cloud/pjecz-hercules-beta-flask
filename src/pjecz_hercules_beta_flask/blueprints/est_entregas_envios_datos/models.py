"""
EstEntregasEnviosDatos, modelos
"""

from decimal import Decimal
from typing import Optional

from sqlalchemy import Boolean, ForeignKey, Index, Numeric, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pjecz_hercules_beta_flask.config.extensions import database
from pjecz_hercules_beta_flask.lib.universal_mixin import UniversalMixin


class EstEntregaEnvioDato(database.Model, UniversalMixin):
    """EstEntregaEnvioDato"""

    # Nombre de la tabla
    __tablename__ = "est_entregas_envios_datos"

    # Clave primaria
    id: Mapped[int] = mapped_column(primary_key=True)

    # Claves foráneas
    est_entrega_envio_id: Mapped[int] = mapped_column(ForeignKey("est_entregas_envios.id"))
    est_entrega_envio: Mapped["EstEntregaEnvio"] = relationship(back_populates="est_entregas_envios_datos")
    est_variable_id: Mapped[int] = mapped_column(ForeignKey("est_variables.id"))
    est_variable: Mapped["EstVariable"] = relationship(back_populates="est_entregas_envios_datos")

    # Columnas
    valor_numerico: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 4), index=True)
    valor_texto: Mapped[Optional[str]] = mapped_column(Text)
    valor_booleano: Mapped[Optional[bool]] = mapped_column(Boolean)
    metadatos_extra: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)

    __table_args__ = (Index("idx_est_datos_envio_variable", "est_entrega_envio_id", "est_variable_id"),)

    def __repr__(self):
        """Representación"""
        return f"<EstEntregaEnvioDato {self.id}>"
