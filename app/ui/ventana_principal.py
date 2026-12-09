
import logging
import threading
import queue

import customtkinter as ctk

from app.services.coordinador import Coordinador
from app.services.exportador import Exportador


class VentanaPrincipal(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Empleo Público Scraper")
        self.geometry("850x650")
        self.minsize(750, 550)

        self.coordinador = Coordinador()
        self.resultados = []
        self.cola = queue.Queue()
        self.busqueda_activa = False

        self.crear_interfaz()
        self.after(100, self.procesar_cola)

    def crear_interfaz(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        encabezado = ctk.CTkFrame(self, fg_color="transparent")
        encabezado.grid(
            row=0, column=0, padx=25, pady=(25, 10), sticky="ew"
        )

        ctk.CTkLabel(
            encabezado,
            text="Empleo Público Scraper",
            font=ctk.CTkFont(size=25, weight="bold")
        ).pack(anchor="w")

        ctk.CTkLabel(
            encabezado,
            text="Búsqueda de convocatorias laborales en Lima Metropolitana",
            font=ctk.CTkFont(size=13)
        ).pack(anchor="w", pady=(5, 0))

        panel_busqueda = ctk.CTkFrame(self)
        panel_busqueda.grid(
            row=1, column=0, padx=25, pady=10, sticky="ew"
        )
        panel_busqueda.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            panel_busqueda,
            text="Palabras clave",
            font=ctk.CTkFont(size=15, weight="bold")
        ).grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")

        self.entrada_keywords = ctk.CTkEntry(
            panel_busqueda,
            placeholder_text="Ejemplo: sistemas, datos, informatica",
            height=38
        )
        self.entrada_keywords.grid(
            row=1, column=0, padx=15, pady=5, sticky="ew"
        )

        self.boton_buscar = ctk.CTkButton(
            panel_busqueda,
            text="Iniciar búsqueda",
            command=self.iniciar_busqueda,
            height=38
        )
        self.boton_buscar.grid(
            row=2, column=0, padx=15, pady=(10, 15), sticky="ew"
        )

        panel_estado = ctk.CTkFrame(self, fg_color="transparent")
        panel_estado.grid(
            row=2, column=0, padx=25, pady=10, sticky="ew"
        )
        panel_estado.grid_columnconfigure(0, weight=1)

        self.etiqueta_estado = ctk.CTkLabel(
            panel_estado,
            text="Estado: esperando búsqueda",
            anchor="w"
        )
        self.etiqueta_estado.grid(row=0, column=0, sticky="ew")

        self.barra_progreso = ctk.CTkProgressBar(panel_estado)
        self.barra_progreso.grid(
            row=1, column=0, pady=(8, 5), sticky="ew"
        )
        self.barra_progreso.set(0)

        self.etiqueta_resultados = ctk.CTkLabel(
            panel_estado,
            text="Registros encontrados: 0",
            anchor="w"
        )
        self.etiqueta_resultados.grid(row=2, column=0, sticky="w")

        panel_log = ctk.CTkFrame(self)
        panel_log.grid(
            row=3, column=0, padx=25, pady=10, sticky="nsew"
        )
        panel_log.grid_columnconfigure(0, weight=1)
        panel_log.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            panel_log,
            text="Registro de actividad",
            font=ctk.CTkFont(size=15, weight="bold")
        ).grid(row=0, column=0, padx=15, pady=10, sticky="w")

        self.consola = ctk.CTkTextbox(panel_log, wrap="word")
        self.consola.grid(
            row=1, column=0, padx=15, pady=(0, 15), sticky="nsew"
        )
        self.consola.configure(state="disabled")

        self.boton_exportar = ctk.CTkButton(
            self,
            text="Exportar resultados a Excel",
            command=self.exportar_resultados,
            state="disabled",
            height=40
        )
        self.boton_exportar.grid(
            row=4, column=0, padx=25, pady=(5, 20), sticky="ew"
        )

    def escribir_log(self, mensaje):
        self.consola.configure(state="normal")
        self.consola.insert("end", mensaje + "\n")
        self.consola.see("end")
        self.consola.configure(state="disabled")

    def iniciar_busqueda(self):
        if self.busqueda_activa:
            return

        texto = self.entrada_keywords.get().strip()

        if not texto:
            self.escribir_log("Ingresa al menos una palabra clave.")
            return

        keywords = [
            palabra.strip()
            for palabra in texto.split(",")
            if palabra.strip()
        ]

        if not keywords:
            return

        self.resultados = []
        self.busqueda_activa = True

        self.boton_buscar.configure(state="disabled")
        self.boton_exportar.configure(state="disabled")

        self.barra_progreso.configure(mode="indeterminate")
        self.barra_progreso.start()

        self.etiqueta_estado.configure(text="Estado: iniciando búsqueda...")
        self.etiqueta_resultados.configure(
            text="Registros encontrados: 0"
        )

        self.escribir_log("=" * 45)
        self.escribir_log(
            f"Iniciando búsqueda: {', '.join(keywords)}"
        )

        hilo = threading.Thread(
            target=self.ejecutar_busqueda,
            args=(keywords,),
            daemon=True
        )
        hilo.start()

    def ejecutar_busqueda(self, keywords):
        try:
            resultados = self.coordinador.procesar_convocatorias(
                keywords,
                on_progress=lambda evento: self.cola.put(
                    ("progreso", evento)
                )
            )
            self.cola.put(("exito", resultados))

        except Exception as error:
            logging.exception("Error durante la búsqueda")
            self.cola.put(("error", str(error)))

    def actualizar_progreso(self, evento):
        tipo = evento["tipo"]

        if tipo == "keyword_inicio":
            self.barra_progreso.stop()
            self.barra_progreso.configure(mode="determinate")
            self.barra_progreso.set(
                (evento["numero"] - 1) / evento["total_keywords"]
            )

            self.etiqueta_estado.configure(
                text=(
                    f"Procesando keyword "
                    f"{evento['numero']}/{evento['total_keywords']}: "
                    f"{evento['keyword']}"
                )
            )

            self.escribir_log(
                f"\n[{evento['numero']}/{evento['total_keywords']}] "
                f"Iniciando: {evento['keyword']}"
            )

        elif tipo == "fichas_encontradas":
            self.escribir_log(
                f"Se encontraron {evento['total_fichas']} fichas "
                f"para '{evento['keyword']}'."
            )

            if evento["total_fichas"] == 0:
                progreso = (
                    evento["numero"] / evento["total_keywords"]
                )
                self.barra_progreso.set(progreso)

        elif tipo == "progreso_fichas":
            total = evento["total_fichas"]
            procesadas = evento["procesadas"]

            if total > 0:
                avance_keyword = procesadas / total
                avance_general = (
                    evento["numero"] - 1 + avance_keyword
                ) / evento["total_keywords"]

                self.barra_progreso.set(avance_general)

            self.etiqueta_estado.configure(
                text=(
                    f"Procesando {evento['keyword']}: "
                    f"{procesadas}/{total} fichas"
                )
            )

            self.etiqueta_resultados.configure(
                text=(
                    f"Registros encontrados: "
                    f"{evento['registros_total']}"
                )
            )

        elif tipo == "keyword_finalizada":
            self.escribir_log(
                f"Finalizada '{evento['keyword']}': "
                f"{evento['registros_keyword']} registros válidos."
            )

            self.barra_progreso.set(
                evento["numero"] / evento["total_keywords"]
            )

    def procesar_cola(self):
        try:
            while True:
                tipo, contenido = self.cola.get_nowait()

                if tipo == "progreso":
                    self.actualizar_progreso(contenido)

                elif tipo == "exito":
                    self.resultados = contenido
                    cantidad = len(self.resultados)

                    self.barra_progreso.stop()
                    self.barra_progreso.configure(mode="determinate")
                    self.barra_progreso.set(1)

                    self.busqueda_activa = False
                    self.boton_buscar.configure(state="normal")

                    self.etiqueta_estado.configure(
                        text="Estado: búsqueda finalizada"
                    )
                    self.etiqueta_resultados.configure(
                        text=f"Registros encontrados: {cantidad}"
                    )

                    self.escribir_log(
                        f"\nBúsqueda finalizada: {cantidad} registros."
                    )

                    if cantidad > 0:
                        self.boton_exportar.configure(state="normal")

                elif tipo == "error":
                    self.barra_progreso.stop()
                    self.barra_progreso.configure(mode="determinate")
                    self.barra_progreso.set(0)

                    self.busqueda_activa = False
                    self.boton_buscar.configure(state="normal")

                    self.etiqueta_estado.configure(
                        text="Estado: error durante la búsqueda"
                    )
                    self.escribir_log(f"ERROR: {contenido}")

        except queue.Empty:
            pass

        self.after(100, self.procesar_cola)

    def exportar_resultados(self):
        if not self.resultados:
            return

        try:
            ruta = Exportador.exportar_excel(self.resultados)

            self.escribir_log(f"\nExcel generado correctamente:\n{ruta}")
            self.etiqueta_estado.configure(
                text="Estado: archivo Excel generado"
            )

        except Exception as error:
            self.escribir_log(f"Error al exportar: {error}")
            logging.exception("Error al exportar Excel")
