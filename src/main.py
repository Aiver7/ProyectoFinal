# Este archivo SOLO se encarga de la interacción con el administrador
#   - validaciones.py : revisa que cada dato escrito sea válido.
#   - archivos.py     : lee/escribe los 4 archivos planos y genera el radicado.
#   - reportes.py     : calcula las estadísticas.


import os
import textwrap
from datetime import datetime

import archivos
import reportes
import validaciones as val

ANCHO_PANTALLA = 70
CANCELAR = "0"  # El administrador escribe 0 para cancelar la operación en curso


class OperacionCancelada(Exception):
    """Se lanza cuando el administrador escribe 0 para cancelar lo que estaba haciendo."""


# =============================================================================
# FUNCIONES DE APOYO PARA LA CONSOLA
# =============================================================================

def mostrar_titulo(texto):
    """Imprime un título centrado entre dos líneas de '='."""
    print("\n" + "=" * ANCHO_PANTALLA)
    print(texto.center(ANCHO_PANTALLA))
    print("=" * ANCHO_PANTALLA)


def pausar():
    input("\nPresione Enter para continuar...")


def confirmar(pregunta):
    """Pregunta sí/no y retorna True o False."""
    while True:
        respuesta = input(f"{pregunta} (s/n): ").strip().lower()
        if respuesta in ("s", "si", "sí"):
            return True
        if respuesta in ("n", "no"):
            return False
        print("  ERROR: responda 's' (sí) o 'n' (no).")


def pedir_dato(mensaje, validador):
    """
    Pide un dato escrito y repite la pregunta hasta que pase la validación.
    Retorna el dato sin espacios sobrantes. Si el administrador escribe 0, cancela.
    """
    while True:
        valor = input(f"{mensaje}: ").strip()
        if valor == CANCELAR:
            raise OperacionCancelada()
        es_valido, mensaje_error = validador(valor)
        if es_valido:
            return valor
        print(f"  ERROR: {mensaje_error}")


def elegir_de_lista(titulo, opciones, etiquetas=None):
    """
    Muestra una lista numerada y retorna la opción elegida.
    Como el valor sale de la lista, siempre es uno de los valores permitidos.
    'etiquetas' (opcional) es un diccionario {opcion: texto_a_mostrar}.
    """
    while True:
        print(f"\n{titulo}")
        for numero, opcion in enumerate(opciones, start=1):
            texto = etiquetas[opcion] if etiquetas else opcion
            print(f"  {numero}. {texto}")
        respuesta = input("Seleccione una opción: ").strip()
        if respuesta == CANCELAR:
            raise OperacionCancelada()
        try:
            numero_elegido = int(respuesta)
        except ValueError:
            numero_elegido = -1
        if 1 <= numero_elegido <= len(opciones):
            return opciones[numero_elegido - 1]
        print(f"  ERROR: escriba un número entre 1 y {len(opciones)}.")


def pedir_fecha_radicacion():
    """Pide la fecha de radicación (Enter = ahora). Retorna un objeto datetime."""
    while True:
        texto = input(
            "Fecha de radicación [Enter = ahora, o AAAA-MM-DD / AAAA-MM-DD HH:MM:SS]: "
        ).strip()
        if texto == CANCELAR:
            raise OperacionCancelada()
        if texto == "":
            return datetime.now().replace(microsecond=0)
        es_valida, resultado = val.validar_fecha_radicacion(texto)
        if es_valida:
            return resultado
        print(f"  ERROR: {resultado}")


def pedir_tipo_y_id():
    """Pide el tipo de solicitud y el ID para identificar una PQRS. Retorna (tipo, id_entero)."""
    tipo = elegir_de_lista("Tipo de solicitud:", val.TIPOS_SOLICITUD)
    texto_id = pedir_dato("ID de la PQRS", val.validar_id)
    return tipo, int(texto_id)


def ruta_relativa(ruta):
    """Muestra la ruta del archivo relativa a la carpeta del proyecto (más fácil de leer)."""
    return os.path.relpath(ruta, archivos.CARPETA_BASE)


