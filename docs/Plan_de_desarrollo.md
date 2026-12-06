# Plan de desarrollo: FundoTask (Proyecto Integrado)

> **Versión express:** como el plazo es el domingo 06-12 a las 23:59, el plan prioriza lo que más mueve la nota (informe alineado a la rúbrica + dashboard funcional) y deja explícito qué se corta si falta tiempo. Si la fecha límite fuera el domingo 13-12, avísame y lo estiro.

| | |
|---|---|
| **Proyecto** | FundoTask: gestión de personal, tareas y monitoreo de cisterna, Fundo San Carlos |
| **Asignatura / Profesor** | Proyecto Integrado / Javier Hardy |
| **Equipo** | Millaray Arredondo, Benjamín Barra, Juan Pablo Alvarado |
| **Inicio del plan** | Miércoles 02-12-2026 |
| **Entrega límite** | **Domingo 06-12-2026, 23:59** (recuperar la nota de 2.4 a un máximo de 5.0). Meta real: subir antes de las 20:00 |
| **Días disponibles** | 4 y medio: mié 02 (noche), jue 03, vie 04, sáb 05 y dom 06 |
| **Metodología** | Kanban (como dice el informe): Pendiente → En proceso → Finalizado, máximo 3 tareas en proceso por persona |

---

## 1. Objetivo y alcance

Dos entregables en paralelo y con la misma fecha límite:

1. **App**: pasar el dashboard actual a un dashboard más limpio y profesional, siguiendo el diseño del profesor, y adaptar las tareas por **frecuencia** (diaria, semanal, mensual) y por **momento del turno** (inicio, durante, fin).
2. **Informe**: corregirlo siguiendo las rúbricas y retroalimentaciones anteriores, y actualizarlo para que coincida con lo que realmente quedó en la app.

**Fuera de alcance:** calidad de la leche, criaderos de terneros, pozo de purines, segunda etapa de sensores.

---

## 2. Resumen de cambios

| # | Cambio | Dónde impacta |
|---|---|---|
| 1 | Dashboard nuevo según diseño del profesor | `base.html`, `inicio.html`, plantillas de tareas/sensor/alertas |
| 2 | Tareas por frecuencia: diaria, semanal, mensual | Modelo `Tarea`, formulario, listado, calendario |
| 3 | Tareas por momento del turno: inicio, durante, fin | Modelo `Tarea`, listado, vista del trabajador |
| 4 | Instalar Antigravity | Entorno de desarrollo |
| 5 | Informe corregido según rúbrica y feedback previo | Todo el documento (ver sección 7) |

---

## 3. Diseño del profesor: qué es cada pieza

Lo que se ve en el wireframe y cómo se traduce a la app:

| Elemento del wireframe | Qué es | De dónde sale el dato | Quién lo ve |
|---|---|---|---|
| **Sidebar** | Calendario, Tareas, Sensor estanque, Alertas, Personal | Rutas ya existentes (la de Alertas falta o hay que armarla) | Según rol |
| **4 tarjetas verdes (8, 45, 4, 18%)** | KPIs resumen | Ver supuestos abajo | Admin / supervisor |
| **Barra amarilla de filtros** | Fecha (desde/hasta) y estado (completada, etc.) | Querystring sobre el listado de tareas | Admin / supervisor |
| **Botón azul "+ nueva tarea"** | Abre un panel lateral (flecha hacia el rectángulo amarillo) | Formulario de creación de tarea | Admin / supervisor |
| **Panel amarillo grande a la derecha** | Panel lateral (drawer) con el formulario de nueva tarea | `Tarea` + `Asignación` | Admin / supervisor |
| **Gauge (velocímetro)** | Nivel del estanque, con zonas rojo / amarillo / verde | `LecturaSensor` más reciente | Todos |
| **Recuadro "Listado"** | Listado de tareas, afectado por los filtros | `Tarea` / `Asignación` | Según rol |

