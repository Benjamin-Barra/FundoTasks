# Guía de corrección del informe: FundoTask / Fundo San Carlos

Análisis del informe `Informe_Proyecto_Integrado__1__1.docx` contra las rúbricas corregidas de las 3 evaluaciones, con lo que falta y textos listos para pegar.

> **Regla de oro:** donde dice `[COMPLETAR]` o `[CONFIRMAR]` el dato tiene que salir de lo que realmente hicieron (resultados de pruebas, sesiones con usuarios, versiones, nombres de archivos). No inventen resultados ni retroalimentación: el profe ya marcó que había partes sin ejecución, y una invención es peor que un hueco.

---

## 0. Dónde estás hoy

| Evaluación | Puntaje actual | Máximo |
|---|---|---|
| Evaluación 1 (necesidades, historias, requisitos, metodología, seguridad) | 68.55 | 100 |
| Evaluación 2 (planificación, arquitectura, prototipo, BD, seguridad, pruebas) | 64.50 | 100 |
| Evaluación 3 (interfaces, BD, código, entorno, pruebas, informe final) | **28.75** | 100 |

**La Evaluación 3 es donde está el hueco gordo:** 4 criterios están en cero (35 puntos): documentación de la implementación (5), ejecución del protocolo de pruebas (10), validación de resultados (10) y comparación obtenido vs esperado (10). Los tres últimos se arreglan juntos: ejecutando las pruebas y llenando la sección 9.3.

Nota: en la rúbrica 3 hay dos criterios que llegaron sin numeración completa (`.3` y `.4`). Los traté como 3.1.2.3 (estructura de la BD) y 3.1.2.4 (optimización y normalización).

---

## 1. Orden de ataque (puntos por esfuerzo)

| # | Bloque | Criterios que cubre | Puntos en juego |
|---|---|---|---|
| 1 | Pruebas: plan corregido, ejecución y resultados | E3: cobertura, ejecución, validación, comparación, recomendaciones. E2: pruebas y herramientas | ≈ 43 |
| 2 | Implementación y documentación técnica (capítulo nuevo) | E3: entorno, documentación, patrones de seguridad, colaboración | ≈ 17 |
| 3 | Seguridad y ética | E2: autenticación y autorización, amenazas, codificación segura. E1: necesidades de seguridad, impacto ético | ≈ 20 |
| 4 | Necesidades, tendencias, priorización, historias, requisitos y metodología | E1 completa (salvo seguridad) | ≈ 20 |
| 5 | Prototipo, interfaz y guía de estilo | E2: prototipo, consistencia, retroalimentación. E3: coherencia y lineamientos | ≈ 10 |
| 6 | Base de datos: modelo físico, normalización, datos no estructurados | E2: entidades, bases. E3: estructura, optimización | ≈ 10 |
| 7 | Arquitectura 4+1 y tecnologías | E2: puntos de vista, tecnologías | ≈ 6 |
| 8 | Cronograma, dependencias y responsables | E2: fases, dependencias | ≈ 3 |
| 9 | Formato del informe final y referencias | E3: elaboración del informe | ≈ 3 |
| 10 | Preguntas orales | E1, E2 y E3: responde preguntas | ≈ 5 |

**Plan sugerido con tus días:** viernes y sábado bloques 1, 2 y 3 (son los que más suman y los que necesitan que la app esté corriendo). El resto se pega desde esta guía en horas, no en días.

---

## BLOQUE 1: Pruebas (el más importante)

### Lo que dijo el profe
- **E2:** «5 casos con resultado esperado, sin estado ni ejecución. Hay errores conceptuales.» y «Postman no puede simular un sensor.»
- **E3:** ejecución, validación y comparación en **0**; cobertura y recomendaciones en nivel 2.

### 1.1 Errores conceptuales que hay que corregir en 9.1

| Dónde | Error | Corrección |
|---|---|---|
| Prueba 2 | Herramienta **JUnit** en un proyecto Django | Django TestCase |
| Prueba 4 | «se guarda en la tabla **ASISTENCIA**» pero es una prueba de tareas | Tabla de **asignación de tareas** (usa el nombre real de tu modelo) |
| Prueba 1 | Mezcla dos casos (contraseña mala y rol sin permiso) y se marca «Unitaria» aunque pasa por login y vistas | Separar en 1a y 1b, y marcarlas **Integral** |
| Prueba 5 | «Unitaria», pero recorre el login completo | **Integral** |
| Todo el 9.1 | Ningún caso tiene estado, resultado obtenido ni evidencia | Agregar columnas (ver 1.2) |
| Párrafo de herramientas de integración | Postman «simula» el sensor | Reemplazar por el texto de abajo |

**Texto para reemplazar el párrafo de Postman:**

> Postman no reemplaza al sensor físico: se utiliza para simular el mensaje que enviaría el microcontrolador (una petición POST a `/api/lecturas/` con el encabezado `X-API-KEY` y la distancia medida), de modo de validar el endpoint, el almacenamiento de la lectura y la generación de alertas. El comportamiento del sensor y del microcontrolador reales se valida por separado mediante una prueba manual en terreno, que consiste en comparar la lectura enviada con una medición real a distintos niveles de la cisterna y verificar la recepción en el panel web.

### 1.2 Tabla de casos corregida (reemplaza la del 9.1)

Las columnas de resultado se llenan en el 9.3. Los casos 13 a 22 son nuevos y cubren **bordes, errores y estrés** (lo que pide el criterio de cobertura).

| ID | Tipo | Módulo | Descripción | Herramienta | Resultado esperado |
|---|---|---|---|---|---|
| 1a | Integral | Seguridad | Ingresar con contraseña incorrecta | Django TestCase (Client) | Rechaza el acceso y muestra mensaje de error |
| 1b | Integral | Seguridad | Usuario con rol trabajador abre el listado de personal (módulo administrativo) | Django TestCase (Client) | Acceso denegado |
| 2 | Unitaria | Recursos hídricos | Enviar lecturas de 0 cm y de la altura total al cálculo del nivel | Django TestCase | 0 % y 100 % de capacidad (según la orientación real del sensor) |
| 3 | Integral | Telemetría IoT | Simular el POST del microcontrolador con una lectura válida | Postman | Lectura guardada y visible en el panel en menos de 2 segundos |
| 4 | Integral | Tareas | Crear una tarea, asignarla a un trabajador activo y marcarla como completada desde su cuenta | Django TestCase (Client) | El estado de la **asignación** pasa a completada |
| 5 | Integral | Seguridad | Cuenta autorregistrada (inactiva) intenta iniciar sesión | Django TestCase (Client) | Rechaza e informa que está pendiente de aprobación |
| 6 | Integral | Gestión de personal | Dar de baja a un trabajador activo | Django TestCase (Client) | Personal inactivo, cuenta desactivada, ya no inicia sesión |
| 7 | Unitaria | Gestión de personal | RUT con dígito verificador incorrecto y RUT repetido en el formulario | Django TestCase | El formulario rechaza ambos |
| 8 | Integral | Asistencia | Trabajador activo inicia su turno dos veces el mismo día | Django TestCase (Client) | Una sola asistencia y mensaje informativo |
| 9 | Integral | Tareas | Trabajador intenta crear o asignar una tarea | Django TestCase (Client) | Acceso denegado en ambas acciones |
| 10 | Integral | Tareas | Trabajador intenta completar la asignación de otro | Django TestCase (Client) | La asignación ajena no se modifica |
| 11 | Unitaria | Tareas | Asignar la misma tarea dos veces a la misma persona | Django TestCase | Rechaza la segunda asignación |
| 12 | Integral | Inicio | Consultar las tareas de hoy y de otra fecha | Django TestCase (Client) | Solo se listan las del día actual |
| 13 | Integral (borde) | Telemetría IoT | POST sin `X-API-KEY` o con una incorrecta | Django TestCase (Client) | Rechazado y sin lectura guardada |
| 14 | Integral (borde) | Telemetría IoT | Lectura fuera de rango (negativa o mayor que la altura de la cisterna) | Django TestCase (Client) | Descartada y sin alerta |
| 15 | Unitaria (borde) | Alertas | Niveles de borde: 39 %, 40 %, 89 % y 90 % | Django TestCase | Estados crítico, medio, medio y lleno respectivamente `[CONFIRMAR umbrales]` |
| 16 | Integral | Alertas | Dos lecturas seguidas en el mismo estado | Django TestCase (Client) | Solo se envía el aviso en el **cambio** de estado, sin duplicados |
| 17 | Integral | Alertas | Cambio de estado de la cisterna | Django TestCase + correo de prueba | Se registra la alerta y se envía el correo a admin y supervisor |
| 18 | Integral (borde) | Tareas | Filtro de fechas con «desde» mayor que «hasta» y con fecha inválida | Django TestCase (Client) | Sin error 500: lista vacía o aviso |
| 19 | Integral | Seguridad | Trabajador entra por URL directa a rutas administrativas | Django TestCase (Client) | Acceso denegado o redirección |
| 20 | Unitaria | Seguridad | Autorregistro con contraseña común o solo numérica | Django TestCase | Rechazada por las reglas de validación |
| 21 | Rendimiento | Tareas y personal | 50 usuarios concurrentes consultando el listado de tareas | Apache JMeter | Tiempo medio y p95 bajo el umbral `[definir, ej. 2 s]`, 0 % de errores |
| 22 | Estrés | Telemetría IoT | Ráfaga de 200 lecturas seguidas al endpoint | Apache JMeter | El servidor no cae y no pierde lecturas válidas |