# =============================================================================
# 1. REGISTRAR PQRS
# =============================================================================

def registrar_pqrs():
    mostrar_titulo("REGISTRAR PQRS")
    print("Escriba 0 en cualquier momento para cancelar el registro.")

    # --- Datos del solicitante ---
    print("\n--- DATOS DEL SOLICITANTE ---")
    nombre = pedir_dato("Nombre completo", val.validar_nombre_completo)

    etiquetas_documento = {codigo: f"{codigo} - {nombre_doc}"
                           for codigo, nombre_doc in val.TIPOS_DOCUMENTO.items()}
    tipo_documento = elegir_de_lista("Tipo de documento:", list(val.TIPOS_DOCUMENTO),
                                     etiquetas_documento)
    numero_documento = pedir_dato("Número de documento (solo dígitos)",
                                  val.validar_numero_documento)

    tipo_telefono = elegir_de_lista("Tipo de teléfono:", val.TIPOS_TELEFONO)
    telefono = pedir_dato("Teléfono de contacto (10 dígitos)", val.validar_telefono_contacto)
    correo = pedir_dato("Correo electrónico", val.validar_correo_electronico)
    direccion = pedir_dato("Dirección (opcional, Enter para omitir)", val.validar_direccion)

    # --- Información de la PQRS ---
    print("\n--- INFORMACIÓN DE LA PQRS ---")
    tipo_solicitud = elegir_de_lista("Tipo de solicitud:", val.TIPOS_SOLICITUD)
    fecha_radicacion = pedir_fecha_radicacion()
    canal = elegir_de_lista("Canal de recepción:", val.CANALES_RECEPCION)
    asunto = pedir_dato("Asunto o título (5 a 150 caracteres)", val.validar_asunto_titulo)
    descripcion = pedir_dato("Descripción detallada (mínimo 20 caracteres)",
                             val.validar_descripcion_detallada)

    # --- Información relacionada ---
    print("\n--- INFORMACIÓN RELACIONADA ---")
    tipo_mascota = elegir_de_lista("Tipo de mascota:", val.TIPOS_MASCOTA)
    campus = elegir_de_lista("Campus relacionado:", val.CAMPUS_PERMITIDOS)

    # --- Gestión de tiempos: fecha máxima = fecha de radicación + 30 días calendario ---
    fecha_maxima = val.calcular_fecha_maxima_respuesta(fecha_radicacion)

    print("\n--- RESUMEN DEL REGISTRO ---")
    print(f"  Tipo de solicitud     : {tipo_solicitud}")
    print(f"  Solicitante           : {nombre} ({tipo_documento} {numero_documento})")
    print(f"  Asunto                : {asunto}")
    print(f"  Fecha de radicación   : {fecha_radicacion.strftime(val.FORMATO_FECHA_HORA)}")
    print(f"  Fecha máx. respuesta  : {fecha_maxima.strftime(val.FORMATO_FECHA_HORA)}")
    if not confirmar("\n¿Desea guardar esta PQRS?"):
        raise OperacionCancelada()

    datos = {
        "nombre_completo": nombre,
        "tipo_documento": tipo_documento,
        "numero_documento": numero_documento,
        "tipo_telefono": tipo_telefono,
        "telefono_contacto": telefono,
        "correo_electronico": correo,
        "direccion": direccion,
        "tipo_solicitud": tipo_solicitud,
        "fecha_radicacion": fecha_radicacion.strftime(val.FORMATO_FECHA_HORA),
        "canal_recepcion": canal,
        "asunto_titulo": asunto,
        "descripcion_detallada": descripcion,
        "tipo_mascota": tipo_mascota,
        "campus_relacionado": campus,
        "fecha_maxima_respuesta": fecha_maxima.strftime(val.FORMATO_FECHA_HORA),
    }

    # archivos.guardar_pqrs asigna el ID consecutivo, el estado "Registrada" y guarda el registro
    registro = archivos.guardar_pqrs(datos)
    ruta, texto_radicado = archivos.exportar_radicado_txt(registro)

    print(f"\nPQRS registrada con éxito. ID asignado: {registro['id']:04d} ({tipo_solicitud}).\n")
    print(texto_radicado)
    print(f"\nComprobante guardado en: {ruta_relativa(ruta)}")


