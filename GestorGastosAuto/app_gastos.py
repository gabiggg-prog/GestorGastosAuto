"""
Gestor de Gastos · Aplicación web local
---------------------------------------
Abre una pantalla en el navegador para añadir y borrar ingresos y gastos
sin tocar el CSV a mano. Cada movimiento se clasifica automáticamente y se
guarda en datos/movimientos.csv. Desde la misma pantalla se genera el informe.

Uso:
    python app_gastos.py        (se abre solo en el navegador)
    Para cerrarlo: Ctrl + C en la terminal, o el botón ⏹ de VS Code.

Solo usa la librería estándar de Python: no hay que instalar nada.
Proyecto desarrollado con ayuda de IA.
"""

import csv
import socket
import threading
import webbrowser
from datetime import date, datetime
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlencode, urlparse

from gestor_gastos import (CONFIG_POR_DEFECTO, CSV_POR_DEFECTO, analizar,
                           cargar_config, cargar_movimientos, categorizar,
                           generar_html)

CSV = CSV_POR_DEFECTO


# ---------------------------------------------------------------- datos

def leer() -> list[dict]:
    if not CSV.exists():
        CSV.parent.mkdir(parents=True, exist_ok=True)
        guardar([])
    return cargar_movimientos(CSV)


def guardar(movimientos: list[dict]) -> None:
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["fecha", "concepto", "importe"])
        for m in movimientos:
            w.writerow([m["fecha"].isoformat(), m["concepto"], f'{m["importe"]:.2f}'])


def filtrar(movimientos: list[dict], mes: str) -> list[dict]:
    return [m for m in movimientos if not mes or m["fecha"].strftime("%Y-%m") == mes]


# ---------------------------------------------------------------- página

