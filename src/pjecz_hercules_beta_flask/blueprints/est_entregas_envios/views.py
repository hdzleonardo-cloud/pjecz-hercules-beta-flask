"""
EstEntregasEnvios, vistas
"""

import json
from datetime import datetime
from decimal import Decimal, InvalidOperation

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from pjecz_hercules_beta_flask.config.extensions import database
from pjecz_hercules_beta_flask.blueprints.bitacoras.models import Bitacora
from pjecz_hercules_beta_flask.blueprints.est_entregas.models import EstEntrega
from pjecz_hercules_beta_flask.blueprints.est_entregas_envios.forms import (
    EstEntregaEnvioForm,
    EstEntregaEnvioRevisionForm,
)
from pjecz_hercules_beta_flask.blueprints.est_entregas_envios.models import EstEntregaEnvio
from pjecz_hercules_beta_flask.blueprints.est_entregas_envios_datos.models import EstEntregaEnvioDato
from pjecz_hercules_beta_flask.blueprints.est_unidades.models import EstUnidad
from pjecz_hercules_beta_flask.blueprints.est_unidades_usuarios.models import EstUnidadUsuario
from pjecz_hercules_beta_flask.blueprints.est_unidades_variables.models import EstUnidadVariable
from pjecz_hercules_beta_flask.blueprints.modulos.models import Modulo
from pjecz_hercules_beta_flask.blueprints.permisos.models import Permiso
from pjecz_hercules_beta_flask.blueprints.usuarios.decorators import permission_required
from pjecz_hercules_beta_flask.lib.datatables import get_datatable_parameters, output_datatable_json
from pjecz_hercules_beta_flask.lib.safe_string import safe_message, safe_string

MODULO = "EST ENTREGAS ENVIOS"

est_entregas_envios = Blueprint("est_entregas_envios", __name__, template_folder="templates")


def puede_revisar_todos():
    """Indica si el usuario puede administrar o revisar todos los envíos."""
    return (
        current_user.can_admin(MODULO)
        or "ADMINISTRADOR" in current_user.get_roles()
        or "ESTADISTICA" in current_user.get_roles()
    )


@est_entregas_envios.before_request
@login_required
def before_request():
    """Validación de permisos y acceso"""
    # Rutas permitidas a usuarios asignados
    rutas_usuario = [
        "est_entregas_envios.mis_entregas",
        "est_entregas_envios.captura",
        "est_entregas_envios.iniciar",
    ]
    if request.endpoint in rutas_usuario:
        return
    # Rutas administrativas requieren permiso VER del módulo
    if not current_user.can_view(MODULO):
        abort(403)


@est_entregas_envios.route("/est_entregas_envios/datatable_json", methods=["GET", "POST"])
def datatable_json():
    """DataTable JSON para listado de Envíos de Estadística"""
    draw, start, rows_per_page = get_datatable_parameters()
    consulta = EstEntregaEnvio.query
    if not puede_revisar_todos():
        asignaciones = EstUnidadUsuario.query.filter_by(usuario_id=current_user.id, estatus="A").all()
        unidades_ids = [asignacion.est_unidad_id for asignacion in asignaciones]
        if unidades_ids:
            consulta = consulta.filter(EstEntregaEnvio.est_unidad_id.in_(unidades_ids))
        else:
            consulta = consulta.filter(EstEntregaEnvio.id == -1)
    if "estatus" in request.form:
        consulta = consulta.filter(EstEntregaEnvio.estatus == request.form["estatus"])
    else:
        consulta = consulta.filter(EstEntregaEnvio.estatus == "A")
    if "est_entrega_id" in request.form:
        try:
            est_entrega_id = int(request.form["est_entrega_id"])
            consulta = consulta.filter(EstEntregaEnvio.est_entrega_id == est_entrega_id)
        except ValueError:
            pass
    if "est_unidad_id" in request.form:
        try:
            est_unidad_id = int(request.form["est_unidad_id"])
            consulta = consulta.filter(EstEntregaEnvio.est_unidad_id == est_unidad_id)
        except ValueError:
            pass
    if "estado" in request.form and request.form["estado"] != "":
        consulta = consulta.filter(EstEntregaEnvio.estado == request.form["estado"])

    registros = consulta.order_by(EstEntregaEnvio.id.desc()).offset(start).limit(rows_per_page).all()
    total = consulta.count()
    data = []
    for resultado in registros:
        data.append(
            {
                "detalle": {
                    "id": str(resultado.id),
                    "url": url_for("est_entregas_envios.detail", est_entrega_envio_id=resultado.id),
                },
                "entrega_clave": resultado.est_entrega.clave if resultado.est_entrega else "",
                "unidad_clave": resultado.est_unidad.clave if resultado.est_unidad else "",
                "unidad_descripcion": resultado.est_unidad.descripcion if resultado.est_unidad else "",
                "autoridad": resultado.est_unidad.autoridad.clave if (resultado.est_unidad and resultado.est_unidad.autoridad) else "",
                "estado": resultado.estado,
                "fecha_envio": resultado.fecha_envio.strftime("%Y-%m-%d %H:%M") if resultado.fecha_envio else "",
            }
        )
    return output_datatable_json(draw, total, data)


