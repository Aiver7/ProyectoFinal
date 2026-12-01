# Módulo de validaciones para el Gestor de PQRS - Huellas al Día

from datetime import datetime, timedelta

# =============================================================================
# CONSTANTES DE VALORES PERMITIDOS (reutilizables desde main.py)
# =============================================================================

TIPOS_DOCUMENTO = {
    "CC": "Cédula de ciudadanía",
    "TI": "Tarjeta de identidad",
    "CE": "Cédula de extranjería",
    "PP": "Pasaporte",
    "NIT": "NIT"
}

TIPOS_TELEFONO = [
    "Celular",
    "Fijo",
    "Corporativo",
    "Otro"
]

TIPOS_SOLICITUD = [
    "Petición",
    "Queja",
    "Reclamo",
    "Sugerencia"
]

CANALES_RECEPCION = [
    "Presencial",
    "Correo electrónico",
    "Página web",
    "Teléfono",
    "Redes sociales",
    "Otro"
]

TIPOS_MASCOTA = [
    "Perro",
    "Gato"
]

CAMPUS_PERMITIDOS = [
    "Campus Medellín - Ciudad Universitaria",
    "Campus Medellín - Ciudadela Robledo",
    "Campus en el Área de la salud",
    "Campus Medellín - Sede de Posgrado",
    "Campus Medellín - Edificio San Ignacio",
    "Campus Medellín - Antigua Escuela de Derecho",
    "Campus Medellín - Edificio Antioquia",
    "Campus Medellín - Casas Patrimoniales",
    "Campus Medellín - Edificio de Extensión"
]

ESTADOS_PERMITIDOS = [
    "Registrada",
    "En proceso",
    "Solucionada"
]

FORMATO_FECHA_HORA = "%Y-%m-%d %H:%M:%S"
FORMATO_FECHA_SOLA = "%Y-%m-%d"

# Conjuntos de caracteres permitidos
LETRAS_ESPANOL = (
    "abcdefghijklmnopqrstuvwxyz"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "áéíóúÁÉÍÓÚñÑüÜ"
)
DIGITOS = "0123456789"


# =============================================================================
# VALIDACIONES DE DATOS DEL SOLICITANTE
# =============================================================================

def validar_nombre_completo(nombre):
    """
    Valida el nombre completo:
    - Obligatorio, entre 3 y 100 caracteres.
    - Solo letras (con tildes y ñ), espacios, apóstrofes (') y guiones (-).
    - No permite números ni otros caracteres especiales.
    """
    texto = nombre.strip()
    if len(texto) < 3 or len(texto) > 100:
        return False, "El nombre completo debe tener entre 3 y 100 caracteres."

    caracteres_validos = LETRAS_ESPANOL + " '-"
    tiene_letra = False

    for caracter in texto:
        if caracter not in caracteres_validos:
            return False, f"El nombre contiene un carácter no permitido: '{caracter}'."
        if caracter in LETRAS_ESPANOL:
            tiene_letra = True

    if not tiene_letra:
        return False, "El nombre completo debe contener al menos una letra."

    return True, ""


def validar_tipo_documento(tipo_doc):
    """Valida que el tipo de documento sea CC, TI, CE, PP o NIT."""
    codigo = tipo_doc.strip().upper()
    if codigo not in TIPOS_DOCUMENTO:
        return False, "Tipo de documento inválido. Valores permitidos: CC, TI, CE, PP, NIT."
    return True, ""


def validar_numero_documento(numero):
    """
    Valida el número de documento:
    - Obligatorio, entre 3 y 15 dígitos numéricos.
    """
    texto = numero.strip()
    if len(texto) < 3 or len(texto) > 15:
        return False, "El número de documento debe tener entre 3 y 15 dígitos."

    for caracter in texto:
        if caracter not in DIGITOS:
            return False, "El número de documento solo puede contener dígitos (sin letras ni símbolos)."

    return True, ""


