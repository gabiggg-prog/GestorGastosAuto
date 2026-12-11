# 💰 Gestor de Gastos Automático

> 🤖 **Proyecto desarrollado con IA.** Lo he creado con ayuda de inteligencia artificial para practicar la automatización de procesos con Python y aprender a trabajar con herramientas de IA en el desarrollo.

Script en **Python** que **automatiza el control de gastos personales**. Lee un CSV de movimientos bancarios, **clasifica cada movimiento automáticamente** por categorías, comprueba los **presupuestos** y genera un **informe HTML** con el resumen y las gráficas.

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![HTML](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![IA](https://img.shields.io/badge/Hecho%20con-IA-8A2BE2?style=for-the-badge)

---

## ✨ Qué hace

- 🖥️ **Tiene una aplicación con formulario** que se abre en el navegador: apuntas tus ingresos y gastos sin tocar ningún archivo.
- 📥 **Lee** los movimientos desde un CSV (por ejemplo, el que exporta tu banco).
- 🏷️ **Clasifica** automáticamente cada gasto (Supermercado, Ocio, Transporte…) según palabras clave.
- 🎯 **Comprueba presupuestos** por categoría y avisa cuando te pasas.
- 📊 **Genera un informe HTML** con ingresos, gastos, balance, porcentaje de ahorro y gráficas de barras.
- 💾 **Exporta** un CSV con todos los movimientos ya clasificados.
- 📅 **Filtra por mes** para ver solo un periodo.

## 🖼️ Capturas

**Aplicación para apuntar movimientos**

![Aplicación](GestorGastosAuto/captura_app.png)

**Informe generado**

![Informe de gastos](GestorGastosAuto/captura_informe.png)

## 📂 Estructura

```
GestorGastosAuto/
├── app_gastos.py           # Aplicación con formulario (se abre en el navegador)
├── gestor_gastos.py        # Lógica: clasificación, análisis e informe
├── config.json             # Categorías (palabras clave) y presupuestos
├── datos/
│   └── movimientos.csv     # Movimientos de ejemplo
└── informes/               # Se crea al ejecutar: informes HTML y CSV
```

## ▶️ Cómo usarlo

**Requisitos:** Python 3.10 o superior. No hace falta instalar nada más, porque solo usa la librería estándar.

> 📁 Los ficheros del proyecto están en la carpeta [`GestorGastosAuto/`](GestorGastosAuto). Los comandos de abajo se ejecutan desde dentro de ella (`cd GestorGastosAuto`).

### Opción 1: con la aplicación (recomendado)

```bash
python app_gastos.py
```

Se abre sola en el navegador. Desde ahí puedes:
- ➕ **Añadir** ingresos y gastos con el formulario.
- ✕ **Borrar** movimientos.
- 📅 **Filtrar** por mes.
- 📊 **Ver el informe** con un clic.

Todo se guarda automáticamente en `datos/movimientos.csv`. Para cerrar la aplicación, pulsa `Ctrl + C` en la terminal.

### Opción 2: desde la terminal

```bash
# Procesar todos los movimientos de ejemplo
python gestor_gastos.py

# Solo un mes concreto
python gestor_gastos.py -m 2026-11

# Con tu propio fichero
python gestor_gastos.py -f mis_movimientos.csv
```

Salida en la terminal:

```
✅ 23 movimientos procesados
   Ingresos: 665.00 €  |  Gastos: 506.74 €  |  Balance: +158.26 €
   ⚠️  Supermercado: 223.95 € gastados, presupuesto 200.00 € (+23.95 €)
📄 Informe generado: informes/informe_2026-11.html
```

Abre el `.html` generado en tu navegador para ver el informe.

## ⚙️ Personalización

### Formato del CSV
Separado por `;`, con estas columnas (los gastos en negativo):

```
fecha;concepto;importe
2026-11-02;Mercadona Madrid;-45.30
2026-11-01;Nómina;650.00
```

### Categorías y presupuestos
Edita `config.json` para añadir palabras clave o cambiar los límites:

```json
"categorias": { "Supermercado": ["mercadona", "lidl"] },
"presupuestos": { "Supermercado": 200 }
```

## 🧠 Lo que he aprendido

- Leer y escribir ficheros **CSV** y **JSON** en Python
- Crear una **aplicación web local** con el servidor HTTP de Python (`http.server`), con formularios GET y POST
- Crear una **interfaz de línea de comandos** con `argparse`
- Agrupar y calcular datos con `defaultdict`
- **Generar HTML** desde código para crear informes
- Usar la **IA como apoyo** para diseñar, escribir y documentar código

---

👤 **Autor:** Gabriel González-Chamarro · [GitHub](https://github.com/gabiggg-prog)
