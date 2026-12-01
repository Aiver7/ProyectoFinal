# Módulo de gestión de archivos planos y generación de radicados ASCII (120 caracteres)

import os
import textwrap
from datetime import datetime
from validaciones import FORMATO_FECHA_HORA

# =============================================================================
# CONFIGURACIÓN DE RUTAS Y ESTRUCTURA DE DATOS
# =============================================================================

# Detecta la raíz del proyecto para ubicar siempre la carpeta data/
CARPETA_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA_DATA = os.path.join(CARPETA_BASE, "data")
CARPETA_RADICADOS = os.path.join(CARPETA_DATA, "radicados")

ARCHIVOS_POR_TIPO = {
    "Petición": "Peticion.txt",
    "Queja": "Queja.txt",
    "Reclamo": "Reclamo.txt",
    "Sugerencia": "Sugerencia.txt"
}

# Separador seguro para archivos planos
SEPARADOR = "|"

# Los 17 campos recomendados + fecha_solucion (para calcular el promedio de días de respuesta)
CAMPOS = [
    "id",
    "nombre_completo",
    "tipo_documento",
    "numero_documento",
    "tipo_telefono",
    "telefono_contacto",
    "correo_electronico",
    "direccion",
    "tipo_solicitud",
    "fecha_radicacion",
    "canal_recepcion",
    "asunto_titulo",
    "descripcion_detallada",
    "tipo_mascota",
    "campus_relacionado",
    "fecha_maxima_respuesta",
    "estado_peticion",
    "fecha_solucion"
]

ANCHO_RADICADO = 120


# =============================================================================
# FUNCIONES AUXILIARES DE ARCHIVOS
# =============================================================================

def inicializar_archivos():
    """Crea la carpeta data/ y los 4 archivos planos con su encabezado si no existen."""
    os.makedirs(CARPETA_DATA, exist_ok=True)
    os.makedirs(CARPETA_RADICADOS, exist_ok=True)

    encabezado = SEPARADOR.join(CAMPOS) + "\n"
    for nombre_archivo in ARCHIVOS_POR_TIPO.values():
        ruta = os.path.join(CARPETA_DATA, nombre_archivo)
        # Se escribe el encabezado si el archivo no existe O si existe pero está vacío
        # (por ejemplo, un .txt vacío descargado de GitHub). Sin esto, el primer
        # registro quedaría en la línea 1 y se confundiría con el encabezado.
        if not os.path.exists(ruta) or os.path.getsize(ruta) == 0:
            with open(ruta, "w", encoding="utf-8") as archivo:
                archivo.write(encabezado)


def obtener_ruta_archivo(tipo_solicitud):
    """Retorna la ruta completa del archivo plano correspondiente al tipo de PQRS."""
    nombre_archivo = ARCHIVOS_POR_TIPO[tipo_solicitud]
    return os.path.join(CARPETA_DATA, nombre_archivo)


def _limpiar_campo(valor):
    """Evita que saltos de línea o el separador '|' dañen la estructura del archivo plano."""
    return str(valor).replace("\n", " ").replace("\r", " ").replace(SEPARADOR, "/").strip()


# =============================================================================
# LECTURA, ESCRITURA Y ACTUALIZACIÓN DE REGISTROS
# =============================================================================

def leer_registros_por_tipo(tipo_solicitud):
    """Lee todos los registros de un archivo plano y los retorna como una lista de diccionarios."""
    inicializar_archivos()
    ruta = obtener_ruta_archivo(tipo_solicitud)
    registros = []

    with open(ruta, "r", encoding="utf-8") as archivo:
        lineas = archivo.readlines()

    for linea in lineas:
        linea_limpia = linea.strip("\r\n")
        if not linea_limpia:
            continue
        valores = linea_limpia.split(SEPARADOR)

        # Se omite el encabezado (su primer campo es el texto "id") y cualquier
        # línea dañada cuyo ID no sea un número entero, para que el programa no se caiga.
        if not valores[0].strip().isdigit():
            continue

        # Compatibilidad si algún registro antiguo no trae fecha_solucion
        while len(valores) < len(CAMPOS):
            valores.append("")

        registro = {}
        for i in range(len(CAMPOS)):
            registro[CAMPOS[i]] = valores[i]
        registro["id"] = int(registro["id"])
        registros.append(registro)

    return registros