@est_entregas_envios.route("/est_entregas_envios")
def list_active():
    """Listado general de Envíos activos (administración STP)"""
    if not puede_revisar_todos():
        abort(403)
    return render_template(
        "est_entregas_envios/list.jinja2",
        filtros=json.dumps({"estatus": "A"}),
        titulo="Envíos de Estadística",
        estatus="A",
    )


@est_entregas_envios.route("/est_entregas_envios/inactivos")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def list_inactive():
    """Listado de Envíos inactivos"""
    return render_template(
        "est_entregas_envios/list.jinja2",
        filtros=json.dumps({"estatus": "B"}),
        titulo="Envíos de Estadística Inactivos",
        estatus="B",
    )


@est_entregas_envios.route("/est_entregas_envios/mis_entregas")
def mis_entregas():
    """Portal del usuario: Entregas asignadas a las unidades del usuario actual"""
    # Buscar unidades asignadas al usuario actual
    asignaciones = EstUnidadUsuario.query.filter_by(usuario_id=current_user.id, estatus="A").all()
    unidades = [a.est_unidad for a in asignaciones if a.est_unidad and a.est_unidad.estatus == "A"]
    unidades_ids = [u.id for u in unidades]

    # Entregas abiertas actualmente
    entregas_abiertas = EstEntrega.query.filter_by(estado="ABIERTO", estatus="A").order_by(EstEntrega.fecha_termino).all()

    # Mapeo de envíos existentes por (entrega_id, unidad_id)
    envios_existentes = {}
    if unidades_ids:
        envios = EstEntregaEnvio.query.filter(
            EstEntregaEnvio.est_unidad_id.in_(unidades_ids),
            EstEntregaEnvio.estatus == "A",
        ).all()
        for env in envios:
            envios_existentes[(env.est_entrega_id, env.est_unidad_id)] = env

    # Construir listado de tareas pendientes o realizadas
    items = []
    for entrega in entregas_abiertas:
        for unidad in unidades:
            envio = envios_existentes.get((entrega.id, unidad.id))
            items.append(
                {
                    "entrega": entrega,
                    "unidad": unidad,
                    "envio": envio,
                    "estado": envio.estado if envio else "NO_INICIADO",
                }
            )

    return render_template(
        "est_entregas_envios/mis_entregas.jinja2",
        titulo="Mis Formularios de Estadística",
        items=items,
        unidades=unidades,
    )