### Supuestos que hay que confirmar con el profe

Las 4 tarjetas no tienen etiqueta en el wireframe. Propuesta:

| Tarjeta | Propuesta |
|---|---|
| **8** | Tareas del día |
| **45** | Tareas completadas del mes |
| **4** | Alertas activas (o trabajadores presentes hoy) |
| **18%** | Nivel actual del estanque (coincide con la aguja en rojo del gauge) |

La segunda imagen del wireframe reemplaza el gauge y el listado por bloques de colores (amarillo y azul): es la misma estructura, solo marcando dónde van.

### Propuesta de vistas por rol

Tu requisito anterior era que el inicio fuera **solo lo importante** (tareas del día + asistencia) porque los usuarios son personas mayores. El diseño del profe es un dashboard completo. Para no contradecir ninguno de los dos:

- **Admin / supervisor** → dashboard completo del profe (KPIs, filtros, gauge, listado, panel lateral).
- **Trabajador** → vista simplificada: botón de asistencia + tareas del día agrupadas en *Inicio / Durante / Fin del turno* + gauge del estanque.

Conviene mostrarle esto al profe antes de construirlo.

---

## 4. Tareas por frecuencia y por momento del turno

### 4.1 Qué se necesita

| Dato nuevo en `Tarea` | Valores | Para qué |
|---|---|---|
| **Frecuencia** | Única, diaria, semanal, mensual | Saber cuándo "toca" la tarea |
| **Momento del turno** | Inicio, durante, fin | Agrupar la lista del trabajador y filtrar |
| **Día de la semana** (si es semanal) | Lunes a domingo | Saber qué día se repite |
| **Día del mes** (si es mensual) | 1 a 31 | Saber qué día se repite |

Son campos nuevos en la tabla existente, **no tablas nuevas**, así que el diagrama de clases solo cambia en atributos.

### 4.2 Matriz de ejemplo (a validar con el cliente)

| | Inicio del turno | Durante el turno | Fin del turno |
|---|---|---|---|
| **Diaria** | Revisar nivel de la cisterna | Tareas del ordeño | Dejar el área limpia y ordenada |
| **Semanal** | Revisión de equipos | Mantención programada | Reporte semanal |
| **Mensual** | Inspección general | Revisión de infraestructura | Cierre mensual |

> Los ejemplos son ilustrativos. Las tareas reales hay que sacarlas del cliente o de lo que ya tienen cargado.

### 4.3 Decisión técnica pendiente

¿Cómo se "repite" una tarea recurrente?

- **Opción A (propuesta):** la tarea recurrente es una plantilla. Al entrar el primer usuario del día se generan las asignaciones que tocan ese día. No necesita cron ni Celery.
- **Opción B:** calcular "toca hoy" al vuelo con una regla, sin guardar instancias. Más simple, pero el historial y el calendario mensual se complican.

Si el tiempo aprieta, se corta a solo campo + filtro + agrupación (ver sección 5). Con la Opción A el calendario y el histórico (H5, F11, F12) siguen funcionando igual.

### 4.3.1 Desafío para vos (backend)

Antes de implementarlo, escribí en papel qué pasa en estos casos y qué debería hacer el sistema:

1. Una tarea diaria que nadie completó ayer: ¿se acumula o se da por perdida?
2. Una tarea mensual el día 31 en un mes de 30 días.
3. Dos personas asignadas a la misma tarea de inicio de turno: ¿cuenta como una o como dos completadas en el KPI "45"?

---

## 5. Plan por fases (versión express)

### Cronograma

