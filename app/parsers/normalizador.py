
import re


class Normalizador:

    @staticmethod
    def limpiar_texto(texto):
        if not texto:
            return ""

        return re.sub(r"\s+", " ", str(texto)).strip()

    @classmethod
    def normalizar_grado(cls, texto):
        texto = cls.limpiar_texto(texto)

        reemplazos = {
            "magíster": "Maestría",
            "magister": "Maestría",
            "maestría": "Maestría",
            "maestria": "Maestría",
            "título": "Titulado",
            "titulo": "Titulado",
        }

        for original, normalizado in reemplazos.items():
            texto = re.sub(
                re.escape(original),
                normalizado,
                texto,
                flags=re.IGNORECASE
            )

        return texto

    @staticmethod
    def normalizar_numero_vacantes(texto):
        if not texto:
            return ""

        coincidencia = re.search(r"\d+", str(texto))
        return int(coincidencia.group()) if coincidencia else ""

    @classmethod
    def normalizar_registro(cls, registro):
        resultado = {}

        for campo, valor in registro.items():
            if isinstance(valor, str):
                valor = cls.limpiar_texto(valor)

            resultado[campo] = valor

        resultado["GRADO"] = cls.normalizar_grado(
            resultado.get("GRADO", "")
        )

        resultado["VACANTES"] = cls.normalizar_numero_vacantes(
            resultado.get("VACANTES", "")
        )

        return resultado
