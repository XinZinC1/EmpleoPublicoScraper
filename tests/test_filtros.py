
import unittest

from app.services.filtros import (
    DISTRITOS_LIMA_METROPOLITANA,
    clasificar_ubicacion,
    aplicar_filtro_geografico,
)


class TestFiltroGeografico(unittest.TestCase):

    def test_todos_los_distritos_de_lima_metropolitana(self):
        """Los 43 distritos deben ser incluidos."""

        self.assertEqual(len(DISTRITOS_LIMA_METROPOLITANA), 43)

        for distrito in DISTRITOS_LIMA_METROPOLITANA:
            with self.subTest(distrito=distrito):
                self.assertEqual(
                    clasificar_ubicacion(distrito),
                    "INCLUIR"
                )

    def test_distritos_en_formato_departamento_distrito(self):
        distritos = [
            "Lima - Miraflores",
            "Lima - San Isidro",
            "Lima - San Juan de Lurigancho",
            "Lima - Villa El Salvador",
            "Lima - Pachacamac",
        ]

        for lugar in distritos:
            with self.subTest(lugar=lugar):
                self.assertEqual(
                    clasificar_ubicacion(lugar),
                    "INCLUIR"
                )

    def test_provincias_de_lima_deben_excluirse(self):
        provincias = [
            "Huaral",
            "Cañete",
            "Huaura",
            "Cajatambo",
            "Canta",
            "Huarochiri",
            "Barranca",
            "Oyon",
            "Yauyos",
        ]

        for provincia in provincias:
            with self.subTest(provincia=provincia):
                self.assertEqual(
                    clasificar_ubicacion(provincia),
                    "EXCLUIR"
                )

    def test_provincias_de_lima_en_texto_compuesto(self):
        ubicaciones = [
            "Lima - Huaral",
            "Lima Convocatoria Hospital de Huaral",
            "Hospital San Juan Bautista Huaral Lima",
            "Cañete - Lima",
        ]

        for lugar in ubicaciones:
            with self.subTest(lugar=lugar):
                self.assertEqual(
                    clasificar_ubicacion(lugar),
                    "EXCLUIR"
                )

    def test_callao_y_otras_regiones(self):
        ubicaciones = [
            "Callao",
            "Cusco",
            "Arequipa",
            "Piura",
            "Junin",
        ]

        for lugar in ubicaciones:
            with self.subTest(lugar=lugar):
                self.assertEqual(
                    clasificar_ubicacion(lugar),
                    "EXCLUIR"
                )

    def test_lima_sin_distrito_se_incluye(self):
        self.assertEqual(
            clasificar_ubicacion("Lima"),
            "INCLUIR"
        )

    def test_ubicacion_vacia_requiere_revision(self):
        self.assertEqual(
            clasificar_ubicacion(""),
            "REVISION"
        )

    def test_aplicar_filtro_geografico(self):
        registro = {
            "CONVOCATORIA": "Analista de Sistemas",
            "LUGAR": "Lima",
            "REVISION_MANUAL": "SI",
        }

        resultado, clasificacion = aplicar_filtro_geografico(registro)

        self.assertEqual(clasificacion, "INCLUIR")
        self.assertEqual(resultado["REVISION_MANUAL"], "NO")


if __name__ == "__main__":
    unittest.main(verbosity=2)