@est_entregas_envios.route("/est_entregas_envios/iniciar/<int:est_entrega_id>/<int:est_unidad_id>")
def iniciar(est_entrega_id, est_unidad_id):
    """Iniciar o abrir formulario de entrega para una unidad"""
    # Validar que el usuario tenga asignada la unidad o sea administrador
    asignado = EstUnidadUsuario.query.filter_by(est_unidad_id=est_unidad_id, usuario_id=current_user.id, estatus="A").first()
    if not asignado and not puede_revisar_todos():
        abort(403)

    entrega = EstEntrega.query.get_or_404(est_entrega_id)
    if entrega.estado != "ABIERTO" and not current_user.can_admin(MODULO):
        flash("Este periodo de entrega no se encuentra abierto para captura.", "warning")
        return redirect(url_for("est_entregas_envios.mis_entregas"))

    envio = EstEntregaEnvio.query.filter_by(
        est_entrega_id=est_entrega_id,
        est_unidad_id=est_unidad_id,
        estatus="A",
    ).first()

    if not envio:
        envio = EstEntregaEnvio(
            est_entrega_id=est_entrega_id,
            est_unidad_id=est_unidad_id,
            estado="PENDIENTE",
        )
        envio.save()

    return redirect(url_for("est_entregas_envios.captura", est_entrega_envio_id=envio.id))


@est_entregas_envios.route("/est_entregas_envios/captura/<int:est_entrega_envio_id>", methods=["GET", "POST"])
def captura(est_entrega_envio_id):
    """Llenado dinámico del formulario de estadística por parte del usuario o entidad"""
    envio = EstEntregaEnvio.query.get_or_404(est_entrega_envio_id)

    # Validar permisos
    asignado = EstUnidadUsuario.query.filter_by(est_unidad_id=envio.est_unidad_id, usuario_id=current_user.id, estatus="A").first()
    if not asignado and not puede_revisar_todos():
        abort(403)

    # Obtener variables configuradas para esta unidad
    unidades_vars = EstUnidadVariable.query.filter_by(
        est_unidad_id=envio.est_unidad_id,
        estatus="A",
    ).order_by(EstUnidadVariable.orden).all()

    # Obtener valores ya almacenados
    datos_guardados = {d.est_variable_id: d for d in envio.est_entregas_envios_datos if d.estatus == "A"}

    # Determinar si es editable
    es_editable = (envio.estado in ["PENDIENTE", "RECHAZADO"]) or current_user.can_edit(MODULO)
    if envio.est_entrega.estado == "CERRADO" and not current_user.can_admin(MODULO):
        es_editable = False

    if request.method == "POST" and es_editable:
        accion = request.form.get("accion", "guardar_borrador")
        errores = []

        for uv in unidades_vars:
            var = uv.est_variable
            campo_key = f"var_{var.id}"
            valor_raw = request.form.get(campo_key, "").strip()
            nota_raw = request.form.get(f"nota_{var.id}", "").strip()

            dato = datos_guardados.get(var.id)
            if not dato:
                dato = EstEntregaEnvioDato(
                    est_entrega_envio_id=envio.id,
                    est_variable_id=var.id,
                )

            # Validar obligatoriedad al presionar ENVIAR
            if accion == "enviar" and uv.obligatoria and valor_raw == "" and var.tipo_dato != "BOOLEAN":
                errores.append(f"La variable '{var.descripcion}' es obligatoria.")

            # Procesar según tipo de dato
            if var.tipo_dato in ["INT", "DECIMAL"]:
                if valor_raw != "":
                    try:
                        num = Decimal(valor_raw)
                        dato.valor_numerico = num
                    except (InvalidOperation, ValueError):
                        errores.append(f"El valor para '{var.descripcion}' debe ser un número válido.")
                else:
                    dato.valor_numerico = None
                dato.valor_texto = None
                dato.valor_booleano = None
            elif var.tipo_dato == "BOOLEAN":
                dato.valor_booleano = (campo_key in request.form)
                dato.valor_numerico = 1 if dato.valor_booleano else 0
                dato.valor_texto = "SI" if dato.valor_booleano else "NO"
            else:  # TEXT o CATALOGO
                dato.valor_texto = valor_raw if valor_raw != "" else None
                dato.valor_numerico = None
                dato.valor_booleano = None

            if nota_raw:
                dato.metadatos_extra = {"nota": nota_raw}
            else:
                dato.metadatos_extra = {}

            database.session.add(dato)

        if accion == "enviar" and errores:
            database.session.rollback()
            for err in errores:
                flash(err, "warning")
            return redirect(url_for("est_entregas_envios.captura", est_entrega_envio_id=envio.id))

        # Guardar datos
        database.session.commit()

        if accion == "enviar":
            envio.estado = "EN_REVISION"
            envio.fecha_envio = datetime.now()
            envio.save()

            bitacora = Bitacora(
                modulo=Modulo.query.filter_by(nombre=MODULO).first(),
                usuario=current_user,
                descripcion=safe_message(f"Enviado informe de estadística: Entrega {envio.est_entrega.clave} - Unidad {envio.est_unidad.clave}"),
                url=url_for("est_entregas_envios.detail", est_entrega_envio_id=envio.id),
            )
            bitacora.save()
            flash("Su informe de estadística ha sido enviado correctamente a revisión.", "success")
            return redirect(url_for("est_entregas_envios.detail", est_entrega_envio_id=envio.id))
        else:
            flash("Borrador guardado exitosamente. Puede continuar capturando cuando lo desee.", "info")
            return redirect(url_for("est_entregas_envios.captura", est_entrega_envio_id=envio.id))

    return render_template(
        "est_entregas_envios/captura.jinja2",
        envio=envio,
        unidades_vars=unidades_vars,
        datos_guardados=datos_guardados,
        es_editable=es_editable,
        titulo=f"Captura: {envio.est_unidad.clave} ({envio.est_entrega.clave})",
    )


