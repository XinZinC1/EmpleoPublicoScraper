from app.services.exportador import Exportador

registros = [
    {
        "CONVOCATORIA": "Prueba de convocatoria",
        "KEYWORD": "datos",
        "GRADO": "Bachiller",
        "AÑOS G": "2 años",
        "AÑOS E": "1 año",
        "DIPLOMADO": "",
        "CURSO": "SQL",
        "OTROS_REQUISITOS": "Excel avanzado | Power BI",
        "SUELDO": "S/ 4000",
        "VACANTES": 2,
        "LUGAR": "Lima",
        "PLAZO": "20 dic 2026",
        "ENLACE": "https://ejemplo.com",
        "REVISION_MANUAL": "NO",
    }
]

ruta = Exportador.exportar_excel(registros)

print(f"Archivo generado: {ruta}")