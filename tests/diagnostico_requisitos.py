
import requests
from bs4 import BeautifulSoup


URLS = {
    "AGROBANCO": "https://www.convocatoriasdetrabajo.com/oportunidad-laboral-practicas-agrobanco-economia-estadistica-ingenieria-sistemas-diciembre-2026-650992.html",

    "INICTEL": "https://www.convocatoriasdetrabajo.com/oportunidad-laboral-cas-009-especialista-logistica-inictel-uni-lima-650978.html",

    "SUTRAN": "https://www.convocatoriasdetrabajo.com/oportunidad-laboral-cas-263-analista-inteligencia-datos-sutran-lima-650780.html",
}


session = requests.Session()
session.headers.update({
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    )
})


for nombre, url in URLS.items():

    print("\n" + "=" * 80)
    print(nombre)
    print("=" * 80)

    respuesta = session.get(url, timeout=30)
    respuesta.raise_for_status()

    soup = BeautifulSoup(respuesta.text, "html.parser")

    requisitos = soup.select_one(".requisitos")

    if requisitos is None:
        print("No se encontró el contenedor .requisitos")
        continue

    for elemento in requisitos.find_all(["p", "li"], recursive=True):
        texto = elemento.get_text(" ", strip=True)

        if texto:
            print(f"\nETIQUETA: {elemento.name}")
            print(f"TEXTO: {texto}")
            print(f"HTML: {elemento}")