```mermaid
gantt
    title Plan FundoTask (miércoles 02 al domingo 06 de diciembre de 2026)
    dateFormat YYYY-MM-DD
    axisFormat %d/%m

    section Preparación
    Antigravity, Kanban y checklist de rúbrica     :p1, 2026-12-02, 1d

    section Informe
    Inconsistencias con la app y rúbrica           :i1, 2026-12-02, 2d
    Contenido nuevo, mockups y diagramas           :i2, 2026-12-04, 1d
    Pruebas 9.3, anexos y ortografía               :i3, 2026-12-05, 1d
    Revisión final contra rúbrica y subida         :i4, 2026-12-06, 1d

    section App backend
    Campos frecuencia y momento, filtros           :b1, 2026-12-03, 1d
    Datos de KPIs y recurrencia mínima             :b2, 2026-12-04, 1d

    section App frontend
    Layout, sidebar, KPIs y gauge                  :f1, 2026-12-03, 1d
    Listado, panel lateral y vista trabajador      :f2, 2026-12-04, 1d

    section Cierre de la app
    Banner de alertas y pruebas con pantallazos    :c1, 2026-12-05, 1d

    section Hito
    Congelar funcionalidades (sáb 14:00)           :milestone, m1, 2026-12-05, 0d
    Entrega límite (dom 23:59)                     :milestone, m2, 2026-12-06, 0d
```

### Qué se corta si falta tiempo (en este orden)

1. Conexión real del Arduino: se demuestra con lecturas enviadas por Postman al endpoint.
2. Recurrencia automática de tareas: queda solo el campo de frecuencia, el filtro y la agrupación en pantalla.
3. Vista dedicada de "Alertas" (queda el banner en el inicio).
4. Vista simplificada del trabajador (queda el mismo dashboard con menos opciones).

**No se corta nunca:** correcciones del informe según rúbrica, sección 9.3 con pantallazos, dashboard con el layout del profe, campos de frecuencia y momento del turno.

---

### Mié 02 (noche): preparación

- [ ] Pasarme la **rúbrica** y las **retroalimentaciones anteriores** (con eso se arma la lista real de correcciones)
- [ ] **Instalar Antigravity** (sección 6)
- [ ] Rama `feature/dashboard` en Git
- [ ] Tablero Kanban con columnas Pendiente / En proceso / Finalizado (máx. 3 en proceso por persona)
- [ ] Repartir áreas (sección 8)
- [ ] Informe: empezar por las inconsistencias de la sección 7.1 (sensor, roles, base de datos, alertas)

### Jue 03: base de la app + correcciones del informe

**Backend (Benjamín)**
- [ ] Campos nuevos en `Tarea`: frecuencia, momento del turno (y día de semana / de mes si aplica) + migración
- [ ] Formulario y vista de creación con los campos nuevos
- [ ] Filtros en el listado: fecha desde/hasta, estado, frecuencia, momento del turno

**Frontend (Clau)**
- [ ] `base.html` con sidebar (Calendario, Tareas, Sensor estanque, Alertas, Personal) y barra superior
- [ ] 4 tarjetas KPI (con valores de ejemplo mientras llegan los datos reales)
- [ ] Gauge del estanque conectado a la última lectura

**Informe (equipo)**
- [ ] Aplicar la lista de correcciones de la rúbrica
- [ ] Corregir sección 7.1 completa y los errores de redacción de la 7.4

### Vie 04: dashboard completo + contenido nuevo del informe

**Backend**
- [ ] Datos de las tarjetas KPI
- [ ] Recurrencia mínima de tareas (si no alcanza, se corta, ver arriba)
- [ ] Tests con Django TestCase para filtros y permisos

**Frontend**
- [ ] Listado agrupado por *Inicio / Durante / Fin del turno*
- [ ] Barra de filtros conectada
- [ ] Panel lateral "+ nueva tarea"
- [ ] Revisar en celular

**Informe**
- [ ] Agregar H8 y H9, F15 y F16 (sección 7.2)
- [ ] Reemplazar mockups por el diseño final (capturas reales de la app)
- [ ] Actualizar diagramas de clases, ER y relacional con los campos nuevos
- [ ] Cronograma con fechas reales (usar el Gantt)

