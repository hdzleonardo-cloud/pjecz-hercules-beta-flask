"""
EstEntregas, vistas
"""

import json

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from pjecz_hercules_beta_flask.blueprints.bitacoras.models import Bitacora
from pjecz_hercules_beta_flask.blueprints.est_entregas.forms import EstEntregaForm
from pjecz_hercules_beta_flask.blueprints.est_entregas.models import EstEntrega
from pjecz_hercules_beta_flask.blueprints.est_entregas_envios.models import EstEntregaEnvio
from pjecz_hercules_beta_flask.blueprints.est_unidades.models import EstUnidad
from pjecz_hercules_beta_flask.blueprints.modulos.models import Modulo
from pjecz_hercules_beta_flask.blueprints.permisos.models import Permiso
from pjecz_hercules_beta_flask.blueprints.usuarios.decorators import permission_required
from pjecz_hercules_beta_flask.lib.datatables import get_datatable_parameters, output_datatable_json
from pjecz_hercules_beta_flask.lib.safe_string import safe_clave, safe_message, safe_string

MODULO = "EST ENTREGAS"

est_entregas = Blueprint("est_entregas", __name__, template_folder="templates")


@est_entregas.before_request
@login_required
@permission_required(MODULO, Permiso.VER)
def before_request():
    """Permiso por defecto"""


@est_entregas.route("/est_entregas/datatable_json", methods=["GET", "POST"])
def datatable_json():
    """DataTable JSON para listado de Periodos de Entregas"""
    draw, start, rows_per_page = get_datatable_parameters()
    consulta = EstEntrega.query
    if "estatus" in request.form:
        consulta = consulta.filter(EstEntrega.estatus == request.form["estatus"])
    else:
        consulta = consulta.filter(EstEntrega.estatus == "A")
    if "clave" in request.form:
        try:
            clave = safe_clave(request.form["clave"])
            if clave != "":
                consulta = consulta.filter(EstEntrega.clave.contains(clave))
        except ValueError:
            pass
    if "descripcion" in request.form:
        descripcion = safe_string(request.form["descripcion"], save_enie=True)
        if descripcion != "":
            consulta = consulta.filter(EstEntrega.descripcion.contains(descripcion))
    if "estado" in request.form and request.form["estado"] != "":
        consulta = consulta.filter(EstEntrega.estado == request.form["estado"])
    registros = consulta.order_by(EstEntrega.clave.desc()).offset(start).limit(rows_per_page).all()
    total = consulta.count()
    data = []
    for resultado in registros:
        data.append(
            {
                "detalle": {
                    "clave": resultado.clave,
                    "url": url_for("est_entregas.detail", est_entrega_id=resultado.id),
                },
                "descripcion": resultado.descripcion,
                "fecha_inicio": resultado.fecha_inicio.strftime("%Y-%m-%d") if resultado.fecha_inicio else "",
                "fecha_termino": resultado.fecha_termino.strftime("%Y-%m-%d") if resultado.fecha_termino else "",
                "estado": resultado.estado,
            }
        )
    return output_datatable_json(draw, total, data)


@est_entregas.route("/est_entregas")
def list_active():
    """Listado de Entregas activas"""
    return render_template(
        "est_entregas/list.jinja2",
        filtros=json.dumps({"estatus": "A"}),
        titulo="Periodos de Entregas de Estadística",
        estatus="A",
    )


@est_entregas.route("/est_entregas/inactivos")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def list_inactive():
    """Listado de Entregas inactivas"""
    return render_template(
        "est_entregas/list.jinja2",
        filtros=json.dumps({"estatus": "B"}),
        titulo="Periodos de Entregas Inactivos",
        estatus="B",
    )


@est_entregas.route("/est_entregas/<int:est_entrega_id>")
def detail(est_entrega_id):
    """Detalle de una Entrega de Estadística"""
    est_entrega = EstEntrega.query.get_or_404(est_entrega_id)
    return render_template("est_entregas/detail.jinja2", est_entrega=est_entrega)


@est_entregas.route("/est_entregas/nuevo", methods=["GET", "POST"])
@permission_required(MODULO, Permiso.CREAR)
def new():
    """Nuevo Periodo de Entrega"""
    form = EstEntregaForm()
    if form.validate_on_submit():
        es_valido = True
        clave = safe_clave(form.clave.data)
        if EstEntrega.query.filter_by(clave=clave).first():
            flash("La clave del periodo ya está en uso. Debe de ser única.", "warning")
            es_valido = False
        if es_valido:
            est_entrega = EstEntrega(
                clave=clave,
                descripcion=safe_string(form.descripcion.data, save_enie=True),
                fecha_inicio=form.fecha_inicio.data,
                fecha_termino=form.fecha_termino.data,
                estado=form.estado.data,
            )
            est_entrega.save()
            bitacora = Bitacora(
                modulo=Modulo.query.filter_by(nombre=MODULO).first(),
                usuario=current_user,
                descripcion=safe_message(f"Nuevo Periodo de Entrega {est_entrega.clave}"),
                url=url_for("est_entregas.detail", est_entrega_id=est_entrega.id),
            )
            bitacora.save()
            flash(bitacora.descripcion, "success")
            return redirect(bitacora.url)
    return render_template("est_entregas/new.jinja2", form=form)


