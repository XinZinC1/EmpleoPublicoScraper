
import logging

from app.scrapers.convocatorias import ConvocatoriasScraper
from app.parsers.convocatorias_parser import ConvocatoriasParser

logger = logging.getLogger(__name__)


class Coordinador:
    def __init__(self):
        self.scraper_convocatorias = ConvocatoriasScraper()

    def procesar_convocatorias(self, keywords, on_progress=None):
        def notificar(evento):
            if on_progress:
                on_progress(evento)

        if isinstance(keywords, str):
            keywords = [keywords]

        keywords_limpias = []
        keywords_procesadas = set()

        for keyword in keywords:
            keyword = str(keyword).strip()

            if not keyword:
                continue

            clave = keyword.lower()

            if clave not in keywords_procesadas:
                keywords_limpias.append(keyword)
                keywords_procesadas.add(clave)

        resultados = []
        registros_procesados = set()
        total_keywords = len(keywords_limpias)

        for numero_keyword, keyword in enumerate(
            keywords_limpias, start=1
        ):
            logger.info("Iniciando búsqueda para '%s'.", keyword)

            notificar({
                "tipo": "keyword_inicio",
                "keyword": keyword,
                "numero": numero_keyword,
                "total_keywords": total_keywords,
                "total_fichas": 0,
                "procesadas": 0,
            })

            convocatorias = (
                self.scraper_convocatorias.obtener_convocatorias(keyword)
            )

            total_fichas = len(convocatorias)
            registros_keyword = 0

            logger.info(
                "Se encontraron %s enlaces para '%s'.",
                total_fichas,
                keyword
            )

            notificar({
                "tipo": "fichas_encontradas",
                "keyword": keyword,
                "numero": numero_keyword,
                "total_keywords": total_keywords,
                "total_fichas": total_fichas,
                "procesadas": 0,
            })

            for indice, convocatoria in enumerate(
                convocatorias, start=1
            ):
                enlace = convocatoria["ENLACE"]

                clave_registro = (enlace, keyword.lower())

                if clave_registro in registros_procesados:
                    continue

                registros_procesados.add(clave_registro)

                logger.info(
                    "Procesando ficha %s/%s para '%s': %s",
                    indice,
                    total_fichas,
                    keyword,
                    convocatoria["CONVOCATORIA"]
                )

                soup = self.scraper_convocatorias.obtener_pagina(enlace)

                if soup is not None:
                    registro = ConvocatoriasParser.parsear_ficha(
                        soup,
                        keyword=keyword,
                        enlace=enlace
                    )

                    if registro is not None:
                        resultados.append(registro)
                        registros_keyword += 1

                notificar({
                    "tipo": "progreso_fichas",
                    "keyword": keyword,
                    "numero": numero_keyword,
                    "total_keywords": total_keywords,
                    "total_fichas": total_fichas,
                    "procesadas": indice,
                    "registros_keyword": registros_keyword,
                    "registros_total": len(resultados),
                })

            notificar({
                "tipo": "keyword_finalizada",
                "keyword": keyword,
                "numero": numero_keyword,
                "total_keywords": total_keywords,
                "total_fichas": total_fichas,
                "procesadas": total_fichas,
                "registros_keyword": registros_keyword,
                "registros_total": len(resultados),
            })

            logger.info(
                "Finalizada keyword '%s': %s registros válidos.",
                keyword,
                registros_keyword
            )

        logger.info(
            "Procesamiento completo: %s registros.",
            len(resultados)
        )

        notificar({
            "tipo": "finalizado",
            "registros_total": len(resultados),
            "total_keywords": total_keywords,
        })

        return resultados