### Sáb 05: pruebas y cierre de la app

- [ ] Banner de alerta de nivel en `inicio.html`
- [ ] `python manage.py test` y guardar la salida
- [ ] Probar el endpoint del sensor con Postman
- [ ] **Pantallazos** de cada prueba
- [ ] Llenar sección 9.3 y corregir la tabla de pruebas (7.3)
- [ ] Anexos
- [ ] **14:00: congelar funcionalidades.** Después solo se arreglan errores
- [ ] Último commit de la app, sin `.env` ni claves en el repo

### Dom 06: revisión final y subida

- [ ] Recorrer la **rúbrica punto por punto** (sección 7.5) y marcar cada uno
- [ ] Lectura completa del informe (ortografía y numeración)
- [ ] Exportar a PDF y revisar que los diagramas se vean
- [ ] Probar la app en un equipo que no sea el de desarrollo
- [ ] **Subir antes de las 20:00.** Las 23:59 son solo margen de emergencia (plataformas que se caen, archivos que pesan mucho, etc.)


## 6. Antigravity

- [ ] Descargar e instalar desde el sitio oficial
- [ ] Iniciar sesión y abrir la carpeta del proyecto FundoTask
- [ ] Verificar que `.env` esté en `.gitignore` y **no compartir claves ni credenciales** con ninguna herramienta de IA
- [ ] Probarlo primero en algo chico (por ejemplo, una plantilla) antes de usarlo en el backend

**Regla de trabajo:** úsenlo como ayudante, no como reemplazo. Ya les pasó que un proyecto hecho todo con IA no se pudo defender. Para la defensa, cada integrante tiene que poder explicar cada vista, modelo y ruta que esté en el proyecto. Si no lo podés explicar, no lo aceptes.

---

## 7. Correcciones al informe

Detectadas al leer el documento. Orden sugerido: primero lo que contradice a la app, luego lo que pida la rúbrica.

### 7.1 Inconsistencias con lo que realmente hay en la app (prioridad alta)

| Dónde | Problema | Qué hacer |
|---|---|---|
| 3.1 y 9.1 | El sensor aparece como **HC-SR04** en un lado y **JSN-SR04T** en otro | Elegir el que realmente se usa y unificar todo |
| 3.1, 4, 5, 10.3 | Roles: el informe dice **secretario y trabajador** | Revisar que coincidan con los de la app (admin / supervisor / trabajador) |
| 7.3 y 9.1 | Mencionan "servicio de almacenamiento en la nube" | Hoy todo va en la base Oracle; quitar la nube o explicar qué parte sí lo usa |
| 11 (Mockups) | Alertas: "menos de 30% recomienda verificar, menos de 20% notifica" | Alinear con los 3 estados reales (lleno, medio, crítico) y con el correo a admin/supervisor |
| 11 (Mockups) | Mockups describen una versión anterior | Reemplazar por el diseño final del dashboard (sección 3) |
| 10.1 | Dice que el RUT se **almacena cifrado** | Verificar que sea cierto; si no, cambiar la redacción |

### 7.2 Contenido nuevo que falta

| Dónde | Qué agregar |
|---|---|
| 4 (Historias de usuario) | **H8** tareas por frecuencia (diaria, semanal, mensual) y **H9** tareas por momento del turno, con criterios de aceptación |
| 5 (Requerimientos) | **F15** y **F16** para esas dos funcionalidades; requerimiento de filtros del dashboard |
| 6.1.1 y 7 (Diagramas) | Actualizar clases, ER y relacional con los campos nuevos de `Tarea` (no pude ver los diagramas, solo el texto) |
| 8.4 (Cronograma) | Agregar fechas reales (usar el Gantt de arriba) |
| 9 (Plan de desarrollo) | El texto habla de "cinco fases" pero no las lista con sus fechas |
| 9.1 (Casos de prueba) | Agregar casos para recurrencia, filtros y alertas |
| 9.3 | Está **vacío**: completar con resultados reales y pantallazos |
| 13 (Anexos) | "Documentación:" está vacío |

