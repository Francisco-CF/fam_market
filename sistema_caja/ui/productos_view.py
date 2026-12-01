import os
import shutil
import customtkinter as ctk
from PIL import Image
from tkinter import filedialog

from ui.styles import COLORS, FONTS
from core import database
from core.qr_generator import generar_qr, generar_codigo_unico, abrir_archivo

COLORES_QR = {            # solo colores oscuros: un QR claro no se escanea bien
    "Negro": "black",
    "Verde F.A.M": "#15803D",
    "Gris oscuro": "#1F2937",
}


class ProductosView(ctk.CTkFrame):
    """Registrar un producto en la BD y generar su código QR."""

    def __init__(self, master):
        super().__init__(master, fg_color=COLORS["bg_primary"])
        self.qr_path = None
        self._img = None
        self._build()

    def _entry(self, parent, placeholder):
        return ctk.CTkEntry(parent, height=45, font=FONTS["body"], placeholder_text=placeholder,
                            fg_color=COLORS["bg_secondary"], border_color=COLORS["border"],
                            text_color=COLORS["text_primary"])

    def _build(self):
        ctk.CTkLabel(self, text="Productos y Códigos QR", font=FONTS["title"],
                     text_color=COLORS["text_primary"]).pack(pady=(30, 5))
        ctk.CTkLabel(self, text="Registra el producto y se genera su QR único.",
                     font=FONTS["body"], text_color=COLORS["text_muted"]).pack(pady=(0, 20))

        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=50, pady=10)
        container.grid_columnconfigure(0, weight=2)
        container.grid_columnconfigure(1, weight=1)
        container.grid_rowconfigure(0, weight=1)

        # ---- Formulario ----
        form = ctk.CTkFrame(container, fg_color=COLORS["bg_card"], corner_radius=20,
                            border_width=1, border_color=COLORS["border"])
        form.grid(row=0, column=0, sticky="nsew", padx=(0, 15))

        ctk.CTkLabel(form, text="Nombre del producto *", font=FONTS["subtitle"],
                     text_color=COLORS["text_primary"]).pack(anchor="w", padx=30, pady=(22, 5))
        self.nombre = self._entry(form, "Ej: Leche Gloria 1L")
        self.nombre.pack(fill="x", padx=30)

        ctk.CTkLabel(form, text="Precio (S/) *", font=FONTS["subtitle"],
                     text_color=COLORS["text_primary"]).pack(anchor="w", padx=30, pady=(15, 5))
        self.precio = self._entry(form, "Ej: 4.50")
        self.precio.pack(fill="x", padx=30)

        ctk.CTkLabel(form, text="Código (opcional)", font=FONTS["body"],
                     text_color=COLORS["text_muted"]).pack(anchor="w", padx=30, pady=(15, 5))
        fila = ctk.CTkFrame(form, fg_color="transparent")
        fila.pack(fill="x", padx=30)
        self.codigo = self._entry(fila, "Vacío = automático")
        self.codigo.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(fila, text="🎲", width=50, height=45, fg_color=COLORS["bg_secondary"],
                      hover_color=COLORS["border"], command=self._codigo_auto
                      ).pack(side="left", padx=(8, 0))

        ctk.CTkLabel(form, text="Color del QR", font=FONTS["body"],
                     text_color=COLORS["text_muted"]).pack(anchor="w", padx=30, pady=(15, 5))
        self.color_var = ctk.StringVar(value="Negro")
        ctk.CTkOptionMenu(form, values=list(COLORES_QR), variable=self.color_var, height=42,
                          font=FONTS["body"], fg_color=COLORS["bg_secondary"],
                          button_color=COLORS["accent"], button_hover_color=COLORS["accent_hover"],
                          text_color=COLORS["text_primary"], dropdown_fg_color=COLORS["bg_secondary"]
                          ).pack(fill="x", padx=30)

        ctk.CTkButton(form, text="💾  Registrar y generar QR", font=FONTS["button"], height=52,
                      fg_color=COLORS["success"], hover_color=COLORS["success_hover"],
                      command=self._registrar).pack(fill="x", padx=30, pady=(25, 20))

        # ---- Vista previa ----
        prev = ctk.CTkFrame(container, fg_color=COLORS["bg_card"], corner_radius=20,
                            border_width=1, border_color=COLORS["border"])
        prev.grid(row=0, column=1, sticky="nsew")
        ctk.CTkLabel(prev, text="Vista previa", font=FONTS["subtitle"],
                     text_color=COLORS["text_primary"]).pack(pady=(20, 5))
        self.preview = ctk.CTkLabel(prev, text="Aún no hay QR", font=FONTS["body"],
                                    text_color=COLORS["text_muted"])
        self.preview.pack(pady=15)
        self.info = ctk.CTkLabel(prev, text="", font=("Segoe UI", 11),
                                 text_color=COLORS["text_muted"], wraplength=230)
        self.info.pack(pady=(0, 10), padx=10)

        self.botones = []
        for texto, cmd in [("📁  Guardar como...", self._guardar_como),
                           ("🖨️  Imprimir", lambda: self._abrir(True)),
                           ("👁️  Abrir imagen", lambda: self._abrir(False))]:
            b = ctk.CTkButton(prev, text=texto, font=FONTS["body"], height=38,
                              fg_color=COLORS["bg_secondary"], hover_color=COLORS["border"],
                              state="disabled", command=cmd)
            b.pack(fill="x", padx=20, pady=4)
            self.botones.append(b)

        self.result = ctk.CTkLabel(self, text="", font=FONTS["body"], text_color=COLORS["text_primary"])
        self.result.pack(pady=8)

    def _codigo_auto(self):
        self.codigo.delete(0, "end")
        self.codigo.insert(0, generar_codigo_unico())

    def _registrar(self):
        nombre = self.nombre.get().strip()
        precio_txt = self.precio.get().strip().replace(",", ".")
        codigo = self.codigo.get().strip()

        if not nombre or not precio_txt:
            return self._msg("Completa nombre y precio.", "warning")
        try:
            precio = float(precio_txt)
            if precio <= 0:
                raise ValueError
        except ValueError:
            return self._msg("El precio debe ser un número mayor a 0.", "danger")
        if not codigo:
            codigo = generar_codigo_unico()

        try:
            ok, msg = database.registrar_producto(codigo, nombre, precio)
        except Exception as e:
            return self._msg(f"Error de base de datos: {e}", "danger")
        if not ok:
            return self._msg(msg, "warning")

        self.qr_path = generar_qr(codigo, color=COLORES_QR.get(self.color_var.get(), "black"))
        img = Image.open(self.qr_path).resize((210, 210))
        self._img = ctk.CTkImage(light_image=img, dark_image=img, size=(210, 210))
        self.preview.configure(image=self._img, text="")
        self.info.configure(text=f"{nombre}\nS/ {precio:.2f}\n{codigo}")
        for b in self.botones:
            b.configure(state="normal")
        self._msg(msg, "success")
        for e in (self.nombre, self.precio, self.codigo):
            e.delete(0, "end")

    def _guardar_como(self):
        if not self.qr_path:
            return
        destino = filedialog.asksaveasfilename(
            defaultextension=".png", filetypes=[("Imagen PNG", "*.png")],
            initialfile=os.path.basename(self.qr_path), title="Guardar QR como...")
        if destino:
            shutil.copy(self.qr_path, destino)
            self._msg(f"Guardado en: {destino}", "success")

    def _abrir(self, imprimir):
        if not self.qr_path:
            return
        try:
            abrir_archivo(self.qr_path, imprimir)
        except Exception as e:
            self._msg(f"No se pudo abrir/imprimir: {e}", "danger")

    def _msg(self, texto, estado):
        self.result.configure(text=texto, text_color=COLORS[estado])
