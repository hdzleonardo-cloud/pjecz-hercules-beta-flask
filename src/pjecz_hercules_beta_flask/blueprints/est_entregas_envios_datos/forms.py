"""
EstEntregasEnviosDatos, formularios
"""

from flask_wtf import FlaskForm
from wtforms import BooleanField, DecimalField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Optional

from pjecz_hercules_beta_flask.blueprints.est_entregas_envios.models import EstEntregaEnvio
from pjecz_hercules_beta_flask.blueprints.est_variables.models import EstVariable


class EstEntregaEnvioDatoForm(FlaskForm):
    """Formulario EstEntregaEnvioDato"""

    est_entrega_envio = SelectField("Envío", coerce=int, validators=[DataRequired()])
    est_variable = SelectField("Variable", coerce=int, validators=[DataRequired()])
    valor_numerico = DecimalField("Valor Numérico", places=4, validators=[Optional()])
    valor_texto = StringField("Valor Texto", validators=[Optional()])
    valor_booleano = BooleanField("Valor Booleano", validators=[Optional()])
    metadatos_extra = TextAreaField("Metadatos Extra (JSON)", validators=[Optional()], default="{}")
    guardar = SubmitField("Guardar")

    def __init__(self, *args, **kwargs):
        """Inicializar y cargar opciones"""
        super().__init__(*args, **kwargs)
        self.est_entrega_envio.choices = [
            (env.id, f"Envío #{env.id} (Entrega {env.est_entrega.clave} - Unidad {env.est_unidad.clave})")
            for env in EstEntregaEnvio.query.filter_by(estatus="A").all()
        ]
        self.est_variable.choices = [
            (v.id, f"{v.clave} - {v.descripcion} ({v.tipo_dato})")
            for v in EstVariable.query.filter_by(estatus="A").order_by(EstVariable.clave).all()
        ]
