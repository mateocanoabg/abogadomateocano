"""Ventana simple para quien no usa la consola."""

import glob
import os
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, simpledialog, ttk

from . import AUTOR, CONTACTO, __version__, armar, bitacora, contratos, extraer, pases, validar

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def _recetas():
    carpetas = [os.path.join(RAIZ, "recetas"), os.path.join(RAIZ, "recetas_comunidad"),
                os.path.join(os.getcwd(), "mis_recetas")]
    rutas = []
    for c in carpetas:
        rutas += glob.glob(os.path.join(c, "**", "*.yaml"), recursive=True)
    from .recetas import NO_RECETAS
    return sorted(r for r in rutas if os.path.basename(r) not in NO_RECETAS)


class Ventana(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"abogadomateocano {__version__}  |  creado por el {AUTOR}")
        self.geometry("900x640")
        cab = tk.Frame(self, bg="#1f3a5f")
        cab.pack(fill="x")
        tk.Label(cab, text="ABOGADOMATEOCANO", fg="white", bg="#1f3a5f",
                 font=("Segoe UI", 20, "bold")).pack(pady=(10, 0))
        tk.Label(cab, text=f"Creado por el {AUTOR}, abogado  |  {CONTACTO}", fg="#dfe7f1",
                 bg="#1f3a5f", font=("Segoe UI", 11)).pack(pady=(0, 10))

        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True)
        self._tab_armar(tabs)
        self._tab_contrato(tabs)
        self._tab_bandeja(tabs)
        self._tab_pases(tabs)

        self.salida = scrolledtext.ScrolledText(self, height=12, font=("Consolas", 10))
        self.salida.pack(fill="both", expand=False, padx=6, pady=6)

    def log(self, texto):
        self.salida.insert("end", texto + "\n")
        self.salida.see("end")

    # Armar documentos
    def _tab_armar(self, tabs):
        f = ttk.Frame(tabs)
        tabs.add(f, text="Armar documentos")
        self.recetas = _recetas()
        ttk.Label(f, text="1. Elegí qué querés armar:").pack(anchor="w", padx=8, pady=4)
        self.combo = ttk.Combobox(f, state="readonly", width=90,
                                  values=[os.path.relpath(r, RAIZ) for r in self.recetas])
        self.combo.pack(anchor="w", padx=8)
        if self.recetas:
            self.combo.current(0)
        ttk.Label(f, text="2. Agregá los PDF o Word del expediente:").pack(anchor="w", padx=8, pady=4)
        self.archivos = tk.Listbox(f, height=6, width=100)
        self.archivos.pack(anchor="w", padx=8)
        botones = ttk.Frame(f)
        botones.pack(anchor="w", padx=8, pady=4)
        ttk.Button(botones, text="Agregar archivos", command=self._agregar).pack(side="left")
        ttk.Button(botones, text="Vaciar", command=lambda: self.archivos.delete(0, "end")).pack(side="left", padx=4)
        ttk.Button(f, text="3. ARMAR", command=self._armar).pack(anchor="w", padx=8, pady=8)

    def _agregar(self):
        for r in filedialog.askopenfilenames(filetypes=[("Documentos", "*.pdf *.docx *.txt *.png *.jpg")]):
            self.archivos.insert("end", r)

    def _armar(self):
        if not self.recetas:
            messagebox.showwarning("Falta receta", "No hay recetas en la carpeta recetas.")
            return
        receta = self.recetas[self.combo.current()]
        carpeta = filedialog.askdirectory(title="¿Dónde guardo los documentos?")
        if not carpeta:
            return

        def preguntar(nombre, pregunta):
            return simpledialog.askstring("Falta un dato", pregunta, parent=self)

        try:
            res = armar.armar(receta, self.archivos.get(0, "end"), carpeta_salida=carpeta,
                              preguntar=preguntar)
        except Exception as e:  # se muestra en pantalla, sin cerrar el programa
            messagebox.showerror("Error", str(e))
            return
        self.log(f"Listo: {len(res['generados'])} documentos en {carpeta}")
        for a in res["alertas"]:
            self.log("  ! " + a)
        self.log("Revisá CONTROL.txt antes de firmar.")

    # Contratos
    def _tab_contrato(self, tabs):
        f = ttk.Frame(tabs)
        tabs.add(f, text="Controlar contrato")
        tipos = contratos.cargar().get("tipos", {})
        self.tipos = list(tipos)
        ttk.Label(f, text="Tipo de contrato:").pack(anchor="w", padx=8, pady=4)
        self.combo_tipo = ttk.Combobox(f, state="readonly", width=60,
                                       values=[tipos[t].get("nombre", t) for t in self.tipos])
        self.combo_tipo.pack(anchor="w", padx=8)
        self.combo_tipo.current(0)
        ttk.Button(f, text="Elegir contrato y controlar", command=self._contrato).pack(anchor="w", padx=8, pady=8)
        ttk.Button(f, text="Revisar cualquier documento (montos, CUIT, huecos, tildes)",
                   command=self._revisar).pack(anchor="w", padx=8)

    def _contrato(self):
        ruta = filedialog.askopenfilename(filetypes=[("Contrato", "*.docx *.pdf *.txt")])
        if not ruta:
            return
        texto = "\n".join(p.texto for p in extraer.leer(ruta))
        tipo = self.tipos[self.combo_tipo.current()]
        self.log(contratos.informe(contratos.revisar_contrato(texto, tipo)))
        for a in validar.revisar_texto(texto):
            self.log("  ! " + a)

    def _revisar(self):
        for ruta in filedialog.askopenfilenames(filetypes=[("Documentos", "*.docx *.pdf *.txt")]):
            texto = "\n".join(p.texto for p in extraer.leer(ruta))
            alertas = validar.revisar_texto(texto)
            self.log(f"{os.path.basename(ruta)}: {len(alertas)} alertas")
            for a in alertas:
                self.log("  ! " + a)

    # Bandeja
    def _tab_bandeja(self, tabs):
        f = ttk.Frame(tabs)
        tabs.add(f, text="Bitácora de bandeja")
        ttk.Label(f, text="En el Escritorio Único: Ctrl+A y Ctrl+C sobre tus tareas. Pegalo acá:").pack(
            anchor="w", padx=8, pady=4)
        self.pegado = scrolledtext.ScrolledText(f, height=8)
        self.pegado.pack(fill="x", padx=8)
        b = ttk.Frame(f)
        b.pack(anchor="w", padx=8, pady=6)
        ttk.Button(b, text="Registrar", command=self._registrar).pack(side="left")
        ttk.Button(b, text="Exportar historial (Excel/CSV)", command=self._exportar).pack(side="left", padx=4)

    def _registrar(self):
        res = bitacora.registrar_bandeja(self.pegado.get("1.0", "end"))
        self.pegado.delete("1.0", "end")
        self.log(f"En bandeja: {len(res['en_bandeja'])}. Entraron: {len(res['entraron'])}. "
                 f"Salieron: {len(res['salieron'])}.")
        for fila in bitacora.informe():
            marca = "DEMORADO " if fila["demorado"] else ""
            self.log(f"  {marca}{fila['expediente']}: {fila['dias']} días")

    def _exportar(self):
        destino = filedialog.asksaveasfilename(defaultextension=".csv")
        if destino:
            self.log("Exportado: " + bitacora.exportar_csv(destino))

    # Pases
    def _tab_pases(self, tabs):
        f = ttk.Frame(tabs)
        tabs.add(f, text="Textos de pase")
        self.catalogo = pases.cargar()
        ttk.Label(f, text="Elegí el pase; los datos que falten quedan marcados para completar:").pack(
            anchor="w", padx=8, pady=4)
        self.combo_pase = ttk.Combobox(f, state="readonly", width=70, values=list(self.catalogo))
        self.combo_pase.pack(anchor="w", padx=8)
        if self.catalogo:
            self.combo_pase.current(0)
        ttk.Button(f, text="Armar y copiar", command=self._pase).pack(anchor="w", padx=8, pady=8)

    def _pase(self):
        texto = pases.armar_pase(self.combo_pase.get())
        self.clipboard_clear()
        self.clipboard_append(texto)
        self.log(texto)
        self.log("(copiado: pegalo en el GDE con Ctrl+V)")


def abrir():
    Ventana().mainloop()
