"""
Script para configurar el módulo de Estadística.
Ejecutar desde la raíz del proyecto con el .venv activo:
  python setup_estadistica.py
"""
from dotenv import load_dotenv
load_dotenv(".env")

from pjecz_hercules_beta_flask.main import app
from pjecz_hercules_beta_flask.config.extensions import database
from pjecz_hercules_beta_flask.blueprints.modulos.models import Modulo
from pjecz_hercules_beta_flask.blueprints.permisos.models import Permiso
from pjecz_hercules_beta_flask.blueprints.roles.models import Rol

MODULOS_EST = [
    dict(nombre="EST REPORTES",              nombre_corto="Estadística",              icono="mdi mdi-chart-box",                  ruta="/est_reportes",                     en_navegacion=True),
    dict(nombre="EST ENTREGAS ENVIOS",       nombre_corto="Mis Entregas Est.",         icono="mdi mdi-file-document-edit-outline", ruta="/est_entregas_envios/mis_entregas", en_navegacion=False),
    dict(nombre="EST ENTREGAS",              nombre_corto="Periodos Estadística",      icono="mdi mdi-calendar-check",             ruta="/est_entregas",                     en_navegacion=False),
    dict(nombre="EST UNIDADES",              nombre_corto="Unidades Estadística",      icono="mdi mdi-office-building",            ruta="/est_unidades",                     en_navegacion=False),
    dict(nombre="EST CLASES",                nombre_corto="Clases Estadística",        icono="mdi mdi-shape",                      ruta="/est_clases",                       en_navegacion=False),
    dict(nombre="EST VARIABLES",             nombre_corto="Variables Estadística",     icono="mdi mdi-variable",                   ruta="/est_variables",                    en_navegacion=False),
    dict(nombre="EST UNIDADES USUARIOS",     nombre_corto="Usuarios de Unidades",      icono="mdi mdi-account-multiple",           ruta="/est_unidades_usuarios",            en_navegacion=False),
    dict(nombre="EST UNIDADES VARIABLES",    nombre_corto="Variables por Unidad",      icono="mdi mdi-format-list-checks",         ruta="/est_unidades_variables",           en_navegacion=False),
    dict(nombre="EST ENTREGAS ENVIOS DATOS", nombre_corto="Datos de Estadística",      icono="mdi mdi-numeric",                    ruta="/est_entregas_envios_datos",        en_navegacion=False),
]

with app.app_context():
    print("=" * 50)
    print("PASO 1: Creando tablas en la base de datos...")
    print("=" * 50)
    from sqlalchemy import inspect as sa_inspect
    insp = sa_inspect(database.engine)
    antes = set(insp.get_table_names())
    database.create_all()
    insp2 = sa_inspect(database.engine)
    despues = set(insp2.get_table_names())
    nuevas = sorted(despues - antes)
    if nuevas:
        for t in nuevas:
            print(f"  + Tabla creada: {t}")
    else:
        print("  (todas las tablas ya existían)")

    print()
    print("=" * 50)
    print("PASO 2: Configurando módulos de Estadística en la BD...")
    print("=" * 50)
    for m in MODULOS_EST:
        mod = Modulo.query.filter_by(nombre=m["nombre"]).first()
        if mod:
            # Actualizar visibilidad y datos
            mod.en_navegacion = m["en_navegacion"]
            mod.nombre_corto = m["nombre_corto"]
            mod.icono = m["icono"]
            mod.ruta = m["ruta"]
            mod.en_plataforma_hercules_beta = True
            mod.save()
            print(f"  ~ Actualizado: {m['nombre']} (en_navegacion={m['en_navegacion']})")
        else:
            Modulo(
                nombre=m["nombre"],
                nombre_corto=m["nombre_corto"],
                icono=m["icono"],
                ruta=m["ruta"],
                en_navegacion=m["en_navegacion"],
                en_plataforma_carina=False,
                en_plataforma_hercules=False,
                en_plataforma_hercules_beta=True,
                en_plataforma_web=False,
                en_portal_notarias=False,
            ).save()
            print(f"  + Insertado: {m['nombre']} (en_navegacion={m['en_navegacion']})")

    print()
    print("=" * 50)
    print("PASO 3: Dando permisos al rol ADMINISTRADOR...")
    print("=" * 50)
    rol = Rol.query.filter_by(nombre="ADMINISTRADOR").first()
    if not rol:
        print("  ERROR: No se encontró el rol ADMINISTRADOR")
        print("  Roles disponibles:", [r.nombre for r in Rol.query.all()])
    else:
        for m in MODULOS_EST:
            modulo = Modulo.query.filter_by(nombre=m["nombre"]).first()
            if not modulo:
                print(f"  ERROR: Módulo no encontrado: {m['nombre']}")
                continue
            existe = Permiso.query.filter_by(rol_id=rol.id, modulo_id=modulo.id).first()
            if existe:
                print(f"  ~ Ya tiene permiso: {m['nombre']}")
                continue
            Permiso(
                rol=rol,
                modulo=modulo,
                nivel=4,
                nombre=f"{rol.nombre} puede ADMINISTRAR en {m['nombre']}",
            ).save()
            print(f"  + Permiso creado: {m['nombre']}")

    print()
    print("=" * 50)
    print("¡TODO LISTO! Ahora puedes arrancar Flask:")
    print("  source .bashrc && arrancar")
    print("=" * 50)
