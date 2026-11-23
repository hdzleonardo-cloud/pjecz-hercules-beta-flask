"""
EstUnidadesUsuarios, modelos
"""

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pjecz_hercules_beta_flask.config.extensions import database
from pjecz_hercules_beta_flask.lib.universal_mixin import UniversalMixin


class EstUnidadUsuario(database.Model, UniversalMixin):
    """EstUnidadUsuario"""

    # Nombre de la tabla
    __tablename__ = "est_unidades_usuarios"

    # Clave primaria
    id: Mapped[int] = mapped_column(primary_key=True)

    # Claves foráneas
    est_unidad_id: Mapped[int] = mapped_column(ForeignKey("est_unidades.id"))
    est_unidad: Mapped["EstUnidad"] = relationship(back_populates="est_unidades_usuarios")
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    usuario: Mapped["Usuario"] = relationship(back_populates="est_unidades_usuarios")

    def __repr__(self):
        """Representación"""
        return f"<EstUnidadUsuario {self.id}>"