def validar_tipo_telefono(tipo_tel):
    """Valida que el tipo de teléfono esté en la lista permitida."""
    if tipo_tel.strip() not in TIPOS_TELEFONO:
        return False, f"Tipo de teléfono inválido. Opciones: {', '.join(TIPOS_TELEFONO)}."
    return True, ""


def validar_telefono_contacto(telefono):
    """
    Valida el teléfono de contacto:
    - Obligatorio, exactamente 10 dígitos numéricos.
    """
    texto = telefono.strip()
    if len(texto) != 10:
        return False, "El teléfono de contacto debe tener exactamente 10 dígitos."

    for caracter in texto:
        if caracter not in DIGITOS:
            return False, "El teléfono de contacto solo puede contener números."

    return True, ""


def validar_correo_electronico(correo):
    """
    Valida el correo electrónico:
    - Obligatorio, máximo 254 caracteres.
    - Un único '@', sin espacios y con dominio válido (al menos un punto).
    """
    texto = correo.strip()
    if len(texto) == 0:
        return False, "El correo electrónico es obligatorio."
    if len(texto) > 254:
        return False, "El correo electrónico no puede superar los 254 caracteres."
    if " " in texto:
        return False, "El correo electrónico no puede contener espacios."
    if texto.count("@") != 1:
        return False, "El correo electrónico debe contener exactamente un símbolo '@'."

    usuario, dominio = texto.split("@")

    if len(usuario) == 0 or len(dominio) == 0:
        return False, "El correo debe tener texto antes y después del '@'."
    if "." not in dominio:
        return False, "El dominio del correo debe incluir al menos un punto (ej: dominio.com)."
    if dominio.startswith(".") or dominio.endswith(".") or ".." in dominio:
        return False, "El formato del dominio no es válido."

    extension = dominio.split(".")[-1]
    if len(extension) < 2:
        return False, "La extensión del dominio debe tener al menos 2 caracteres (ej: .com, .co)."

    return True, ""


def validar_direccion(direccion):
    """
    Valida la dirección:
    - Campo opcional (si está vacío es válido).
    - Si se ingresa: entre 5 y 200 caracteres.
    - Permite letras, números, espacios y caracteres comunes (#, -, ,, /).
    """
    texto = direccion.strip()
    if texto == "":
        return True, ""

    if len(texto) < 5 or len(texto) > 200:
        return False, "Si ingresa una dirección, debe tener entre 5 y 200 caracteres."

    caracteres_validos = LETRAS_ESPANOL + DIGITOS + " #-,/."
    for caracter in texto:
        if caracter not in caracteres_validos:
            return False, f"La dirección contiene un carácter no permitido: '{caracter}'."

    return True, ""


# =============================================================================
# VALIDACIONES DE INFORMACIÓN DE LA PQRS
# =============================================================================

def validar_tipo_solicitud(tipo):
    """Valida que el tipo de solicitud sea Petición, Queja, Reclamo o Sugerencia."""
    if tipo.strip() not in TIPOS_SOLICITUD:
        return False, f"Tipo de solicitud inválido. Opciones: {', '.join(TIPOS_SOLICITUD)}."
    return True, ""


def validar_fecha_radicacion(fecha_texto):
    """
    Valida la fecha de radicación usando datetime:
    - Acepta formato 'YYYY-MM-DD HH:MM:SS' o 'YYYY-MM-DD'.
    - No puede ser una fecha futura.
    Retorna (True, objeto_datetime) si es válida, o (False, mensaje_error) si falla.
    """
    texto = fecha_texto.strip()
    if texto == "":
        return False, "La fecha de radicación es obligatoria."

    fecha_dt = None
    for formato in (FORMATO_FECHA_HORA, FORMATO_FECHA_SOLA):
        try:
            fecha_dt = datetime.strptime(texto, formato)
            break
        except ValueError:
            continue

    if fecha_dt is None:
        return False, "Formato de fecha inválido. Use YYYY-MM-DD o YYYY-MM-DD HH:MM:SS."

    if fecha_dt > datetime.now():
        return False, "La fecha de radicación no puede ser una fecha futura."

    return True, fecha_dt


