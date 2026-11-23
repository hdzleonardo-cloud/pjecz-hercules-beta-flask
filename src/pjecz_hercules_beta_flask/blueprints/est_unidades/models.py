"""
EstUnidades, modelos
"""

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pjecz_hercules_beta_flask.config.extensions import database
from pjecz_hercules_beta_flask.lib.universal_mixin import UniversalMixin


class EstUnidad(database.Model, UniversalMixin):
    """EstUnidad"""

    # Nombre de la tabla
    __tablename__ = "est_unidades"

    # Clave primaria
    id: Mapped[int] = mapped_column(primary_key=True)

    # Claves foráneas
    autoridad_id: Mapped[int] = mapped_column(ForeignKey("autoridades.id"))
    autoridad: Mapped["Autoridad"] = relationship(back_populates="est_unidades")
    est_clase_id: Mapped[int] = mapped_column(ForeignKey("est_clases.id"))
    est_clase: Mapped["EstClase"] = relationship(back_populates="est_unidades")

    # Columnas
    clave: Mapped[str] = mapped_column(String(64), unique=True)
    descripcion: Mapped[str] = mapped_column(String(256))

    # Hijos
    est_unidades_usuarios: Mapped[list["EstUnidadUsuario"]] = relationship(back_populates="est_unidad")
    est_unidades_variables: Mapped[list["EstUnidadVariable"]] = relationship(back_populates="est_unidad")
    est_entregas_envios: Mapped[list["EstEntregaEnvio"]] = relationship(back_populates="est_unidad")

    def __repr__(self):
        """Representación"""
        return f"<EstUnidad {self.clave}>"
