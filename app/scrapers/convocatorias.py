import logging
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from app.config import BASE_URL_CONVOCATORIAS, URL_LIMA


logger = logging.getLogger(__name__)


class ConvocatoriasScraper:

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0.0.0 Safari/537.36"
            )
        })

    def obtener_pagina(self, url):
        """Descarga una página y devuelve su contenido HTML."""
        try:
            respuesta = self.session.get(url, timeout=30)
            respuesta.raise_for_status()
            return BeautifulSoup(respuesta.text, "html.parser")

        except requests.RequestException as error:
            logger.error("Error al consultar %s: %s", url, error)
            return None

    def obtener_enlaces_pagina(self, soup, keyword):
        """Extrae las convocatorias que coinciden con la palabra clave."""
        resultados = []

        articulos = soup.select("article.convocatoria")

        for articulo in articulos:
            titulo_elemento = articulo.select_one(
                ".convocatoria__title a"
            )

            if not titulo_elemento:
                continue

            titulo = titulo_elemento.get_text(" ", strip=True)

            enlace = titulo_elemento.get("href", "")
            enlace = urljoin(BASE_URL_CONVOCATORIAS, enlace)

            texto = articulo.get_text(" ", strip=True).lower()

            if keyword.lower() not in texto:
                continue

            resultados.append({
                "CONVOCATORIA": titulo,
                "ENLACE": enlace,
                "KEYWORD": keyword
            })

        return resultados

    def obtener_convocatorias(self, keyword, max_paginas=None):
        """
        Recorre las páginas de Lima y recopila los enlaces
        que coinciden con la palabra clave.
        """
        resultados = []
        enlaces_procesados = set()

        pagina_actual = 1

        while True:

            if max_paginas and pagina_actual > max_paginas:
                break

            if pagina_actual == 1:
                url = URL_LIMA
            else:
                url = f"{URL_LIMA}?page={pagina_actual}&sort=1-fechapublicacion"

            logger.info(
                "Consultando página %s para keyword '%s'",
                pagina_actual,
                keyword
            )

            soup = self.obtener_pagina(url)

            if soup is None:
                break

            articulos = soup.select("article.convocatoria")

            if not articulos:
                logger.info("No se encontraron más convocatorias.")
                break

            nuevos = self.obtener_enlaces_pagina(soup, keyword)

            for convocatoria in nuevos:
                enlace = convocatoria["ENLACE"]

                if enlace not in enlaces_procesados:
                    resultados.append(convocatoria)
                    enlaces_procesados.add(enlace)

            logger.info(
                "Página %s: %s convocatorias encontradas, %s coinciden.",
                pagina_actual,
                len(articulos),
                len(nuevos)
            )

            pagina_actual += 1

        return resultados