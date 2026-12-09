
from datetime import datetime
from pathlib import Path

import pandas as pd
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

from app.config import OUTPUT_DIR


COLUMNAS = [
    "CONVOCATORIA",
    "KEYWORD",
    "GRADO",
    "AÑOS G",
    "AÑOS E",
    "DIPLOMADO",
    "CURSO",
    "OTROS_REQUISITOS",
    "SUELDO",
    "VACANTES",
    "LUGAR",
    "PLAZO",
    "ENLACE",
    "REVISION_MANUAL",
]


class Exportador:

    @staticmethod
    def exportar_excel(registros, nombre_archivo=None):
        """Exporta los registros a un archivo Excel."""

        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        if not nombre_archivo:
            fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre_archivo = f"convocatorias_{fecha}.xlsx"

        ruta = OUTPUT_DIR / nombre_archivo

        # Construir el DataFrame con las columnas definidas
        df = pd.DataFrame(registros, columns=COLUMNAS)

        with pd.ExcelWriter(ruta, engine="openpyxl") as writer:
            df.to_excel(
                writer,
                sheet_name="Convocatorias",
                index=False
            )

            hoja = writer.sheets["Convocatorias"]

            # Formato del encabezado
            for celda in hoja[1]:
                celda.font = Font(bold=True, color="FFFFFF")
                celda.fill = PatternFill(
                    fill_type="solid",
                    fgColor="1F4E78"
                )
                celda.alignment = Alignment(
                    horizontal="center",
                    vertical="center"
                )

            # Ajustar ancho de columnas
            anchos = {
                "CONVOCATORIA": 55,
                "KEYWORD": 18,
                "GRADO": 45,
                "AÑOS G": 35,
                "AÑOS E": 55,
                "DIPLOMADO": 50,
                "CURSO": 50,
                "OTROS_REQUISITOS": 65,
                "SUELDO": 18,
                "VACANTES": 12,
                "LUGAR": 30,
                "PLAZO": 18,
                "ENLACE": 55,
                "REVISION_MANUAL": 20,
            }

            for indice, columna in enumerate(COLUMNAS, start=1):
                letra = get_column_letter(indice)
                hoja.column_dimensions[letra].width = anchos[columna]

            # Convertir enlaces en hipervínculos
            columna_enlace = COLUMNAS.index("ENLACE") + 1

            for fila in range(2, hoja.max_row + 1):
                celda = hoja.cell(row=fila, column=columna_enlace)

                if celda.value:
                    celda.hyperlink = celda.value
                    celda.style = "Hyperlink"

            # Ajustes generales
            hoja.freeze_panes = "A2"
            hoja.auto_filter.ref = hoja.dimensions
            hoja.row_dimensions[1].height = 30

            for fila in hoja.iter_rows(min_row=2):
                for celda in fila:
                    celda.alignment = Alignment(
                        vertical="top",
                        wrap_text=True
                    )

        return ruta
