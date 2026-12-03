## 1.0.15

Indicador y Leyenda de Última Cancha Jugada por Equipo al Programar Partidos.

- **Indicador de Última Cancha (`última cancha`)**: En los formularios para programar partido (`Programar Partido`), editar partido (`Editar Partido`) y actualizar resultado (`Registrar Resultado`), se muestra junto al indicador de descansos (`descanso xN`) una etiqueta con la última cancha y fecha en que jugó cada equipo (ej. `La Raza · 1 dic`, o `Sin cancha previa`), con detalle completo al pasar el cursor.
- **Alerta de Rotación de Cancha**: Cuando la liga cuenta con más de una cancha y la cancha seleccionada en el formulario coincide con la última cancha donde jugó el equipo, el distintivo se resalta en color ámbar con la etiqueta `(misma cancha)` en tiempo real para facilitar la rotación de sedes.
- **Soporte en Matriz de Enfrentamientos**: En el modal de programación desde la matriz (`matrixMatchModal`), ambos equipos muestran su insignia de última cancha debajo del conteo de descansos.
- **Opciones Configurables por Liga**: En la pestaña de Configuración de cada liga (debajo de *Establecer límite de jugadores por equipo*) se agregaron los checkboxes **Mostrar descansos en agendar y modificar partido** y **Mostrar cancha de último partido en agendar y modificar partido** para mostrar u ocultar estos indicadores según la preferencia de cada administrador.

## Modificado
* ligapro_manager/ligapro_manager.py
* ligapro_manager/models/league.py
* ligapro_manager/forms/league.py
* ligapro_manager/utils/helpers.py
* ligapro_manager/routes/match.py
* ligapro_manager/routes/league.py
* ligapro_manager/templates/match_form.html
* ligapro_manager/templates/match_result_form.html
* ligapro_manager/templates/league_detail.html
* ligapro_manager/static/js/match_form.js
* ligapro_manager/static/js/league_detail.js
* README.md
* CHANGELOG.md
* VERSION

## 1.0.14

Agrupación y Organización de Ligas por Carpetas en el Dashboard (por Cancha, Día o Categoría).

- **Botón "Agrupar Ligas"**: Se añadió un nuevo botón junto a "Nueva Liga" en el Dashboard principal que abre un modal intuitivo para crear o gestionar carpetas organizadoras.
- **Creación y Edición de Carpetas**:
  - Permite asignar nombre personalizado (ej. "Cancha La Raza", "Liga Lunes", etc.) con botones de sugerencias rápidas.
  - Selección de paleta de colores para identificar cada carpeta visualmente.
  - Selector de ligas con buscador en tiempo real, opciones de "Seleccionar todas" / "Ninguna" y conteo dinámico.
  - Opción de editar el nombre, color y ligas de cualquier carpeta en cualquier momento.
  - Eliminación segura con confirmación, garantizando que borrar una carpeta no elimina las ligas ni sus datos.
- **Navegación por Pestañas y Vistas en el Inicio**:
  - Barra de pestañas interactiva en la parte superior para filtrar al instante por carpeta ("Todas", cada carpeta con su color e insignia de cantidad, y "Sin agrupar").
  - Conmutador de vista: "Por Carpetas" (secciones independientes para cada carpeta con sus tarjetas y acciones) o "Todas" (cuadrícula completa con etiquetas de carpeta y soporte de reordenamiento Drag & Drop).
  - Insignias de carpeta en cada tarjeta de liga para visualización rápida de pertenencia.

## Modificado
* ligapro_manager/templates/dashboard.html
* ligapro_manager/routes/main.py
* ligapro_manager/models/league_group.py
* VERSION

## 1.0.13

Conteo y Visualización de Descansos por Equipo en Formularios de Partidos (`descanso xN`).

- **Visualización de Descansos Acumulados (`descanso xN`)**: En todos los formularios para programar partido (`Programar Partido`), modificar partido (`Editar Partido`) y actualizar resultado (`Registrar Resultado`), se muestra claramente la cantidad de jornadas que cada equipo ha descansado en el torneo (`descanso x1`, `descanso x2`, etc.).
- **Insignia Debajo de los Selectores**:
  - Los selectores de equipo conservan exclusivamente el nombre limpio del equipo sin textos adicionales.
  - Justo debajo de cada selector de equipo, se muestra una insignia destacada con el conteo de descansos acumulados y entre paréntesis las fechas en que descansó (ej. `[descanso x1] (07/09/2026)`), seguida del historial de rivales previos (`Ya jugó contra: ...`).
- **Soporte en Modal de Matriz y Generador de Jornadas**:
  - En la vista de matriz (`matrixMatchModal`), los equipos enfrentados muestran su insignia de descansos en el encabezado.
  - En el modal de Generación Automática de Jornada, la lista de equipos disponibles para descanso muestra cuántos descansos acumulados lleva cada uno.

## Modificado
* ligapro_manager/utils/helpers.py
* ligapro_manager/routes/match.py
* ligapro_manager/routes/league.py
* ligapro_manager/templates/match_form.html
* ligapro_manager/templates/match_result_form.html
* ligapro_manager/templates/league_detail.html
* ligapro_manager/static/js/match_form.js
* ligapro_manager/static/js/league_detail.js
* VERSION

## 1.0.12

Conservación de Descansos al Regenerar Jornadas y Automatización en Rol de Próximos Partidos.

- **Preservación de Equipos que Descansan al Regenerar**: Al regenerar una jornada existente desde la vista de fechas, el sistema ahora detecta qué equipos estaban descansando y los mantiene en descanso, regenerando los cruces únicamente con los equipos que estaban programados para jugar esa fecha. Además, se preservan los horarios y canchas asignados originalmente.
- **Equipos en Descanso en Próximos Partidos / Rol de Juegos**: Al generar el reporte para compartir de "Próximos Partidos" (tanto en la imagen PNG como en PDF), el sistema ahora detecta e incluye automáticamente qué equipos descansan en la jornada, eliminando la necesidad de añadirlos manualmente en las notas adicionales.

## Modificado
* ligapro_manager/routes/match.py
* ligapro_manager/routes/league.py
* ligapro_manager/templates/share_report.html
* ligapro_manager/templates/share_modal_fragment.html
* ligapro_manager/templates/league_detail.html
* VERSION

## 1.0.11

Mejoras en Reportes Financieros, Exportación y Edición de Partidos.

- **Indicadores de Liguilla**: Se añadió el indicador visual de la etapa de liguilla (4TOS, SEMIS, FINAL, etc.) a los partidos dentro de la Agenda Global, en la exportación PNG y en la exportación a Excel.
- **Descarga PNG por Cancha**: Se rediseñó la Agenda Global, reemplazando el botón global de descarga PNG por botones individuales en el encabezado de cada cancha, permitiendo descargar imágenes separadas fácilmente en dispositivos móviles.
- **Historial de Cruces en Resultados**: El formulario de "Registrar/Editar Resultado" (al que se accede desde Fechas) ahora muestra de manera automática el historial de "Último enfrentamiento" y los equipos contra los que ya jugó el local o visitante seleccionado.
- **Filtro de Equipos en Historial Financiero**: Se incorporó un nuevo filtro por equipos en la sección de "Historial y Deudas". Este filtro se actualiza de manera dinámica (en tiempo real) mostrando únicamente los equipos pertenecientes a las ligas que el usuario haya seleccionado en el filtro de ligas.

