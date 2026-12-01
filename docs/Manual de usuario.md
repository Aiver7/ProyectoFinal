# Manual de usuario — Huellas al día

**Gestor de PQRS por consola para la atención de perros y gatos (MEPEGA · Universidad de Antioquia).**

## Contenido

1. [Introducción](#1-introducción)
2. [Requisitos y puesta en marcha](#2-requisitos-y-puesta-en-marcha)
3. [Cómo responder al programa](#3-cómo-responder-al-programa)
4. [Menú principal](#4-menú-principal)
5. [Opción 1: Registrar PQRS](#5-opción-1-registrar-pqrs)
6. [Opción 2: Consultar PQRS](#6-opción-2-consultar-pqrs)
7. [Opción 3: Registrar cambio en PQRS](#7-opción-3-registrar-cambio-en-pqrs)
8. [Opción 4: Estadísticas](#8-opción-4-estadísticas)
9. [Opción 5: Salir](#9-opción-5-salir)
10. [Archivos que genera el programa](#10-archivos-que-genera-el-programa)
11. [Mensajes de error frecuentes](#11-mensajes-de-error-frecuentes)
12. [Preguntas frecuentes](#12-preguntas-frecuentes)

---

## 1. Introducción

**Huellas al día** permite al administrador de MEPEGA:

- Registrar las PQRS (Peticiones, Quejas, Reclamos y Sugerencias) que llegan por cualquier canal.
- Obtener un **comprobante de radicación** en un archivo de texto.
- Consultar el estado de cada PQRS y ver cuáles están por vencer.
- Registrar el avance de cada caso: *Registrada → En proceso → Solucionada*.
- Revisar estadísticas de gestión.

Toda PQRS tiene **30 días calendario** como máximo para ser respondida. El programa calcula esa fecha automáticamente y la muestra en el comprobante.

## 2. Requisitos y puesta en marcha

**Requisito:** tener instalado **Python 3**. Para comprobarlo, abra una terminal y escriba `python --version` (en algunos equipos es `python3 --version` o `py --version`). No hay que instalar ninguna librería adicional.

**Para iniciar el programa**, desde la carpeta principal del proyecto:

```bash
python src/main.py
```

En Windows también puede usar `py src\main.py`. En macOS/Linux, `python3 src/main.py`.

La primera vez, el programa crea automáticamente los cuatro archivos de datos si no existen. Los datos se guardan siempre en la carpeta `data/` del proyecto, sin importar desde dónde se ejecute.

## 3. Cómo responder al programa

| Situación | Qué hacer |
| --- | --- |
| Aparece una **lista numerada** | Escriba el número de la opción y presione Enter. |
| El programa pide un **dato** (nombre, teléfono, etc.) | Escriba el dato y presione Enter. Si no es válido, el programa explica el error y **vuelve a preguntar**. |
| Un dato es **opcional** (la dirección) | Presione Enter sin escribir nada para omitirlo. |
| Quiere **cancelar** el registro o la operación en curso | Escriba `0`. No se guarda nada. |
| Una pregunta es de **sí/no** | Escriba `s` (sí) o `n` (no). |
| Aparece «Presione Enter para continuar...» | Presione Enter para volver al menú. |

## 4. Menú principal

```text
======================================================================
                     BIENVENIDO A HUELLAS AL DÍA
======================================================================
          Gestión de PQRS para la atención de perros y gatos
----------------------------------------------------------------------
  1. Registrar PQRS
  2. Consultar PQRS
  3. Registrar cambio en PQRS
  4. Estadísticas
  5. Salir
----------------------------------------------------------------------
Seleccione una opción (1-5):
```

Escriba el número de la opción y presione Enter. Si escribe algo distinto, el programa lo indica y vuelve a mostrar el menú.

## 5. Opción 1: Registrar PQRS

El programa pide los datos en tres bloques. **Solo se guarda la PQRS si todos los datos pasan las validaciones.**

### Datos del solicitante

| Campo | Cómo se ingresa | Reglas | Ejemplo válido | Ejemplo inválido |
| --- | --- | --- | --- | --- |
| Nombre completo | Escrito | Obligatorio, 3 a 100 caracteres. Solo letras (con tildes y ñ), espacios, apóstrofes (`'`) y guiones (`-`). Sin números. | Juan David Pérez Gómez | Juan123 |
| Tipo de documento | Lista | CC, TI, CE, PP o NIT. | 1 (CC) | — |
| Número de documento | Escrito | Obligatorio, 3 a 15 dígitos, solo números. | 1037654321 | 10376A321 |
| Tipo de teléfono | Lista | Celular, Fijo, Corporativo u Otro. | 1 (Celular) | — |
| Teléfono de contacto | Escrito | Obligatorio, exactamente 10 dígitos, solo números. | 3001234567 | 300123ABCD |
| Correo electrónico | Escrito | Obligatorio, máximo 254 caracteres, un único `@`, sin espacios y con un dominio válido (con punto y extensión de 2+ letras). | usuario@correo.com | usuariocorreo.com |
| Dirección | Escrito | **Opcional** (Enter para omitir). Si se escribe: 5 a 200 caracteres; letras, números, espacios y `#` `-` `,` `.` `/`. | Avenida Siempreviva 742 | Calle 5 *** 10 |

### Información de la PQRS

| Campo | Cómo se ingresa | Reglas | Ejemplo válido |
| --- | --- | --- | --- |
| Tipo de solicitud | Lista | Petición, Queja, Reclamo o Sugerencia. | 1 (Petición) |
| Fecha de radicación | Escrito | **Enter = fecha y hora actuales.** También puede escribir `AAAA-MM-DD` o `AAAA-MM-DD HH:MM:SS` (por ejemplo, si la solicitud llegó días atrás). No puede ser una fecha futura. | 2026-11-10 |
| Canal de recepción | Lista | Presencial, Correo electrónico, Página web, Teléfono, Redes sociales u Otro. | 2 (Correo electrónico) |
| Asunto o título | Escrito | Obligatorio, 5 a 150 caracteres; letras, números y signos de puntuación básicos. | Solicitud de información sobre servicio veterinario |
| Descripción detallada | Escrito | Obligatorio, 20 a 2.000 caracteres; no puede estar vacía ni tener solo espacios. | Solicito información sobre los servicios de consulta para caninos. |

### Información relacionada

| Campo | Cómo se ingresa | Opciones |
| --- | --- | --- |
| Tipo de mascota | Lista | Perro o Gato. |
| Campus relacionado | Lista | Los 9 campus permitidos de la UdeA (Ciudad Universitaria, Ciudadela Robledo, Área de la salud, Sede de Posgrado, Edificio San Ignacio, Antigua Escuela de Derecho, Edificio Antioquia, Casas Patrimoniales y Edificio de Extensión). |

### Resumen y confirmación

Antes de guardar, el programa muestra un resumen y pide confirmación. La **fecha máxima de respuesta** se calcula sola: *fecha de radicación + 30 días calendario*.

```text
--- RESUMEN DEL REGISTRO ---
  Tipo de solicitud     : Petición
  Solicitante           : María Fernanda López Ríos (CC 1037654321)
  Asunto                : Solicitud de información sobre servicio veterinario
  Fecha de radicación   : 2026-11-10 00:00:00
  Fecha máx. respuesta  : 2026-12-10 00:00:00

¿Desea guardar esta PQRS? (s/n):
```

Si responde `s`, el programa:

1. Asigna el **ID consecutivo** de ese tipo de solicitud (cada tipo tiene su propia numeración que empieza en 1).
2. Registra el estado inicial **Registrada**.
3. Guarda el registro en el archivo de su tipo (`Peticion.txt`, `Queja.txt`, `Reclamo.txt` o `Sugerencia.txt`).
4. Muestra el **comprobante de radicación** en pantalla y lo guarda en `data/radicados/`.

### Comprobante de radicación

Cada línea mide exactamente 120 caracteres. No incluye la descripción detallada y muestra `N/A` si no se registró dirección.

```text
+======================================================================================================================+
|                                        HUELLAS AL DÍA - GESTOR DE PQRS (UDEA)                                        |
|                                        COMPROBANTE OFICIAL DE RADICACIÓN PQRS                                        |
+======================================================================================================================+
|                                                  DATOS DEL RADICADO                                                  |
+----------------------------------------------------------------------------------------------------------------------+
| ID de Registro: 0001                                                                                                 |
| Fecha/Hora de Radicación: 2026-11-10 00:00:00                                                                        |
| Estado Actual: Registrada                                                                                            |
| Fecha Máxima de Respuesta: 2026-12-10 00:00:00                                                                       |
+----------------------------------------------------------------------------------------------------------------------+
|                                                DATOS DEL SOLICITANTE                                                 |
+----------------------------------------------------------------------------------------------------------------------+
| Nombre Completo: Andres Lopez Hernandez                                                                           |
| Documento: CC 1234567890                                                                                             |
| Teléfono de Contacto: 3214567890 (Celular)                                                                           |
| Correo Electrónico: andres.lopez@udea.edu.co                                                                          |
| Dirección: Calle 67 # 53-108                                                                                         |
+----------------------------------------------------------------------------------------------------------------------+
|                                               CLASIFICACIÓN Y RESUMEN                                                |
+----------------------------------------------------------------------------------------------------------------------+
| Tipo de Solicitud: Petición                                                                                          |
| Canal de Recepción: Correo electrónico                                                                               |
| Tipo de Mascota: Gato                                                                                                |
| Campus Relacionado: Campus Medellín - Ciudadela Robledo                                                              |
| Asunto / Título: Solicitud de información sobre servicio veterinario                                                 |
+======================================================================================================================+
|        Documento generado automáticamente por Huellas al Día - Plazo máximo de respuesta: 30 días calendario         |
+======================================================================================================================+
```

El archivo se llama, por ejemplo, `Radicado_Peticion_0001.txt` y puede abrirse con cualquier editor de texto (para verlo bien, use una fuente de ancho fijo como Consolas o Courier).

## 6. Opción 2: Consultar PQRS

Al elegir esta opción aparece un submenú:

```text
  1. Consultar una PQRS por tipo e ID
  2. Listar las PQRS activas (Registrada / En proceso)
  3. Listar todas las PQRS de un tipo
  0. Volver al menú principal
```

### 6.1 Consultar una PQRS por tipo e ID

Elija el tipo de solicitud y escriba el ID. El programa muestra la PQRS con **el mismo formato del radicado**, reflejando su **estado actual**, y debajo agrega la fecha de solución (si ya fue solucionada) y la descripción detallada, que el radicado no incluye. Después ofrece guardar el comprobante en TXT con el estado actual (esto reemplaza el archivo anterior de esa PQRS).

Si no existe una PQRS con ese tipo e ID, el programa lo informa.

### 6.2 Listar las PQRS activas

Muestra todas las PQRS que **no** están solucionadas, de las más urgentes a las menos urgentes:

```text
Tipo          ID  Estado      Radicación  Vence       Días rest.  Asunto
--------------------------------------------------------------------------------------------------------------
Petición       1  Registrada  2026-11-10  2026-12-10          15  Solicitud de información sobre servic...

Total: 1 PQRS.
```

- **Días rest.:** días calendario que faltan para la fecha máxima de respuesta. `0` significa que vence hoy.
- **VENCIDA:** aparece cuando la fecha máxima ya pasó.

### 6.3 Listar todas las PQRS de un tipo

Muestra, en la misma tabla, todos los registros de la Petición, Queja, Reclamo o Sugerencia elegida (las solucionadas muestran `-` en «Días rest.»).

## 7. Opción 3: Registrar cambio en PQRS

Sirve para avanzar el estado de una PQRS. El flujo es **obligatorio y en un solo sentido**:

```text
Registrada  ──►  En proceso  ──►  Solucionada
```

**Pasos:**

1. Elija el tipo de solicitud y escriba el ID.
2. El programa muestra el estado actual.
3. Elija el nuevo estado de la lista.
4. Confirme con `s`.

**Reglas:**

- Solo se acepta el **siguiente** estado. Saltar de *Registrada* a *Solucionada*, o retroceder, se rechaza con un mensaje: `Transición no permitida de 'Registrada' a 'Solucionada'. El flujo obligatorio es: Registrada -> En proceso -> Solucionada.`
- Al pasar a **Solucionada**, el programa guarda automáticamente la fecha y hora de solución. Esa fecha se usa para calcular el promedio de días de respuesta.
- Una PQRS **Solucionada** ya no admite más cambios.

## 8. Opción 4: Estadísticas

Muestra en pantalla el reporte y lo guarda en `data/reporte_estadisticas.txt`. Incluye la estadística obligatoria y cinco adicionales:

| Estadística | Qué muestra | Para qué sirve |
| --- | --- | --- |
| **Obligatoria:** promedio de días de respuesta | Promedio (número entero de días) que toma solucionar una PQRS, calculado con las PQRS en estado *Solucionada*. | Medir qué tan rápido responde MEPEGA. Si aún no hay solucionadas, el reporte lo indica. |
| **1.** Cantidad por tipo de solicitud | Cuántas Peticiones, Quejas, Reclamos y Sugerencias hay, con su porcentaje. | Saber qué tipo de solicitud llega más. |
| **2.** Cantidad por tipo de mascota | Cuántas solicitudes son de perros y cuántas de gatos. | Orientar la atención según la especie. |
| **3.** Documento(s) activo(s) más antiguo(s) | La(s) PQRS no solucionada(s) con la fecha de radicación más antigua. | Priorizar los casos que llevan más tiempo abiertos. |
| **4.** Control de vencimientos | PQRS **vencidas** y PQRS **próximas a vencer** (a 5 días o menos de su fecha máxima). | Evitar incumplir el plazo de 30 días. |
| **5.** Volumen por campus | Cantidad de PQRS por campus, de mayor a menor. | Decidir en qué campus concentrar los recursos. |

## 9. Opción 5: Salir

Cierra el programa. **No se modifica ningún registro** y los datos se conservan para la próxima vez que lo abra. También puede cerrar con `Ctrl + C`; el programa termina de forma ordenada.

## 10. Archivos que genera el programa

| Archivo | Contenido |
| --- | --- |
| `data/Peticion.txt` | Registros de peticiones. |
| `data/Queja.txt` | Registros de quejas. |
| `data/Reclamo.txt` | Registros de reclamos. |
| `data/Sugerencia.txt` | Registros de sugerencias. |
| `data/radicados/Radicado_<Tipo>_<ID>.txt` | Comprobante de radicación de cada PQRS (por ejemplo, `Radicado_Queja_0003.txt`). |
| `data/reporte_estadisticas.txt` | Último reporte de estadísticas generado. |

Los cuatro archivos de registros tienen la misma estructura: una línea de encabezado y un registro por línea, con los campos separados por `|`.

## 11. Mensajes de error frecuentes

| Mensaje | Causa | Solución |
| --- | --- | --- |
| `El nombre contiene un carácter no permitido: '1'.` | El nombre tiene números o símbolos. | Escriba solo letras, espacios, apóstrofes o guiones. |
| `El teléfono de contacto debe tener exactamente 10 dígitos.` | Faltan o sobran dígitos. | Escriba los 10 dígitos, sin espacios ni guiones. |
| `El correo electrónico debe contener exactamente un símbolo '@'.` | El correo no tiene `@` o tiene más de uno. | Use el formato `usuario@dominio.com`. |
| `La fecha de radicación no puede ser una fecha futura.` | La fecha es posterior a hoy. | Presione Enter para usar la fecha actual o escriba una fecha pasada. |
| `Formato de fecha inválido. Use YYYY-MM-DD o YYYY-MM-DD HH:MM:SS.` | La fecha no sigue el formato. | Escriba, por ejemplo, `2026-11-10`. |
| `Transición no permitida de ... a ...` | Intento de saltar o retroceder el estado. | Elija el siguiente estado del flujo. |
| `No se encontró ningún registro de tipo '...' con ID ...` | El tipo o el ID no existen. | Revise el tipo y el ID (consulte la lista de PQRS activas). |

## 12. Preguntas frecuentes

**¿Se pierden los datos al cerrar el programa?**
No. Los registros se guardan en los archivos de la carpeta `data/` apenas se confirman.

**¿Puedo editar los archivos `.txt` a mano?**
No se recomienda: un cambio mal hecho puede dañar la estructura de los registros. Use siempre el programa.

**¿Cuánto tiempo hay para responder una PQRS?**
30 días calendario desde la fecha de radicación. La fecha límite aparece en el comprobante y en las consultas.

**¿Por qué el ID de una queja es 1 si ya hay 5 peticiones?**
Cada tipo de solicitud tiene su propia numeración, que empieza en 1.

**Registré una PQRS con datos de prueba. ¿Cómo la elimino?**
El programa no borra registros. Si necesita empezar de cero, cierre el programa y deje cada archivo de `data/` solo con su primera línea (el encabezado) o elimine los cuatro archivos: se crearán de nuevo al abrir el programa.
