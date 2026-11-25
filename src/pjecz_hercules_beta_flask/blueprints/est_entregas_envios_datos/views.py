"""
EstEntregasEnviosDatos, vistas
"""

import json

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from pjecz_hercules_beta_flask.blueprints.bitacoras.models import Bitacora
from pjecz_hercules_beta_flask.blueprints.est_entregas_envios.models import EstEntregaEnvio
from pjecz_hercules_beta_flask.blueprints.est_entregas_envios_datos.forms import EstEntregaEnvioDatoForm
from pjecz_hercules_beta_flask.blueprints.est_entregas_envios_datos.models import EstEntregaEnvioDato
from pjecz_hercules_beta_flask.blueprints.est_variables.models import EstVariable
from pjecz_hercules_beta_flask.blueprints.modulos.models import Modulo
from pjecz_hercules_beta_flask.blueprints.permisos.models import Permiso
from pjecz_hercules_beta_flask.blueprints.usuarios.decorators import permission_required
from pjecz_hercules_beta_flask.lib.datatables import get_datatable_parameters, output_datatable_json
from pjecz_hercules_beta_flask.lib.safe_string import safe_message, safe_string

MODULO = "EST ENTREGAS ENVIOS DATOS"

est_entregas_envios_datos = Blueprint("est_entregas_envios_datos", __name__, template_folder="templates")


def puede_revisar_datos():
    """Indica si el usuario puede revisar los datos consolidados."""
    return (
        current_user.can_admin(MODULO)
        or "ADMINISTRADOR" in current_user.get_roles()
        or "ESTADISTICA" in current_user.get_roles()
    )


@est_entregas_envios_datos.before_request
@login_required
@permission_required(MODULO, Permiso.VER)
def before_request():
    """Permiso por defecto"""
    if not puede_revisar_datos():
        abort(403)


@est_entregas_envios_datos.route("/est_entregas_envios_datos/datatable_json", methods=["GET", "POST"])
def datatable_json():
    """DataTable JSON para listado de datos capturados"""
    draw, start, rows_per_page = get_datatable_parameters()
    consulta = EstEntregaEnvioDato.query
    if "estatus" in request.form:
        consulta = consulta.filter(EstEntregaEnvioDato.estatus == request.form["estatus"])
    else:
        consulta = consulta.filter(EstEntregaEnvioDato.estatus == "A")
    if "est_entrega_envio_id" in request.form:
        try:
            est_entrega_envio_id = int(request.form["est_entrega_envio_id"])
            consulta = consulta.filter(EstEntregaEnvioDato.est_entrega_envio_id == est_entrega_envio_id)
        except ValueError:
            pass
    if "est_variable_id" in request.form:
        try:
            est_variable_id = int(request.form["est_variable_id"])
            consulta = consulta.filter(EstEntregaEnvioDato.est_variable_id == est_variable_id)
        except ValueError:
            pass

    registros = consulta.order_by(EstEntregaEnvioDato.id.desc()).offset(start).limit(rows_per_page).all()
    total = consulta.count()
    data = []
    for resultado in registros:
        val_str = ""
        if resultado.valor_numerico is not None:
            val_str = str(resultado.valor_numerico)
        elif resultado.valor_texto is not None:
            val_str = resultado.valor_texto
        elif resultado.valor_booleano is not None:
            val_str = "SI" if resultado.valor_booleano else "NO"

        data.append(
            {
                "detalle": {
                    "id": str(resultado.id),
                    "url": url_for("est_entregas_envios_datos.detail", est_entrega_envio_dato_id=resultado.id),
                },
                "envio_id": resultado.est_entrega_envio_id,
                "variable_clave": resultado.est_variable.clave if resultado.est_variable else "",
                "variable_descripcion": resultado.est_variable.descripcion if resultado.est_variable else "",
                "valor": val_str,
            }
        )
    return output_datatable_json(draw, total, data)


@est_entregas_envios_datos.route("/est_entregas_envios_datos")
def list_active():
    """Listado de datos activos"""
    return render_template(
        "est_entregas_envios_datos/list.jinja2",
        filtros=json.dumps({"estatus": "A"}),
        titulo="Datos de Estadística Capturados",
        estatus="A",
    )


@est_entregas_envios_datos.route("/est_entregas_envios_datos/inactivos")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def list_inactive():
    """Listado de datos inactivos"""
    return render_template(
        "est_entregas_envios_datos/list.jinja2",
        filtros=json.dumps({"estatus": "B"}),
        titulo="Datos de Estadística Inactivos",
        estatus="B",
    )


@est_entregas_envios_datos.route("/est_entregas_envios_datos/<int:est_entrega_envio_dato_id>")
def detail(est_entrega_envio_dato_id):
    """Detalle de un dato capturado"""
    dato = EstEntregaEnvioDato.query.get_or_404(est_entrega_envio_dato_id)
    return render_template("est_entregas_envios_datos/detail.jinja2", dato=dato)


