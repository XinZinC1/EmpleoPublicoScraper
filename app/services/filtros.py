import re
import unicodedata


DISTRITOS_LIMA_METROPOLITANA = {
    "ANCON",
    "ATE",
    "BARRANCO",
    "BRENA",
    "CERCADO DE LIMA",
    "CARABAYLLO",
    "CHACLACAYO",
    "CHORRILLOS",
    "CIENEGUILLA",
    "COMAS",
    "EL AGUSTINO",
    "INDEPENDENCIA",
    "JESUS MARIA",
    "LA MOLINA",
    "LA VICTORIA",
    "LINCE",
    "LOS OLIVOS",
    "LURIGANCHO",
    "LURIN",
    "MAGDALENA DEL MAR",
    "MIRAFLORES",
    "PACHACAMAC",
    "PUCUSANA",
    "PUEBLO LIBRE",
    "PUENTE PIEDRA",
    "PUNTA HERMOSA",
    "PUNTA NEGRA",
    "RIMAC",
    "SAN BARTOLO",
    "SAN BORJA",
    "SAN ISIDRO",
    "SAN JUAN DE LURIGANCHO",
    "SAN JUAN DE MIRAFLORES",
    "SAN LUIS",
    "SAN MARTIN DE PORRES",
    "SAN MIGUEL",
    "SANTA ANITA",
    "SANTA MARIA DEL MAR",
    "SANTA ROSA",
    "SANTIAGO DE SURCO",
    "SURQUILLO",
    "VILLA EL SALVADOR",
    "VILLA MARIA DEL TRIUNFO",
}


def normalizar_ubicacion(texto):
    texto = str(texto or "").upper().strip()

    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(
        caracter for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )

    return re.sub(r"\s+", " ", texto)


def clasificar_ubicacion(lugar):
    ubicacion = normalizar_ubicacion(lugar)

    if not ubicacion:
        return "REVISION"

    # Excluir provincias de Lima.
    provincias_lima = {
        "BARRANCA", "CAJATAMBO", "CANTA", "CAÑETE",
        "HUARAL", "HUAROCHIRI", "HUAURA", "OYON", "YAUYOS"
    }

    for provincia in provincias_lima:
        provincia_normalizada = normalizar_ubicacion(provincia)

        if provincia_normalizada in ubicacion:
            return "EXCLUIR"

    # Si figura solamente Lima, se considera Lima Metropolitana.
    if ubicacion == "LIMA":
        return "INCLUIR"

    # Excluir Callao.
    if "CALLAO" in ubicacion:
        return "EXCLUIR"

    # Excluir Lima Provincias.
    if ubicacion.startswith("LIMA -"):
        provincia = ubicacion.replace("LIMA -", "", 1).strip()

        if provincia not in DISTRITOS_LIMA_METROPOLITANA:
            return "EXCLUIR"

    # Buscar coincidencias con los 43 distritos.
    for distrito in DISTRITOS_LIMA_METROPOLITANA:
        patron = rf"(?<![A-Z]){re.escape(distrito)}(?![A-Z])"

        if re.search(patron, ubicacion):
            return "INCLUIR"

    # Lima identificada sin distrito.
    if "LIMA" in ubicacion:
        return "REVISION"

    # Otras ubicaciones identificables.
    return "EXCLUIR"


def aplicar_filtro_geografico(registro):
    resultado = registro.copy()

    lugar = resultado.get("LUGAR", "")
    convocatoria = resultado.get("CONVOCATORIA", "")

    contexto = " ".join([
        str(lugar),
        str(convocatoria),
    ])

    clasificacion = clasificar_ubicacion(contexto)

    # Si el lugar es solamente Lima y no se detectó
    # una provincia excluida, se considera Lima Metropolitana.
    if (
        normalizar_ubicacion(lugar) == "LIMA"
        and clasificacion == "REVISION"
    ):
        clasificacion = "INCLUIR"

    resultado["REVISION_MANUAL"] = (
        "SI" if clasificacion == "REVISION" else "NO"
    )

    return resultado, clasificacion