Sobre las pruebas físicas: la **prueba en terreno del sensor** va aparte, como protocolo manual (ver 1.4).

### 1.3 Cómo ejecutarlas y qué guardar como evidencia

```bash
# Todas las pruebas automatizadas, con detalle
python manage.py test -v 2

# Por aplicación
python manage.py test usuarios
python manage.py test tareas

# Cobertura de código (da un número concreto para el criterio de cobertura)
pip install coverage
coverage run manage.py test
coverage report -m
```

Pantallazos a guardar para el anexo:

1. La salida completa de `python manage.py test -v 2` (con «OK» o con las fallas).
2. El resultado de `coverage report -m`.
3. Postman: la petición y la respuesta de los casos 3, 13 y 14.
4. JMeter: el «Summary Report» de los casos 21 y 22 (promedio, p95, % de error, rendimiento).
5. El correo real recibido en el caso 17.

Si un test falla, **no lo borren**: va a la sección 9.3 como discrepancia, con su causa y la corrección. Eso es justo lo que pide el criterio de comparación.

### 1.4 Protocolo manual del sensor en terreno

| Medición | Distancia real (cinta métrica) | Distancia enviada | Nivel calculado | Nivel mostrado en el panel | Diferencia |
|---|---|---|---|---|---|
| 1 | `[COMPLETAR]` | `[COMPLETAR]` | `[COMPLETAR]` | `[COMPLETAR]` | `[COMPLETAR]` |
| 2 | | | | | |
| 3 | | | | | |

Con 3 a 5 mediciones a distintos niveles basta, y la columna «Diferencia» muestra la precisión del sensor.

### 1.5 Sección 9.3: Resultados obtenidos vs esperados (plantilla)

| ID | Esperado | Obtenido | Estado | Discrepancia y causa | Corrección o recomendación | Evidencia |
|---|---|---|---|---|---|---|
| 1a | Rechaza y muestra error | `[COMPLETAR]` | OK / Falla | `[COMPLETAR o «ninguna»]` | `[COMPLETAR]` | Anexo B, fig. `[n]` |
| 1b | Acceso denegado | | | | | |
| … | … | | | | | |

**Cómo redactar una discrepancia** (ejemplo de forma, **no lo copien si no les pasó**):

> En el caso 18, ante un filtro con fecha inválida el sistema devolvió un error 500 en lugar de una lista vacía. La causa fue que el valor recibido por URL se usaba directamente en la consulta sin validar su formato. Se corrigió validando la fecha antes de filtrar y se agregó un caso de prueba que verifica el comportamiento.

### 1.6 Secciones nuevas: 9.4 y 9.5

**9.4 Análisis y validación de resultados**

> Se ejecutaron `[n]` casos de prueba: `[n]` resultaron conformes y `[n]` presentaron discrepancias, que fueron corregidas y vueltas a ejecutar. La cobertura de código medida con la herramienta Coverage fue de `[n] %`. Las pruebas de rendimiento con 50 usuarios concurrentes arrojaron un tiempo medio de `[n]` s y un percentil 95 de `[n]` s, con `[n] %` de errores. La prueba en terreno del sensor mostró una diferencia máxima de `[n]` cm respecto de la medición real. Con estos resultados se considera que `[los requerimientos F… y NF… quedan validados / quedan parcialmente validados por…]`.

**9.5 Recomendaciones**

Una recomendación por cada discrepancia o limitación **real** que encuentren. Estructura: *hallazgo → riesgo → acción → responsable*. Ideas que normalmente salen de este proyecto, para usar solo si se confirman en sus resultados:

- Si las consultas se sienten lentas con la base en la nube: agregar índices y evitar consultas repetidas (ver Bloque 6).
- Bloqueo temporal tras intentos fallidos de inicio de sesión (ya aparece como mejora futura).
- Limitar la frecuencia de peticiones al endpoint del sensor.
- Repetir la prueba del sensor con la instalación final en la cisterna.

---

## BLOQUE 2: Implementación y documentación técnica (capítulo nuevo)

### Lo que dijo la rúbrica
Documentación de la implementación: **0**. Entorno: nivel 2. Colaboración: nivel 2. Patrones de seguridad en el código: nivel 2.

Agreguen un capítulo nuevo antes de «Conclusiones»: **«Implementación y documentación técnica»**, con estas 5 subsecciones.

### 2.1 Configuración del entorno, paso a paso

**Requisitos**

| Componente | Versión / detalle |
|---|---|
| Python | `[CONFIRMAR versión]` |
| Django | `[CONFIRMAR versión]` (ver `requirements.txt`) |
| Base de datos | `[CONFIRMAR: PostgreSQL en Supabase / Oracle]` |
| Git y editor | Git, Visual Studio Code |
| Microcontrolador | LOLIN (WEMOS) D1 mini (ESP8266) con Arduino IDE `[CONFIRMAR]` |

**Instalación del servidor web** (ajusten los nombres a su repo):

