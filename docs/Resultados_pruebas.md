# 9.3 Resultados obtenidos y esperados

**Fecha de ejecución:** 06-12-2026
**Entorno:** Python 3.12.0, Django 6.1.2, Windows 11
**Herramientas:** Django TestCase y Coverage
**Base de datos de prueba:** SQLite en memoria, separada de la base PostgreSQL (Supabase) del sistema. Los correos se capturan en memoria y no se envían.

## Resumen

Las mismas 28 pruebas automatizadas se ejecutaron sobre el código anterior a las correcciones y sobre el código corregido. Luego se agregó la actualización automática del nivel cada 5 segundos y el ingreso con RUT, con 3 pruebas más.

| Ejecución | Pruebas | Conformes | Con falla |
|---|---|---|---|
| Antes de las correcciones | 28 | 19 | 9 |
| Después de las correcciones | 28 | 28 | 0 |
| Versión final, con actualización automática e ingreso con RUT | 31 | 31 | 0 |

La cobertura de código es de **85 %** (807 sentencias, 119 sin ejecutar), sin contar migraciones ni archivos de prueba.

## Casos del plan de pruebas

| ID | Esperado | Obtenido | Estado final |
|---|---|---|---|
| 1a | Contraseña incorrecta: rechaza el acceso y muestra error | No inicia sesión y el formulario muestra el error | OK |
| 1b | Trabajador abre el listado de personal: acceso denegado | Redirige al inicio | OK |
| 2 | Cisterna vacía y llena: 0 % y 100 % | 0 % equivale a 0 L (crítico) y 100 % a 30.000 L (lleno) | OK |
| 3 | Petición válida con Postman: lectura visible en el panel en menos de 2 s | `[COMPLETAR]` | Pendiente |
| 4 | Crear, asignar y completar una tarea | La ejecución de la tarea queda completada, con su fecha y hora | OK |
| 5 | Cuenta autorregistrada: rechaza e informa que está pendiente | No inicia sesión y muestra "pendiente de aprobación" | OK |
| 6 | Dar de baja a un trabajador | Personal inactivo, cuenta desactivada y sin acceso | OK |
| 7 | RUT con dígito incorrecto y RUT repetido: rechazados | El formulario rechaza ambos | OK |
| 8 | Iniciar turno dos veces: una sola asistencia | Un registro y mensaje informativo | OK |
| 9 | Trabajador intenta crear o asignar una tarea: denegado | Redirige al inicio y no se guarda nada | OK |
| 10 | Trabajador intenta completar una tarea ajena | Responde 404 y la tarea no cambia | OK |
| 11 | Asignar dos veces la misma tarea a la misma persona | El formulario rechaza la segunda asignación | OK |
| 12 | El inicio lista solo las tareas del día | Muestra la de hoy y no la de mañana. La de mañana aparece al filtrar por su fecha | OK |
| 13 | Petición sin `X-API-KEY` o con una incorrecta: rechazada | Responde 401 y no guarda la lectura | OK |
| 14 | Lectura fuera de rango: descartada y sin alerta | Con -1, 101 y texto responde 400, sin lectura ni alerta | OK |
| 15 | 39, 40, 89 y 90 %: crítico, medio, medio y lleno | Los cuatro estados coinciden | OK |
| 16 | Dos lecturas en el mismo estado: un solo aviso | Dos lecturas, una alerta y un correo | OK |
| 17 | Cambio de estado: alerta y correo a administrador y secretario | Primera ejecución: solo se avisó al administrador. Tras corregir: se avisa a ambos | OK, corregido (D2) |
| 18 | Filtro de fechas inválido o invertido: sin error 500 | Una fecha inválida muestra las tareas de hoy. Un rango invertido se ordena | OK |
| 19 | Trabajador entra por URL a rutas administrativas: denegado | Redirige al inicio en las 7 rutas probadas. En la primera ejecución `/alertas` respondió 404 porque la página no existía | OK, corregido (D8) |
| 20 | Contraseña común o solo numérica: rechazada | El formulario rechaza ambas | OK |
| 21 | 50 usuarios concurrentes (JMeter) | `[COMPLETAR]` | Pendiente |
| 22 | Ráfaga de 200 lecturas (JMeter) | `[COMPLETAR]` | Pendiente |

**Sobre el caso 2:** el microcontrolador calcula el porcentaje y la API lo recibe listo. Por eso esta prueba valida los litros y el estado. La conversión de distancia a porcentaje se valida en la prueba del sensor en terreno.

## Pruebas adicionales

| Prueba | Antes | Después |
|---|---|---|
| Página del sensor, con y sin lecturas | Falla (D1) | OK |
| Falla del servidor de correo durante una alerta | Falla (D3) | OK |
| Usuario con cargo administrador accede a la administración | Falla (D4) | OK |
| Secretario intenta crear una cuenta de administrador | Falla (D5) | OK |
| Trabajador consulta el calendario | Falla (D6) | OK |
| RUT sin números | Falla (D7) | OK |
| Página de alertas: filtro y paginación | Falla (D8) | OK |
| Repetición semanal y mensual, incluido el día 31 en un mes de 30 días | OK | OK |
| Panel del agua: muestra la última lectura y exige permisos | No existía | OK |
| Ingreso con nombre de usuario o RUT, con y sin puntos y guion | No existía | OK |
| Gráfico con 200 lecturas: se resume en un máximo de 121 puntos | No se probó | OK |

## Discrepancias y correcciones

| ID | Discrepancia | Causa | Corrección |
|---|---|---|---|
| D1 | La página del sensor fallaba cuando existía una lectura | Faltaba la plantilla `includes/badge_estado.html` | Se creó la plantilla |
| D2 | El secretario no recibía las alertas por correo | Se buscaba el cargo "supervisor", que no existe en el sistema | Se usan los cargos administrador y secretario del modelo |
| D3 | Si fallaba el correo, la API del sensor también fallaba | El error de envío no se controlaba | El error queda en el registro del servidor y la API responde 201. El envío tiene un límite de 10 s |
| D4 | Un usuario con cargo administrador no podía administrar | El control de acceso no consideraba ese cargo | Se usa la regla `puede_administrar` del modelo |
| D5 | Un secretario podía crear cuentas de administrador | El formulario ofrecía todos los cargos | El cargo administrador solo está disponible para administradores |
| D6 | El calendario del trabajador no cargaba tareas | La consulta de eventos estaba restringida a la administración | Se permite a todo usuario con sesión iniciada |
| D7 | Un RUT sin números producía un error interno | No se validaba el largo mínimo | Se valida antes de calcular el dígito verificador |
| D8 | La página de alertas no existía | Funcionalidad pendiente | Se agregaron la vista, la ruta y el enlace en el menú |

## Limitaciones y recomendaciones

- **Base de datos:** las pruebas automatizadas usan SQLite y el sistema usa PostgreSQL. Se recomienda repetirlas en una base PostgreSQL de prueba.
- **Correo:** si el envío de una alerta falla, el error se registra, pero el correo no se reintenta. Se recomienda agregar reintentos.
- **Pendiente:** los casos 3, 21 y 22, el envío de un correo real y la prueba del sensor en terreno.

## Cómo repetir las pruebas

```bash
python manage.py test -v 2

pip install coverage
coverage run --source=usuarios,tareas,cisterna,core --omit="*/migrations/*,*/tests.py" manage.py test
coverage report -m
```
