"""
EstEntregasEnvios, modelos
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import Enum, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pjecz_hercules_beta_flask.config.extensions import database
from pjecz_hercules_beta_flask.lib.universal_mixin import UniversalMixin


class EstEntregaEnvio(database.Model, UniversalMixin):
    """EstEntregaEnvio"""

    ESTADOS = {
        "PENDIENTE": "Pendiente",
        "EN_REVISION": "En Revisión",
        "APROBADO": "Aprobado",
        "RECHAZADO": "Rechazado",
    }

    # Nombre de la tabla
    __tablename__ = "est_entregas_envios"

    # Clave primaria
    id: Mapped[int] = mapped_column(primary_key=True)

    # Claves foráneas
    est_entrega_id: Mapped[int] = mapped_column(ForeignKey("est_entregas.id"))
    est_entrega: Mapped["EstEntrega"] = relationship(back_populates="est_entregas_envios")
    est_unidad_id: Mapped[int] = mapped_column(ForeignKey("est_unidades.id"))
    est_unidad: Mapped["EstUnidad"] = relationship(back_populates="est_entregas_envios")

    # Columnas
    estado: Mapped[str] = mapped_column(
        Enum(*ESTADOS, name="est_entregas_envios_estados", native_enum=False), default="PENDIENTE", index=True
    )
    fecha_envio: Mapped[Optional[datetime]]
    comentarios_revision: Mapped[Optional[str]] = mapped_column(Text)

    # Hijos
    est_entregas_envios_datos: Mapped[list["EstEntregaEnvioDato"]] = relationship(
        back_populates="est_entrega_envio", cascade="all, delete-orphan"
    )

    def __repr__(self):
        """Representación"""
        return f"<EstEntregaEnvio {self.id}>"