```bash
git clone <URL_DEL_REPOSITORIO>
cd fundotask
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy .env.example .env         # luego completar las variables
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

**Variables de entorno** (archivo `.env`, que **nunca** se sube al repositorio):

| Variable | Para qué sirve |
|---|---|
| `SECRET_KEY` | Clave secreta de Django `[CONFIRMAR nombre]` |
| `DEBUG` | `False` en producción |
| Variables de la base de datos | Host, nombre, usuario y contraseña `[CONFIRMAR nombres]` |
| Variables del correo (SMTP) | Cuenta y clave de aplicación para enviar alertas `[CONFIRMAR nombres]` |
| Clave de la API del sensor | Valor esperado en el encabezado `X-API-KEY` `[CONFIRMAR nombre]` |

Incluyan en el repositorio un `.env.example` con los **nombres** de las variables y valores de ejemplo falsos.

**Montaje del sensor** (completar con lo real):

| Conexión del sensor | Pin de la placa |
|---|---|
| VCC | `[COMPLETAR]` |
| GND | `[COMPLETAR]` |
| TRIG | `[COMPLETAR]` |
| ECHO | `[COMPLETAR, ojo con el nivel de voltaje del eco]` |

Pasos: instalar el soporte de la placa en Arduino IDE, abrir el sketch `[COMPLETAR nombre]`, configurar red Wi-Fi, URL del servidor y clave de la API, cargar a la placa y verificar en el monitor serie que la respuesta sea **201**.

### 2.2 Estructura del proyecto (documentación para mantenimiento)

| Carpeta o app | Qué contiene | Responsable |
|---|---|---|
| `core/` | Decoradores y utilidades compartidas | `[COMPLETAR]` |
| `usuarios/` | Modelo `Usuario` (login, cargo) y `Personal` (datos de la persona) | `[COMPLETAR]` |
| `tareas/` | Tareas, asignaciones, listado, calendario | `[COMPLETAR]` |
| `[app del sensor]` | Cisterna, lecturas, alertas y endpoint `/api/lecturas/` | `[COMPLETAR]` |
| `templates/` | `base.html` (layout con aside y header) y plantillas por módulo | `[COMPLETAR]` |

Y una tabla corta de **rutas principales** (URL, vista, quién puede entrar): ese es el mapa que alguien usaría para mantener el sistema.

### 2.3 Colaboración en equipo

Qué mostrar (y generarlo de verdad con su repositorio):

```bash
git shortlog -sn --all          # commits por integrante
git log --oneline --graph --all # ramas y fusiones
```

| Evidencia | Qué incluir |
|---|---|
| Control de versiones | Pantallazo de `git shortlog`, convención de ramas (`feature/...`) y mensajes de commit |
| Tablero Kanban | Captura del tablero con las columnas Pendiente, En proceso y Finalizado |
| Aportes por integrante | Tabla: integrante, módulos, commits, pruebas `[COMPLETAR]` |
| Documentación | README del repositorio con la guía de instalación |

### 2.4 Patrones de seguridad implementados (con evidencia en el código)

Cada patrón tiene que apuntar a un archivo real. Completen la columna de evidencia:

| Patrón | Qué hace | Dónde está en el código |
|---|---|---|
| Hash de contraseñas y validadores de Django | Contraseñas no legibles y con reglas mínimas | `settings.py` `[COMPLETAR]` |
| Token CSRF en formularios | Evita envíos falsificados | `{% csrf_token %}` en las plantillas (por ejemplo, el cierre de sesión y completar tarea) |
| Control de acceso por cargo | Cada vista valida el rol | decoradores en `core/` `[COMPLETAR]` |
| Consultas con el ORM | Parametrizadas, previenen inyección SQL | vistas y formularios `[COMPLETAR]` |
| Auto-escape de plantillas | Previene XSS | plantillas Django (comportamiento por defecto) |
| Secretos fuera del código | Claves en `.env` | `settings.py` `[COMPLETAR]` |
| API key del dispositivo + validación de rango | Solo el sensor autorizado y lecturas plausibles | vista del endpoint `[COMPLETAR]` |
| Transacciones atómicas | Operaciones multi-registro consistentes | vistas `[COMPLETAR]` |

> **Ojo con el RUT «cifrado»:** el informe (10.1) dice que el RUT se almacena **cifrado**. Verifíquenlo en el código. Si solo está validado y es único, cambien la frase a «validado y protegido por control de acceso», porque una afirmación falsa en un informe de seguridad les cuesta caro en la defensa.

### 2.5 Interfaces implementadas

Una tabla que enlace cada proceso del negocio con su pantalla real (esto responde al criterio de coherencia entre interfaz y negocio):

| Proceso del negocio | Pantalla | Requerimiento | Rol |
|---|---|---|---|
| Iniciar sesión | Login | F3 | Todos |
| Ver tareas, filtrarlas por fecha y ver resumen | Tareas (tarjetas + filtro + listado) | F10 | Todos |
| Crear y asignar tareas | Crear tarea / Asignar tarea | F8, F9 | Administrativo |
| Completar una tarea propia | Tareas | F10 | Trabajador |
| Ver nivel de la cisterna | Inicio / Sensor estanque | F1 | Todos |
| Gestionar personal y usuarios | Personal | F13, F14 | Administrativo |

---

## BLOQUE 3: Seguridad y ética

### Lo que dijo el profe
- **E2:** «Solo un PIN de 4 dígitos. La matriz de control de acceso tiene una viñeta, sin roles ni permisos.» «3 amenazas genéricas… sin referencia OWASP ni escenarios.» «3 prácticas genéricas, sin estándar nombrado ni código de ejemplo.»
- **E1:** necesidades de seguridad en nivel 2; impacto ético en nivel 3.

Hoy el informe ya habla de usuario y contraseña (no PIN), pero sigue sin tabla de roles, sin escenarios y sin estándar nombrado. Reemplacen 10.1 y 10.3 por lo siguiente.

### 3.1 Necesidades de seguridad TI y su importancia (reemplaza 10.1)

| Propiedad | Qué hay que proteger | Por qué importa para el fundo |
|---|---|---|
| **Confidencialidad** | RUT y datos del personal, cuentas de usuario | Son datos personales de trabajadores; su filtración los expone a ellos y al fundo |
| **Integridad** | Lecturas del sensor, asistencia, asignación y cierre de tareas | Si se pueden alterar, el fundo decide con datos falsos (por ejemplo, creer que hay agua cuando no) |
| **Disponibilidad** | Panel y alertas del nivel de agua | Un corte justo cuando baja la cisterna impide reaccionar a tiempo; el ganado necesita el agua |
| **Trazabilidad** | Quién creó, asignó o completó cada tarea | Permite aclarar responsabilidades sin conflicto entre trabajadores |

### 3.2 Política de autenticación y autorización (reemplaza la «matriz» de 10.3)

**Autenticación**

- Inicio de sesión con usuario y contraseña de Django; contraseñas almacenadas con hash.
- Reglas de contraseña: largo mínimo, no común y no solo numérica `[CONFIRMAR largo mínimo]`.
- Cuentas autorregistradas **inactivas** hasta su aprobación; cuentas dadas de baja no pueden ingresar.
- El cierre de sesión se hace por formulario `POST` con token CSRF.
- Las lecturas del sensor se autentican con una **clave de API** en el encabezado `X-API-KEY`, distinta de las cuentas de personas.

**Autorización: matriz de roles y permisos**

Revisen los cargos reales de la app: el informe habla de «secretario» y «trabajador», pero el modelo tiene admin, supervisor y trabajador. Usen los mismos nombres en todo el informe.

| Recurso o acción | Administrador / secretario | Supervisor | Trabajador |
|---|---|---|---|
| Iniciar sesión | Sí | Sí | Sí |
| Registrar usuarios y personal, aprobar cuentas | Sí | `[CONFIRMAR]` | No |
| Dar de baja personal | Sí (no a sí mismo) | `[CONFIRMAR]` | No |
| Crear tareas y asignarlas | Sí | `[CONFIRMAR]` | No |
| Ver listado de tareas (todas, con prioridad a las propias) | Sí | Sí | Sí, solo lectura de las ajenas |
| Marcar una tarea como completada | `[CONFIRMAR]` | `[CONFIRMAR]` | Solo las propias |
| Registrar asistencia | No aplica | No aplica | Sí (propia, una vez al día) |
| Consultar historial de asistencia | Todos | Todos | Solo el propio |
| Ver nivel de la cisterna | Sí | Sí | Sí |
| Ver historial de alertas | Sí | Sí | `[CONFIRMAR]` |
| Recibir correo de alerta de nivel | Sí | Sí | No |
| Modificar lecturas del sensor | No | No | No |

### 3.3 Amenazas, escenarios y mitigaciones (reemplaza la matriz de amenazas)

Las categorías están tomadas del **OWASP Top 10** (por nombre, para no depender del año de la lista).

| # | Amenaza | Escenario concreto en el fundo | Categoría OWASP | Mitigación | Estado |
|---|---|---|---|---|---|
| A1 | Fuerza bruta de contraseñas | Alguien prueba claves hasta entrar a una cuenta del secretario | Identification and Authentication Failures | Hash, reglas de contraseña, cuentas inactivas hasta aprobar | Implementado. Bloqueo por intentos: **futuro** |
| A2 | Acceso a módulos sin permiso | Un trabajador escribe a mano la URL de «Crear tarea» | Broken Access Control | Verificación de cargo en cada vista | Implementado `[CONFIRMAR]` |
| A3 | Inyección SQL | Un valor malicioso en el filtro de fechas o en un formulario | Injection | ORM con consultas parametrizadas y validación de formularios | Implementado |
| A4 | Script en la página (XSS) | Un nombre de tarea con código HTML | Injection (XSS) | Auto-escape de las plantillas de Django | Implementado |
| A5 | Envío de formularios falsificados | Un enlace externo que completa una tarea por el trabajador | Broken Access Control / CSRF | Token CSRF y métodos `POST` para acciones que cambian datos | Implementado |
| A6 | Lecturas falsas del sensor | Alguien envía un POST con un nivel inventado | Software and Data Integrity Failures | Clave de API, validación de rango y de estado | Implementado `[CONFIRMAR]` |
| A7 | Filtración de claves | Subir el `.env` al repositorio | Security Misconfiguration | Secretos en `.env`, ignorado por Git | Implementado |
| A8 | Configuración insegura en producción | `DEBUG` activo muestra detalles internos | Security Misconfiguration | `DEBUG` desactivado, HTTPS y `check --deploy` | Definido para el despliegue |
| A9 | Escalada de privilegios | Un usuario cambia su propio cargo a administrador | Broken Access Control | Nadie puede cambiar su propio cargo ni darse de baja | Implementado |
| A10 | Caída del servicio o de la red | El fundo pierde Wi-Fi y no llegan lecturas | (Disponibilidad) | Alerta si no hay lecturas por cierto tiempo `[CONFIRMAR si existe]` | Futuro |

### 3.4 Estándares de codificación segura (reemplaza «3 prácticas genéricas»)

**Estándares adoptados (nombrados):**

- **OWASP Application Security Verification Standard (ASVS)**, como lista de verificación de referencia.
- **Checklist de despliegue y guía de seguridad de Django** (`python manage.py check --deploy`).
- **PEP 8** para el estilo de código Python.

**Reglas y ejemplo de código** (reemplacen por su código real, tomen estos como forma):

| Regla | Ejemplo |
|---|---|
| Control de acceso por rol en cada vista administrativa | Decorador que lanza `PermissionDenied` si el cargo no corresponde |
| Comparar claves en tiempo constante | `hmac.compare_digest` |
| Secretos fuera del código | `config("SECRET_KEY")` con `python-decouple` |
| Operaciones multi-registro atómicas | `transaction.atomic()` |
| Nunca armar SQL con texto | Filtros del ORM (`filter(campo__gte=valor)`) |

```python
# Control de acceso por cargo (ejemplo: reemplazar por el decorador real de core/)
from functools import wraps
from django.core.exceptions import PermissionDenied

def cargo_requerido(*cargos):
    def decorador(vista):
        @wraps(vista)
        def envoltura(request, *args, **kwargs):
            if not request.user.is_authenticated or request.user.cargo not in cargos:
                raise PermissionDenied
            return vista(request, *args, **kwargs)
        return envoltura
    return decorador
```

```python
# Validación de la clave de API del microcontrolador
import hmac
from django.conf import settings

def api_key_valida(request):
    enviada = request.headers.get("X-API-KEY", "")
    return hmac.compare_digest(enviada, settings.API_KEY_SENSOR)  # [CONFIRMAR nombre del ajuste]
```

```python
# Secretos y modo de depuración desde variables de entorno
from decouple import config

SECRET_KEY = config("SECRET_KEY")
DEBUG = config("DEBUG", default=False, cast=bool)
```

```python
# Operación que modifica varios registros: todo o nada
from django.db import transaction

with transaction.atomic():
    asignacion.save()
    # ...otras escrituras relacionadas
