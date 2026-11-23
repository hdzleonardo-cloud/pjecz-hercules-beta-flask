"""
EstUnidades, vistas
"""

import json

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from pjecz_hercules_beta_flask.blueprints.autoridades.models import Autoridad
from pjecz_hercules_beta_flask.blueprints.bitacoras.models import Bitacora
from pjecz_hercules_beta_flask.blueprints.est_clases.models import EstClase
from pjecz_hercules_beta_flask.blueprints.est_unidades.forms import EstUnidadForm
from pjecz_hercules_beta_flask.blueprints.est_unidades.models import EstUnidad
from pjecz_hercules_beta_flask.blueprints.modulos.models import Modulo
from pjecz_hercules_beta_flask.blueprints.permisos.models import Permiso
from pjecz_hercules_beta_flask.blueprints.usuarios.decorators import permission_required
from pjecz_hercules_beta_flask.lib.datatables import get_datatable_parameters, output_datatable_json
from pjecz_hercules_beta_flask.lib.safe_string import safe_clave, safe_message, safe_string

MODULO = "EST UNIDADES"

est_unidades = Blueprint("est_unidades", __name__, template_folder="templates")


@est_unidades.before_request
@login_required
@permission_required(MODULO, Permiso.VER)
def before_request():
    """Permiso por defecto"""


@est_unidades.route("/est_unidades/datatable_json", methods=["GET", "POST"])
def datatable_json():
    """DataTable JSON para listado de Unidades de Estadística"""
    # Tomar parámetros de Datatables
    draw, start, rows_per_page = get_datatable_parameters()
    # Consultar
    consulta = EstUnidad.query
    # Primero filtrar por columnas propias
    if "estatus" in request.form:
        consulta = consulta.filter(EstUnidad.estatus == request.form["estatus"])
    else:
        consulta = consulta.filter(EstUnidad.estatus == "A")
    if "autoridad_id" in request.form:
        try:
            autoridad_id = int(request.form["autoridad_id"])
            consulta = consulta.filter(EstUnidad.autoridad_id == autoridad_id)
        except ValueError:
            pass
    if "est_clase_id" in request.form:
        try:
            est_clase_id = int(request.form["est_clase_id"])
            consulta = consulta.filter(EstUnidad.est_clase_id == est_clase_id)
        except ValueError:
            pass
    if "clave" in request.form:
        try:
            clave = safe_clave(request.form["clave"])
            if clave != "":
                consulta = consulta.filter(EstUnidad.clave.contains(clave))
        except ValueError:
            pass
    if "descripcion" in request.form:
        descripcion = safe_string(request.form["descripcion"], save_enie=True)
        if descripcion != "":
            consulta = consulta.filter(EstUnidad.descripcion.contains(descripcion))
    # Ordenar y paginar
    registros = consulta.order_by(EstUnidad.clave).offset(start).limit(rows_per_page).all()
    total = consulta.count()
    # Elaborar datos para DataTable
    data = []
    for resultado in registros:
        data.append(
            {
                "detalle": {
                    "clave": resultado.clave,
                    "url": url_for("est_unidades.detail", est_unidad_id=resultado.id),
                },
                "descripcion": resultado.descripcion,
                "autoridad_clave": resultado.autoridad.clave if resultado.autoridad else "",
                "clase_clave": resultado.est_clase.clave if resultado.est_clase else "",
            }
        )
    # Entregar JSON
    return output_datatable_json(draw, total, data)


@est_unidades.route("/est_unidades")
def list_active():
    """Listado de Unidades activas"""
    return render_template(
        "est_unidades/list.jinja2",
        filtros=json.dumps({"estatus": "A"}),
        titulo="Unidades de Estadística",
        estatus="A",
    )


@est_unidades.route("/est_unidades/inactivos")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def list_inactive():
    """Listado de Unidades inactivas"""
    return render_template(
        "est_unidades/list.jinja2",
        filtros=json.dumps({"estatus": "B"}),
        titulo="Unidades de Estadística Inactivas",
        estatus="B",
    )


@est_unidades.route("/est_unidades/<int:est_unidad_id>")
def detail(est_unidad_id):
    """Detalle de una Unidad de Estadística"""
    est_unidad = EstUnidad.query.get_or_404(est_unidad_id)
    return render_template("est_unidades/detail.jinja2", est_unidad=est_unidad)