@est_entregas_envios_datos.route("/est_entregas_envios_datos/nuevo", methods=["GET", "POST"])
@permission_required(MODULO, Permiso.CREAR)
def new():
    """Nuevo dato administrativo"""
    form = EstEntregaEnvioDatoForm()
    if form.validate_on_submit():
        metadatos = {}
        if form.metadatos_extra.data:
            try:
                metadatos = json.loads(form.metadatos_extra.data)
            except json.JSONDecodeError:
                pass
        dato = EstEntregaEnvioDato(
            est_entrega_envio_id=form.est_entrega_envio.data,
            est_variable_id=form.est_variable.data,
            valor_numerico=form.valor_numerico.data,
            valor_texto=safe_string(form.valor_texto.data or "", save_enie=True) if form.valor_texto.data else None,
            valor_booleano=form.valor_booleano.data,
            metadatos_extra=metadatos,
        )
        dato.save()
        bitacora = Bitacora(
            modulo=Modulo.query.filter_by(nombre=MODULO).first(),
            usuario=current_user,
            descripcion=safe_message(f"Nuevo Dato Estadística {dato.id}"),
            url=url_for("est_entregas_envios_datos.detail", est_entrega_envio_dato_id=dato.id),
        )
        bitacora.save()
        flash(bitacora.descripcion, "success")
        return redirect(bitacora.url)
    return render_template("est_entregas_envios_datos/new.jinja2", form=form)


@est_entregas_envios_datos.route("/est_entregas_envios_datos/edicion/<int:est_entrega_envio_dato_id>", methods=["GET", "POST"])
@permission_required(MODULO, Permiso.MODIFICAR)
def edit(est_entrega_envio_dato_id):
    """Editar dato administrativo"""
    dato = EstEntregaEnvioDato.query.get_or_404(est_entrega_envio_dato_id)
    form = EstEntregaEnvioDatoForm()
    if form.validate_on_submit():
        metadatos = {}
        if form.metadatos_extra.data:
            try:
                metadatos = json.loads(form.metadatos_extra.data)
            except json.JSONDecodeError:
                pass
        dato.est_entrega_envio_id = form.est_entrega_envio.data
        dato.est_variable_id = form.est_variable.data
        dato.valor_numerico = form.valor_numerico.data
        dato.valor_texto = safe_string(form.valor_texto.data or "", save_enie=True) if form.valor_texto.data else None
        dato.valor_booleano = form.valor_booleano.data
        dato.metadatos_extra = metadatos
        dato.save()
        bitacora = Bitacora(
            modulo=Modulo.query.filter_by(nombre=MODULO).first(),
            usuario=current_user,
            descripcion=safe_message(f"Editado Dato Estadística {dato.id}"),
            url=url_for("est_entregas_envios_datos.detail", est_entrega_envio_dato_id=dato.id),
        )
        bitacora.save()
        flash(bitacora.descripcion, "success")
        return redirect(bitacora.url)
    form.est_entrega_envio.data = dato.est_entrega_envio_id
    form.est_variable.data = dato.est_variable_id
    form.valor_numerico.data = dato.valor_numerico
    form.valor_texto.data = dato.valor_texto
    form.valor_booleano.data = dato.valor_booleano
    form.metadatos_extra.data = json.dumps(dato.metadatos_extra or {}, indent=2)
    return render_template("est_entregas_envios_datos/edit.jinja2", form=form, dato=dato)


@est_entregas_envios_datos.route("/est_entregas_envios_datos/eliminar/<int:est_entrega_envio_dato_id>")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def delete(est_entrega_envio_dato_id):
    """Eliminar dato"""
    dato = EstEntregaEnvioDato.query.get_or_404(est_entrega_envio_dato_id)
    if dato.estatus == "A":
        dato.delete()
        bitacora = Bitacora(
            modulo=Modulo.query.filter_by(nombre=MODULO).first(),
            usuario=current_user,
            descripcion=safe_message(f"Eliminado Dato {dato.id}"),
            url=url_for("est_entregas_envios_datos.detail", est_entrega_envio_dato_id=dato.id),
        )
        bitacora.save()
        flash(bitacora.descripcion, "success")
    return redirect(url_for("est_entregas_envios_datos.detail", est_entrega_envio_dato_id=dato.id))


@est_entregas_envios_datos.route("/est_entregas_envios_datos/recuperar/<int:est_entrega_envio_dato_id>")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def recover(est_entrega_envio_dato_id):
    """Recuperar dato"""
    dato = EstEntregaEnvioDato.query.get_or_404(est_entrega_envio_dato_id)
    if dato.estatus == "B":
        dato.recover()
        bitacora = Bitacora(
            modulo=Modulo.query.filter_by(nombre=MODULO).first(),
            usuario=current_user,
            descripcion=safe_message(f"Recuperado Dato {dato.id}"),
            url=url_for("est_entregas_envios_datos.detail", est_entrega_envio_dato_id=dato.id),
        )
        bitacora.save()
        flash(bitacora.descripcion, "success")
    return redirect(url_for("est_entregas_envios_datos.detail", est_entrega_envio_dato_id=dato.id))