```

### 3.5 Impacto ético y profesional de **cada** medida (reemplaza 10.2)

El criterio pide integrar la ética **en cada medida de seguridad**, no un párrafo aparte. Usen esta tabla:

| Medida de seguridad | Impacto ético y profesional | Referencia |
|---|---|---|
| Control de acceso por roles | Principio de mínimo acceso: cada persona ve solo lo que necesita. Protege la privacidad del personal y evita que un trabajador acceda a datos de otros | Ley 19.628 (vigente); Código de ética de la ACM |
| Protección del RUT (validación y acceso restringido) | Los datos personales se tratan solo para la finalidad declarada (gestión del personal) y con acceso limitado | Ley 19.628. La Ley 21.719 la reemplaza `[ver nota legal]` |
| Registro de asistencia opcional y simple | Proporcionalidad: se registra lo necesario, sin vigilancia excesiva ni barreras técnicas para personas con poca experiencia digital | Principio de finalidad y de proporcionalidad |
| Tareas visibles para todos | Transparencia que evita que dos personas hagan lo mismo (el problema original del fundo). Se evita convertirlo en ranking de rendimiento entre personas | Código de ética de la ACM (no causar daño) |
| Validación de lecturas y alertas por correo | Veracidad de la información y responsabilidad sobre un recurso crítico (agua para el ganado) | Código de ética de la ACM (honestidad) |
| Baja de cuentas | Cuando una persona deja el fundo, pierde acceso: protege tanto al fundo como a la persona | Mínimo privilegio |

**Nota legal (verificada al 4-12-2026):** la Ley 19.628 sigue vigente. La Ley 21.719, publicada el 13-12-2024, reemplaza a la anterior, pero su entrada en vigencia fue **postergada al 15-10-2027** por la Ley 21.855, publicada el 23-11-2026. Confírmenlo en el sitio de la Biblioteca del Congreso Nacional (bcn.cl) antes de entregar, porque es un tema que se ha movido.


---

## BLOQUE 4: Necesidades, tendencias, priorización, historias, requisitos y metodología (Evaluación 1)

### 4.1 Necesidades TI con buenas prácticas de la industria (criterio 1.1.1.1, hoy 1.95/5)

El informe nombra las necesidades pero casi no ancla cada una a una **buena práctica o estándar**. Agreguen esta tabla al final del 3.1:

| Necesidad TI | Buena práctica o estándar de la industria | Cómo se aplica en el proyecto |
|---|---|---|
| Control de personal, asistencia y tareas | Gestión visual del flujo de trabajo (Kanban) y fuente única de información | Un solo sistema para asignar, ver y cerrar tareas, evitando duplicar el trabajo |
| Usabilidad para personal con poca experiencia digital | Diseño centrado en el usuario (ISO 9241-210) y criterios de accesibilidad WCAG (contraste, tamaño de botones, no depender solo del color) | Botones grandes, texto legible, estados con color **y** texto, flujo de pocos pasos |
| Monitoreo del nivel de agua | Telemetría IoT periódica con umbrales y alertas por **cambio de estado** | Lecturas del sensor, estados lleno/medio/crítico y aviso por correo |
| Seguridad de la información | Tríada de confidencialidad, integridad y disponibilidad (ISO/IEC 27001) y OWASP Top 10 | Roles, hash de contraseñas, clave de API del dispositivo, validación de datos |
| Calidad del software | Modelo de calidad ISO/IEC 25010 | Los requisitos no funcionales se clasifican con esas características (ver 4.5) |
| Datos personales | Ley 19.628 de protección de la vida privada | Minimización: solo los datos necesarios del personal, con acceso restringido |
| Gestión del desarrollo | Metodología ágil y control de versiones | Kanban y Git con ramas por funcionalidad |

### 4.2 Tendencias y su impacto (criterio 1.1.1.2, hoy 3.65/5)

Hoy hay dos tendencias y su impacto está explicado en general. Reemplacen por esta tabla, que agrega impacto concreto y limitaciones:

| Tendencia | Qué es | Impacto en el Fundo San Carlos | Cómo se refleja en el proyecto | Limitación o riesgo |
|---|---|---|---|---|
| Agricultura de precisión e IoT de bajo costo | Sensores y microcontroladores económicos que reportan datos en tiempo real | Pasar de revisar la cisterna en terreno a verla en pantalla y recibir aviso antes de que falte agua | Sensor ultrasónico y microcontrolador con Wi-Fi, y alertas | Depende de la señal Wi-Fi del predio y de proteger el sensor de la humedad |
| Digitalización de la gestión del personal | Reemplazar registros manuales por flujos digitales simples | Menos tareas duplicadas y más claridad de quién hace qué | Asistencia con un botón y asignación de tareas con estado | Exige que el personal adopte la herramienta |
| Aplicaciones web adaptables (mobile-first) | Una sola web que funciona en celular y escritorio, sin instalar nada | El personal la usa desde el teléfono que ya tiene | Interfaz con Tailwind, aside en escritorio y navegación inferior en móvil | Requiere conexión a internet |
| Datos y servicios en la nube | Bases de datos y servicios gestionados, sin servidor propio | Menos mantenimiento y acceso desde cualquier lugar | Base de datos en la nube `[CONFIRMAR]` | Latencia y dependencia de un proveedor externo |

Para cada tendencia pueden agregar un **indicador de éxito acordado con el cliente** (por ejemplo, «tiempo desde que baja el nivel hasta que alguien se entera»). No inventen cifras: si no hay línea base, escriban que se medirá en terreno.

### 4.3 Priorización justificada (criterio 1.1.1.3, hoy 1.95/5)

La tabla actual tiene dos incoherencias: marca «Alta» a recursos hídricos pero lo justifica como «complementario», y justifica «Baja» a la leche diciendo que es «el núcleo económico». Reemplácenla por una **matriz con criterios**:

**Criterios y pesos:** impacto en la operación (40 %), urgencia (25 %), factibilidad técnica en el plazo (25 %) y control del fundo sobre el proceso (10 %). Escala de 1 a 5. Puntaje ≥ 4 es Alta, entre 3 y 3,9 es Media, menor que 3 es Baja.

| Necesidad TI | Impacto (40 %) | Urgencia (25 %) | Factibilidad (25 %) | Control (10 %) | **Puntaje** | Prioridad |
|---|---|---|---|---|---|---|
| Control de personal, asistencia y tareas | 5 | 4 | 5 | 5 | **4,75** | Alta |
| Monitoreo de recursos hídricos | 4 | 5 | 4 | 5 | **4,35** | Alta |
| Monitoreo del área de crianza de terneros | 3 | 3 | 3 | 4 | **3,10** | Media |
| Gestión de calidad de la leche | 4 | 2 | 1 | 1 | **2,45** | Baja |

> Estos puntajes son una **propuesta**: ajústenlos a lo que dijo el cliente en la entrevista del 04/09/2026 y justifiquen cada nota en una frase. Lo importante es que el criterio sea explícito.

**Justificación de la leche (reemplaza la actual):** alto impacto económico, pero el control de calidad lo realiza Colun, por lo que el fundo no puede intervenir en ese proceso y queda fuera del alcance.

### 4.4 Historias de usuario (criterios 1.1.2.4 a 1.1.2.6)

**Adaptación a usuarios finales (1.1.2.6):** agreguen una tabla de perfiles antes de las historias.

| Perfil | Características del contexto | Implicancia de diseño |
|---|---|---|
| Trabajador | Personal en terreno, en general de mayor edad y con poca experiencia digital, que usa el celular | Pantallas simples, botones grandes, pocos pasos, solo lo importante en el inicio `[CONFIRMAR con el cliente]` |
| Secretario o administrativo | Planifica y asigna tareas, revisa el avance | Listados con filtros y resumen |
| Supervisor | Vigila el recurso hídrico y recibe las alertas | Aviso por correo y vista del estado de la cisterna |
| Administrador técnico (programadores) | Soporte y mantención | Acceso completo y trazabilidad |

**Ajustes a las historias existentes** (roles y criterios, que es lo que pide 1.1.2.5):

- **H1:** el actor es «usuario del sistema», no solo «secretario». Agregar un criterio sobre cuentas inactivas.
- **H4:** hoy tiene **un solo criterio**. Reemplazar por:
  1. El sistema debe listar las tareas del usuario y mostrar también las de los demás en solo lectura, priorizando las propias `[CONFIRMAR]`.
  2. El inicio debe mostrar las tareas programadas para el día.
  3. Solo el trabajador asignado puede marcar su tarea como completada, con confirmación previa.
  4. Al completarla, el estado cambia y queda visible en el historial.
- **H7:** el actor son todos los roles (no solo el secretario). Reemplazar criterios por: (1) medidor visual del nivel en el menú principal, (2) refleja la última lectura en menos de 2 segundos, (3) el estado se indica con color **y** texto. Además, corregir «estanco» por «estanque».

**Historias nuevas** (incluyan solo las que queden implementadas):

| H8 | Planificar tareas por frecuencia |
| --- | --- |
| **Como** secretario, **Quiero** definir si una tarea es única, diaria, semanal o mensual, **Para** no recrear a mano las tareas que se repiten en el fundo. |  |
| Criterios de aceptación |  |
| 1. | Al crear una tarea, el sistema debe solicitar su frecuencia. |
| 2. | Si es semanal, debe indicarse el día de la semana, y si es mensual, el día del mes. |
| 3. | El listado de tareas debe poder filtrarse por frecuencia. |

| H9 | Organizar las tareas por momento del turno |
| --- | --- |
| **Como** trabajador, **Quiero** ver mis tareas agrupadas en inicio, durante y fin del turno, **Para** saber qué hacer en cada etapa de mi jornada sin confundirme. |  |
| Criterios de aceptación |  |
| 1. | Cada tarea debe tener asociado un momento del turno (inicio, durante o fin). |
| 2. | El listado del día debe mostrarse agrupado por momento del turno. |
| 3. | El listado debe poder filtrarse por momento del turno. |

| H10 | Recibir alertas del nivel de agua |
| --- | --- |
| **Como** supervisor, **Quiero** recibir un correo cuando la cisterna cambie de estado (lleno, medio o crítico), **Para** actuar antes de que falte agua para el ganado. |  |
| Criterios de aceptación |  |
| 1. | El sistema debe clasificar el nivel en lleno (90 % o más), medio y crítico (menos de 40 %) `[CONFIRMAR umbrales]`. |
| 2. | Debe enviarse un aviso solo cuando cambia el estado, sin duplicados mientras el estado se mantenga. |
| 3. | El aviso debe llegar a los usuarios con cargo administrador y supervisor. |
| 4. | Cada aviso debe quedar registrado como alerta en el sistema. |

| H11 | Revisar el avance de las tareas por fechas |
| --- | --- |
| **Como** secretario o supervisor, **Quiero** filtrar las tareas por rango de fechas y ver un resumen de pendientes y completadas, **Para** revisar el avance del personal de un vistazo. |  |
| Criterios de aceptación |  |
| 1. | El sistema debe mostrar tarjetas con el total, las pendientes y las completadas del rango elegido. |
| 2. | Debe existir un filtro «desde» y «hasta», y una opción para limpiarlo. |
| 3. | Una fecha inválida o un rango invertido no debe provocar un error. |

### 4.5 Requisitos: relación con las necesidades (criterio 1.1.3.9) y ajustes

**Requisitos nuevos** (según lo que quede implementado): F15 frecuencia de tareas, F16 momento del turno, F17 alertas de nivel por correo, F18 filtros por fecha y resumen de tareas.

**Requisitos no funcionales: renumerar de NF1 a NF6** (hoy parten en NF°13) y clasificarlos con **ISO/IEC 25010**, con una métrica medible cada uno:

| N° | Nombre | Característica ISO 25010 | Métrica |
|---|---|---|---|
| NF1 | Usabilidad | Capacidad de uso | Texto legible, botones grandes, tareas clave en pocos pasos |
| NF2 | Fiabilidad del hardware | Fiabilidad | El sensor resiste humedad y gases propios del ambiente |
| NF3 | Rendimiento | Eficiencia de desempeño | Lectura visible en menos de 2 s, listados en menos de `[2 s]` |
| NF4 | Escalabilidad y mantenibilidad (hoy «Estabilidad») | Mantenibilidad | Agregar sensores sin rediseñar la base |
| NF5 | **Seguridad** (nuevo: hoy falta) | Seguridad | Roles, contraseñas con hash, protección CSRF y clave de API |
| NF6 | **Compatibilidad** (nuevo) | Compatibilidad | Funciona en navegadores actuales de celular y escritorio |

**Matriz de trazabilidad** (agregar al final del capítulo 5):

| Necesidad | Objetivo del proyecto | Historias | Requisitos | Pruebas |
|---|---|---|---|---|
| Control de personal y tareas | Centralizar asistencia y asignación para evitar sobrecarga y trabajo duplicado | H1 a H6, H8, H9, H11 | F3 a F14, F15, F16, F18, NF1 | 1a, 1b, 4 a 12, 18 a 20 |
| Recursos hídricos | Ver el nivel de la cisterna en tiempo real y recibir alertas preventivas | H7, H10 | F1, F2, F17, NF2, NF3 | 2, 3, 13 a 17, 21, 22 |
| Seguridad (transversal) | Proteger datos y accesos | H1 | F3, F4, F14, NF5 | 1a, 1b, 5, 13, 19, 20 |

### 4.6 Metodología (criterios 1.1.4.10 a 1.1.4.12)

**Comparación con criterios ponderados (1.1.4.12, hoy 1.95/5).** La tabla actual describe cada metodología pero no «compara» con un resultado. Agreguen esta matriz debajo de la existente:

| Criterio | Peso | Kanban | Scrum | Cascada | XP |
|---|---|---|---|---|---|
| Adecuación a un equipo de 3 personas | 25 % | 5 | 3 | 2 | 3 |
| Flexibilidad ante cambios de prioridad | 20 % | 5 | 4 | 1 | 5 |
| Carga de ceremonias y burocracia | 15 % | 5 | 2 | 4 | 3 |
| Visibilidad del avance | 15 % | 5 | 4 | 2 | 3 |
| Curva de aprendizaje | 15 % | 5 | 3 | 4 | 2 |
| Entregas parciales en plazos cortos | 10 % | 4 | 5 | 2 | 4 |
| **Puntaje ponderado** | 100 % | **4,90** | 3,40 | 2,40 | 3,35 |

**Conclusión para pegar:**

> Kanban obtiene el mayor puntaje ponderado (4,90 sobre 5). Scrum y XP aportan buenas prácticas, pero su estructura de roles y ceremonias es excesiva para un equipo de tres integrantes con plazos académicos cortos, y Cascada no permite ajustar prioridades. Del enfoque Scrum se adopta la revisión periódica de avances con el cliente y el profesor, sin adoptar el marco completo.

**Relación con el cliente y la problemática (1.1.4.11)**

| Solicitud o característica del cliente | Cómo responde Kanban |
|---|---|
| El fundo priorizó solo dos necesidades y puede reordenarlas | Las prioridades se cambian en el tablero sin esperar un ciclo fijo |
| Usuarios con poca experiencia digital | Entregas pequeñas que se validan una a una, evitando cambios bruscos de interfaz |
| Proyecto que combina software y hardware, con riesgos distintos | El límite de trabajo en curso evita avanzar en ambos frentes a medias |
| Equipo de tres, sin roles formales | No exige roles ni reuniones obligatorias |

---

## BLOQUE 5: Prototipo, interfaz y guía de estilo

### Lo que dijo el profe
- **E2:** «5 capturas estáticas, sin Figma ni HTML navegable. Faltan PIN, panel de asistencia y calendario.» «No documentan guía de estilo ni adaptación a otros tamaños.» «Hay una entrevista y un acta genérica. No hay retroalimentación sobre el diseño.»

### 5.1 Reemplazar la sección 11 (Mockups)

1. Incluir el **diseño del profesor** (las dos imágenes) como punto de partida, con su descripción.
2. Incluir **capturas reales** de la app final, por rol (administrativo y trabajador) y en dos tamaños (escritorio y celular).
3. Eliminar o corregir el texto de los mockups viejos (hoy habla de umbrales de 30 % y 20 % y de «ajustes»; tiene que coincidir con los 3 estados reales).

### 5.2 Prototipo interactivo funcional

La mejor respuesta es que **la aplicación misma es el prototipo funcional**. Documéntenlo así:

> El prototipo interactivo es la propia aplicación web desarrollada, ejecutable en un servidor local `[o en la URL de despliegue]`. Se adjunta un video con el recorrido de las interacciones clave `[enlace]`.

| Interacción clave | Pantalla | Resultado |
|---|---|---|
| Iniciar sesión | Login | Acceso al panel según el cargo |
| Ver el nivel de la cisterna | Inicio / Sensor estanque | Medidor con estado en color y texto |
| Revisar tareas con filtro y resumen | Tareas | Tarjetas, filtro por fechas y listado |
| Crear una tarea | Crear tarea | Tarea con nombre, descripción, fecha, frecuencia y momento del turno |
| Asignar una tarea | Asignar tarea | Asignación pendiente al trabajador |
| Completar una tarea | Tareas | Estado cambia a completada |
| Registrar asistencia | Inicio del trabajador | Registro de la jornada |
| Consultar el calendario | Calendario | Tareas completadas por día |
| Gestionar personal | Personal | Alta, edición, baja y perfil |

Graben un video corto de pantalla (2 a 3 minutos) recorriendo esta tabla: es la evidencia más barata de «prototipo funcional» y sirve también para la defensa.

### 5.3 Guía de estilo (sale directo de su `base.html`)

| Elemento | Definición |
|---|---|
| Color principal | Verde esmeralda: `#059669` (botones y acentos), `#047857` (hover) |
| Neutros | Fondo `#f8fafc`, texto `#0f172a` y `#334155`, bordes `#e2e8f0` |
| Estados | Pendiente en ámbar (`#f59e0b`), completada en verde, crítico en rojo; **siempre con etiqueta de texto e ícono**, no solo color |
| Tipografía | Fuente sans-serif del sistema; títulos extrabold de 30 px, texto base de 18 px |
| Componentes | Botones grandes con esquinas redondeadas, tarjetas con borde de color por estado, íconos Boxicons |
| Navegación | Aside fijo en escritorio, con enlaces simples; navegación inferior en celular |
| Accesibilidad | Anillo de foco visible en todos los controles, contraste alto, tamaños táctiles amplios |
| Marco técnico | Tailwind CSS y plantillas Django (`base.html` como layout común) |