## Modificado
* ligapro_manager/routes/match.py
* ligapro_manager/routes/report.py
* ligapro_manager/templates/match_result_form.html
* ligapro_manager/templates/report/global_schedule.html
* ligapro_manager/templates/report/share_global_schedule.html
* ligapro_manager/templates/report/history.html
* VERSION

## 1.0.10

Mejoras en UI de Equipos que Descansan y Modales de Eliminacin.

- **Equipos que Descansan**: Correccin de un error visual donde solo se mostraba a un equipo descansando en la interfaz, ahora se listan dinmicamente todos los equipos que descansaron en la jornada.
- **Corrección de Generación Automtica**: Solucionado un problema en el backend donde la autogeneracin de partidos ignoraba a los equipos seleccionados para descansar (UUIDs).
- **Nuevo Modal de Eliminación**: Reemplazo de las alertas nativas del navegador por un modal elegante y personalizado para eliminar partidos. Para usuarios ULTRA, este modal permite elegir entre un borrado total o un borrado conservando el registro financiero en el Reporte IA.
- **Conservación de Cancha**: Al eliminar un partido y mantener su registro financiero, el sistema ahora guarda correctamente el nombre de la cancha donde se jug para su visualizacin en la Agenda Global.

## Modificado
* ligapro_manager/routes/match.py
* ligapro_manager/routes/match_matrix.py
* ligapro_manager/templates/base.html
* ligapro_manager/templates/league_detail.html
* ligapro_manager/templates/match_form.html
* ligapro_manager/templates/match_result_form.html
* VERSION

## 1.0.9

Gesti�n de Adeudos y Borrado de Jornadas Autom�ticas.

- **Borrado de Jornadas Autom�ticas**: Implementaci�n de la opci�n para borrar por completo una jornada autogenerada, siempre y cuando ninguno de sus partidos haya finalizado (tenga resultado). Tambi�n se incluy� la capacidad de regenerar los enfrentamientos de la jornada usando equipos distintos.
- **Identificaci�n de Deudores en Agenda Global**: En la vista web de la agenda global, al compartir (PNG) y en el Excel exportado, los equipos que presenten adeudos (balance negativo) aparecer�n con su nombre resaltado en color rojo, mejorando la visibilidad para el administrador y los due�os.
- **Ocultamiento de Saldos en Cero**: En el Resumen General Financiero y sus respectivas exportaciones, los equipos y �rbitros cuyo balance llegue exactamente a  dejar�n de mostrarse en la tabla de deudores, limpiando el reporte de informaci�n innecesaria.
- **Informaci�n de Descansos**: Al generar autom�ticamente una jornada en ligas con cantidad impar de equipos, el sistema ahora indica visualmente qu� equipo fue asignado para descansar esa fecha.
- **Resaltado de Enfrentamientos Previos**: En el modal de agendar partidos manuales, el �ltimo enfrentamiento contra cada equipo se resalta en color rojo para una identificaci�n visual r�pida de los cruces previos.

## Modificado
* ligapro_manager/routes/match.py
* ligapro_manager/routes/report.py
* ligapro_manager/templates/league/matches_by_date.html
* ligapro_manager/templates/report/global_schedule.html
* ligapro_manager/templates/report/share_global_schedule.html
* VERSION
## 1.0.8

Generación Automática de Jornadas y Auto-completado de Título.

- **Generación Automática de Jornadas**: Implementación de un botón interactivo y modal en la vista de liga que permite la generación secuencial y automática de una jornada entera. El sistema inteligente busca equipos activos, revisa su historial de partidos previos (evitando repetirlos), maneja descansos si son impares, y escala los horarios basándose en un intervalo configurado (30, 40, 50 mins, etc.).
- **Auto-completado Inteligente en Reportes**: Al intentar compartir el Rol de Juegos (Generar Reporte), el sistema detecta de forma automática cuál fue la jornada más alta registrada y pre-llena la entrada del "Título de Jornada", minimizando la introducción manual de texto.

## Modificado
* `ligapro_manager/routes/match.py`
* `ligapro_manager/routes/league.py`
* `ligapro_manager/templates/league_detail.html`
* `VERSION`

## 1.0.7

Generación Manual de Liguilla y Mejoras en el Footer de Contacto.

- **Generación Manual de Liguilla**: Se implementó una nueva función que permite a los presidentes de liga crear manualmente los cruces de Liguilla (Repechaje, Cuartos, Semis, etc.) asignando equipos uno por uno. Esto permite mayor flexibilidad para torneos con reglas especiales.
- **Botones de Liguilla Estéticos**: Se rediseñaron los botones de acciones de liguilla (Generación Manual, Añadir Ronda, Borrar Liguilla, Avanzar Ronda) para mantener consistencia visual en tamaño y estilos diferenciados por color.
- **Sección de Contacto (Footer)**: Se agregaron íconos oficiales (WhatsApp, Facebook, Correo) en el pie de página de la aplicación, haciéndolo visible globalmente para que los usuarios puedan contactar al administrador del sistema directamente.

## Modificado
* `ligapro_manager/routes/match.py`
* `ligapro_manager/templates/league_detail.html`
* `ligapro_manager/templates/base.html`
* `VERSION`

## 1.0.6

Actualización de Estética en Reportes de Liga y Credenciales "Registro 2".

- **Visibilidad de Canchas**: Se incrementó el tamaño de fuente y mejoró la visibilidad de los nombres de las canchas en los reportes de rol de juegos compartidos (Share Report), facilitando la lectura rápida.
- **Color de Credenciales "Registro 2"**: Se actualizó el esquema de colores de la plantilla de credenciales "Registro 2" para coincidir de manera precisa con los colores de marca personalizados extraídos de referencias visuales.

## Modificado
* `ligapro_manager/templates/share_report.html`
* `ligapro_manager/templates/credentials.html`

## 1.0.5

Filtros Múltiples de Finanzas (Ligas y Canchas) y Arrastrar/Soltar en Dispositivos Móviles.

- **Filtros Múltiples**: Se implementó la selección múltiple interactiva en los módulos de Resumen, Finanzas e Historial. Los dueños de ligas ahora pueden seleccionar varias ligas y/o varias canchas simultáneamente (a través de la librería `Choices.js`) para consolidar la visualización y descarga (Excel/PDF) de datos precisos combinando filtros múltiples (mediante consultas optimizadas `SQL IN` y agrupaciones).
- **Arrastrar y Soltar**: Se optimizó la interfaz de arrastrar y soltar las ligas para dispositivos móviles (SortableJS). Ahora se requiere presionar prolongadamente (delay de 300 ms) sobre una liga en un teléfono móvil para comenzar a ordenarla, evitando que se desplace accidentalmente al hacer scroll hacia abajo en la pantalla.

## Modificado
* `ligapro_manager/routes/report.py`
* `ligapro_manager/templates/report/summary.html`
* `ligapro_manager/templates/report/financials.html`
* `ligapro_manager/templates/report/history.html`
* `ligapro_manager/templates/league/index.html`

## 1.0.4

Preservación de Historial en Agenda Global y Resumen.