@est_unidades.route("/est_unidades/nuevo", methods=["GET", "POST"])
@permission_required(MODULO, Permiso.CREAR)
def new():
    """Nueva Unidad de Estadística"""
    form = EstUnidadForm()
    if form.validate_on_submit():
        es_valido = True
        clave = safe_clave(form.clave.data)
        if EstUnidad.query.filter_by(clave=clave).first():
            flash("La clave ya está en uso. Debe de ser única.", "warning")
            es_valido = False
        if es_valido:
            est_unidad = EstUnidad(
                clave=clave,
                descripcion=safe_string(form.descripcion.data, save_enie=True),
                autoridad_id=form.autoridad.data,
                est_clase_id=form.est_clase.data,
            )
            est_unidad.save()
            bitacora = Bitacora(
                modulo=Modulo.query.filter_by(nombre=MODULO).first(),
                usuario=current_user,
                descripcion=safe_message(f"Nueva Unidad de Estadística {est_unidad.clave}"),
                url=url_for("est_unidades.detail", est_unidad_id=est_unidad.id),
            )
            bitacora.save()
            flash(bitacora.descripcion, "success")
            return redirect(bitacora.url)
    return render_template("est_unidades/new.jinja2", form=form)


@est_unidades.route("/est_unidades/edicion/<int:est_unidad_id>", methods=["GET", "POST"])
@permission_required(MODULO, Permiso.MODIFICAR)
def edit(est_unidad_id):
    """Editar Unidad de Estadística"""
    est_unidad = EstUnidad.query.get_or_404(est_unidad_id)
    form = EstUnidadForm()
    if form.validate_on_submit():
        es_valido = True
        clave = safe_clave(form.clave.data)
        if est_unidad.clave != clave:
            existente = EstUnidad.query.filter_by(clave=clave).first()
            if existente and existente.id != est_unidad.id:
                es_valido = False
                flash("La clave ya está en uso. Debe de ser única.", "warning")
        if es_valido:
            est_unidad.clave = clave
            est_unidad.descripcion = safe_string(form.descripcion.data, save_enie=True)
            est_unidad.autoridad_id = form.autoridad.data
            est_unidad.est_clase_id = form.est_clase.data
            est_unidad.save()
            bitacora = Bitacora(
                modulo=Modulo.query.filter_by(nombre=MODULO).first(),
                usuario=current_user,
                descripcion=safe_message(f"Editada Unidad de Estadística {est_unidad.clave}"),
                url=url_for("est_unidades.detail", est_unidad_id=est_unidad.id),
            )
            bitacora.save()
            flash(bitacora.descripcion, "success")
            return redirect(bitacora.url)
    form.clave.data = est_unidad.clave
    form.descripcion.data = est_unidad.descripcion
    form.autoridad.data = est_unidad.autoridad_id
    form.est_clase.data = est_unidad.est_clase_id
    return render_template("est_unidades/edit.jinja2", form=form, est_unidad=est_unidad)


@est_unidades.route("/est_unidades/eliminar/<int:est_unidad_id>")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def delete(est_unidad_id):
    """Eliminar Unidad de Estadística"""
    est_unidad = EstUnidad.query.get_or_404(est_unidad_id)
    if est_unidad.estatus == "A":
        est_unidad.delete()
        bitacora = Bitacora(
            modulo=Modulo.query.filter_by(nombre=MODULO).first(),
            usuario=current_user,
            descripcion=safe_message(f"Eliminada Unidad de Estadística {est_unidad.clave}"),
            url=url_for("est_unidades.detail", est_unidad_id=est_unidad.id),
        )
        bitacora.save()
        flash(bitacora.descripcion, "success")
    return redirect(url_for("est_unidades.detail", est_unidad_id=est_unidad.id))


@est_unidades.route("/est_unidades/recuperar/<int:est_unidad_id>")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def recover(est_unidad_id):
    """Recuperar Unidad de Estadística"""
    est_unidad = EstUnidad.query.get_or_404(est_unidad_id)
    if est_unidad.estatus == "B":
        est_unidad.recover()
        bitacora = Bitacora(
            modulo=Modulo.query.filter_by(nombre=MODULO).first(),
            usuario=current_user,
            descripcion=safe_message(f"Recuperada Unidad de Estadística {est_unidad.clave}"),
            url=url_for("est_unidades.detail", est_unidad_id=est_unidad.id),
        )
        bitacora.save()
        flash(bitacora.descripcion, "success")
    return redirect(url_for("est_unidades.detail", est_unidad_id=est_unidad.id))
