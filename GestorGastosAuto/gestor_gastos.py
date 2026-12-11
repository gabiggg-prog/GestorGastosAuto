"""
Gestor de Gastos Automático
---------------------------
Lee un CSV con movimientos bancarios, los clasifica automáticamente por
categorías según palabras clave y genera un informe HTML con el resumen
del mes, gráficas de barras y alertas de presupuesto.

Uso:
    python gestor_gastos.py                         # usa datos/movimientos.csv
    python gestor_gastos.py -f mis_movimientos.csv
    python gestor_gastos.py -m 2026-11              # filtra un mes concreto

Proyecto desarrollado con ayuda de IA.
"""

import argparse
import csv
import json
import sys
from collections import defaultdict
from datetime import datetime
from html import escape
from pathlib import Path

BASE = Path(__file__).parent
CSV_POR_DEFECTO = BASE / "datos" / "movimientos.csv"
CONFIG_POR_DEFECTO = BASE / "config.json"
SALIDA = BASE / "informes"


# ---------------------------------------------------------------- carga

def cargar_config(ruta: Path) -> dict:
    """Carga categorías (palabras clave) y presupuestos desde JSON."""
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def cargar_movimientos(ruta: Path) -> list[dict]:
    """Lee el CSV (fecha;concepto;importe) y devuelve una lista de movimientos."""
    movimientos = []
    with open(ruta, encoding="utf-8") as f:
        lector = csv.DictReader(f, delimiter=";")
        for n, fila in enumerate(lector, start=2):
            try:
                movimientos.append({
                    "fecha": datetime.strptime(fila["fecha"].strip(), "%Y-%m-%d").date(),
                    "concepto": fila["concepto"].strip(),
                    "importe": float(fila["importe"].replace(",", ".")),
                })
            except (KeyError, ValueError) as e:
                print(f"⚠️  Línea {n} ignorada ({e}): {fila}")
    return movimientos


# ---------------------------------------------------------------- lógica

def categorizar(concepto: str, categorias: dict) -> str:
    """Devuelve la primera categoría cuya palabra clave aparece en el concepto."""
    texto = concepto.lower()
    for categoria, palabras in categorias.items():
        if any(p.lower() in texto for p in palabras):
            return categoria
    return "Otros"


def analizar(movimientos: list[dict], config: dict) -> dict:
    """Clasifica los movimientos y calcula totales, presupuestos y alertas."""
    gastos_cat = defaultdict(float)
    ingresos = gastos = 0.0

    for m in movimientos:
        if m["importe"] >= 0:
            m["categoria"] = "Ingresos"
            ingresos += m["importe"]
        else:
            m["categoria"] = categorizar(m["concepto"], config["categorias"])
            gastos += -m["importe"]
            gastos_cat[m["categoria"]] += -m["importe"]

    alertas = []
    for cat, limite in config.get("presupuestos", {}).items():
        gastado = gastos_cat.get(cat, 0)
        if gastado > limite:
            alertas.append(f"{cat}: {gastado:.2f} € gastados, presupuesto {limite:.2f} € "
                           f"(+{gastado - limite:.2f} €)")

    mayor = max((m for m in movimientos if m["importe"] < 0),
                key=lambda m: -m["importe"], default=None)

    return {
        "ingresos": ingresos,
        "gastos": gastos,
        "balance": ingresos - gastos,
        "ahorro_pct": (ingresos - gastos) / ingresos * 100 if ingresos else 0,
        "por_categoria": dict(sorted(gastos_cat.items(), key=lambda x: -x[1])),
        "alertas": alertas,
        "mayor_gasto": mayor,
        "movimientos": sorted(movimientos, key=lambda m: m["fecha"]),
    }


# ---------------------------------------------------------------- informe

def generar_html(r: dict, periodo: str, config: dict) -> str:
    """Construye un informe HTML autocontenido (sin librerías externas)."""
    maximo = max(r["por_categoria"].values(), default=1)
    presupuestos = config.get("presupuestos", {})

    barras = ""
    for cat, total in r["por_categoria"].items():
        ancho = total / maximo * 100
        limite = presupuestos.get(cat)
        clase = "over" if limite and total > limite else ""
        extra = f" / {limite:.0f} €" if limite else ""
        barras += (f'<div class="fila"><span class="cat">{escape(cat)}</span>'
                   f'<div class="barra"><div class="relleno {clase}" style="width:{ancho:.1f}%"></div></div>'
                   f'<span class="num">{total:.2f} €{extra}</span></div>')

    alertas = "".join(f"<li>⚠️ {escape(a)}</li>" for a in r["alertas"]) or "<li>✅ Todo dentro del presupuesto</li>"

    filas = "".join(
        f'<tr><td>{m["fecha"]:%d/%m/%Y}</td><td>{escape(m["concepto"])}</td>'
        f'<td>{escape(m["categoria"])}</td>'
        f'<td class="{"pos" if m["importe"] >= 0 else "neg"}">{m["importe"]:+.2f} €</td></tr>'
        for m in r["movimientos"])

    mg = r["mayor_gasto"]
    mayor = f'{escape(mg["concepto"])} ({-mg["importe"]:.2f} €)' if mg else "—"

    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<title>Informe de gastos · {periodo}</title>
