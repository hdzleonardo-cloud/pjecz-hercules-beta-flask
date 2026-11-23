"""
EstClases, modelos
"""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pjecz_hercules_beta_flask.config.extensions import database
from pjecz_hercules_beta_flask.lib.universal_mixin import UniversalMixin


class EstClase(database.Model, UniversalMixin):
    """EstClase"""

    # Nombre de la tabla
    __tablename__ = "est_clases"

    # Clave primaria
    id: Mapped[int] = mapped_column(primary_key=True)

    # Columnas
    clave: Mapped[str] = mapped_column(String(64), unique=True)
    descripcion: Mapped[str] = mapped_column(String(256))

    # Hijos
    est_unidades: Mapped[list["EstUnidad"]] = relationship(back_populates="est_clase")

    def __repr__(self):
        """Representación"""
        return f"<EstClase {self.clave}>"
