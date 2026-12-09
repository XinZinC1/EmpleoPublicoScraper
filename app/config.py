
import sys
from pathlib import Path

if getattr(sys, "frozen", False):
    # Cuando se ejecuta como .exe
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    # Cuando se ejecuta desde Python
    BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
OUTPUT_DIR = DATA_DIR / "output"

BASE_URL_CONVOCATORIAS = "https://www.convocatoriasdetrabajo.com"

URL_LIMA = (
    f"{BASE_URL_CONVOCATORIAS}/buscar-trabajos-en-LIMA-15.html"
)

REQUEST_TIMEOUT = 30
