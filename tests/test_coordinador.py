from app.services.coordinador import Coordinador
from app.services.exportador import Exportador

coordinador = Coordinador()

keywords = ["sistemas", "datos", "informatica"]
resultados = coordinador.procesar_convocatorias(keywords)

ruta = Exportador.exportar_excel(resultados)

print("\nRESUMEN")
print("--------------------")
print(f"Registros obtenidos: {len(resultados)}")
print(f"Excel generado: {ruta}")