### 7.3 Errores en la tabla de pruebas (9.1)

- Prueba 2: usa **JUnit**, pero el proyecto es Django. Cambiar a Django TestCase.
- Prueba 4: dice que el cambio se guarda en la tabla **ASISTENCIA**, pero es una prueba de tareas (debería ser la tabla de asignación de tareas).
- Prueba 1: la descripción mezcla dos casos y se entiende mal. Separar en dos.
- La sección de tipos de pruebas menciona Kotest y JUnit: sacarlos si no se usan.

### 7.4 Redacción y formato

- Sección 2.2: "alcalde" → **alcance**
- Sección 4 (H7) y 5: "estanco" → **estanque**
- Sección 6.5.1: "accedes" → **acceder**
- Sección 11: "nivel bajá" → **baja**
- Requerimientos no funcionales numerados **NF°13 a NF°16**: deberían partir en NF1
- Títulos de sección en minúscula ("contexto de la empresa...", "historias de usuario"): unificar el formato
- Revisar que la sección 3.3 empiece con mayúscula

### 7.5 Rúbrica y retroalimentación anterior

> **Falta pegar acá:** los puntos de la rúbrica y los comentarios del profe de entregas anteriores.

| Criterio de la rúbrica / comentario del profe | Dónde se cumple en el informe | Estado |
|---|---|---|
| _(completar)_ | | ☐ |
| _(completar)_ | | ☐ |
| _(completar)_ | | ☐ |

---

## 8. Reparto de trabajo

| Área | Responsable propuesto |
|---|---|
| Backend: modelos, vistas, rutas, formularios, API | Benjamín |
| Frontend: plantillas, Tailwind, dashboard | Clau (con revisión de Benjamín) |
| Sensor y conexión Arduino | Por asignar |
| Pruebas, pantallazos, sección 9.3 | Por asignar |
| Informe: correcciones y diagramas | Equipo (repartir por sección) |
| Revisión final contra la rúbrica | Todo el equipo |

---

## 9. Riesgos

| Riesgo | Probabilidad | Mitigación |
|---|---|---|
| Plazo muy corto (4 días y medio) | Alta | Lista de recortes de la sección 5; congelar el sábado 14:00 |
| Rúbrica o feedback sin revisar a tiempo | Alta | Pasarla hoy; sin ella no se sabe qué corregir primero |
| Informe y app quedan desfasados | Alta | Dejar mockups y pruebas para el final, con capturas reales |
| Intentar todo y no terminar nada | Alta | Tablero Kanban con máx. 3 tareas en proceso por persona |
| Arduino no conecta (ya dio HTTP -1) | Media | Lecturas simuladas por Postman para la demostración |
| Código que nadie entiende | Media | Regla de la sección 6: cada uno explica lo que sube |
| Falla la plataforma de entrega a última hora | Baja | Subir antes de las 20:00, no a las 23:50 |
| Claves filtradas en el repo | Baja | `.env` en `.gitignore`, revisar antes de subir |

## 10. Criterio de "terminado"

**App**
- [ + ] El dashboard se parece al diseño del profesor
- [ + ] Las tareas se pueden crear con frecuencia y momento del turno
- [ + ] El trabajador ve sus tareas agrupadas por inicio / durante / fin
- [  ] El gauge refleja la última lectura del sensor
- [ + ] Las alertas llegan por correo a admin/supervisor
- [ + ] Funciona en celular

**Informe**
- [ ] Todas las contradicciones de la sección 7.1 resueltas
- [ ] Sección 9.3 completa con pantallazos
- [ ] Mockups finales incluidos
- [ ] Cada punto de la rúbrica marcado como cumplido
- [ ] Sin errores de ortografía ni de numeración
- [ ] Subido antes de las 20:00 del domingo 06-12