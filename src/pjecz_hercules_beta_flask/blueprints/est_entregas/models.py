"""
EstEntregas, modelos
"""

from datetime import date

from sqlalchemy import Date, Enum, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pjecz_hercules_beta_flask.config.extensions import database
from pjecz_hercules_beta_flask.lib.universal_mixin import UniversalMixin


class EstEntrega(database.Model, UniversalMixin):
    """EstEntrega"""

    ESTADOS = {
        "BORRADOR": "Borrador",
        "ABIERTO": "Abierto",
        "CERRADO": "Cerrado",
    }

    # Nombre de la tabla
    __tablename__ = "est_entregas"

    # Clave primaria
    id: Mapped[int] = mapped_column(primary_key=True)

    # Columnas
    clave: Mapped[str] = mapped_column(String(64), unique=True)
    descripcion: Mapped[str] = mapped_column(String(256))
    fecha_inicio: Mapped[date] = mapped_column(Date)
    fecha_termino: Mapped[date] = mapped_column(Date)
    estado: Mapped[str] = mapped_column(
        Enum(*ESTADOS, name="est_entregas_estados", native_enum=False), default="BORRADOR", index=True
    )

    # Hijos
    est_entregas_envios: Mapped[list["EstEntregaEnvio"]] = relationship(back_populates="est_entrega")

    def __repr__(self):
        """Representación"""
        return f"<EstEntrega {self.clave}>"