### 5.4 Adaptabilidad a otros tamaños

> El diseño es responsive: bajo 768 px (punto de quiebre `md` de Tailwind) el aside se reemplaza por una barra de navegación inferior y un menú «Más»; sobre ese ancho se muestra el aside fijo. La interfaz respeta las áreas seguras de los teléfonos con pantalla completa.

Agreguen una tabla de **dispositivos y navegadores probados** con lo que realmente usaron: `[COMPLETAR]`.

### 5.5 Retroalimentación integrada en el diseño

**Fuente 1: el docente (ya la tienen).** El diseño del dashboard que entregó el profesor es retroalimentación sobre su diseño. Documenten el antes y el después:

| Retroalimentación | Cambio realizado | Estado |
|---|---|---|
| Aside simple con Calendario, Tareas, Sensor estanque, Alertas y Personal | Aside sin desplegables, con esos accesos | `[COMPLETAR]` |
| Tarjetas resumen en la parte superior | Tarjetas de total, pendientes y completadas en Tareas | `[COMPLETAR]` |
| Barra de filtros por fecha y estado | Filtro por rango de fechas (el de estado: `[COMPLETAR]`) | `[COMPLETAR]` |
| Botón «+ nueva tarea» | Botones «Crear tarea» y «Asignar tarea» para roles administrativos | `[COMPLETAR]` |
| Medidor del estanque | Medidor de nivel con 3 estados | `[COMPLETAR]` |
| Perfil de usuario | Botón de perfil en el header | `[COMPLETAR]` |

