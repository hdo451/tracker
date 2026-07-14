# Tracker

Aplicación de escritorio para registrar el tiempo dedicado a distintas tareas. Está
construida con Python, PySide6 y SQLite, y actualmente está orientada a macOS.

## Requisitos

- Python 3.10 o superior
- `pip`, incluido normalmente con Python
- macOS para la detección de inactividad utilizada por la aplicación

Puedes comprobar tu versión de Python desde la terminal integrada de VS Code:

```bash
python3 --version
```

## Instalación

### 1. Obtener y abrir el proyecto en VS Code

Si todavía no tienes el proyecto, clona el repositorio y entra en su carpeta:

```bash
git clone https://github.com/hdo451/tracker.git
cd tracker
```

Si ya trabajas con la copia local de este proyecto, su carpeta raíz es:

```text
/Users/hernancarvallo/Desktop/tracker
```

En VS Code puedes abrirla desde **File > Open Folder**. Después abre la terminal
integrada con **Terminal > New Terminal** y confirma que estás en la raíz del
proyecto:

```bash
pwd
```

### 2. Crear un entorno virtual

Un entorno virtual mantiene las dependencias de Tracker separadas de las de otros
proyectos de Python:

```bash
python3 -m venv .venv
```

Solo necesitas crearlo una vez.

### 3. Activar el entorno virtual

En macOS o Linux:

```bash
source .venv/bin/activate
```

Cuando esté activo, la terminal mostrará normalmente `(.venv)` al comienzo de la
línea. Para salir del entorno más adelante, ejecuta:

```bash
deactivate
```

### 4. Seleccionar el intérprete en VS Code

1. Abre la paleta de comandos con `Cmd + Shift + P`.
2. Busca **Python: Select Interpreter**.
3. Selecciona el intérprete ubicado en `.venv/bin/python`.

Así, VS Code ejecutará y analizará el código usando el mismo entorno virtual que
preparaste en la terminal.

### 5. Instalar las dependencias

Con el entorno virtual activado, ejecuta:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

`requirements.txt` contiene las dependencias externas necesarias para ejecutar el
proyecto. Los módulos como `sqlite3`, `datetime` y `pathlib` ya forman parte de
Python y no se instalan por separado.

## Ejecución

Desde la raíz del repositorio y con el entorno virtual activado:

```bash
python -m app.main
```

La aplicación crea su base de datos local en `data/timetracker.db`. Este archivo
contiene información personal de ejecución y Git no lo incluye en el repositorio.

Para cerrar Tracker correctamente, usa el botón **Exit** de la aplicación. Esto
permite cerrar la sesión de tiempo que esté activa antes de salir.

## Launcher de escritorio en macOS

En la máquina de desarrollo puede existir el script:

```text
~/Desktop/Run_Tracker.command
```

Puedes abrirlo con doble clic para iniciar Tracker. Este launcher es una comodidad
local y no forma parte del repositorio; la forma reproducible de ejecutar el
proyecto es `python -m app.main`.

## Estructura del proyecto

```text
tracker/
├── app/
│   ├── application/   # Coordina los casos de uso de seguimiento y reportes
│   ├── domain/        # Modelos y estados principales del negocio
│   ├── persistence/   # Acceso a SQLite y almacenamiento de sesiones
│   ├── services/      # Detección de inactividad y suspensión del sistema
│   ├── ui/            # Ventanas y componentes visuales de PySide6
│   └── main.py        # Punto de entrada de la aplicación
├── data/              # Base de datos local generada durante la ejecución
├── requirements.txt   # Dependencias externas de Python
└── README.md          # Instalación, uso y documentación del proyecto
```

El flujo principal es:

```text
Interfaz (ui)
    → controladores (application)
    → modelos y estado (domain)
    → repositorio y SQLite (persistence)
```

Los servicios de inactividad y suspensión informan a la interfaz cuando el registro
activo debe pausarse automáticamente.

## Verificación básica

Para comprobar que los archivos de Python no contienen errores de sintaxis:

```bash
python -m compileall -q app
```

Este comando no sustituye las pruebas automatizadas, pero sirve como primera
verificación. Añadir una suite de pruebas será una de las próximas mejoras del
proyecto.

## Solución de problemas

### `python: command not found`

Comprueba que el entorno virtual esté activado. Si todavía no lo has creado, sigue
los pasos de instalación usando `python3`.

### `No module named PySide6`

Activa `.venv` e instala las dependencias:

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### VS Code no reconoce las importaciones

Selecciona `.venv/bin/python` mediante **Python: Select Interpreter** y vuelve a
abrir la terminal integrada.

## Repositorio

- GitHub: <https://github.com/hdo451/tracker>
- Rama principal: `main`
