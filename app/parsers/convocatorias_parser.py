
import re

from app.parsers.normalizador import Normalizador
from app.services.filtros import aplicar_filtro_geografico


class ConvocatoriasParser:

    @staticmethod
    def obtener_texto(elemento):
        if elemento is None:
            return ""

        return elemento.get_text(" ", strip=True)

    @classmethod
    def obtener_contenido_etiqueta(cls, parrafo):
        """Obtiene el texto posterior al span de una etiqueta."""
        span = parrafo.find("span")

        if not span:
            return ""

        # Extraer únicamente el contenido que no pertenece
        # a listas anidadas.
        partes = []

        for elemento in parrafo.contents:
            if elemento is span:
                continue

            if getattr(elemento, "name", None) in ("ul", "ol"):
                continue

            if hasattr(elemento, "get_text"):
                partes.append(elemento.get_text(" ", strip=True))
            else:
                partes.append(str(elemento).strip())

        return " ".join(partes).strip()

    
    @classmethod
    def obtener_items_lista(cls, elemento):
        """
        Obtiene elementos de listas, conservando el contexto
        de encabezados como 'Experiencia Específica'.
        """
        resultados = []

        def recorrer_lista(lista, contexto_especifico=False):
            contexto_actual = contexto_especifico

            for li in lista.find_all("li", recursive=False):

                texto_directo = " ".join(
                    contenido.strip()
                    if isinstance(contenido, str)
                    else contenido.get_text(" ", strip=True)
                    for contenido in li.contents
                    if not getattr(contenido, "name", None)
                    in ("ul", "ol")
                )

                texto_directo = re.sub(
                    r"\s+", " ", texto_directo
                ).strip()

                texto_lower = texto_directo.lower()

                if (
                    "experiencia específica" in texto_lower
                    or "experiencia especifica" in texto_lower
                ):
                    contexto_actual = True

                sublistas = li.find_all(
                    ["ul", "ol"],
                    recursive=False
                )

                if texto_directo and not sublistas:
                    resultados.append(
                        (texto_directo, contexto_actual)
                    )

                for sublista in sublistas:
                    recorrer_lista(sublista, contexto_actual)

        if elemento.name in ("ul", "ol"):
            recorrer_lista(elemento)

        else:
            for lista in elemento.find_all(
                ["ul", "ol"],
                recursive=False
            ):
                recorrer_lista(lista)

        return resultados


    @classmethod
    def buscar_parrafo(cls, contenedor, etiqueta):
        """Busca un párrafo por el texto de su etiqueta span."""
        for parrafo in contenedor.select("p"):
            span = parrafo.find("span")

            if span:
                texto = cls.obtener_texto(span).lower()

                if etiqueta.lower() in texto:
                    return parrafo

        return None

    
    @classmethod
    def extraer_items_seccion(cls, contenedor, etiqueta):
        """
        Extrae listas que aparecen después de una etiqueta,
        incluso cuando están fuera del párrafo.
        """
        parrafo = cls.buscar_parrafo(contenedor, etiqueta)

        if parrafo is None:
            return []

        resultados = []

        # Primero revisar listas dentro del propio párrafo.
        resultados.extend(cls.obtener_items_lista(parrafo))

        # Luego revisar elementos hermanos posteriores.
        for hermano in parrafo.next_siblings:

            if not getattr(hermano, "name", None):
                continue

            if hermano.name == "p" and hermano.find("span"):
                break

            if hermano.name in ("ul", "ol"):
                resultados.extend(
                    cls.obtener_items_lista(hermano)
                )

            elif hermano.name == "li":
                texto = cls.obtener_texto(hermano)
                if texto:
                    resultados.append((texto, False))

        return resultados


    
    @classmethod
    def extraer_otros_requisitos(cls, requisitos):
        etiquetas = [
            "Requisitos:",
            "Conocimiento técnico:",
            "Conocimientos:",
        ]

        resultados = []

        for etiqueta in etiquetas:
            items = cls.extraer_items_seccion(
                requisitos,
                etiqueta
            )

            resultados.extend(
                texto for texto, _ in items if texto
            )

        return " | ".join(dict.fromkeys(resultados))

    @classmethod
    def extraer_dato_requisito(cls, contenedor, etiqueta):
        parrafo = cls.buscar_parrafo(contenedor, etiqueta)

        if parrafo is None:
            return ""

        texto = cls.obtener_contenido_etiqueta(parrafo)

        if texto:
            return texto

        items = cls.extraer_items_seccion(contenedor, etiqueta)
        return " | ".join(texto for texto, _ in items)


    @classmethod
    def extraer_experiencia(cls, requisitos, datos):
        parrafo = cls.buscar_parrafo(requisitos, "Experiencia:")

        if parrafo is None:
            return

        items = cls.extraer_items_seccion(
            requisitos,
            "Experiencia:"
        )

        experiencias_especificas = []

        for texto, contexto_especifico in items:
            texto_lower = texto.lower()

            if "experiencia general:" in texto_lower:
                valor = re.sub(
                    r"^.*?experiencia general:\s*",
                    "",
                    texto,
                    flags=re.IGNORECASE
                ).strip()

                if valor:
                    datos["AÑOS G"] = valor

            elif contexto_especifico or (
                "experiencia específica" in texto_lower
                or "experiencia especifica" in texto_lower
            ):
                # Evitar guardar encabezados sin contenido.
                valor = re.sub(
                    r"^experiencia específic[ao]:?\s*",
                    "",
                    texto,
                    flags=re.IGNORECASE
                ).strip()

                valor = re.sub(
                    r"^experiencia especifica:?\s*",
                    "",
                    valor,
                    flags=re.IGNORECASE
                ).strip()

                if valor:
                    experiencias_especificas.append(valor)

        datos["AÑOS E"] = " | ".join(
            experiencias_especificas
        )

    @classmethod
    def extraer_cursos_y_diplomados(cls, requisitos, datos):
        parrafo = cls.buscar_parrafo(
            requisitos,
            "Cursos y/o programas de especialización:"
        )

        if parrafo is None:
            return

        items = cls.obtener_items_lista(parrafo)

        textos = [texto for texto, _ in items]

        if not textos:
            texto = cls.obtener_contenido_etiqueta(parrafo)
            if texto:
                textos = [texto]

        cursos = []
        diplomados = []

        for texto in textos:
            texto_lower = texto.lower()

            menciona_diplomado = "diplomado" in texto_lower
            menciona_programa = (
                "programa de especialización" in texto_lower
                or "programa de especializacion" in texto_lower
            )
            menciona_curso = "curso" in texto_lower

            if menciona_diplomado or menciona_programa:
                diplomados.append(texto)

            elif menciona_curso:
                cursos.append(texto)

            else:
                # Si no se puede clasificar, conservamos
                # el requisito en CURSO para no perderlo.
                cursos.append(texto)

        datos["CURSO"] = " | ".join(cursos)
        datos["DIPLOMADO"] = " | ".join(diplomados)

    
    @classmethod
    def parsear_ficha(cls, soup, keyword="", enlace=""):

        convocatoria = soup.select_one(
            ".contenido1 .convocatoria"
        )

        if convocatoria is None:
            return None

        datos = {
            "CONVOCATORIA": cls.obtener_texto(
                convocatoria.select_one("h1")
            ),
            "ENLACE": enlace,
            "KEYWORD": keyword,
            "GRADO": "",
            "AÑOS G": "",
            "AÑOS E": "",
            "DIPLOMADO": "",
            "CURSO": "",
            "OTROS_REQUISITOS": "",
            "SUELDO": "",
            "VACANTES": "",
            "LUGAR": "",
            "PLAZO": "",
            "REVISION_MANUAL": "NO",
        }

        # Datos generales
        for clave in soup.select(
            ".contenido1 .claves__grid .clave"
        ):
            etiqueta = cls.obtener_texto(
                clave.select_one("span")
            ).lower()

            valor = cls.obtener_texto(
                clave.select_one("b")
            )

            if "vacante" in etiqueta:
                datos["VACANTES"] = valor

            elif "remuneración" in etiqueta:
                datos["SUELDO"] = valor

            elif "lugar de labores" in etiqueta:
                datos["LUGAR"] = valor

            elif "plazo para postular" in etiqueta:
                datos["PLAZO"] = valor

        # Requisitos
        requisitos = soup.select_one(".requisitos")

        if requisitos:
            datos["GRADO"] = cls.extraer_dato_requisito(
                requisitos,
                "Formación Académica:"
            )

            # Alternativa para convocatorias de prácticas.
            if not datos["GRADO"]:
                datos["GRADO"] = cls.extraer_dato_requisito(
                    requisitos,
                    "Pueden postular:"
                )

            cls.extraer_experiencia(requisitos, datos)

            cls.extraer_cursos_y_diplomados(
                requisitos,
                datos
            )

            datos["OTROS_REQUISITOS"] = (
                cls.extraer_otros_requisitos(requisitos)
            )

        datos = Normalizador.normalizar_registro(datos)

        datos, clasificacion = aplicar_filtro_geografico(
            datos
        )

        if clasificacion == "EXCLUIR":
            return None

        return datos