# =============================================================================
# 2. CONSULTAR PQRS
# =============================================================================

def mostrar_detalle(registro):
    """Muestra una PQRS con el formato del radicado + datos que el radicado no incluye."""
    print(archivos.construir_texto_radicado(registro))
    if registro["estado_peticion"] == "Solucionada" and registro["fecha_solucion"]:
        print(f"Fecha de solución: {registro['fecha_solucion']}")
    print("\nDescripción detallada (no se incluye en el radicado):")
    print(textwrap.fill(registro["descripcion_detallada"], width=100,
                        initial_indent="  ", subsequent_indent="  "))


def imprimir_tabla(registros):
    """Imprime una lista de PQRS en forma de tabla."""
    print(f"\n{'Tipo':<11}{'ID':>5}  {'Estado':<12}{'Radicación':<12}{'Vence':<12}"
          f"{'Días rest.':>10}  Asunto")
    print("-" * 110)
    for reg in registros:
        if reg["estado_peticion"] == "Solucionada":
            dias_texto = "-"
        else:
            dias = reportes.calcular_dias_restantes(reg)
            if dias is None:
                dias_texto = "?"
            elif dias < 0:
                dias_texto = "VENCIDA"
            else:
                dias_texto = str(dias)
        asunto = reg["asunto_titulo"]
        if len(asunto) > 40:
            asunto = asunto[:37] + "..."
        print(f"{reg['tipo_solicitud']:<11}{reg['id']:>5}  {reg['estado_peticion']:<12}"
              f"{reg['fecha_radicacion'][:10]:<12}{reg['fecha_maxima_respuesta'][:10]:<12}"
              f"{dias_texto:>10}  {asunto}")
    print(f"\nTotal: {len(registros)} PQRS.")


def consultar_una_pqrs():
    tipo, id_buscado = pedir_tipo_y_id()
    registro = archivos.buscar_pqrs(tipo, id_buscado)
    if registro is None:
        print(f"\nNo se encontró ningún registro de tipo '{tipo}' con ID {id_buscado}.")
        return
    print()
    mostrar_detalle(registro)
    if confirmar("\n¿Desea guardar este comprobante en TXT con el estado actual?"):
        ruta, _ = archivos.exportar_radicado_txt(registro)
        print(f"Comprobante guardado en: {ruta_relativa(ruta)}")


def listar_pqrs_activas():
    """Lista las PQRS que aún no están solucionadas, las más urgentes primero."""
    activas = [r for r in archivos.leer_todos_los_registros()
               if r["estado_peticion"] != "Solucionada"]
    if not activas:
        print("\nNo hay PQRS activas en este momento.")
        return

    def urgencia(reg):
        dias = reportes.calcular_dias_restantes(reg)
        return (dias if dias is not None else 10 ** 6, reg["tipo_solicitud"], reg["id"])

    activas.sort(key=urgencia)
    imprimir_tabla(activas)


def listar_pqrs_por_tipo():
    tipo = elegir_de_lista("¿De qué tipo de solicitud desea ver los registros?",
                           val.TIPOS_SOLICITUD)
    registros = archivos.leer_registros_por_tipo(tipo)
    if not registros:
        print(f"\nTodavía no hay registros de tipo '{tipo}'.")
        return
    imprimir_tabla(registros)


def menu_consultar():
    while True:
        mostrar_titulo("CONSULTAR PQRS")
        print("  1. Consultar una PQRS por tipo e ID")
        print("  2. Listar las PQRS activas (Registrada / En proceso)")
        print("  3. Listar todas las PQRS de un tipo")
        print("  0. Volver al menú principal")
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            ejecutar(consultar_una_pqrs)
        elif opcion == "2":
            ejecutar(listar_pqrs_activas)
        elif opcion == "3":
            ejecutar(listar_pqrs_por_tipo)
        elif opcion == "0":
            return
        else:
            print("  ERROR: opción no válida. Escriba 1, 2, 3 o 0.")