def leer_todos_los_registros():
    """Retorna una lista combinada con todos los registros de los 4 archivos planos."""
    todos = []
    for tipo in ARCHIVOS_POR_TIPO:
        todos.extend(leer_registros_por_tipo(tipo))
    return todos


def obtener_siguiente_id(tipo_solicitud):
    """
    Calcula el siguiente ID entero auto-incremental independiente para el archivo
    correspondiente, comenzando en 1.
    """
    registros = leer_registros_por_tipo(tipo_solicitud)
    if not registros:
        return 1
    ultimo_id = max(r["id"] for r in registros)
    return ultimo_id + 1


def guardar_pqrs(datos_pqrs):
    """
    Asigna el ID consecutivo correspondiente al tipo de solicitud,
    guarda el registro al final del archivo plano y retorna el diccionario guardado.
    """
    inicializar_archivos()
    tipo = datos_pqrs["tipo_solicitud"]
    nuevo_id = obtener_siguiente_id(tipo)

    registro = dict(datos_pqrs)
    registro["id"] = nuevo_id
    registro["estado_peticion"] = "Registrada"
    registro["fecha_solucion"] = ""

    # Se limpian los campos ANTES de guardar para que lo que se retorna (y se imprime
    # en el radicado) sea exactamente lo que quedó almacenado en el archivo plano.
    for campo in CAMPOS:
        if campo != "id":
            registro[campo] = _limpiar_campo(registro.get(campo, ""))

    linea = SEPARADOR.join(str(registro.get(campo, "")) for campo in CAMPOS) + "\n"
    ruta = obtener_ruta_archivo(tipo)

    with open(ruta, "a", encoding="utf-8") as archivo:
        archivo.write(linea)

    return registro


def buscar_pqrs(tipo_solicitud, id_buscar):
    """Busca una PQRS específica por tipo de solicitud e ID. Retorna el diccionario o None."""
    registros = leer_registros_por_tipo(tipo_solicitud)
    for registro in registros:
        if registro["id"] == id_buscar:
            return registro
    return None


def actualizar_estado_pqrs(tipo_solicitud, id_buscar, nuevo_estado):
    """
    Actualiza el estado de una PQRS en su archivo plano correspondiente.
    Si pasa a 'Solucionada', guarda automáticamente la fecha/hora actual en fecha_solucion.
    Retorna el registro actualizado o None si no se encontró.
    """
    registros = leer_registros_por_tipo(tipo_solicitud)
    actualizado = None

    for registro in registros:
        if registro["id"] == id_buscar:
            registro["estado_peticion"] = nuevo_estado
            if nuevo_estado == "Solucionada":
                registro["fecha_solucion"] = datetime.now().strftime(FORMATO_FECHA_HORA)
            actualizado = registro
            break

    if actualizado is None:
        return None

    # Reescribe el archivo conservando el encabezado y todos los registros.
    # Se escribe primero en un archivo temporal y luego se reemplaza el original:
    # así, si el programa se cierra a mitad de la escritura, no se pierden los datos.
    ruta = obtener_ruta_archivo(tipo_solicitud)
    ruta_temporal = ruta + ".tmp"
    with open(ruta_temporal, "w", encoding="utf-8") as archivo:
        archivo.write(SEPARADOR.join(CAMPOS) + "\n")
        for reg in registros:
            linea = SEPARADOR.join(_limpiar_campo(reg.get(campo, "")) for campo in CAMPOS) + "\n"
            archivo.write(linea)
    os.replace(ruta_temporal, ruta)

    return actualizado


# =============================================================================
# GENERACIÓN DE COMPROBANTE / RADICADO ASCII (120 CARACTERES EXACTOS)
# =============================================================================

def _linea_borde(caracter="-"):
    """Retorna una línea de borde de exactamente 120 caracteres: +---...---+"""
    return "+" + (caracter * (ANCHO_RADICADO - 2)) + "+"


def _linea_centrada(texto):
    """Retorna una línea centrada dentro del marco ASCII de exactamente 120 caracteres."""
    ancho_interno = ANCHO_RADICADO - 2
    texto_ajustado = str(texto)[:ancho_interno]
    return "|" + texto_ajustado.center(ancho_interno) + "|"


