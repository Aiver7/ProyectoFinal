# Módulo de estadísticas y generación de reportes para Huellas al Día

import os
from datetime import datetime
from validaciones import (
    FORMATO_FECHA_HORA,
    FORMATO_FECHA_SOLA,
    TIPOS_SOLICITUD,
    TIPOS_MASCOTA,
)
from archivos import (
    leer_todos_los_registros,
    inicializar_archivos,
    CARPETA_DATA,
)


# =============================================================================
# FUNCIÓN AUXILIAR DE FECHAS
# =============================================================================

def _parsear_fecha(fecha_texto):
    """Convierte una cadena de fecha/hora a objeto datetime. Retorna None si está vacía o es inválida."""
    texto = str(fecha_texto).strip()
    if not texto:
        return None
    for formato in (FORMATO_FECHA_HORA, FORMATO_FECHA_SOLA):
        try:
            return datetime.strptime(texto, formato)
        except ValueError:
            continue
    return None


def calcular_dias_restantes(registro, ahora=None):
    """
    Retorna cuántos días calendario faltan para la fecha máxima de respuesta de una PQRS:
    positivo = faltan días, 0 = vence hoy, negativo = ya está vencida.
    Retorna None si la fecha máxima no se puede interpretar.
    Se comparan solo las fechas (no las horas) porque el plazo es de 30 días CALENDARIO.
    (timedelta.days con horas daba un día de más en las PQRS vencidas.)
    """
    if ahora is None:
        ahora = datetime.now()
    fecha_max = _parsear_fecha(registro["fecha_maxima_respuesta"])
    if fecha_max is None:
        return None
    return (fecha_max.date() - ahora.date()).days


# =============================================================================
# ESTADÍSTICA OBLIGATORIA
# =============================================================================

def calcular_promedio_dias_respuesta(registros):
    """
    ESTADÍSTICA OBLIGATORIA:
    Calcula el promedio de días (en valor entero) que toma dar respuesta
    a las PQRS que ya se encuentran en estado 'Solucionada'.
    Retorna (promedio_entero, cantidad_solucionadas).
    """
    dias_totales = 0
    cantidad_solucionadas = 0

    for reg in registros:
        if reg["estado_peticion"] == "Solucionada":
            fecha_rad = _parsear_fecha(reg["fecha_radicacion"])
            fecha_sol = _parsear_fecha(reg.get("fecha_solucion", ""))
            if fecha_rad is not None and fecha_sol is not None:
                # Se comparan solo las FECHAS (días calendario), igual que el plazo de 30 días
                diferencia = (fecha_sol.date() - fecha_rad.date()).days
                if diferencia < 0:
                    diferencia = 0
                dias_totales += diferencia
                cantidad_solucionadas += 1

    if cantidad_solucionadas == 0:
        return None, 0

    # Redondeo "normal" (2.5 -> 3). La función round() de Python redondea 2.5 a 2
    # y 0.5 a 0 (redondeo bancario), lo que daría resultados confusos.
    promedio_entero = int(dias_totales / cantidad_solucionadas + 0.5)
    return promedio_entero, cantidad_solucionadas


# =============================================================================
# CINCO ESTADÍSTICAS ADICIONALES
# =============================================================================

def estadistica_cantidad_por_tipo(registros):
    """
    ESTADÍSTICA ADICIONAL 1:
    Cuenta cuántas PQRS hay registradas por cada tipo de solicitud
    (Petición, Queja, Reclamo, Sugerencia).
    """
    conteo = {}
    for tipo in TIPOS_SOLICITUD:
        conteo[tipo] = 0

    for reg in registros:
        tipo = reg["tipo_solicitud"]
        if tipo in conteo:
            conteo[tipo] += 1

    return conteo


def estadistica_por_tipo_mascota(registros):
    """
    ESTADÍSTICA ADICIONAL 2:
    Cuenta la cantidad de solicitudes registradas para Perros y para Gatos.
    """
    conteo = {}
    for mascota in TIPOS_MASCOTA:
        conteo[mascota] = 0

    for reg in registros:
        mascota = reg["tipo_mascota"]
        if mascota in conteo:
            conteo[mascota] += 1

    return conteo


def estadistica_documentos_mas_antiguos(registros):
    """
    ESTADÍSTICA ADICIONAL 3:
    Identifica el documento o los documentos activos (no solucionados)
    más antiguos según su fecha de radicación.
    """
    activos = []
    for reg in registros:
        if reg["estado_peticion"] != "Solucionada":
            fecha_rad = _parsear_fecha(reg["fecha_radicacion"])
            if fecha_rad is not None:
                activos.append((fecha_rad, reg))

    if not activos:
        return []

    fecha_minima = min(item[0] for item in activos)
    mas_antiguos = [item[1] for item in activos if item[0] == fecha_minima]
    return mas_antiguos


def estadistica_proximas_a_vencer(registros, dias_alerta=5):
    """
    ESTADÍSTICA ADICIONAL 4:
    Identifica las PQRS activas (Registrada o En proceso) que están próximas
    a vencer (a 'dias_alerta' días o menos de su fecha máxima de 30 días)
    y separa las que ya están vencidas.
    """
    ahora = datetime.now()
    proximas = []
    vencidas = []

    for reg in registros:
        if reg["estado_peticion"] == "Solucionada":
            continue

        dias_restantes = calcular_dias_restantes(reg, ahora)
        if dias_restantes is None:
            continue

        if dias_restantes < 0:
            vencidas.append((dias_restantes, reg))
        elif dias_restantes <= dias_alerta:
            proximas.append((dias_restantes, reg))

    proximas.sort(key=lambda x: x[0])
    vencidas.sort(key=lambda x: x[0])
    return proximas, vencidas