- **Inyección en Agenda Global**: Al restablecer o eliminar una liga (exclusivo para usuarios Ultra), los datos financieros y de marcadores guardados en el archivo (vía JSON) se inyectan dinámicamente en la vista de Agenda Global y Compartir Agenda como "Partidos Archivados" de solo lectura, permitiendo visualizar los registros inmutables.
- **Resumen e Historial**: Los partidos archivados también forman parte ahora de la lógica en la sección de Resumen Financiero y en el Historial de Ligas (incluyendo los reportes en Excel). De este modo, los dueños de liga pueden iniciar nuevas temporadas (borrando la liga) pero manteniendo intacta toda la rentabilidad y estadística pasada sin afectar el rendimiento ni el almacenamiento de Railway.
- **Inmutabilidad en UI**: Se deshabilitaron los botones de edición y entradas de pago en la Agenda Global para partidos detectados como archivados (`is_archived`), evitando modificaciones accidentales sobre ligas que ya no existen en la base de datos de operaciones.

## Modificado
* `ligapro_manager/routes/report.py`
* `ligapro_manager/templates/report/global_schedule.html`

## 1.0.3

Implementación de Desglose y Agrupación de Archivos Financieros (Premium Ultra).

- **Desglose de Partidos**: Se modificó la arquitectura de guardado de los Archivos Financieros. Al eliminar o restablecer una liga (si el usuario es Ultra), el sistema ahora guarda el desglose exacto de cada partido que conforma esa estadística (equipos que se enfrentaron, pagos de cada equipo, y descuento del árbitro).
- **Agrupación Inteligente (Lotes)**: Para evitar que la sección de "Archivos Financieros" se sature con múltiples filas por cada fecha/cancha en la que hubo partidos, la interfaz ahora agrupa de forma dinámica todos los partidos en un único "Lote" basado en la fecha y hora exacta en que se archivaron.
- **Borrado Individual y Masivo**: La interfaz agrupada (acordeón) permite desplegar el lote para visualizar todos los partidos, ofreciendo botones independientes y asíncronos (`fetch` API) para borrar un único partido (descontando montos al instante) o el botón principal para borrar permanentemente todo el lote.
- **Optimización de Almacenamiento**: La base de datos omite el guardado de desgloses JSON extensos si el dueño de la liga posee una cuenta Gratuita o Premium estándar, ahorrando sustancialmente almacenamiento en servidores de producción al mantener solo los totales.

## Modificado
* `ligapro_manager/models/archived_finance.py`
* `ligapro_manager/ligapro_manager.py`
* `ligapro_manager/utils/helpers.py`
* `ligapro_manager/routes/report.py`
* `ligapro_manager/templates/report/archived_finances.html`

## 1.0.2

Actualización del Diseño de Credenciales "Registro 2".

- **Rediseño Visual de Registro 2**: Se actualizaron los componentes visuales de la plantilla "Registro 2" de credenciales. El logo y el nombre del equipo ahora ocupan una posición central destacada (con fondo difuminado "glassmorphism") para mayor legibilidad. El nombre del jugador se movió a la parte superior junto con su número, truncando el texto automáticamente. El CURP fue movido debajo de la foto del jugador para una estructura más limpia.
- **Tamaño de Impresión 1:1 Oficial**: Se actualizó el motor de exportación a PDF (`html2pdf`) configurándolo nativamente en formato A4 con dimensiones exactas en milímetros. Esto bloquea el re-escalado automático del navegador y garantiza que al imprimir el archivo, la credencial tenga el tamaño físico internacional estándar CR80 / ID-1 de 8.6 cm x 5.4 cm, igual al de una identificación oficial o INE mexicano, lo cual permite que las copias traseras coincidan a la perfección.

## Modificado
* `ligapro_manager/templates/credentials.html`

## 1.0.1

Historial de Enfrentamientos Previos al Agendar Partidos.

- **Último Enfrentamiento Visual**: Al seleccionar dos equipos en cualquier interfaz de programación de partidos (formulario principal o vista de matriz), el sistema verifica automáticamente si existe un historial entre ambos y despliega visualmente la fecha de su último encuentro. Esto facilita la toma de decisiones para los administradores y mejora el contexto de la rivalidad al momento de calendarizar.
- **Disponibilidad Global**: La validación funciona de forma asíncrona tanto en el formulario de edición tradicional (`match_form`) como dentro del cuadro modal interactivo de la Vista de Matriz (`league_detail`).

## Modificado
* `ligapro_manager/routes/match.py`
* `ligapro_manager/routes/league.py`
* `ligapro_manager/templates/match_form.html`
* `ligapro_manager/templates/league_detail.html`
* `ligapro_manager/static/js/match_form.js`
* `ligapro_manager/static/js/league_detail.js`

## 1.0.0

Sección de Goleadores en la Vista de Equipo y Buscador de Estadísticas.

- **Goleadores del Equipo**: Ahora los delegados (capitanes) y administradores pueden ver una tabla con los máximos anotadores de su propio equipo directamente en la vista "Ver Mi Equipo". Esta lista muestra el nombre, fotografía y cantidad de goles registrados por el administrador, permitiendo un seguimiento más detallado del rendimiento de los jugadores internamente.
- **Buscador en Estadísticas**: Se añadió un buscador dinámico en la sección de estadísticas generales de la liga, tanto para los Goleadores como para los Arqueros Menos Goleados, permitiendo ubicar fácilmente a los jugadores mediante un filtrado en tiempo real.

## Modificado
* `ligapro_manager/routes/team.py`
* `ligapro_manager/templates/team_detail.html`
* `ligapro_manager/templates/league_detail.html`


## 0.16.0

Restricción de Jugadores por Equipo (Premium) y Correcciones Visuales.

- **Límite de Jugadores por Equipo**: Funcionalidad exclusiva para usuarios Premium que permite a los administradores de liga establecer un máximo de jugadores permitidos por equipo.
- **Bloqueo Visual de Jugadores**: Si un equipo excede el límite de jugadores configurado, los jugadores adicionales se muestran bloqueados (estilo grisáceo) indicando "Límite Alcanzado", y no pueden ser seleccionados para la impresión de credenciales ni editados.
- **Corrección de Cámara Web**: Se corrigió un error crítico en el código de la plantilla de detalles de la liga que bloqueaba el uso del botón de cámara en la "Personalización Visual", permitiendo de nuevo la carga directa de imágenes para el logo de la liga mediante Cloudinary.
- **Seguridad y Restricciones Mejoradas**: Los capitanes ahora están estrictamente restringidos en el backend de agregar más jugadores si el límite de jugadores ha sido alcanzado. Además, las vistas correspondientes ocultan el botón de añadir automáticamente.

## Modificado
* `ligapro_manager/models/league.py`
* `ligapro_manager/forms/league.py`
* `ligapro_manager/routes/league.py`
* `ligapro_manager/routes/player.py`
* `ligapro_manager/templates/league_detail.html`
* `ligapro_manager/templates/team_detail.html`

## 0.15.0

Indicador de Ganador en Desempate (Shutdown) y Números de Jugadores en Goleo.