Incluyan capturas de la **versión anterior y la nueva** lado a lado.

**Fuente 2: usuarios reales.** Hagan una sesión corta (aunque sea de 15 minutos) con el cliente o con una o dos personas que representen al personal: que usen la app con tareas concretas (iniciar sesión, ver una tarea, completarla) y registren qué les costó. Plantilla de acta:

| Campo | Contenido |
|---|---|
| Fecha y lugar | `[COMPLETAR]` |
| Participantes (rol) | `[COMPLETAR]` |
| Tareas que se pidió hacer | `[COMPLETAR]` |
| Dificultades observadas | `[COMPLETAR]` |
| Cambios hechos por esto | `[COMPLETAR]` |

> No fabriquen esta sesión: si no alcanza a hacerse antes de la entrega, dejen solo la Fuente 1 y declaren la sesión con usuarios como trabajo siguiente.

### 5.6 Cumplimiento de lineamientos funcionales y estéticos

Tabla de verificación contra el diseño del docente y su guía de estilo:

| Lineamiento | Cumple | Dónde se ve |
|---|---|---|
| Aside con Calendario, Tareas, Sensor estanque, Alertas y Personal | `[ ]` | `base.html` |
| 4 tarjetas resumen | `[ ]` | `[COMPLETAR]` |
| Filtros por fecha y estado | `[ ]` | Tareas |
| Acción «nueva tarea» | `[ ]` | Tareas |
| Medidor del estanque y listado | `[ ]` | Inicio |
| Consistencia de colores, tipografía y componentes | `[ ]` | Guía de estilo |

---

## BLOQUE 6: Base de datos

### Lo que dijo el profe
- **E2:** «ER conceptual, modelo relacional con PK/FK. **Falta el modelo físico real** y hay **inconsistencias entre diagramas**.» «Solo parte relacional. No hay mención a datos no estructurados.»
- **E3:** estructura y optimización/normalización en nivel 2.

### 6.1 Modelo físico real (reemplaza el texto de 7.3)

La sección 7.3 hoy describe «un computador local y un servicio en la nube», que es **infraestructura, no un modelo físico**. Un modelo físico es la definición real de las tablas. Sáquenla desde la base:

```bash
# Esquema real de las tablas creadas por Django
python manage.py inspectdb > esquema.py
# SQL de una migración concreta
python manage.py sqlmigrate tareas 0001
```

Si la base está en Supabase, también pueden exportar el esquema desde su panel (editor SQL o vista de tablas).

Una tabla por entidad con este formato:

| Tabla | Columna | Tipo | Nulo | Clave | Restricción o índice |
|---|---|---|---|---|---|
| `Tarea` | `id` | `[COMPLETAR]` | No | PK | |
| `Tarea` | `nombreTarea` | `[COMPLETAR]` | No | | |
| `Tarea` | `descripcion` | `[COMPLETAR]` | Sí | | |
| `Tarea` | `fechaProgramada` | `[COMPLETAR]` | No | | Índice (filtro por fechas) |
| `Tarea` | `frecuencia`, `momento_turno` | `[COMPLETAR]` | `[COMPLETAR]` | | Nuevos campos |
| `Asignacion` | `tarea`, `personal`, estado | `[COMPLETAR]` | No | FK, FK | Única por (tarea, personal) |
| … | | | | | `Usuario`, `Personal`, `Asistencia`, `Cisterna`, `LecturaSensor`, `Alerta` |

### 6.2 Consistencia entre diagramas

El profe marcó inconsistencias. Hagan esta verificación y corrijan lo que no coincida:

| Entidad | Diagrama de clases | ER | Relacional | Físico | ¿Mismo nombre y atributos? |
|---|---|---|---|---|---|
| Usuario | | | | | |
| Personal | | | | | |
| Asistencia | | | | | |
| Tarea (con frecuencia y momento del turno) | | | | | |
| Asignación | | | | | |
| Cisterna | | | | | |
| LecturaSensor | | | | | |
| Alerta | | | | | |

### 6.3 Normalización (sección nueva 7.5)

> El modelo se encuentra en tercera forma normal. Todos los atributos son atómicos (1FN); en las relaciones con clave compuesta ningún atributo depende solo de una parte de la clave (2FN) y ningún atributo no clave depende de otro atributo no clave (3FN). Las decisiones concretas fueron: (1) separar `Usuario` (credenciales y cargo) de `Personal` (datos de la persona) en una relación uno a uno, para no mezclar la autenticación con los datos personales; (2) separar `Tarea` (qué hay que hacer) de `Asignación` (quién la hace y en qué estado), para no repetir nombre y descripción por cada persona asignada; (3) separar `LecturaSensor` de `Cisterna`, ya que una cisterna tiene muchas lecturas y sus datos fijos no se repiten en cada una; (4) registrar las `Alerta` como entidad propia relacionada con la cisterna. `[CONFIRMAR contra sus diagramas finales]`

### 6.4 Optimización (misma sección 7.5)

| Medida | Para qué |
|---|---|
| Índice en `fechaProgramada` de `Tarea` | Acelera el filtro por rango de fechas |
| Índice compuesto (cisterna, fecha) en `LecturaSensor` | Acelera «última lectura» y el historial |
| Restricciones únicas (RUT, correo, tarea por persona) | Evitan duplicados desde la base de datos |
| `select_related` en las vistas | Evita una consulta por cada fila (problema N+1) |
| Paginación de listados | Controla el tiempo de respuesta con muchos registros |
| Resumir o archivar lecturas antiguas | Controla el crecimiento de la tabla de lecturas |

```python
# Índices en el modelo (ejemplo)
class Meta:
    indexes = [models.Index(fields=["fechaProgramada"])]
```

> Si usan una base en la nube y notaron lentitud, midan el tiempo de las vistas antes y después de aplicar estas medidas y regístrenlo en 9.3 y 9.5. Un «antes y después» real vale más que la lista.

### 6.5 Bases estructuradas y no estructuradas (criterio 2.1.4.9)

Elijan **una** de estas dos opciones, según lo que realmente hagan:

**Opción A (recomendada si les da el tiempo: es un cambio chico).** Agregar a `LecturaSensor` un campo JSON (`JSONField`) con el mensaje completo que envía el microcontrolador:

> Los datos estructurados (usuarios, personal, tareas, asistencias y lecturas) se almacenan en tablas relacionales con integridad referencial. Además, cada lectura del sensor conserva el mensaje original recibido en un campo JSON, lo que permite almacenar datos semiestructurados cuyo formato puede variar al incorporar nuevos sensores sin modificar la tabla.

**Opción B (si no implementan nada).** Justificar sin afirmar lo que no existe:

> El sistema utiliza exclusivamente una base relacional, porque los datos son interrelacionados y requieren integridad referencial. Como mejora para la segunda etapa se contempla incorporar almacenamiento no estructurado o semiestructurado (por ejemplo, registros crudos de sensores o fotografías de los criaderos de terneros), para lo cual podría usarse un almacén de documentos o campos JSON de la propia base.

---

## BLOQUE 7: Arquitectura 4+1 y tecnologías

### Lo que dijo el profe
- **E2:** «Las 5 vistas están, pero con huecos serios. **No hay diagrama de secuencia.**» «Solo justifican el sensor. No declaran la plataforma de la app, el backend, el motor de BD, la nube ni el microcontrolador.»

### 7.1 Qué ajustar en cada vista