@est_entregas_envios.route("/est_entregas_envios/<int:est_entrega_envio_id>")
def detail(est_entrega_envio_id):
    """Detalle de un Envío de Estadística"""
    envio = EstEntregaEnvio.query.get_or_404(est_entrega_envio_id)
    asignado = EstUnidadUsuario.query.filter_by(
        est_unidad_id=envio.est_unidad_id,
        usuario_id=current_user.id,
        estatus="A",
    ).first()
    if not asignado and not puede_revisar_todos():
        abort(403)
    return render_template("est_entregas_envios/detail.jinja2", envio=envio)


@est_entregas_envios.route("/est_entregas_envios/revisar/<int:est_entrega_envio_id>", methods=["GET", "POST"])
@permission_required(MODULO, Permiso.MODIFICAR)
def revisar(est_entrega_envio_id):
    """Revisión y dictamen de un envío por parte de STP"""
    envio = EstEntregaEnvio.query.get_or_404(est_entrega_envio_id)
    form = EstEntregaEnvioRevisionForm()
    if form.validate_on_submit():
        nuevo_estado = form.estado.data
        envio.estado = nuevo_estado
        envio.comentarios_revision = safe_string(form.comentarios_revision.data or "", save_enie=True)
        envio.save()

        bitacora = Bitacora(
            modulo=Modulo.query.filter_by(nombre=MODULO).first(),
            usuario=current_user,
            descripcion=safe_message(f"Dictamen de envío {envio.id}: {nuevo_estado} ({envio.est_unidad.clave})"),
            url=url_for("est_entregas_envios.detail", est_entrega_envio_id=envio.id),
        )
        bitacora.save()
        flash(f"El envío ha sido marcado como {nuevo_estado}.", "success")
        return redirect(url_for("est_entregas_envios.detail", est_entrega_envio_id=envio.id))

    form.estado.data = envio.estado if envio.estado in ["APROBADO", "RECHAZADO"] else "APROBADO"
    form.comentarios_revision.data = envio.comentarios_revision
    return render_template("est_entregas_envios/revisar.jinja2", envio=envio, form=form)


@est_entregas_envios.route("/est_entregas_envios/nuevo", methods=["GET", "POST"])
@permission_required(MODULO, Permiso.CREAR)
def new():
    """Nuevo Envío administrativo"""
    form = EstEntregaEnvioForm()
    if form.validate_on_submit():
        es_valido = True
        entrega_id = form.est_entrega.data
        unidad_id = form.est_unidad.data
        existente = EstEntregaEnvio.query.filter_by(
            est_entrega_id=entrega_id,
            est_unidad_id=unidad_id,
            estatus="A",
        ).first()
        if existente:
            flash("Ya existe un registro de envío para esta entrega y unidad.", "warning")
            es_valido = False
        if es_valido:
            envio = EstEntregaEnvio(
                est_entrega_id=entrega_id,
                est_unidad_id=unidad_id,
                estado=form.estado.data,
                comentarios_revision=safe_string(form.comentarios_revision.data or "", save_enie=True),
            )
            envio.save()
            bitacora = Bitacora(
                modulo=Modulo.query.filter_by(nombre=MODULO).first(),
                usuario=current_user,
                descripcion=safe_message(f"Nuevo Envío {envio.id}"),
                url=url_for("est_entregas_envios.detail", est_entrega_envio_id=envio.id),
            )
            bitacora.save()
            flash(bitacora.descripcion, "success")
            return redirect(bitacora.url)
    return render_template("est_entregas_envios/new.jinja2", form=form)