- **Indicador de Shutdown**: Los partidos que terminen en empate y se decidan por desempate en "Shutdown" (punto extra) ahora muestran un identificador visual ("SD: [Equipo]" o "GN: [Equipo]") debajo del marcador, informando qué escuadra se llevó la victoria. Esto aplica para las vistas de la liga, el historial de cada equipo y el reporte exportable (tanto web como PDF).
- **Números en Goleadores**: Al añadir estadísticas de goleo en la administración de la liga, el listado de jugadores ahora incluye el formato "Nombre #Número" para aquellos futbolistas que tengan un dorsal registrado, facilitando su identificación rápida.

## Modificado
* `ligapro_manager/routes/league.py`
* `ligapro_manager/static/js/league_detail.js`
* `ligapro_manager/templates/league_detail.html`
* `ligapro_manager/templates/team_detail.html`
* `ligapro_manager/templates/share_report.html`

## 0.14.0

Implementación de Fecha de Registro y Etiquetas de Práctica en Equipos.

- **Fecha de Registro**: Agregada una nueva opción a la personalización visual (exclusivo Premium) para que aparezca la fecha de registro en las tarjetas de credencial impresas, posicionada de manera estandarizada arriba de la fotografía del jugador.
- **Formularios Dinámicos**: Una vez encendida la configuración de liga, la fecha de registro se integra al cuestionario al editar o crear un jugador.
- **Historial de Prácticas**: Ahora el listado de "Partidos" en el panel detallado de cada Equipo marca con una etiqueta amarilla de `Práctica` aquellos encuentros que sean amistosos asistiéndole visualmente a los manejadores de los respectivos planteles.
- **Persistencia Cuidada**: Mejoras al recolector de formulario general (Settings) validando el procesamiento del modelo.

## Modificado
* `ligapro_manager/models/league.py`
* `ligapro_manager/models/player.py`
* `ligapro_manager/forms/league.py`
* `ligapro_manager/forms/player.py`
* `ligapro_manager/routes/league.py`
* `ligapro_manager/routes/player.py`
* `ligapro_manager/templates/league_detail.html`
* `ligapro_manager/templates/player_form.html`
* `ligapro_manager/templates/credentials.html`
* `ligapro_manager/templates/team_detail.html`
* `ligapro_manager/ligapro_manager.py`

## 0.13.1

Implementación de Partido por el 3er Lugar en Liguillas.

- **Generación Automática de Bronce**: Cuando una Liguilla de corte directo o repechaje supera la fase de Semifinales, el motor de llaves ahora evalúa inmediatamente a los dos equipos que resultaron perdedores.
- **Tercer Lugar Paralelo**: Se crea de manera instantánea la llave cruzada del "Tercer Lugar" acompañando a la "Gran Final", heredando automáticamente los atributos de la liguilla (como cobros arbitrales e ida/vuelta).
- **Interfaz Interactiva**: El Dashboard de la liga ahora renderiza esta fase con un estilo bronce/naranja exclusivo entre las llaves de Semifinal y de Final para que pueda ser editada fácilmente.

## Modificado
* `ligapro_manager/routes/league.py`
* `ligapro_manager/routes/match.py`
* `ligapro_manager/templates/league_detail.html`

## 0.13.0

- **Título Editable de Jornadas**: Nueva función (si la liga lo habilita) que permite añadir campos personalizados para indicar el número o título de "Jornada Actual" y "Próxima Jornada" en las capturas de imágenes y PDFs generados.
- **Formato PDF Ultra-Compacto**: Se rediseñó exhaustivamente la plantilla de guardado en PDF para la vista compartida. Se removieron contenedores acolchonados y tarjetas voluminosas en la agenda y resultados en favor de líneas vectorizadas, ahorrando drásticamente el espacio e imprimiendo la liga completa en una sola cara orientada al ahorro de tinta (contraste más negro).
- **Rol "Delegado"**: Todo el sistema visible de cara a usuarios y menús adoptó la terminología "Delegado" en lugar de "Capitán", preservando internamente las automatizaciones antiguas (credenciales en backend y correos).
- **Scroll Infinito en Paneles de Compartición**: Ahora el Modal principal `(ShareModal)` para configurar recortes y opciones de descarga acepta Scroll interno.

## Modificado
* `ligapro_manager/models/league.py`
* `ligapro_manager/forms/league.py`
* `ligapro_manager/routes/league.py`
* `ligapro_manager/templates/league_detail.html`
* `ligapro_manager/templates/share_report.html`
* `ligapro_manager/static/js/share_modal.js`
* Reemplazo masivo de la etiqueta "Capitán" por "Delegado" en múltiples templates y plantillas HTML.

## 0.12.0

Notas Privadas de Equipos y Control de Restricción para Capitanes.

- **Notas Privadas**: Ahora los dueños de liga pueden marcar notas como "Privadas". Estas notas solo son visibles para el dueño y no para los capitanes. Las notas públicas siguen siendo visibles para ambos.
- **Eliminación de Notas**: Nueva funcionalidad para eliminar notas de equipo (disponible solo para el administrador/dueño).
- **Restricción de Capitanes**: Nueva opción en configuración de liga para permitir o prohibir que los capitanes añadan jugadores.
- **Seguridad en Registros**: Si la opción de añadir jugadores está desactivada para capitanes, también se ocultan automáticamente las herramientas de generación de registros (credenciales) y botones de impresión para dicho rol.
- **Auto-Migración**: El sistema ahora detecta y añade automáticamente las nuevas columnas de base de datos (`allow_captains_add_players`, `is_public`) al iniciar la aplicación en entornos como Railway.
- **Mejora en Gráficas Semanales**: Se actualizaron las leyendas del eje X en las gráficas financieras semanales para usuarios Ultra. Ahora muestran un formato más legible: "Sem. [Nº] (DD/MM)", facilitando la interpretación de las fechas para los clientes.

## Modificado
* `ligapro_manager/models/team.py`
* `ligapro_manager/models/league.py`
* `ligapro_manager/forms/league.py`
* `ligapro_manager/routes/league.py`
* `ligapro_manager/routes/team.py`
* `ligapro_manager/routes/player.py`
* `ligapro_manager/routes/main.py`
* `ligapro_manager/templates/league_detail.html`
* `ligapro_manager/templates/team_detail.html`
* `ligapro_manager/templates/captain_dashboard.html`
* `ligapro_manager/routes/report.py`
* `ligapro_manager/ligapro_manager.py`

## 0.11.0

Refinamiento de Reportes PDF Dinámicos y Filtros Financieros por Liga.

