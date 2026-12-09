
import requests
from bs4 import BeautifulSoup

from app.parsers.convocatorias_parser import ConvocatoriasParser


URLS = {
    "AGROBANCO": "https://www.convocatoriasdetrabajo.com/oportunidad-laboral-practicas-agrobanco-economia-estadistica-ingenieria-sistemas-diciembre-2026-650992.html",

    "INICTEL": "https://www.convocatoriasdetrabajo.com/oportunidad-laboral-cas-009-especialista-logistica-inictel-uni-lima-650978.html",

    "SUTRAN": "https://www.convocatoriasdetrabajo.com/oportunidad-laboral-cas-263-analista-inteligencia-datos-sutran-lima-650780.html",
}


session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 Chrome/131.0.0.0 Safari/537.36"
})


for nombre, url in URLS.items():

    print("\n" + "=" * 70)
    print(nombre)
    print("=" * 70)

    respuesta = session.get(url, timeout=30)
    respuesta.raise_for_status()

    soup = BeautifulSoup(respuesta.text, "html.parser")

    registro = ConvocatoriasParser.parsear_ficha(
        soup,
        keyword="diagnostico",
        enlace=url
    )

    if registro is None:
        print("Ficha excluida o no reconocida.")
        continue

    for campo, valor in registro.items():
        print(f"{campo}: {valor}")
