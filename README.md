# LigaPro Manager

Sistema profesional de gestión de ligas de fútbol desarrollado con Python y Flask. Diseñado para simplificar la administración de torneos, desde la creación de equipos hasta la generación de reportes y credenciales.

## 🚀 Características Principales

### 🏆 Gestión Deportiva
*   **Ligas y Torneos:** Crea y administra múltiples ligas con configuraciones personalizadas y organización por **carpetas** en el Dashboard.
*   **Equipos y Jugadores:** Registro completo con fotos, estadísticas y perfiles detallados.
*   **Canchas:** Asignación de canchas específicas para los encuentros e historial de última cancha jugada por equipo para facilitar la rotación.

### 📅 Competencia
*   **Calendario Inteligente:** Vista de matriz, agrupación **Por Fechas**, conteo de descansos (`descanso xN`) e indicador de última cancha jugada al programar partidos.
*   **Resultados en Vivo:** Actualización de marcadores con colores dinámicos por resultado.
*   **Liguilla (Playoffs):** Generación automática de cruces interactivos en formato de **Llaves (Brackets)**, con soporte para Repechajes, Cuartos y **Octavos de Final**.

### 📊 Reportes y Credenciales
*   **Reportes de Resumen:** Visualización e imágenes de tabla, próximos partidos (con equipos en descanso automáticos) y resultados recientes con personalización premium (colores, tamaños).
*   **Agenda Global y Exportación:** Exportación de calendario a Excel, generación de imágenes por cancha separada e identificación de etapas de liguilla.
*   **Credenciales de Jugador:** Generación de credenciales imprimibles con fotos y logos de liga.

### 👥 Roles de Usuario
*   **Gratuito:** Gestión básica de ligas.
*   **Premium / Ultra:**
    *   Ligas ilimitadas.
    *   Personalización de reportes avanzada (colores por resultado, fecha y cancha).
    *   Estadísticas e Informes financieros detallados con **Filtros Múltiples** (selección de múltiples ligas, canchas y **equipos** simultáneamente) (Ultra).
    *   **Prioridad de Privilegios:** Los usuarios Ultra disfrutan de todas las funciones Premium.

## 🛠️ Tecnologías

*   **Backend:** Python 3, Flask, SQLAlchemy.
*   **Frontend:** HTML5, Jinja2, Tailwind CSS (Diseño moderno "Glassmorphism").
*   **Herramientas:** `html2canvas` y `html2pdf.js` (Exportaciones PDF/PNG asíncronas de escritorio y móvil), `requests` (Proxy).
*   **Base de Datos:** SQLite (Desarrollo), PostgreSQL (Producción).

## ⚙️ Instalación y Ejecución

1.  **Clonar el repositorio:**
    ```bash
    git clone https://github.com/carlosjr-19/LigaPro-Manager.git
    cd LigaPro-Manager
    ```

2.  **Crear entorno virtual (Recomendado):**
    ```bash
    python -m venv .venv
    # Windows
    .venv\Scripts\activate
    # Mac/Linux
    source .venv/bin/activate
    ```

3.  **Instalar dependencias:**
    ```bash
    pip install -r ligapro_manager/requirements.txt
    ```

4.  **Iniciar la aplicación:**
    ```bash
    python ligapro_manager/ligapro_manager.py
    ```

5.  **Acceso:**
    *   Abre tu navegador en `http://localhost:8001`
    *   Usuario Admin por defecto (si se inicializa): `delegado@ligapro.com` / `password123`

## 📂 Estructura del Proyecto

*   `ligapro_manager/`: Paquete principal de la aplicación.
    *   `ligapro_manager.py`: Punto de entrada del servidor.
    *   `models/`: Modelos de base de datos (League, Team, Match, User).
    *   `routes/`: Lógica de las rutas (Blueprint).
    *   `templates/`: Archivos HTML con Jinja2.
    *   `static/`: Archivos CSS, JS e imágenes.
    *   `instance/`: Base de datos SQLite local.
*   `CHANGELOG.md`: Registro de cambios y versiones.
*   `VERSION`: Archivo de control de versión actual.

## 🔄 Últimas Actualizaciones (v1.0.15)

- **Indicador de Última Cancha Jugada y Configuración (1.0.15)**: Visualización de la última cancha y fecha en que jugó cada equipo (etiqueta y aviso de misma cancha) al programar o editar partidos y desde la matriz de enfrentamientos, con checkboxes en la configuración de la liga para mostrar u ocultar descansos y última cancha.
- **Carpetas en el Dashboard (1.0.14)**: Agrupación y organización de ligas por carpetas personalizables (por cancha, día o categoría) con pestañas y vistas separadas.
- **Indicador de Descansos por Equipo (1.0.13)**: Visualización de descansos acumulados (`descanso xN`) y sus fechas en formularios de partidos, matriz y generador automático.
- **Conservación de Descansos y Rol de Juegos (1.0.12)**: Preservación de equipos en descanso al regenerar jornadas e inclusión automática de descansos en reportes de próximos partidos.
- **Mejoras en Reportes y Cruces (1.0.11)**: Indicadores de liguilla en Agenda Global, descarga PNG individual por cancha, historial en resultados y filtro por equipos en historial financiero.
- **Mejoras UI y Modal de Eliminación (1.0.10)**: Modales personalizados y mejorados para la eliminación de partidos respetando la trazabilidad de las canchas y arreglos visuales a equipos en descanso.

---
Desarrollado por **CarlosJr19** | &copy; 2026 LigaPro Manager