# =============================================================================
# 3. REGISTRAR CAMBIO EN PQRS (cambio de estado)
# =============================================================================

def cambiar_estado_pqrs():
    mostrar_titulo("REGISTRAR CAMBIO DE ESTADO")
    print("Escriba 0 en cualquier momento para cancelar.")
    tipo, id_buscado = pedir_tipo_y_id()

    registro = archivos.buscar_pqrs(tipo, id_buscado)
    if registro is None:
        print(f"\nNo se encontró ningún registro de tipo '{tipo}' con ID {id_buscado}.")
        return

    estado_actual = registro["estado_peticion"]
    print(f"\n{tipo} #{registro['id']:04d} - {registro['asunto_titulo']}")
    print(f"Estado actual: {estado_actual}")
    if estado_actual == "Solucionada":
        print("Esta PQRS ya está 'Solucionada' y no admite más cambios.")
        return

    nuevo_estado = elegir_de_lista("Seleccione el nuevo estado:", val.ESTADOS_PERMITIDOS)

    # El flujo es estricto: Registrada -> En proceso -> Solucionada (sin saltos ni retrocesos)
    es_valido, mensaje_error = val.validar_cambio_estado(estado_actual, nuevo_estado)
    if not es_valido:
        print(f"\nERROR: {mensaje_error}")
        return

    if not confirmar(f"\n¿Confirma el cambio de '{estado_actual}' a '{nuevo_estado}'?"):
        raise OperacionCancelada()

    actualizado = archivos.actualizar_estado_pqrs(tipo, id_buscado, nuevo_estado)
    print(f"\nEstado actualizado: {estado_actual} -> {actualizado['estado_peticion']}")
    if nuevo_estado == "Solucionada":
        print(f"Fecha de solución registrada: {actualizado['fecha_solucion']}")


# =============================================================================
# 4. ESTADÍSTICAS
# =============================================================================

def mostrar_estadisticas():
    ruta, texto = reportes.exportar_reporte_estadisticas()
    print()
    print(texto)
    print(f"\nReporte guardado en: {ruta_relativa(ruta)}")


# =============================================================================
# MENÚ PRINCIPAL
# =============================================================================

def ejecutar(accion, con_pausa=True):
    """Ejecuta una opción del menú; si el administrador cancela, lo informa sin cerrar el programa."""
    try:
        accion()
    except OperacionCancelada:
        print("\nOperación cancelada. No se modificó ningún registro.")
    if con_pausa:
        pausar()


def mostrar_menu_principal():
    mostrar_titulo("BIENVENIDO A HUELLAS AL DÍA")
    print("Gestión de PQRS para la atención de perros y gatos".center(ANCHO_PANTALLA))
    print("-" * ANCHO_PANTALLA)
    print("  1. Registrar PQRS")
    print("  2. Consultar PQRS")
    print("  3. Registrar cambio en PQRS")
    print("  4. Estadísticas")
    print("  5. Salir")
    print("-" * ANCHO_PANTALLA)


def main():
    archivos.inicializar_archivos()
    try:
        while True:
            mostrar_menu_principal()
            opcion = input("Seleccione una opción (1-5): ").strip()

            if opcion == "1":
                ejecutar(registrar_pqrs)
            elif opcion == "2":
                ejecutar(menu_consultar, con_pausa=False)
            elif opcion == "3":
                ejecutar(cambiar_estado_pqrs)
            elif opcion == "4":
                ejecutar(mostrar_estadisticas)
            elif opcion == "5":
                break
            else:
                print("  ERROR: opción no válida. Escriba un número del 1 al 5.")
    except (KeyboardInterrupt, EOFError):
        print()  # Ctrl+C / Ctrl+D: se cierra de forma ordenada
    print("\nGracias por usar Huellas al Día. ¡Hasta pronto!")


if __name__ == "__main__":
    main()