@est_entregas_envios.route("/est_entregas_envios/edicion/<int:est_entrega_envio_id>", methods=["GET", "POST"])
@permission_required(MODULO, Permiso.MODIFICAR)
def edit(est_entrega_envio_id):
    """Editar Envío administrativo"""
    envio = EstEntregaEnvio.query.get_or_404(est_entrega_envio_id)
    form = EstEntregaEnvioForm()
    if form.validate_on_submit():
        es_valido = True
        entrega_id = form.est_entrega.data
        unidad_id = form.est_unidad.data
        if envio.est_entrega_id != entrega_id or envio.est_unidad_id != unidad_id:
            existente = EstEntregaEnvio.query.filter_by(
                est_entrega_id=entrega_id,
                est_unidad_id=unidad_id,
                estatus="A",
            ).first()
            if existente and existente.id != envio.id:
                es_valido = False
                flash("Ya existe un registro de envío para esta entrega y unidad.", "warning")
        if es_valido:
            envio.est_entrega_id = entrega_id
            envio.est_unidad_id = unidad_id
            envio.estado = form.estado.data
            envio.comentarios_revision = safe_string(form.comentarios_revision.data or "", save_enie=True)
            envio.save()
            bitacora = Bitacora(
                modulo=Modulo.query.filter_by(nombre=MODULO).first(),
                usuario=current_user,
                descripcion=safe_message(f"Editado Envío {envio.id}"),
                url=url_for("est_entregas_envios.detail", est_entrega_envio_id=envio.id),
            )
            bitacora.save()
            flash(bitacora.descripcion, "success")
            return redirect(bitacora.url)
    form.est_entrega.data = envio.est_entrega_id
    form.est_unidad.data = envio.est_unidad_id
    form.estado.data = envio.estado
    form.comentarios_revision.data = envio.comentarios_revision
    return render_template("est_entregas_envios/edit.jinja2", form=form, envio=envio)


@est_entregas_envios.route("/est_entregas_envios/eliminar/<int:est_entrega_envio_id>")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def delete(est_entrega_envio_id):
    """Eliminar Envío"""
    envio = EstEntregaEnvio.query.get_or_404(est_entrega_envio_id)
    if envio.estatus == "A":
        envio.delete()
        bitacora = Bitacora(
            modulo=Modulo.query.filter_by(nombre=MODULO).first(),
            usuario=current_user,
            descripcion=safe_message(f"Eliminado Envío {envio.id}"),
            url=url_for("est_entregas_envios.detail", est_entrega_envio_id=envio.id),
        )
        bitacora.save()
        flash(bitacora.descripcion, "success")
    return redirect(url_for("est_entregas_envios.detail", est_entrega_envio_id=envio.id))


@est_entregas_envios.route("/est_entregas_envios/recuperar/<int:est_entrega_envio_id>")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def recover(est_entrega_envio_id):
    """Recuperar Envío"""
    envio = EstEntregaEnvio.query.get_or_404(est_entrega_envio_id)
    if envio.estatus == "B":
        envio.recover()
        bitacora = Bitacora(
            modulo=Modulo.query.filter_by(nombre=MODULO).first(),
            usuario=current_user,
            descripcion=safe_message(f"Recuperado Envío {envio.id}"),
            url=url_for("est_entregas_envios.detail", est_entrega_envio_id=envio.id),
        )
        bitacora.save()
        flash(bitacora.descripcion, "success")
    return redirect(url_for("est_entregas_envios.detail", est_entrega_envio_id=envio.id))