MESES = ["", "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def nombre_mes(clave: str) -> str:
    a, m = clave.split("-")
    return f"{MESES[int(m)].capitalize()} {a}"


def pagina(mes: str, aviso: str = "", error: str = "") -> str:
    config = cargar_config(CONFIG_POR_DEFECTO)
    todos = leer()
    meses = sorted({m["fecha"].strftime("%Y-%m") for m in todos}, reverse=True)
    vista = filtrar(todos, mes)

    ingresos = sum(m["importe"] for m in vista if m["importe"] > 0)
    gastos = -sum(m["importe"] for m in vista if m["importe"] < 0)
    balance = ingresos - gastos

    opciones = '<option value="">Todos los meses</option>' + "".join(
        f'<option value="{k}" {"selected" if k == mes else ""}>{nombre_mes(k)}</option>' for k in meses)

    filas = ""
    orden = sorted(enumerate(todos), key=lambda x: x[1]["fecha"], reverse=True)
    for i, m in orden:
        if mes and m["fecha"].strftime("%Y-%m") != mes:
            continue
        cat = "Ingresos" if m["importe"] >= 0 else categorizar(m["concepto"], config["categorias"])
        clase = "pos" if m["importe"] >= 0 else "neg"
        filas += (f'<tr><td>{m["fecha"]:%d/%m/%Y}</td><td>{escape(m["concepto"])}</td>'
                  f'<td><span class="cat">{escape(cat)}</span></td>'
                  f'<td class="{clase}">{m["importe"]:+.2f} €</td>'
                  f'<td><form method="post" action="/eliminar" onsubmit="return confirm(\'¿Borrar este movimiento?\')">'
                  f'<input type="hidden" name="id" value="{i}"><input type="hidden" name="mes" value="{mes}">'
                  f'<button class="x" title="Borrar">✕</button></form></td></tr>')
    filas = filas or '<tr><td colspan="5" class="vacio">Todavía no hay movimientos. ¡Añade el primero!</td></tr>'

    mensaje = (f'<div class="msg ok">{escape(aviso)}</div>' if aviso else "") + \
              (f'<div class="msg err">{escape(error)}</div>' if error else "")
    informe = "/informe" + (f"?mes={mes}" if mes else "")

    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Gestor de Gastos</title>
<style>
 *{{box-sizing:border-box}}
 body{{font-family:system-ui,sans-serif;max-width:980px;margin:32px auto;padding:0 20px;color:#1f2937;background:#f3f4f6}}
 h1{{margin:0 0 4px}} .sub{{color:#6b7280;margin:0 0 20px}}
 .card{{background:#fff;border:1px solid #e5e7eb;border-radius:12px;padding:18px;margin-bottom:16px}}
 .kpis{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:16px}}
 .kpi{{background:#fff;border:1px solid #e5e7eb;border-radius:12px;padding:14px}} .kpi b{{display:block;font-size:24px;margin-top:4px}}
 form.nuevo{{display:grid;grid-template-columns:130px 150px 1fr 120px auto;gap:10px;align-items:end}}
 label{{font-size:13px;color:#4b5563;display:flex;flex-direction:column;gap:4px}}
 input,select{{font:inherit;padding:9px 10px;border:1px solid #d1d5db;border-radius:8px;background:#fff}}
 button{{font:inherit;cursor:pointer}}
 .btn{{background:#6366f1;color:#fff;border:0;border-radius:8px;padding:10px 18px;font-weight:600}}
 .btn:hover{{background:#4f46e5}} .btn.verde{{background:#059669;text-decoration:none;display:inline-block}}
 .barra{{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:10px}}
 table{{width:100%;border-collapse:collapse;font-size:14px}} td,th{{padding:8px;border-bottom:1px solid #f3f4f6;text-align:left}}
 .pos{{color:#059669;text-align:right;font-weight:600}} .neg{{color:#dc2626;text-align:right;font-weight:600}}
 .cat{{background:#eef2ff;color:#4338ca;padding:2px 8px;border-radius:999px;font-size:12px}}
 .x{{border:0;background:none;color:#9ca3af;font-size:15px}} .x:hover{{color:#dc2626}}
 .vacio{{text-align:center;color:#9ca3af;padding:30px}}
 .msg{{padding:10px 14px;border-radius:8px;margin-bottom:14px}} .ok{{background:#d1fae5;color:#065f46}} .err{{background:#fee2e2;color:#991b1b}}
 @media(max-width:700px){{form.nuevo{{grid-template-columns:1fr 1fr}} .kpis{{grid-template-columns:1fr}}}}
</style></head><body>
<h1>💰 Gestor de Gastos</h1>
<p class="sub">Apunta tus ingresos y gastos: se clasifican solos y puedes generar el informe cuando quieras.</p>
{mensaje}
<div class="card">
 <form class="nuevo" method="post" action="/anadir">
  <input type="hidden" name="mes" value="{mes}">
  <label>Tipo<select name="tipo"><option value="gasto">➖ Gasto</option><option value="ingreso">➕ Ingreso</option></select></label>
  <label>Fecha<input type="date" name="fecha" value="{date.today().isoformat()}" required></label>
  <label>Concepto<input name="concepto" placeholder="Ej: Mercadona, Cine, Nómina…" maxlength="80" required autofocus></label>
  <label>Importe (€)<input type="number" name="importe" step="0.01" min="0.01" placeholder="0,00" required></label>
  <button class="btn">Añadir</button>
 </form>
</div>
<div class="kpis">
 <div class="kpi">Ingresos<b style="color:#059669">{ingresos:.2f} €</b></div>
 <div class="kpi">Gastos<b style="color:#dc2626">{gastos:.2f} €</b></div>
 <div class="kpi">Balance<b>{balance:+.2f} €</b></div>
</div>
<div class="card">
 <div class="barra">
  <form method="get" action="/"><select name="mes" onchange="this.form.submit()">{opciones}</select></form>
  <a class="btn verde" href="{informe}" target="_blank">📊 Ver informe</a>
 </div>
 <table><tr><th>Fecha</th><th>Concepto</th><th>Categoría</th><th style="text-align:right">Importe</th><th></th></tr>{filas}</table>
</div>
</body></html>"""


# ---------------------------------------------------------------- servidor

class App(BaseHTTPRequestHandler):

    def _enviar(self, html: str, codigo: int = 200) -> None:
        cuerpo = html.encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def _volver(self, **params) -> None:
        params = {k: v for k, v in params.items() if v}
        self.send_response(303)
        self.send_header("Location", "/" + (f"?{urlencode(params)}" if params else ""))
        self.end_headers()

    def _formulario(self) -> dict:
        largo = int(self.headers.get("Content-Length", 0))
        datos = parse_qs(self.rfile.read(largo).decode("utf-8"))
        return {k: v[0].strip() for k, v in datos.items()}

    def do_GET(self) -> None:
        url = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        mes = q.get("mes", "")
        if url.path == "/":
            self._enviar(pagina(mes, q.get("ok", ""), q.get("error", "")))
        elif url.path == "/informe":
            movs = filtrar(leer(), mes)
            if not movs:
                self._volver(mes=mes, error="No hay movimientos para generar el informe.")
                return
            periodo = nombre_mes(mes) if mes else "Todos los movimientos"
            config = cargar_config(CONFIG_POR_DEFECTO)
            self._enviar(generar_html(analizar(movs, config), periodo, config))
        else:
            self._enviar("<h1>404</h1>", 404)

    def do_POST(self) -> None:
        f = self._formulario()
        mes = f.get("mes", "")
        movimientos = leer()

        if self.path == "/anadir":
            try:
                fecha = datetime.strptime(f.get("fecha", ""), "%Y-%m-%d").date()
                importe = float(f.get("importe", "").replace(",", "."))
                concepto = f.get("concepto", "").replace(";", ",")
                if not concepto:
                    raise ValueError("El concepto no puede estar vacío")
                if importe <= 0:
                    raise ValueError("El importe tiene que ser mayor que 0")
            except ValueError as e:
                msg = str(e) if "concepto" in str(e) or "importe" in str(e) else "Revisa la fecha y el importe"
                self._volver(mes=mes, error=msg)
                return
            if f.get("tipo") == "gasto":
                importe = -importe
            movimientos.append({"fecha": fecha, "concepto": concepto, "importe": importe})
            guardar(movimientos)
            self._volver(mes=mes, ok=f"Añadido: {concepto} ({importe:+.2f} €)")

        elif self.path == "/eliminar":
            try:
                borrado = movimientos.pop(int(f.get("id", "-1")))
                guardar(movimientos)
                self._volver(mes=mes, ok=f"Borrado: {borrado['concepto']}")
            except (ValueError, IndexError):
                self._volver(mes=mes, error="No se ha encontrado ese movimiento")
        else:
            self._enviar("<h1>404</h1>", 404)

    def log_message(self, *args) -> None:
        pass  # no llenar la terminal con cada petición


def puerto_libre(inicio: int = 8000) -> int:
    for p in range(inicio, inicio + 50):
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", p)) != 0:
                return p
    raise RuntimeError("No hay puertos libres")


def main() -> None:
    puerto = puerto_libre()
    servidor = ThreadingHTTPServer(("127.0.0.1", puerto), App)
    url = f"http://localhost:{puerto}"
    print(f"💰 Gestor de Gastos abierto en {url}")
    print("   Para cerrarlo pulsa Ctrl + C (o el botón ⏹ en VS Code)")
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Cerrado")


if __name__ == "__main__":
    main()