@est_entregas.route("/est_entregas/edicion/<int:est_entrega_id>", methods=["GET", "POST"])
@permission_required(MODULO, Permiso.MODIFICAR)
def edit(est_entrega_id):
    """Editar Periodo de Entrega"""
    est_entrega = EstEntrega.query.get_or_404(est_entrega_id)
    form = EstEntregaForm()
    if form.validate_on_submit():
        es_valido = True
        clave = safe_clave(form.clave.data)
        if est_entrega.clave != clave:
            existente = EstEntrega.query.filter_by(clave=clave).first()
            if existente and existente.id != est_entrega.id:
                es_valido = False
                flash("La clave del periodo ya está en uso. Debe de ser única.", "warning")
        if es_valido:
            est_entrega.clave = clave
            est_entrega.descripcion = safe_string(form.descripcion.data, save_enie=True)
            est_entrega.fecha_inicio = form.fecha_inicio.data
            est_entrega.fecha_termino = form.fecha_termino.data
            est_entrega.estado = form.estado.data
            est_entrega.save()
            bitacora = Bitacora(
                modulo=Modulo.query.filter_by(nombre=MODULO).first(),
                usuario=current_user,
                descripcion=safe_message(f"Editado Periodo de Entrega {est_entrega.clave}"),
                url=url_for("est_entregas.detail", est_entrega_id=est_entrega.id),
            )
            bitacora.save()
            flash(bitacora.descripcion, "success")
            return redirect(bitacora.url)
    form.clave.data = est_entrega.clave
    form.descripcion.data = est_entrega.descripcion
    form.fecha_inicio.data = est_entrega.fecha_inicio
    form.fecha_termino.data = est_entrega.fecha_termino
    form.estado.data = est_entrega.estado
    return render_template("est_entregas/edit.jinja2", form=form, est_entrega=est_entrega)


@est_entregas.route("/est_entregas/abrir/<int:est_entrega_id>")
@permission_required(MODULO, Permiso.MODIFICAR)
def abrir(est_entrega_id):
    """Abrir periodo de entrega y generar envíos iniciales para unidades activas"""
    est_entrega = EstEntrega.query.get_or_404(est_entrega_id)
    est_entrega.estado = "ABIERTO"
    est_entrega.save()

    # Generar envíos pendientes para todas las unidades activas que tengan variables configuradas
    unidades_activas = EstUnidad.query.filter_by(estatus="A").all()
    generados = 0
    for unidad in unidades_activas:
        envio_existente = EstEntregaEnvio.query.filter_by(
            est_entrega_id=est_entrega.id,
            est_unidad_id=unidad.id,
            estatus="A",
        ).first()
        if not envio_existente:
            nuevo_envio = EstEntregaEnvio(
                est_entrega_id=est_entrega.id,
                est_unidad_id=unidad.id,
                estado="PENDIENTE",
            )
            nuevo_envio.save()
            generados += 1

    bitacora = Bitacora(
        modulo=Modulo.query.filter_by(nombre=MODULO).first(),
        usuario=current_user,
        descripcion=safe_message(f"Periodo {est_entrega.clave} ABIERTO. Se inicializaron {generados} envíos."),
        url=url_for("est_entregas.detail", est_entrega_id=est_entrega.id),
    )
    bitacora.save()
    flash(bitacora.descripcion, "success")
    return redirect(url_for("est_entregas.detail", est_entrega_id=est_entrega.id))


@est_entregas.route("/est_entregas/cerrar/<int:est_entrega_id>")
@permission_required(MODULO, Permiso.MODIFICAR)
def cerrar(est_entrega_id):
    """Cerrar periodo de entrega"""
    est_entrega = EstEntrega.query.get_or_404(est_entrega_id)
    est_entrega.estado = "CERRADO"
    est_entrega.save()
    bitacora = Bitacora(
        modulo=Modulo.query.filter_by(nombre=MODULO).first(),
        usuario=current_user,
        descripcion=safe_message(f"Periodo {est_entrega.clave} CERRADO."),
        url=url_for("est_entregas.detail", est_entrega_id=est_entrega.id),
    )
    bitacora.save()
    flash(bitacora.descripcion, "info")
    return redirect(url_for("est_entregas.detail", est_entrega_id=est_entrega.id))


@est_entregas.route("/est_entregas/eliminar/<int:est_entrega_id>")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def delete(est_entrega_id):
    """Eliminar Periodo de Entrega"""
    est_entrega = EstEntrega.query.get_or_404(est_entrega_id)
    if est_entrega.estatus == "A":
        est_entrega.delete()
        bitacora = Bitacora(
            modulo=Modulo.query.filter_by(nombre=MODULO).first(),
            usuario=current_user,
            descripcion=safe_message(f"Eliminado Periodo {est_entrega.clave}"),
            url=url_for("est_entregas.detail", est_entrega_id=est_entrega.id),
        )
        bitacora.save()
        flash(bitacora.descripcion, "success")
    return redirect(url_for("est_entregas.detail", est_entrega_id=est_entrega.id))


@est_entregas.route("/est_entregas/recuperar/<int:est_entrega_id>")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def recover(est_entrega_id):
    """Recuperar Periodo de Entrega"""
    est_entrega = EstEntrega.query.get_or_404(est_entrega_id)
    if est_entrega.estatus == "B":
        est_entrega.recover()
        bitacora = Bitacora(
            modulo=Modulo.query.filter_by(nombre=MODULO).first(),
            usuario=current_user,
            descripcion=safe_message(f"Recuperado Periodo {est_entrega.clave}"),
            url=url_for("est_entregas.detail", est_entrega_id=est_entrega.id),
        )
        bitacora.save()
        flash(bitacora.descripcion, "success")
    return redirect(url_for("est_entregas.detail", est_entrega_id=est_entrega.id))