<style>
 body{{font-family:system-ui,sans-serif;max-width:900px;margin:40px auto;padding:0 20px;color:#1f2937;background:#f9fafb}}
 h1{{margin-bottom:4px}} .sub{{color:#6b7280;margin-top:0}}
 .kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:24px 0}}
 .kpi{{background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:14px}}
 .kpi b{{display:block;font-size:22px;margin-top:4px}}
 .card{{background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:18px;margin-bottom:18px}}
 .fila{{display:flex;align-items:center;gap:10px;margin:8px 0}}
 .cat{{width:130px}} .num{{width:150px;text-align:right;font-variant-numeric:tabular-nums}}
 .barra{{flex:1;background:#eef2ff;border-radius:6px;height:16px}}
 .relleno{{background:#6366f1;height:100%;border-radius:6px}} .relleno.over{{background:#ef4444}}
 table{{width:100%;border-collapse:collapse;font-size:14px}}
 td,th{{padding:6px 8px;border-bottom:1px solid #f3f4f6;text-align:left}}
 .pos{{color:#059669;text-align:right}} .neg{{color:#dc2626;text-align:right}}
 ul{{padding-left:18px}}
</style></head><body>
<h1>💰 Informe de gastos</h1>
<p class="sub">Periodo: {periodo} · Generado el {datetime.now():%d/%m/%Y %H:%M}</p>
<div class="kpis">
 <div class="kpi">Ingresos<b style="color:#059669">{r['ingresos']:.2f} €</b></div>
 <div class="kpi">Gastos<b style="color:#dc2626">{r['gastos']:.2f} €</b></div>
 <div class="kpi">Balance<b>{r['balance']:+.2f} €</b></div>
 <div class="kpi">Ahorro<b>{r['ahorro_pct']:.1f} %</b></div>
</div>
<div class="card"><h2>Gastos por categoría</h2>{barras}</div>
<div class="card"><h2>Alertas de presupuesto</h2><ul>{alertas}</ul>
<p>Mayor gasto del periodo: <b>{mayor}</b></p></div>
<div class="card"><h2>Movimientos</h2>
<table><tr><th>Fecha</th><th>Concepto</th><th>Categoría</th><th style="text-align:right">Importe</th></tr>{filas}</table></div>
</body></html>"""


def exportar_csv(movimientos: list[dict], ruta: Path) -> None:
    """Guarda los movimientos ya categorizados en un CSV nuevo."""
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["fecha", "concepto", "categoria", "importe"])
        for m in movimientos:
            w.writerow([m["fecha"], m["concepto"], m["categoria"], f'{m["importe"]:.2f}'])


# ---------------------------------------------------------------- main

def main() -> None:
    p = argparse.ArgumentParser(description="Categoriza movimientos y genera un informe de gastos.")
    p.add_argument("-f", "--fichero", type=Path, default=CSV_POR_DEFECTO, help="CSV de movimientos")
    p.add_argument("-c", "--config", type=Path, default=CONFIG_POR_DEFECTO, help="JSON de categorías")
    p.add_argument("-m", "--mes", help="Filtrar por mes (formato AAAA-MM)")
    args = p.parse_args()

    if not args.fichero.exists():
        sys.exit(f"❌ No existe el fichero {args.fichero}")

    config = cargar_config(args.config)
    movimientos = cargar_movimientos(args.fichero)
    if args.mes:
        movimientos = [m for m in movimientos if m["fecha"].strftime("%Y-%m") == args.mes]
    if not movimientos:
        sys.exit("❌ No hay movimientos para ese periodo")

    periodo = args.mes or f'{movimientos[0]["fecha"]:%d/%m/%Y} – {movimientos[-1]["fecha"]:%d/%m/%Y}'
    r = analizar(movimientos, config)

    SALIDA.mkdir(exist_ok=True)
    nombre = args.mes or "completo"
    html = SALIDA / f"informe_{nombre}.html"
    html.write_text(generar_html(r, periodo, config), encoding="utf-8")
    exportar_csv(r["movimientos"], SALIDA / f"movimientos_categorizados_{nombre}.csv")

    print(f"✅ {len(movimientos)} movimientos procesados")
    print(f"   Ingresos: {r['ingresos']:.2f} €  |  Gastos: {r['gastos']:.2f} €  |  Balance: {r['balance']:+.2f} €")
    for a in r["alertas"]:
        print(f"   ⚠️  {a}")
    print(f"📄 Informe generado: {html}")


if __name__ == "__main__":
    main()
