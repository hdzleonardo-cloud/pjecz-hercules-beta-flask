"""
EstUnidades, formularios
"""

from flask_wtf import FlaskForm
from wtforms import SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Length

from pjecz_hercules_beta_flask.blueprints.autoridades.models import Autoridad
from pjecz_hercules_beta_flask.blueprints.est_clases.models import EstClase


class EstUnidadForm(FlaskForm):
    """Formulario EstUnidad"""

    clave = StringField("Clave", validators=[DataRequired(), Length(max=64)])
    descripcion = StringField("Descripción", validators=[DataRequired(), Length(max=256)])
    autoridad = SelectField("Autoridad", coerce=int, validators=[DataRequired()])
    est_clase = SelectField("Clase", coerce=int, validators=[DataRequired()])
    guardar = SubmitField("Guardar")

    def __init__(self, *args, **kwargs):
        """Inicializar y cargar opciones en autoridades y clases"""
        super().__init__(*args, **kwargs)
        self.autoridad.choices = [
            (a.id, f"{a.clave} : {a.descripcion_corta}")
            for a in Autoridad.query.filter_by(estatus="A").order_by(Autoridad.clave).all()
        ]
        self.est_clase.choices = [
            (c.id, f"{c.clave} - {c.descripcion}")
            for c in EstClase.query.filter_by(estatus="A").order_by(EstClase.clave).all()
        ]
