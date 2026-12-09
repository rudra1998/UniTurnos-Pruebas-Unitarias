# UniTurnos — pruebas unitarias

Proyecto académico de ejemplo para gestionar citas y solicitudes de servicios universitarios.

## Requisitos
Python 3.10 o superior.

## Instalación
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Ejecutar pruebas
Desde la carpeta raíz:
```bash
pytest -v
```

## Generar cobertura
```bash
coverage run --source=app -m pytest
coverage report -m
coverage html
```
El informe HTML queda en `htmlcov/index.html`. Para regenerar el reporte después de cambiar código, vuelve a ejecutar los tres comandos.

## Funcionalidades probadas
Validación de datos, creación/agendamiento de citas, detección de cruces de horario, cancelación, reprogramación, finalización de citas, creación de solicitudes y transiciones de estado.

## Repositorio
Después de crear el repositorio público en GitHub, pega aquí su URL: **[PEGAR URL DEL REPOSITORIO]**
