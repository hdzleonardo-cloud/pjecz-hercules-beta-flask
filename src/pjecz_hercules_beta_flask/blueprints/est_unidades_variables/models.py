"""
EstUnidadesVariables, modelos
"""

from sqlalchemy import Boolean, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pjecz_hercules_beta_flask.config.extensions import database
from pjecz_hercules_beta_flask.lib.universal_mixin import UniversalMixin


class EstUnidadVariable(database.Model, UniversalMixin):
    """EstUnidadVariable"""

    # Nombre de la tabla
    __tablename__ = "est_unidades_variables"

    # Clave primaria
    id: Mapped[int] = mapped_column(primary_key=True)

    # Claves foráneas
    est_unidad_id: Mapped[int] = mapped_column(ForeignKey("est_unidades.id"))
    est_unidad: Mapped["EstUnidad"] = relationship(back_populates="est_unidades_variables")
    est_variable_id: Mapped[int] = mapped_column(ForeignKey("est_variables.id"))
    est_variable: Mapped["EstVariable"] = relationship(back_populates="est_unidades_variables")

    # Columnas
    obligatoria: Mapped[bool] = mapped_column(Boolean, default=True)
    orden: Mapped[int] = mapped_column(Integer, default=1)

    def __repr__(self):
        """Representación"""
        return f"<EstUnidadVariable {self.id}>"
