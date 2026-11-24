"""
Script para forzar la actualización de navegación en la Base de Datos
"""
from dotenv import load_dotenv
load_dotenv(".env")

from pjecz_hercules_beta_flask.main import app
from pjecz_hercules_beta_flask.blueprints.modulos.models import Modulo

with app.app_context():
    print("=" * 60)
    print("ACTUALIZANDO MODULOS EN BASE DE DATOS...")
    print("=" * 60)

    # 1. Poner en navegación única y exclusivamente a EST REPORTES con nombre 'Estadística'
    rep = Modulo.query.filter_by(nombre="EST REPORTES").first()
    if rep:
        rep.en_navegacion = True
        rep.nombre_corto = "Estadística"
        rep.icono = "mdi mdi-chart-box"
        rep.ruta = "/est_reportes"
        rep.en_plataforma_hercules_beta = True
        rep.save()
        print(f"  [OK] {rep.nombre} -> en_navegacion=True, nombre_corto='{rep.nombre_corto}'")
    else:
        print("  [ERROR] No se encontró el módulo EST REPORTES")

    # 2. Desactivar en_navegacion para TODOS los demás módulos EST
    submodulos = [
        "EST ENTREGAS ENVIOS",
        "EST ENTREGAS",
        "EST UNIDADES",
        "EST CLASES",
        "EST VARIABLES",
        "EST UNIDADES USUARIOS",
        "EST UNIDADES VARIABLES",
        "EST ENTREGAS ENVIOS DATOS",
    ]

    for nom in submodulos:
        mod = Modulo.query.filter_by(nombre=nom).first()
        if mod:
            mod.en_navegacion = False
            mod.en_plataforma_hercules_beta = True
            mod.save()
            print(f"  [OCULTO] {mod.nombre} -> en_navegacion=False")
        else:
            print(f"  [OMITIDO] No existe en BD: {nom}")

    print("=" * 60)
    print("ESTADO ACTUAL EN LA BD DE MODULOS EST_*:")
    for m in Modulo.query.filter(Modulo.nombre.like("EST %")).all():
        print(f"  * {m.nombre:26} | visible={m.en_navegacion} | corto='{m.nombre_corto}' | ruta={m.ruta}")
    print("=" * 60)
    print("¡Listo! Cierra sesión y vuelve a entrar en la web si no se refleja.")
