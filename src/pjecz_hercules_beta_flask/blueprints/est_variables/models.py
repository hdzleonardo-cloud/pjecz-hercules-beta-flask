"""
EstVariables, modelos
"""

from typing import Optional

from sqlalchemy import Enum, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pjecz_hercules_beta_flask.config.extensions import database
from pjecz_hercules_beta_flask.lib.universal_mixin import UniversalMixin


class EstVariable(database.Model, UniversalMixin):
    """EstVariable"""

    TIPOS_DATOS = {
        "INT": "Entero",
        "DECIMAL": "Decimal",
        "TEXT": "Texto",
        "BOOLEAN": "Booleano",
        "CATALOGO": "Catálogo",
    }

    # Nombre de la tabla
    __tablename__ = "est_variables"

    # Clave primaria
    id: Mapped[int] = mapped_column(primary_key=True)

    # Columnas
    clave: Mapped[str] = mapped_column(String(64), unique=True)
    descripcion: Mapped[str] = mapped_column(String(256))
    tipo_dato: Mapped[str] = mapped_column(
        Enum(*TIPOS_DATOS, name="est_variables_tipos_datos", native_enum=False), index=True
    )
    unidad_medida: Mapped[str] = mapped_column(String(64), default="", server_default="")
    reglas_validacion: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)

    # Hijos
    est_unidades_variables: Mapped[list["EstUnidadVariable"]] = relationship(back_populates="est_variable")
    est_entregas_envios_datos: Mapped[list["EstEntregaEnvioDato"]] = relationship(back_populates="est_variable")

    def __repr__(self):
        """Representación"""
        return f"<EstVariable {self.clave}>"
