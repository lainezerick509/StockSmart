<div align="center">

<img src="static/img/logo.png" alt="StockSmart" width="450">

# StockSmart

### Sistema inteligente de gestión de inventario para pequeños negocios

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1.3-black?logo=flask)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black)
![Chart.js](https://img.shields.io/badge/Chart.js-FF6384?logo=chartdotjs)

**Universidad Gerardo Barrios**

Programación Computacional III

Laboratorio 2 - Tercer Cómputo - Segundo Avance

</div>

---

## Integrantes del equipo

| Nombre completo | Carnet |
|---|---|
| Erick Joel Laínez Ramírez | SMTR022625 |
| Erwin Noé Rivera Fuentes | SMTR018925 |
| Deny Alexi Quintanilla Morataya | SMTR046425 |
| Josue Ulises Zelaya Perdomo | SMTR034525 |

## Descripción del proyecto

StockSmart es un sistema web de gestión de inventario
diseñado para facilitar la administración de productos,
existencias y ventas en pequeños negocios.

El sistema permite centralizar la información comercial,
controlar los movimientos de inventario y visualizar
estadísticas mediante reportes y gráficas dinámicas,
facilitando la toma de decisiones.

## Objetivo general

Desarrollar una solución tecnológica que permita optimizar
la gestión de inventarios y ventas de pequeños negocios
mediante una plataforma web intuitiva y funcional.

## Funcionalidades implementadas

### Panel principal

- Visualización general del sistema.
- Acceso a los diferentes módulos.
- Indicadores de información comercial.

### Gestión de productos

- Administración de productos.
- Consulta de productos registrados.
- Control de información y precios.

### Gestión de inventario

- Control de existencias.
- Registro de entradas y salidas.
- Consulta de movimientos.
- Identificación de productos con existencias bajas.

### Gestión de ventas

- Registro de ventas.
- Control de unidades vendidas.
- Actualización de existencias.
- Consulta de información comercial.

### Reportes y estadísticas

- Indicadores de ingresos totales.
- Cantidad de ventas registradas.
- Total de unidades vendidas.
- Cantidad de productos.
- Gráfica de ingresos por día.
- Gráfica de productos más vendidos.
- Gráfica del estado del inventario.
- Gráfica de movimientos de inventario.

### Ajustes globales

- Personalización de la apariencia del sistema.
- Interfaz visual consistente entre módulos.

## Tecnologías utilizadas

| Tecnología | Función |
|---|---|
| Python | Lógica del servidor |
| Flask | Framework de desarrollo web |
| HTML5 | Estructura de las interfaces |
| CSS3 | Diseño y estilos visuales |
| JavaScript | Interactividad |
| SQLite | Almacenamiento de información |
| Chart.js | Gráficas estadísticas |
| Git | Control de versiones |
| GitHub | Desarrollo colaborativo |

## Librerías y versiones

| Librería | Versión |
|---|---|
| Flask | 3.1.3 |
| Blinker | 1.9.0 |
| Click | 8.5.1 |
| ItsDangerous | 2.2.0 |
| Jinja2 | 3.1.6 |
| MarkupSafe | 3.0.4 |
| Werkzeug | 3.1.9 |

Chart.js se encuentra incluido localmente en el proyecto.
SQLite se utiliza mediante el módulo sqlite3 de Python.

## Requisitos de instalación

- Python 3.10 o superior.
- Git.
- Navegador web.
- Visual Studio Code (opcional).

## Instalación del proyecto

### 1. Clonar el repositorio

```bash
git clone https://github.com/lainezerick509/StockSmart.git
```

### 2. Entrar a la carpeta

```bash
cd StockSmart
```

### 3. Crear un entorno virtual

```bash
python -m venv venv
```

### 4. Activar el entorno virtual en Windows

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Instalar las dependencias

```bash
python -m pip install -r requirements.txt
```

### 6. Ejecutar el sistema

```bash
python app.py
```

### 7. Acceder desde el navegador

Abrir la siguiente dirección:

http://127.0.0.1:5000

## Base de datos

El proyecto utiliza SQLite para almacenar la información
de productos, inventario, ventas y movimientos.

El archivo de base de datos se encuentra en:

```text
database/stocksmart.db
```

## Estructura del proyecto

```text
StockSmart/
├── database/
│   ├── database.py
│   └── stocksmart.db
├── static/
│   ├── css/
│   ├── js/
│   └── img/
│       └── logo.png
├── templates/
├── app.py
├── .gitignore
├── requirements.txt
├── README.md
└── StockSmart_primer_avance.pdf
```

## Desarrollo colaborativo

El proyecto fue desarrollado mediante Git y GitHub,
utilizando ramas de trabajo para implementar los
diferentes módulos del sistema.

| Rama | Propósito |
|---|---|
| main | Versión integrada del proyecto |
| feature/Erwin64 | Desarrollo inicial |
| feature/inventario | Gestión de inventario |
| feature/ajustes-globales | Ventas y ajustes globales |
| feature/reportes | Reportes y gráficas |

Las funcionalidades fueron integradas en la rama
principal mediante un Pull Request, conservando
el historial de commits de los integrantes.

## Estado del proyecto

Segundo avance - Noviembre de 2026.

## Créditos

Proyecto académico desarrollado por estudiantes de
la Universidad Gerardo Barrios.

<div align="center">

**StockSmart © 2026**

Tecnología para una gestión de inventario más inteligente.

</div>