def validar_canal_recepcion(canal):
    """Valida que el canal de recepción esté dentro de las opciones permitidas."""
    if canal.strip() not in CANALES_RECEPCION:
        return False, f"Canal de recepción inválido. Opciones: {', '.join(CANALES_RECEPCION)}."
    return True, ""


def validar_asunto_titulo(asunto):
    """
    Valida el asunto o título:
    - Obligatorio, entre 5 y 150 caracteres.
    - Permite letras, números, espacios y signos de puntuación básicos.
    """
    texto = asunto.strip()
    if len(texto) < 5 or len(texto) > 150:
        return False, "El asunto o título debe tener entre 5 y 150 caracteres."

    puntuacion_basica = " .,;:¿?¡!-()'\"/#"
    caracteres_validos = LETRAS_ESPANOL + DIGITOS + puntuacion_basica

    for caracter in texto:
        if caracter not in caracteres_validos:
            return False, f"El asunto contiene un carácter no permitido: '{caracter}'."

    return True, ""


def validar_descripcion_detallada(descripcion):
    """
    Valida la descripción detallada:
    - Obligatorio, entre 20 y 2000 caracteres.
    - No puede estar vacía ni contener solo espacios.
    """
    texto = descripcion.strip()
    if len(texto) < 20 or len(texto) > 2000:
        return False, "La descripción detallada debe tener entre 20 y 2000 caracteres."

    return True, ""


def validar_id(texto):
    """
    Valida el ID que el administrador escribe al consultar o actualizar una PQRS:
    - Solo dígitos (entero positivo, el primer ID es 1).
    """
    valor = texto.strip()
    if valor == "":
        return False, "El ID es obligatorio."
    for caracter in valor:
        if caracter not in DIGITOS:
            return False, "El ID debe ser un número entero positivo (sin letras ni símbolos)."
    if int(valor) < 1:
        return False, "El ID debe ser mayor o igual a 1."
    return True, ""


# =============================================================================
# VALIDACIONES DE INFORMACIÓN RELACIONADA, TIEMPOS Y ESTADO
# =============================================================================

def validar_tipo_mascota(mascota):
    """Valida que el tipo de mascota sea Perro o Gato."""
    if mascota.strip() not in TIPOS_MASCOTA:
        return False, "Tipo de mascota inválido. Solo se permite 'Perro' o 'Gato'."
    return True, ""


def validar_campus_relacionado(campus):
    """Valida que el campus esté dentro de los 9 campus permitidos de la UdeA."""
    if campus.strip() not in CAMPUS_PERMITIDOS:
        return False, "El campus seleccionado no corresponde a una sede permitida."
    return True, ""


def calcular_fecha_maxima_respuesta(fecha_registro_dt):
    """
    Calcula la fecha máxima de respuesta sumando 30 días calendario
    a la fecha de registro usando timedelta.
    """
    return fecha_registro_dt + timedelta(days=30)


def validar_cambio_estado(estado_actual, nuevo_estado):
    """
    Valida el flujo estricto de estados:
    Registrada -> En proceso -> Solucionada
    No permite saltos ni retrocesos.
    """
    if estado_actual not in ESTADOS_PERMITIDOS or nuevo_estado not in ESTADOS_PERMITIDOS:
        return False, "Estado no reconocido por el sistema."

    if estado_actual == "Registrada" and nuevo_estado == "En proceso":
        return True, ""
    elif estado_actual == "En proceso" and nuevo_estado == "Solucionada":
        return True, ""
    elif estado_actual == "Solucionada":
        return False, "La PQRS ya se encuentra 'Solucionada' y no admite más cambios."
    else:
        return False, (
            f"Transición no permitida de '{estado_actual}' a '{nuevo_estado}'. "
            "El flujo obligatorio es: Registrada -> En proceso -> Solucionada."
        )