| Vista | Qué falta o está desalineado | Acción |
|---|---|---|
| Lógica (clases) | Atributos nuevos de `Tarea` y entidades del sensor | Actualizar con `frecuencia`, `momento_turno`, `Cisterna`, `LecturaSensor` y `Alerta` |
| Procesos | No hay diagrama de secuencia | Agregar los dos de abajo |
| Desarrollo (componentes) | Debe mostrar el microcontrolador y el envío de correo | Incluir navegador, apps de Django, base de datos, microcontrolador y servicio de correo |
| Física (despliegue) | El informe habla de «computador local y nube» sin definir cuál es el real | Dibujar **su** despliegue real (ver 7.4) |
| Escenarios (casos de uso) | Roles distintos a los de la app | Actores: trabajador, administrativo, supervisor, y el microcontrolador como actor externo |

Agreguen también una tabla corta de trazabilidad entre vistas:

| Vista | Pregunta que responde | Requisitos que cubre |
|---|---|---|
| Lógica | ¿Qué información maneja el sistema? | F1 a F18 |
| Procesos | ¿Cómo fluye la información? | F2, F5, F9, F10, F17 |
| Desarrollo | ¿Cómo se organiza el código? | NF4 |
| Física | ¿Dónde se ejecuta y cómo se conecta? | NF2, NF3 |
| Escenarios | ¿Quién hace qué? | H1 a H11 |

### 7.2 Diagramas de secuencia (pegar el código en mermaid.live y exportar como imagen)

**Secuencia 1: lectura del sensor y alerta.** Ajusten si el cálculo del porcentaje se hace en el microcontrolador y no en el servidor.

```mermaid
sequenceDiagram
    autonumber
    participant S as Sensor ultrasónico
    participant M as Microcontrolador
    participant A as API Django (/api/lecturas/)
    participant D as Base de datos
    participant C as Servicio de correo
    participant U as Admin y supervisor
    S->>M: Pulso de eco (tiempo de rebote)
    M->>A: POST con distancia medida y X-API-KEY
    A->>A: Valida clave de API y rango de la lectura
    alt Clave inválida o lectura fuera de rango
        A-->>M: Rechaza la petición
    else Lectura válida
        A->>A: Calcula el nivel y el estado (lleno, medio, crítico)
        A->>D: Guarda la lectura
        opt Cambió el estado respecto de la lectura anterior
            A->>D: Registra la alerta
            A->>C: Envía el correo
            C-->>U: Aviso del nivel de la cisterna
        end
        A-->>M: 201 Creado
    end
```

**Secuencia 2: inicio de sesión y cierre de una tarea.**

```mermaid
sequenceDiagram
    autonumber
    actor T as Trabajador
    participant W as Navegador
    participant V as Django (vistas)
    participant D as Base de datos
    T->>W: Ingresa usuario y contraseña
    W->>V: POST login con token CSRF
    V->>D: Verifica credenciales y cuenta activa
    D-->>V: Usuario y cargo
    alt Credenciales inválidas o cuenta inactiva
        V-->>W: Mensaje de error
    else Acceso correcto
        V-->>W: Panel según el cargo
    end
    T->>W: Marca una tarea como completada
    W->>V: POST completar tarea
    V->>D: ¿La asignación pertenece al usuario?
    alt Es suya y está pendiente
        V->>D: Actualiza el estado (transacción)
        V-->>W: Confirmación
    else No le pertenece
        V-->>W: Acceso denegado
    end
```

### 7.3 Tecnologías y herramientas justificadas (sección nueva 6.6)

| Capa | Tecnología | Para qué | Por qué se eligió (y alternativa descartada) | Proyección futura |
|---|---|---|---|---|
| Aplicación y backend | Python y Django | Lógica, autenticación, formularios, migraciones | Trae autenticación, protección CSRF y ORM listos y facilita el desarrollo en equipo. Se descartó construir todo con un framework más liviano por mayor esfuerzo en seguridad | Agregar módulos (terneros, purines) como nuevas apps |
| Interfaz | Plantillas de Django, Tailwind CSS y Boxicons | Web adaptable a celular y escritorio | Una sola base de código, sin instalar nada. Se descartó una aplicación móvil nativa por costo y mantención | Convertir en aplicación instalable (PWA) |
| Base de datos | `[CONFIRMAR: PostgreSQL en Supabase / Oracle]` | Almacenar usuarios, tareas, lecturas y alertas | Datos interrelacionados con integridad referencial. Se descartó una base NoSQL por la naturaleza relacional de los datos | Nuevas tablas para más sensores |
| Microcontrolador | LOLIN (WEMOS) D1 mini, ESP8266 `[CONFIRMAR]` | Leer el sensor y enviar por Wi-Fi | Wi-Fi integrado y bajo costo | Reemplazable por un modelo con más pines |
| Sensor | `[CONFIRMAR: HC-SR04 / JSN-SR04T]` | Medir la distancia al nivel del agua | Medición sin contacto con el agua, económico. Se descartó la sonda de presión por costo y complejidad | Un sensor por estanque o pozo |
| Comunicación | HTTP con JSON y clave de API | Enviar lecturas al servidor | Simple y soportado por el microcontrolador. Se descartó MQTT por requerir un servidor adicional | Cifrado con HTTPS en producción |
| Notificaciones | Correo electrónico (SMTP) | Avisar cambios de estado | Los usuarios no necesitan instalar nada. Se descartó Telegram porque el personal es de mayor edad y con poca experiencia digital | Otros canales si el cliente lo pide |
| Configuración | `python-decouple` y archivo `.env` | Mantener claves fuera del código | Evita filtrar secretos al repositorio | Gestor de secretos en producción |
| Pruebas | Django TestCase, Postman, Apache JMeter, Coverage | Funcionales, de API, de carga y de cobertura | Cada herramienta cubre un tipo de prueba distinto | Integración continua |
| Gestión y versiones | Git, GitHub, tablero Kanban (`[Trello / Jira]`) y Visual Studio Code | Colaboración y seguimiento | Estándares de la industria y gratuitos | |
| Despliegue | `[COMPLETAR: servidor definido]` | Poner el sistema en producción | `[COMPLETAR]` | |

> **Ojo con el sensor:** el informe elige el HC-SR04 en la sección 3.1 pero el plan de pruebas habla del JSN-SR04T. Hay que decidir **uno**. El JSN-SR04T tiene una sonda sellada pensada para humedad, que es el entorno de una cisterna, mientras que el HC-SR04 no es resistente al agua. Si el prototipo se armó con HC-SR04 pero la instalación final llevaría JSN-SR04T, escríbanlo así, tal cual: «prototipo con HC-SR04, instalación definitiva con JSN-SR04T por su sonda sellada».

### 7.4 Coherencia del despliegue (vista física y modelo de datos)

Hoy el informe dice cosas distintas: 7.3 y 9.1 mencionan una base en la nube, y 7.4 dice «Oracle local». Definan **una sola** realidad y úsenla en 6.4, 6.6, 7.3, 7.4, 9.1 y las conclusiones:

> El sistema se ejecuta en `[servidor local del fundo / servicio de alojamiento]`, con la base de datos en `[Supabase (PostgreSQL) / instancia local de Oracle]`. El microcontrolador se conecta por Wi-Fi a la red del predio y envía sus lecturas por HTTP al servidor. Los usuarios acceden desde el navegador de su celular o computador.

---

## BLOQUE 8: Cronograma, dependencias y responsables

### Lo que dijo el profe
- **E2:** «5 fases con 8 tareas y fechas en una Gantt (19/10 a 11/11). **No hay responsable por tarea.** Tabla T1 a T8 con prioridad y predecesora. Sin justificación por fila, sin ruta crítica, **y no coincide con la Gantt.**»

El informe actual tiene T1 a T9 y **no incluye ninguna tarea del sensor**, siendo la mitad del proyecto. Reemplacen la tabla del 8.4:

| ID | Tarea | Responsable | Inicio | Fin | Predecesora | Prioridad | Justificación |
|---|---|---|---|---|---|---|---|
| T1 | Configuración de Django y la base de datos | `[COMPLETAR]` | | | Ninguna | Alta | Base de todos los módulos |
| T2 | Autenticación y control de acceso por roles | `[COMPLETAR]` | | | T1 | Alta | Todo lo demás depende de saber quién es el usuario |
| T3 | Gestión de personal, usuarios y asistencia | `[COMPLETAR]` | | | T2 | Alta | Necesidad prioritaria del fundo |
| T4 | Creación y asignación de tareas (con frecuencia y momento del turno) | `[COMPLETAR]` | | | T2 | Alta | Núcleo del control de personal |
| T5 | Listado de tareas con filtros, resumen y adaptación móvil | `[COMPLETAR]` | | | T4 | Alta | Lo que usa el trabajador a diario |
| T6 | Montaje del sensor y programa del microcontrolador | `[COMPLETAR]` | | | T1 | Alta | Se puede avanzar en paralelo al software |
| T7 | Endpoint de lecturas, alertas por correo y medidor del estanque | `[COMPLETAR]` | | | T2, T6 | Alta | Cubre la segunda necesidad prioritaria |
| T8 | Calendario mensual e histórico de tareas | `[COMPLETAR]` | | | T5 | Media | Complementa el seguimiento |
| T9 | Rediseño del dashboard según el diseño del docente | `[COMPLETAR]` | | | T3, T5, T7, T8 | Media | Integra todo en una sola vista |
| T10 | Ejecución del plan de pruebas y documentación de resultados | `[COMPLETAR]` | | | T9 | Alta | Valida los requisitos antes de desplegar |
| T11 | Despliegue y pruebas en terreno | `[COMPLETAR]` | | | T10 | Media | Cierre del proyecto |