def estadistica_por_campus(registros):
    """
    ESTADÍSTICA ADICIONAL 5:
    Cuenta el volumen de PQRS por campus de la UdeA y los ordena
    de mayor a menor demanda para apoyar la asignación de recursos.
    """
    conteo = {}
    for reg in registros:
        campus = reg["campus_relacionado"]
        conteo[campus] = conteo.get(campus, 0) + 1

    ordenado = sorted(conteo.items(), key=lambda x: x[1], reverse=True)
    return ordenado


# =============================================================================
# GENERACIÓN Y EXPORTACIÓN DEL REPORTE COMPLETO
# =============================================================================

def construir_reporte_estadisticas():
    """Construye el texto completo con la estadística obligatoria y las 5 adicionales."""
    registros = leer_todos_los_registros()
    total = len(registros)

    lineas = [
        "=" * 80,
        "HUELLAS AL DÍA - REPORTE DE ESTADÍSTICAS DE GESTIÓN PQRS".center(80),
        f"Generado el: {datetime.now().strftime(FORMATO_FECHA_HORA)}".center(80),
        "=" * 80,
        f"Total de PQRS registradas en el sistema: {total}",
        ""
    ]

    if total == 0:
        lineas.append("No hay registros de PQRS todavía para calcular estadísticas.")
        lineas.append("=" * 80)
        return "\n".join(lineas)

    # --- ESTADÍSTICA OBLIGATORIA ---
    promedio, cant_sol = calcular_promedio_dias_respuesta(registros)
    lineas.append("-" * 80)
    lineas.append("[OBLIGATORIA] Promedio de días de respuesta (PQRS solucionadas):")
    if promedio is None:
        lineas.append("  Aún no existen PQRS en estado 'Solucionada' para calcular el promedio.")
    else:
        lineas.append(f"  Promedio de respuesta: {promedio} día(s) (basado en {cant_sol} caso(s) solucionado(s)).")

    # --- ESTADÍSTICA ADICIONAL 1 ---
    por_tipo = estadistica_cantidad_por_tipo(registros)
    lineas.append("-" * 80)
    lineas.append("[1] Cantidad de registros por tipo de solicitud (Petición, Queja, Reclamo, Sugerencia):")
    for tipo, cantidad in por_tipo.items():
        porcentaje = (cantidad / total) * 100
        lineas.append(f"  - {tipo:<12}: {cantidad:>4} ({porcentaje:5.1f}%)")

    # --- ESTADÍSTICA ADICIONAL 2 ---
    por_mascota = estadistica_por_tipo_mascota(registros)
    lineas.append("-" * 80)
    lineas.append("[2] Cantidad de registros por tipo de mascota:")
    for mascota, cantidad in por_mascota.items():
        porcentaje = (cantidad / total) * 100
        lineas.append(f"  - {mascota:<12}: {cantidad:>4} ({porcentaje:5.1f}%)")

    # --- ESTADÍSTICA ADICIONAL 3 ---
    mas_antiguos = estadistica_documentos_mas_antiguos(registros)
    lineas.append("-" * 80)
    lineas.append("[3] Documento(s) activo(s) más antiguo(s):")
    if not mas_antiguos:
        lineas.append("  No hay PQRS activas (todas se encuentran solucionadas).")
    else:
        for reg in mas_antiguos:
            lineas.append(
                f"  - [{reg['tipo_solicitud']} #{int(reg['id']):04d}] "
                f"Radicado: {reg['fecha_radicacion']} | Estado: {reg['estado_peticion']} | "
                f"Asunto: {reg['asunto_titulo']}"
            )

    # --- ESTADÍSTICA ADICIONAL 4 ---
    proximas, vencidas = estadistica_proximas_a_vencer(registros, dias_alerta=5)
    lineas.append("-" * 80)
    lineas.append("[4] Control de vencimientos (plazo máximo 30 días calendario):")
    lineas.append(f"  * PQRS vencidas: {len(vencidas)}")
    for dias, reg in vencidas:
        lineas.append(
            f"    - [{reg['tipo_solicitud']} #{int(reg['id']):04d}] "
            f"Vencida hace {abs(dias)} día(s) | Límite: {reg['fecha_maxima_respuesta']}"
        )
    lineas.append(f"  * PQRS próximas a vencer (<= 5 días): {len(proximas)}")
    for dias, reg in proximas:
        lineas.append(
            f"    - [{reg['tipo_solicitud']} #{int(reg['id']):04d}] "
            f"Vence en {dias} día(s) | Límite: {reg['fecha_maxima_respuesta']}"
        )

    # --- ESTADÍSTICA ADICIONAL 5 ---
    por_campus = estadistica_por_campus(registros)
    lineas.append("-" * 80)
    lineas.append("[5] Volumen de PQRS por campus relacionado (mayor a menor):")
    for campus, cantidad in por_campus:
        porcentaje = (cantidad / total) * 100
        lineas.append(f"  - {campus}: {cantidad} ({porcentaje:.1f}%)")

    lineas.append("=" * 80)
    return "\n".join(lineas)


def exportar_reporte_estadisticas():
    """Guarda el reporte de estadísticas en data/reporte_estadisticas.txt y retorna (ruta, texto)."""
    inicializar_archivos()
    texto = construir_reporte_estadisticas()
    ruta = os.path.join(CARPETA_DATA, "reporte_estadisticas.txt")
    with open(ruta, "w", encoding="utf-8") as archivo:
        archivo.write(texto + "\n")
    return ruta, texto