def _linea_izquierda(etiqueta, valor):
    """
    Retorna una o más líneas alineadas a la izquierda dentro del marco de 120 caracteres.
    Si el texto es largo (como el asunto o un correo extenso), lo divide en varias líneas
    SIN perder información y sin romper el ancho de 120 caracteres.
    """
    ancho_interno = ANCHO_RADICADO - 4  # 2 bordes '|' + 2 espacios de margen interno
    prefijo = f"{etiqueta}: "
    sangria = " " * len(prefijo)

    # textwrap parte el texto en líneas de máximo 'ancho_interno' caracteres.
    # break_long_words=True corta una palabra gigante (ej. un correo de 254 caracteres)
    # en lugar de truncarla, así nunca se pierden datos.
    partes = textwrap.wrap(
        str(valor),
        width=ancho_interno,
        initial_indent=prefijo,
        subsequent_indent=sangria,
        break_long_words=True,
        break_on_hyphens=False,
    )
    if not partes:  # valor vacío: se muestra solo la etiqueta
        partes = [prefijo.rstrip()]

    return [f"| {parte.ljust(ancho_interno)} |" for parte in partes]


def construir_texto_radicado(registro):
    """
    Construye el comprobante de radicación en formato ASCII de 120 caracteres exactos.
    - Excluye la descripción detallada.
    - Muestra 'N/A' si la dirección está vacía.
    - Se reutiliza tanto al imprimir radicado como al consultar el estado de una PQRS.
    """
    direccion_mostrar = registro["direccion"].strip() if registro["direccion"].strip() else "N/A"
    id_formateado = f"{int(registro['id']):04d}"
    documento_completo = f"{registro['tipo_documento']} {registro['numero_documento']}"
    telefono_completo = f"{registro['telefono_contacto']} ({registro['tipo_telefono']})"

    lineas = [
        _linea_borde("="),
        _linea_centrada("HUELLAS AL DÍA - GESTOR DE PQRS (UDEA)"),
        _linea_centrada("COMPROBANTE OFICIAL DE RADICACIÓN PQRS"),
        _linea_borde("="),
        _linea_centrada("DATOS DEL RADICADO"),
        _linea_borde("-"),
    ]
    lineas.extend(_linea_izquierda("ID de Registro", id_formateado))
    lineas.extend(_linea_izquierda("Fecha/Hora de Radicación", registro["fecha_radicacion"]))
    lineas.extend(_linea_izquierda("Estado Actual", registro["estado_peticion"]))
    lineas.extend(_linea_izquierda("Fecha Máxima de Respuesta", registro["fecha_maxima_respuesta"]))

    lineas.extend([
        _linea_borde("-"),
        _linea_centrada("DATOS DEL SOLICITANTE"),
        _linea_borde("-"),
    ])
    lineas.extend(_linea_izquierda("Nombre Completo", registro["nombre_completo"]))
    lineas.extend(_linea_izquierda("Documento", documento_completo))
    lineas.extend(_linea_izquierda("Teléfono de Contacto", telefono_completo))
    lineas.extend(_linea_izquierda("Correo Electrónico", registro["correo_electronico"]))
    lineas.extend(_linea_izquierda("Dirección", direccion_mostrar))

    lineas.extend([
        _linea_borde("-"),
        _linea_centrada("CLASIFICACIÓN Y RESUMEN"),
        _linea_borde("-"),
    ])
    lineas.extend(_linea_izquierda("Tipo de Solicitud", registro["tipo_solicitud"]))
    lineas.extend(_linea_izquierda("Canal de Recepción", registro["canal_recepcion"]))
    lineas.extend(_linea_izquierda("Tipo de Mascota", registro["tipo_mascota"]))
    lineas.extend(_linea_izquierda("Campus Relacionado", registro["campus_relacionado"]))
    lineas.extend(_linea_izquierda("Asunto / Título", registro["asunto_titulo"]))

    lineas.extend([
        _linea_borde("="),
        _linea_centrada("Documento generado automáticamente por Huellas al Día - Plazo máximo de respuesta: 30 días calendario"),
        _linea_borde("="),
    ])

    return "\n".join(lineas)


def exportar_radicado_txt(registro):
    """
    Genera y guarda el archivo TXT del radicado dentro de data/radicados/
    y retorna la ruta del archivo creado junto con el texto generado.
    """
    inicializar_archivos()
    texto = construir_texto_radicado(registro)
    tipo_limpio = registro["tipo_solicitud"].replace("ó", "o")
    nombre_archivo = f"Radicado_{tipo_limpio}_{int(registro['id']):04d}.txt"
    ruta_salida = os.path.join(CARPETA_RADICADOS, nombre_archivo)

    with open(ruta_salida, "w", encoding="utf-8") as archivo:
        archivo.write(texto + "\n")

    return ruta_salida, texto