**Ruta crítica** (la cadena más larga de dependencias): **T1 → T2 → T4 → T5 → T8 → T9 → T10 → T11**. Cualquier atraso en esas tareas atrasa la entrega. T3, T6 y T7 tienen holgura porque avanzan en paralelo. **Confírmenla con las duraciones reales:** si el sensor (T1 → T6 → T7 → T9) resulta más largo que la cadena de tareas, la ruta crítica pasa por ahí.

**Responsables:** asignen nombres según lo que declara la sección 8.3 (un integrante en backend y base de datos, otro en interfaces y seguridad, otro en pruebas, documentación y monitoreo hídrico).

**Gantt** (generen el real con las mismas IDs y fechas de la tabla; **las fechas de abajo son solo de ejemplo**):

```mermaid
gantt
    title Cronograma FundoTask (fechas de ejemplo, reemplazar por las reales)
    dateFormat YYYY-MM-DD
    axisFormat %d/%m
    section Base
    T1 Configuración Django y BD      :t1, 2026-10-19, 4d
    T2 Autenticación y roles          :t2, after t1, 5d
    section Personal y tareas
    T3 Personal y asistencia          :t3, after t2, 6d
    T4 Creación y asignación          :t4, after t2, 6d
    T5 Listado, filtros y móvil       :t5, after t4, 5d
    T8 Calendario e histórico         :t8, after t5, 4d
    section Recursos hídricos
    T6 Sensor y microcontrolador      :t6, after t1, 7d
    T7 Endpoint, alertas y medidor    :t7, after t6, 6d
    section Cierre
    T9 Rediseño del dashboard         :t9, after t8, 4d
    T10 Pruebas y resultados          :t10, after t9, 4d
    T11 Despliegue y terreno          :t11, after t10, 3d
```

**Además:** el texto del capítulo 9 dice «cinco fases secuenciales» pero no las lista. Escríbanlas con sus fechas y qué tareas contiene cada una (por ejemplo: Fundamentos, Personal y tareas, Recursos hídricos, Integración y dashboard, Pruebas y despliegue). Y ajusten la frase que dice que el sensor es «una segunda etapa»: el sensor de la cisterna **sí** es parte de esta etapa; lo que queda para la segunda etapa son otros sensores (pozo de purines, criaderos).

---

## BLOQUE 9: Formato del informe final y referencias

### Lo que dijo la rúbrica
E3 «Elaboración del informe final»: nivel 2 (cumple parcialmente el formato base). **No tengo el formato base que entregó el profe**, así que lo de abajo es un control general; compárenlo contra esa pauta.

### 9.1 Errores concretos que encontré

| Dónde | Problema | Corrección |
|---|---|---|
| Títulos de capítulos | Algunos en minúscula: «2 contexto de la empresa…», «3 diagnóstico de necesidades TI», «4 historias de usuario», «6.1 vista lógica» | Mismo formato en todos los títulos |
| 2.2 | «limitar el **alcalde**» | «alcance» |
| 4 (H7) | «sensor ultrasónico **estanco**» | «estanque» |
| 5 | Requisitos no funcionales numerados **NF°13 a NF°16** | NF1 a NF6 |
| 6.5.1 | «y **accedes** a los datos» | «acceder» |
| 11 | «si el nivel **bajá**» | «baja» |
| 3.1 | «Hc-sr04» | «HC-SR04» |
| 9.1 | «WI-FI», «Iot», «Junit» | «Wi-Fi», «IoT» y quitar JUnit |
| 3.3 | El párrafo empieza con «para asegurar…» en minúscula | Mayúscula inicial |
| 2.3 (Acta) | El proyecto se llama «Sistema de Control y Automatización Agrícola», pero en la app es «FundoTasks» y en el resto, otro nombre | **Un solo nombre** en todo el documento |
| 2.3 (Acta) | Sin fecha ni cargo del representante del fundo | Agregar la fecha (04/09/2026) y el cargo |
| 1 (Resumen) | La frase «tienen una ‘prueba de calidad’ antes de que la leche se venda» es confusa | Reescribir |
| 12 (Conclusiones) | Habla de «parámetros ambientales» (no se miden) y de «seleccionar el sensor» como próximo paso (ya está seleccionado) | Actualizar con lo realmente hecho y los resultados |
| 13 (Anexos) | «Documentación:» está vacío | Incluir acta, evidencias de pruebas, enlace al repositorio y manual de instalación |

### 9.2 Elementos de formato que suelen pedirse

- Índice automático y numeración de páginas.
- Cada figura y tabla con número, título y fuente (por ejemplo, «Figura 3. Diagrama de componentes. Fuente: elaboración propia»).
- Referencias bibliográficas en un formato único (APA).
- Mismo tipo de letra, interlineado y estilos de títulos en todo el documento.
- Las imágenes de los diagramas legibles al exportar a PDF.

### 9.3 Referencias sugeridas (todas verificables)

- OWASP Foundation. *OWASP Top 10.* https://owasp.org/www-project-top-ten/
- OWASP Foundation. *Application Security Verification Standard (ASVS).* https://owasp.org/www-project-application-security-verification-standard/
- Django Software Foundation. *Security in Django.* https://docs.djangoproject.com/en/stable/topics/security/
- Django Software Foundation. *Deployment checklist.* https://docs.djangoproject.com/en/stable/howto/deployment/checklist/
- ISO/IEC 25010:2011. *Systems and software engineering: Systems and software quality models.*
- ISO/IEC 27001. *Information security management systems.*
- Anderson, D. J. (2010). *Kanban: Successful Evolutionary Change for Your Technology Business.* Blue Hole Press.
- ACM. (2018). *ACM Code of Ethics and Professional Conduct.* https://www.acm.org/code-of-ethics
- Biblioteca del Congreso Nacional de Chile. *Ley 19.628 sobre protección de la vida privada* y *Ley 21.719 sobre protección y tratamiento de los datos personales.* https://www.bcn.cl

---

## BLOQUE 10: Preguntas orales (3 criterios «Responde preguntas»)

Los tres están en nivel 3. Respondan **en voz alta y sin leer**; cada integrante tiene que poder contestar cualquier pregunta sobre cualquier módulo.

| # | Pregunta probable | Dónde está la respuesta |
|---|---|---|
| 1 | ¿Por qué Kanban y no Scrum? | Matriz ponderada del 8.2 |
| 2 | ¿Cómo evitan que un trabajador haga lo que no le corresponde? | Matriz de roles (3.2) y decorador de cargo |
| 3 | ¿Qué pasa si alguien envía lecturas falsas al servidor? | Amenaza A6 y casos 13 y 14 |
| 4 | ¿Cómo calculan el nivel de agua y qué pasa en los extremos? | Caso 2 y caso 15 |
| 5 | ¿Por qué una base relacional y no NoSQL? | 7.4 y 6.5 |
| 6 | ¿Por qué correo y no WhatsApp o Telegram? | Tabla de tecnologías (7.3) |
| 7 | ¿Qué falló en las pruebas y qué corrigieron? | Sección 9.3 |
| 8 | ¿Cómo normalizaron la base de datos? | 6.3 |
| 9 | ¿Qué datos personales guardan y qué ley aplica? | 3.5 y nota legal |
| 10 | ¿Qué cambiarían para la segunda etapa? | Conclusiones |
| 11 | ¿Cómo repartieron el trabajo y cómo lo prueban? | 2.3 y el tablero Kanban |
| 12 | Explícame este archivo o esta vista línea por línea | Cada uno su módulo |

> Si usaron herramientas de IA para parte del código, prepárense para explicarlo línea por línea: «lo generó la herramienta» no sirve como respuesta en una defensa.

---

## Checklist final antes de subir (domingo, meta 20:00)

**Contenido**
- [ ] 9.3 completo, con evidencias, y 9.4 y 9.5 escritas con datos reales
- [ ] Plan de pruebas corregido (sin JUnit, sin «ASISTENCIA», casos con estado)
- [ ] Capítulo de implementación y documentación técnica
- [ ] Matriz de roles, amenazas con OWASP y estándares nombrados con código
- [ ] Ética por medida de seguridad, con la nota legal verificada
- [ ] Priorización con matriz, historias nuevas, NF renumerados y trazabilidad
- [ ] Matriz ponderada de metodologías
- [ ] Prototipo (video y capturas reales), guía de estilo y retroalimentación documentada
- [ ] Modelo físico real, normalización y tratamiento de datos no estructurados
- [ ] Dos diagramas de secuencia y tabla de tecnologías
- [ ] Cronograma con responsables, ruta crítica y Gantt coherente con la tabla

**Coherencia**
- [ ] Un solo sensor (HC-SR04 o JSN-SR04T) en todo el documento
- [ ] Una sola base de datos y un solo despliegue en todo el documento
- [ ] Roles con los mismos nombres que la app
- [ ] Mismo nombre del proyecto en portada, acta y anexos
- [ ] Todos los diagramas coinciden entre sí

**Formato**
- [ ] Errores de la tabla 9.1 corregidos
- [ ] Índice, figuras numeradas y referencias
- [ ] PDF exportado y revisado visualmente