- **Reporte PDF de Una Sola Página**: Optimización total del diseño para que todos los elementos (Cabecera, Tabla, Goleadores, Resultados y Agenda) se ajusten a una sola hoja horizontal, ideal para impresión industrial.
- **Estadísticas Enriquecidas**: Las listas de Goleadores y Arqueros ahora muestran las iniciales del equipo (3 letras en mayúsculas, ej: [DEP]) y el número de dorsal (ej: #10) para una identificación precisa.
- **Filtro por Liga en Finanzas**: El reporte de Finanzas Mensuales ahora permite filtrar por una liga específica, recalculando ingresos, egresos y ganancias netas de forma instantánea.
- **Exportaciones Inteligentes**: Tanto la exportación a Excel como la generación de imagen PNG en Finanzas ahora incluyen el nombre de la liga filtrada en los encabezados.
- **Agenda PDF de Dos Columnas**: Se eliminó el límite de 6 partidos y se implementó un sistema de flujo dinámico en dos columnas para maximizar el espacio, con horarios en color negro para legibilidad de impresión.

## Modificado
* `ligapro_manager/routes/league.py`
* `ligapro_manager/routes/report.py`
* `ligapro_manager/templates/share_report.html`
* `ligapro_manager/templates/report/financials.html`
* `ligapro_manager/templates/report/share_financials.html`

## 0.10.0

Implementación de Partidos de Práctica, Filtros Horarios Financieros y Ajustes de Puntajes.

- **Partidos de Práctica**: Nueva funcionalidad para agendar partidos que no afectan la tabla de posiciones ni estadísticas. Incluye indicadores visuales ("PRÁCTICA") en la lista de partidos, cuadro de resultados (matriz), vista por fechas, agenda global y reportes compartidos.
- **Modificación Manual de Puntajes**: Se añadió una función en el panel para que los administradores puedan sumar o restar puntos directamente a la tabla sin necesidad de crear partidos ficticios, ideal para resoluciones administrativas.
- **Filtro por Hora en Finanzas**: La Agenda Global ahora permite filtrar los partidos por un rango horario específico, facilitando el cálculo de arbitrajes y pagos para turnos parciales de canchas.
- **Nomenclatura "RG" (Regalo)**: Soporte para marcar el pago de arbitraje como "RG" (Regalo). Estos partidos no generan saldo pendiente ni deudas en el historial del equipo ni en el resumen financiero, pero se mantienen visibles en la agenda.
- **Sincronización de Matriz**: El modal del cuadro de partidos ahora incluye el toggle de "Práctica" y se sincroniza correctamente con el backend para guardar el estado.

## Modificado
* `ligapro_manager/models/match.py`
* `ligapro_manager/models/league.py`
* `ligapro_manager/routes/team.py`
* `ligapro_manager/routes/report.py`
* `ligapro_manager/routes/match.py`
* `ligapro_manager/routes/match_matrix.py`
* `ligapro_manager/routes/league.py`
* `ligapro_manager/utils/helpers.py`
* `ligapro_manager/templates/league_detail.html`
* `ligapro_manager/templates/match_form.html`
* `ligapro_manager/templates/match_result_form.html`
* `ligapro_manager/templates/report/global_schedule.html`
* `ligapro_manager/templates/share_report.html`
* `ligapro_manager/templates/report/financials.html`
* `ligapro_manager/static/js/league_detail.js`
* `ligapro_manager/static/js/report_global_schedule.js`
* `ligapro_manager/static/js/share_modal.js`
* `ligapro_manager/ligapro_manager.py`

## 0.9.10

Añadir funcionalidad para sumar o restar puntos a un equipo.

- **Suma/Resta de Puntos**: Nueva funcionalidad que permite a los administradores sumar o restar puntos a un equipo. Esta acción queda registrada en el historial de partidos con un comentario explicativo.

## Modificado
* `ligapro_manager/models/league.py`
* `ligapro_manager/routes/team.py`
* `ligapro_manager/ligapro_manager.py`
* `ligapro_manager/utils/helpers.py`
* `ligapro_manager/static/js/league_detail.js`
* `ligapro_manager/templates/league_detail.html`



## 0.9.9.9

Mejoras de competencia, restricciones avanzadas de planes y seguridad de datos.

- **Desempate por Shutdown**: Nueva funcionalidad opcional en la configuración de ligas para definir un ganador en partidos que terminan en empate, otorgándole 2 puntos al vencedor del "shutdown" y 1 punto al perdedor. Disponible en todos los formularios de resultados (lista, cuadro de matriz).
- **Protección de Funciones Premium para Capitanes**: Los botones para descargar e imprimir los expedientes oficiales de jugadores ahora requieren que el capitán haya pagado su propia cuota ($50), desvinculando la dependencia del estado premium del dueño de liga.
- **Seguridad en la Eliminación de Usuarios**: El sistema ahora demanda doble factor (confirmación con contraseña actual del Administrador) antes de ejecutar el borrado permanente de cualquier rol de usuario, evitando accidentes.

## Modificado
* `ligapro_manager/models/league.py`
* `ligapro_manager/models/match.py`
* `ligapro_manager/forms/league.py`
* `ligapro_manager/routes/league.py`
* `ligapro_manager/routes/match.py`
* `ligapro_manager/routes/match_matrix.py`
* `ligapro_manager/routes/team.py`
* `ligapro_manager/routes/admin.py`
* `ligapro_manager/utils/helpers.py`
* `ligapro_manager/templates/league_form.html`
* `ligapro_manager/templates/league_detail.html`
* `ligapro_manager/templates/match_result_form.html`
* `ligapro_manager/templates/team_detail.html`
* `ligapro_manager/templates/admin/users.html`
* `ligapro_manager/static/js/league_detail.js`
* `ligapro_manager/ligapro_manager.py`

## 0.9.9.8

Personalización Avanzada de Diseños para Reportes y Compartición de Partidos.

- **Diseños y Temas Premium**: Incorporación de un selector visual moderno en las configuraciones de la liga que le permite a dueños Premium escoger entre diseños (`Menta, Esmeralda, Ciberpunk, Granate, Naranja Oscuro y Naranja-Esmeralda`) para darle a sus descargas de reportes un toque institucional e inversivo.
- **Control Centralizado de Desarrollador**: El panel de desarrollo ahora cuenta con interruptores de permiso. El desarrollador puede otorgar o revocar individualmente el derecho de un Dueño de utilizar fondos personalizados, pudiendo forzar a que su liga utilice un estilo asignado por la administración central.
- **Despliegues Automáticos de Estilos**: Al generar reportes y descargar imágenes PNG de marcadores o tablas, la plataforma renderiza y recorta dinámicamente aplicando estos estilos seleccionados sin perder calidad visual y de manera fluida (cross-device).
- **Correcciones UI/UX**: Arreglos estructurales del Modal de Reportes, impidiendo instancias duplicadas y mejorando la integración estandarizada a nivel global en todos los selectos de la página de Detalles.

## Modificado
* `ligapro_manager/models/user.py`
* `ligapro_manager/models/league.py`
* `ligapro_manager/routes/admin.py`
* `ligapro_manager/routes/league.py`
* `ligapro_manager/routes/report.py`
* `ligapro_manager/templates/admin/users.html`
* `ligapro_manager/templates/league_detail.html`
* `ligapro_manager/templates/league_form.html`
* `ligapro_manager/templates/report/settings.html`
* `ligapro_manager/templates/share_report.html`
* `ligapro_manager/templates/report/share_global_schedule.html`

## 0.9.9.7 Implementación de Gráficas Financieras Interactivas para Usuarios Ultra.

- **Dashboard de Gráficas**: Nueva página dedicada con gráficas de línea interactivas (Chart.js) que muestran la evolución de las ganancias netas.
- **Filtros Temporales**: Posibilidad de agrupar y visualizar ganancias por Día, Semana o Mes.
- **Filtrado por Cancha**: Selector dinámico para analizar el rendimiento económico de una cancha específica o de todas en conjunto.
- **API Exclusiva**: Nueva infraestructura de API para la obtención eficiente de estadísticas financieras agregadas.

## Agregado
* `ligapro_manager/templates/report/financial_charts.html` (Nuevo)

## Modificado
* `ligapro_manager/routes/report.py`
* `ligapro_manager/templates/report.html`

## 0.9.9.6

Eliminación permanente de filas en el Resumen General.

- **Eliminación Persistente**: Se implementó la capacidad de ocultar filas de discrepancias en el Resumen General de forma definitiva. Al pulsar la "X", la elección se guarda en la base de datos vinculada al usuario.
- **Filtrado Automático**: Las filas eliminadas se omiten automáticamente tanto en la vista web como en todas las exportaciones (Imagen/PDF y Excel) sin necesidad de parámetros adicionales en el URL.
- **Nueva Infraestructura**: Creación del modelo `IgnoredDiscrepancy` para gestionar los descartes de forma eficiente y segura por cada dueño de liga.

## Modificado
* `ligapro_manager/models/ignored_discrepancy.py` (Nuevo)
* `ligapro_manager/models/__init__.py`
* `ligapro_manager/routes/report.py`
* `ligapro_manager/templates/report/summary.html`

## 0.9.9.5

Agrupamiento financiero por cancha e indicador visual de pagos de arbitraje. Modificación de edición de partidos desde agenda global para poder eliminar partido

- **Reporte Financiero "Por Cancha"**: Nueva configuración en Panel Ultra que agrupa el reporte de finanzas estructurándolo primero por Cancha, y desglosando posteriormente los días jugados. Incluye generación de subtotales independientes por establecimiento.
- **Exportaciones Agrupadas**: Al seleccionar la opción "Por Cancha", tanto la exportación a Excel (.xlsx) como la generación de imagen PNG respetan el formato agrupado (Cancha -> Fechas -> Subtotal).
- **Indicador Visual de Pagos**: En la Agenda Global, los montos de arbitraje ahora se colorean verde oscuro si el equipo cubrió el total establecido, y en rojo si existe un adeudo, agilizando la identificación de morosos. 
- **Ajustes Estéticos**: Reordenamiento de colores en el resumen general para destacar en verde el ingreso total bruto y en azul la ganancia neta.
- **Eliminar partido**: En la agenda global se implemento en editar partido la opción para eliminar el partido.
- **Credenciales Mejoradas**: Se centró el escudo y el nombre del equipo en el formato impreso de credenciales, y se configuró un ícono por defecto ("silueta de persona") para los jugadores que no tienen fotografía cargada. Además, se eliminó el código de barras y se centró la frase del registro de la liga.
- **Filtro de Fechas en Reportes**: Se agregó la funcionalidad para elegir un rango de fechas ("Desde" y "Hasta") aplicable a "***Próximos Partidos***" al momento de generar el reporte de la jornada a compartir (tanto desde Panel General como Liguilla).
- **Reporte de Jornada Limpio por Defecto**: Las casillas de Goleadores, Arqueros y Próximos Partidos ahora vienen desmarcadas por defecto al abrir el menú de Compartir / Generar Reporte. Dejando como principal información la Tabla de Posiciones.

## Modificado
* `ligapro_manager/routes/report.py`
* `ligapro_manager/routes/league.py`
* `ligapro_manager/templates/report/settings.html`
* `ligapro_manager/templates/credentials.html`
* `ligapro_manager/templates/share_modal_fragment.html`
* `ligapro_manager/templates/league_detail.html`
* `ligapro_manager/static/js/share_modal.js`
* `ligapro_manager/static/js/league_detail.js`
* `ligapro_manager/templates/report/financials.html`
* `ligapro_manager/templates/report/share_financials.html`
* `ligapro_manager/templates/report/global_schedule.html`
* `ligapro_manager/templates/report/share_global_schedule.html`
* `ligapro_manager/static/js/report_global_schedule.js`

## 0.9.9.4 

Estabilización de exportaciones y diseño responsivo en interfaces móviles para reportes y resúmenes.

- **Vistas Previas Independientes**: Se implementaron vistas dedicadas (`share_summary.html` y `share_financials.html`) para las exportaciones en imagen/PDF, lo que garantiza el formato estructurado y clásico sin que sea afectado por el tamaño de pantalla del dispositivo desde el cual se descarga.
- **Correcciones Responsivas**: Los botones de acción en las vistas de detalles y previsualizaciones (`Vista Previa PNG`, `Volver`) dejaron de usar posicionamiento estático flotante que bloqueaba la visibilidad en teléfonos móviles. Ahora se emplean selectores flex responsivos (`overflow-x-auto`) que respetan la estructura de la aplicación.
- **Ajustes de Interfaz Limpia**: Se retiró JS incrustado antiguo (`triggerMobilePrint`) causante de errores de renderización, dando paso a librerías asíncronas modernas como `html2pdf.js` y `html2canvas` para los reportes limpios, manteniendo la posibilidad de guardar fotos temáticas o PDFs con fondo blanco tradicional para impresión.

## Modificado
* `ligapro_manager/routes/report.py`
* `ligapro_manager/templates/report/summary.html`
* `ligapro_manager/templates/report/financials.html`
* `ligapro_manager/templates/report/share_summary.html` (Nuevo)
* `ligapro_manager/templates/report/share_financials.html` (Nuevo)

## 0.9.9.3

Integración nativa con Cloudinary para subida y almacenamiento de imágenes desde dispositivos móviles y web.

- **Cámara Directa**: Se inyectó la librería y flujo de Cloudinary permitiendo a capitanes y administradores subir fotos de jugadores, escudos de equipos y logos de ligas usando directamente la cámara de su teléfono móvil o seleccionando archivos locales.
- **Seguridad Backend**: Implementación de inyección de variables de entorno seguras (`CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_UPLOAD_PRESET`) en el motor de renderizado de Flask sin exponer dependencias ni originar brechas en el respositorio.
- **Ajustes Visuales Premium**: Expandida la zona de *Personalización Visual* dentro de Ligas Premium para incluir subidas directas del Logo.

## Modificado
* `ligapro_manager/config.py`
* `ligapro_manager/ligapro_manager.py` (context processor)
* `ligapro_manager/templates/player_form.html`
* `ligapro_manager/templates/team_form.html`
* `ligapro_manager/templates/league_form.html`
* `ligapro_manager/templates/league_detail.html`

## 0.9.9.2

- **Frase Personalizada en Credenciales**: Se añadió la posibilidad de incluir un eslogan o frase personalizada en la base de la tarjeta de jugador al imprimirse. Si se configura, la foto se adapta orgánicamente y el nombre de la liga incrementa su visibilidad.
- **Formato Oficial PVC**: Se reajustaron las medidas base de las credenciales, unificándolas globalmente a las dimensiones estándar CR80 (8.6cm x 5.4cm) para ser impresas directamente sobre tarjetas plásticas.
- **Impresión Selectiva**: Se agregó una nueva interfaz dentro de los detalles del equipo. Los capitanes dueños de liga Premium ahora encontrarán casillas de selección junto a cada jugador, permitiéndoles generar una hoja de impresión única exclusivamente con las tarjetas seleccionadas (ideal para reposiciones o registros tardíos).

## Modificado
* models/league.py
* forms/league.py
* ligapro_manager.py (migración `credential_phrase`)
* routes/league.py
* routes/team.py
* templates/league_detail.html
* templates/team_detail.html
* templates/credentials.html
* static/css/credentials.css

## 0.9.9.1
Mejoras avanzadas en los Reportes Financieros y exportaciones.

- **Filtro por Rango de Fechas**: Se adaptó el panel general de configuración (`/report/settings`) para que el dueño elija su formato favorito de consulta (Por Mes o Por Fechas). La Tarjeta de Ganancias Netas y los reportes de Exportación modificarán sus encabezados respetando el rango elegido por el usuario (Desde X, Hasta Y). Las validaciones de bases de datos ahora procesan con precisión ambas consultas cruzadas.
- **Exportación en PNG**: Se inyectó e iteró la librería visual `html2canvas` para habilitar el botón "PNG". Este botón descarga instantáneamente una captura fotográfica exacta y nítida ($resolución x2$) de todos los elementos visuales que componen el reporte con su propio color nativo sin afectar el ancho ni las proporciones al hacer scroll en el navegador. 
- **Filtro de Canchas**: Se agregó en la cabecera un nuevo selector en tiempo real que captura inteligentemente la base de datos de los complejos pre-asignados del Dueño. Permite desglosar las variables aislando una Cancha del total (o "Sin Cancha"), recabando sus datos limpios al consultar en el navegador, en Excel y en el botón PNG.
- **Optimización de Interfaz y Totales**: Se ajustó la estética móvil usando librerías nativas `.flex-col` para alinear limpiamente las dos columnas de inputs `Desde` y `Hasta`. Además se integraron nuevas sumatorias totales de las columnas individuales de Ingresos (+), y Egresos (-) para complementar el gran total de Ganancia.
- **Estabilidad de Nombres**: Se unificaron los sufijos automáticos en backend (`filename_suffix`) previniendo excepciones Python ("UnboundLocalError") durante los flujos de impresión con variables incompletas.

## Modificado
* models/user.py
* routes/report.py, ligapro_manager.py
* templates/report/settings.html
* templates/report/financials.html

## 0.9.9.0

- **Configuración Global de Reportes**: Nuevo panel exclusivo para dueños (`/report/settings`) que permite centralizar y definir el color representativo de cada cancha. Las canchas homónimas en distintas ligas heredarán automáticamente esta configuración para mantener consistencia institucional.
- **Exportación de Agenda a Imágenes (PNG)**: Nuevo formato de descarga visual. Al agrupar los partidos del día en la Agenda Global, ahora existe un botón para descargar *porciones independientes* de la sábana de partidos (separadas por cancha) en formato de imagen HD, ideal para compartir por redes sociales o WhatsApp con los administradores de los predios.
- **Personalización de Ligas**: Se habilitó la opción de que cada Liga tenga un color de texto particular para su nombre. Este color se reflejará en el Dashboard, Tablas, Agenda Global y en la propia impresión a PDF o exportación a PNG.
- **Colorización de Exportaciones Analíticas**: La exportación nativa a **Excel (.xlsx)** y a **PDF (Impresión web)** de la "Agenda Global" ahora absorben los mismos colores globales que configures para tus canchas y ligas.
- **Remodelación Arquitectónica**: Eliminación de scripts remanentes de migraciones pre-automatizadas (`alter_db_leagues.py`, etc.) ya que `bootstrap.py` ahora resuelve dinámicamente la construcción de tablas (incluyendo el nuevo modelo `OwnerCourtSetting`) en los despliegues a la nube (Railway).

## Modificado
* models/owner_settings.py (NUEVO), models/__init__.py
* routes/report.py, ligapro_manager.py
* templates/report/*.html (settings, global_schedule, share_global_schedule)
* templates/league_detail.html
* templates/report.html

## 0.9.8.4
Autocompletado de precios y ajustes en Reporte de Finanzas.

- **Autollenar Agenda Global**: Se añadió un nuevo interruptor en la configuración de precios por liga. Si está activado, los partidos nuevos generados (ya sea manuales o por liguilla) heredan automáticamente el costo de arbitraje definido para la liga, marcándose como pagados en la Agenda Global. También aplica al asignar fechas a partidos que previamente tenían costo cero.
- **Edición directa en Agenda Global**: Se agregó un ícono de edición a cada partido dentro de la Agenda Global, permitiendo modificar datos clave (cancha, equipos, hora) por cancelaciones. Al guardar, el sistema redirecciona automáticamente a la agenda para un flujo ininterrumpido.
- **Índice Numérico**: La Agenda Global ahora enumera secuencialmente cada partido por bloque de cancha para un mejor control visual.
- **Claridad de Totales**: Se mejoró la lectura de las sumatorias agregando "Total Ingresos (Local + Visita)" por encima de la ganancia neta.
- **Ajustes de Impresión/PDF**: Las vistas impresas de la Agenda Global ahora empaquetan cada cancha en una hoja nueva (salto de página) y reducen sus proporciones de forma responsiva para evitar cortes horizontales en el margen derecho. Los campos de edición son removidos de la impresión.

## Modificado
* models/league.py
* routes/report.py, routes/match.py, routes/match_matrix.py
* templates/report/config.html, templates/report/global_schedule.html, templates/match_form.html
* ligapro_manager.py (migraciones)

## Removido (Seguro de ignorar en despliegue)
* alter_db.py
* check_db_state.py

## 0.9.8.3

Mejoras de responsividad y UI en móviles.

- **Navegación en Reportes**: Se agregó scroll horizontal a los menús de navegación en la sección de reportes para evitar que se desborden en pantallas pequeñas.
- **Tarjetas de Partidos (Agenda)**: Se ajustó el diseño de las tarjetas de partidos en la vista de lista y de fechas. Los nombres largos de los equipos ahora se truncan correctamente sin empujar los marcadores fuera de la pantalla.
- **Botones de Liguilla**: Se reorganizaron los botones de "Editar / Resultado" en las llaves de Liguilla y Repechaje para que se acomoden en la parte inferior de los nombres de los equipos en vista móvil.
- **Panel de Administrador**: Se optimizó la vista de gestión de usuarios permitiendo que los botones de filtrado y búsqueda se adapten a la pantalla, y se añadió desplazamiento horizontal a todas las tablas (Usuarios, Equipos, Ligas y Dashboard) para evitar recortes en celulares.
- **Reporte para Compartir (Share View)**: La tabla de posiciones y resultados ya no se recorta verticalmente en móviles gracias al scroll panorámico. Se implementó la API nativa de "Compartir" de dispositivos móviles para agilizar la exportación de la imagen.
- **Impresión de Reportes Web en Móviles**: El botón "Imprimir" ahora integra generación inteligente de archivos PDF en dispositivos móviles (Agenda Global y Finanzas) en lugar de usar comandos de navegador inestables.
- **Barra de Navegación de Reportes**: Se arregló definitivamente el menú de navegación (Agenda, Precios, Finanzas, etc.) asegurando que el scroll funcione de extremo a extremo sin apretar los botones.

## Modificado
* templates/report/summary.html
* templates/report/history.html
* templates/report/financials.html
* templates/report/config.html
* templates/report/global_schedule.html
* templates/league_detail.html
* templates/admin/users.html
* templates/admin/teams.html
* templates/admin/leagues.html
* templates/admin/dashboard.html

## 0.9.8.2

Refactorización de plantillas HTML y extracción de recursos estáticos.

- **Organización de Código**: Se extrajo todo el código CSS y JavaScript *in-line* de las plantillas HTML hacia archivos estáticos independientes en las carpetas `static/css/` y `static/js/`.
- **Rendimiento y Mantenibilidad**: Mejora estructural del proyecto separando los lenguajes (HTML, CSS, JS) para facilitar su edición y compresión.
- **Consolidación de Estilos**: Se unificaron estilos repetidos (como visualización de inputs, reportes y vistas de impresión) en archivos CSS compartidos.

## Modificado
* Múltiples plantillas HTML en `templates/` (base, auth, ligas, partidos, reportes, modales, etc.)
* Creación de nuevos archivos CSS en `static/css/` (auth.css, credentials.css, report_financials.css, etc.)
* Creación de nuevos archivos JS en `static/js/` (base.js, league_detail.js, match_form.js, etc.)

## 0.9.8.1

Refinamiento de límites Premium y visibilidad de escudos.

- **Límites Premium Automatizados**: Las ligas ahora regresan automáticamente a los valores por defecto (1 vuelta, 1 cancha, puntaje estándar) cuando expira la suscripción del dueño.
- **Visibilidad de Escudos Mejorada**: Los escudos de los equipos ahora son visibles para todos en el panel, tablas y liguilla. Solo se restringen en las secciones de agenda y resultados del reporte descargable para usuarios gratuitos.
- **Correcciones de Estabilidad**: Se resolvió un error crítico de cálculo en la tabla de posiciones y se mejoró el manejo de datos nulos.

## Modificado
* utils/helpers.py (lógica de tabla y puntos)
* routes/league.py (límites de vueltas y canchas)
* templates/league_detail.html (visibilidad de escudos en dashboard)
* templates/share_report.html (escudos en reporte)

## 0.9.8

Lanzamiento de Planes Ultra Premium y refinamiento de acceso a reportes.

- **Planes Ultra Premium**: Se agregaron opciones de suscripción mensual ($400 MXN) y anual ($3800 MXN) para acceder a funciones avanzadas.
- **Acceso a Reportes Refinado**: La sección de reportes ahora es visible para todos los usuarios.
- **Gated Content**: El contenido de los reportes está restringido a usuarios Ultra, mostrando una invitación a mejorar para los demás.
- **Activación Inmediata**: Los beneficios Ultra se activan de forma instantánea tras completar el pago en Stripe, sin esperar al webhook.
- **Navegación Fluida**: Redireccionamientos internos mejorados para mantener al usuario dentro de la sección de reportes tras intentos de acceso no autorizados.

## Modificado
* routes/premium.py (lógica de checkout y activación inmediata)
* routes/report.py (acceso abierto al index y redirecciones internas)
* templates/premium.html (nuevas tarjetas de precios Ultra)
* templates/report.html (interfaz de acceso restringido y banners)
* templates/base.html (visibilidad permanente del enlace de reportes)
* .env (nuevas variables de precio de Stripe)

## 0.9.7

Visualización de Liguilla (Llaves) y soporte para Octavos de Final.

- **Vista de Llaves (Brackets)**: Nueva visualización gráfica interactiva para los playoffs.
- **Soporte de Octavos de Final**: El sistema ahora permite liguillas de hasta 16 equipos.
- **Cruces de Liguilla Corregidos**: Se implementó el patrón de competencia oficial (1º vs 8º, 2º vs 7º, 3º vs 6º, 4º vs 5º).
- **Agenda por Fechas**: Nueva pestaña en la agenda de partidos para agrupar encuentros por día de juego.
- **Edición de Resultados Flexible**: Se permite editar fecha y cancha de partidos de liguilla sin requerir puntuación obligatoria.
- **Cancha por Defecto**: Asignación automática de la primera cancha registrada al generar liguillas.
- **Persistencia de Vistas**: El navegador ahora recuerda qué vista de partidos o liguilla tenías seleccionada.
- **Unificación de Licencias**: Usuarios con plan Ultra ahora heredan automáticamente todos los beneficios Premium.

## Modificado
* routes/match.py (lógica de generación y avance)
* routes/league.py (agrupación por fechas y manejo de octavos)
* models/user.py (unificación Ultra/Premium)
* forms/match.py (flexibilidad de goles)
* templates/league_detail.html (HTML/CSS/JS de brackets y fechas)
* templates/match_result_form.html (layout de edición)

## 0.9.6

Personalización visual premium para reportes. 

- **Resaltado de Tabla**: Ahora solo se resaltan los números de las posiciones, manteniendo el fondo de la fila limpio.
- **Canchas Individuales**: Se agregó color y alineación personalizable para cada cancha de forma independiente.
- **Fecha de Partido**: Se incluyó personalización de color y tamaño de fuente para las fechas de los partidos en el reporte.
- **Interfaz**: Switches de configuración redondeados para un look más premium.

## Modificado
* league.py (models & routes & forms)
* court.py (models)
* ligapro_manager.py (migrations)
* league_detail.html
* share_report.html

## 0.9.5.1

Se agregó en el reporte de agenda global la opción para colocar el marcador directamente desde allí y esta sincronizado con la agenda de partidos de caad liga.

Se colocó global el número de la versión de la aplicación

## Modificado

* global_schedule.html
* report.py
* base.html
* ligapro_manager.py


## 0.9.5

Se ajusto las fechas de cobro para el reporte de finanzas para establecer si se cobra desde al inicar la liga o desde una fecha especificas

## Modificado
* ligapro_manager.py
* league.py
* report.py
* config.html

## 0.9.4.1

Modificando el diseño responsivo para dispositivos móviles de la plataforma

## Modificado
* base.html
* landing.html
* league_detail.html

## 0.9.4

Se agregó la funcionalidad de incluir notas al generar el rol o reporte de la liga

Se cambiaron los colores de los resultados en el cuadro para ganador de color verde y perdedor de color rojo

## Modificado

* league.py
* league_detail.html
* share_modal_fragment.html
* share_report.html

## 0.9.3

Funcionalidad para generar reportes sobre las ligas y ver balance financiero general o por liga, función únicamente para usuarios con el plan premiun Ultra

## Agregado

* repor.html
* config.html
* global_schedule.html
* history.html
* summary.html

todas páginas para la sección de reporte sobre las ligas

## Modificado

* ligapro_manager.py
* requeriments.txt 
se agrego la libreria openpyxl para la generacion de reportes en formato excel
* league.py
se agrego la funcion de generar reportes de partidos en formato excel
* report.py
* admin.py
* user.py
* match.py



## 0.9.2

## Modificado

* league_detail.html
* league.py
* match.py
* match_matrix.py
* ligapro_manager.py

correción de bug en producción que sobrescribia los resultados del cuadro 2 en el cuadro 1 al agendar partidos

## 0.9.1

##  Modificado

* credentials.html 
Se agrando el logo de la liga en los registros de los jugadores
  
* share_report.html
Se agrando la tabla de posiciones en el reporte de partidos


## 0.9.0

##  Agregado

* VERSION
* CHANGELOG.md

## Modificado

* README.md

##  Removido

* Script check_db_schema.py
* Script migrate_color_root.py




