import os
import customtkinter as ctk
from ui.styles import COLORS, FONTS
from core import database
from core.qr_generator import generar_qr, ruta_qr, abrir_archivo


class InventarioView(ctk.CTkFrame):
    """Lista de productos registrados (para volver a abrir/imprimir un QR)."""

    def __init__(self, master):
        super().__init__(master, fg_color=COLORS["bg_primary"])
        self._build()

    def _build(self):
        ctk.CTkLabel(self, text="Inventario", font=FONTS["title"],
                     text_color=COLORS["text_primary"]).pack(pady=(30, 5))
        ctk.CTkLabel(self, text="Productos registrados en la base de datos.",
                     font=FONTS["body"], text_color=COLORS["text_muted"]).pack(pady=(0, 10))

        ctk.CTkButton(self, text="🔄  Actualizar", width=140, height=36,
                      fg_color=COLORS["bg_secondary"], hover_color=COLORS["border"],
                      command=self.on_show).pack(pady=(0, 10))

        self.lista = ctk.CTkScrollableFrame(self, fg_color=COLORS["bg_card"], corner_radius=16)
        self.lista.pack(fill="both", expand=True, padx=50, pady=(0, 10))
        self.lista.grid_columnconfigure(1, weight=1)

        self.result = ctk.CTkLabel(self, text="", font=FONTS["body"], text_color=COLORS["text_muted"])
        self.result.pack(pady=(0, 10))

    def on_show(self):
        for w in self.lista.winfo_children():
            w.destroy()
        try:
            productos = database.listar_productos()
        except Exception as e:
            self.result.configure(text=f"Error de base de datos: {e}", text_color=COLORS["danger"])
            return
        self.result.configure(text=f"{len(productos)} productos", text_color=COLORS["text_muted"])

        for col, t in enumerate(["Código", "Producto", "Precio", "Estado", ""]):
            ctk.CTkLabel(self.lista, text=t, font=("Segoe UI", 12, "bold"),
                         text_color=COLORS["text_muted"]).grid(row=0, column=col, sticky="w", padx=8, pady=6)

        for r, p in enumerate(productos, start=1):
            vendido = p["estado"] == "vendido"
            ctk.CTkLabel(self.lista, text=p["codigo_qr"], font=("Consolas", 12),
                         text_color=COLORS["text_primary"]).grid(row=r, column=0, sticky="w", padx=8, pady=3)
            ctk.CTkLabel(self.lista, text=p["nombre"], font=FONTS["body"],
                         text_color=COLORS["text_primary"]).grid(row=r, column=1, sticky="w", padx=8)
            ctk.CTkLabel(self.lista, text=f"S/ {p['precio']:.2f}", font=FONTS["body"],
                         text_color=COLORS["text_primary"]).grid(row=r, column=2, sticky="w", padx=8)
            ctk.CTkLabel(self.lista, text="Vendido" if vendido else "Disponible", font=FONTS["body"],
                         text_color=COLORS["warning"] if vendido else COLORS["success"]
                         ).grid(row=r, column=3, sticky="w", padx=8)
            ctk.CTkButton(self.lista, text="Ver QR", width=70, height=28,
                          fg_color=COLORS["bg_secondary"], hover_color=COLORS["border"],
                          command=lambda c=p["codigo_qr"]: self._ver_qr(c)
                          ).grid(row=r, column=4, padx=8)

    def _ver_qr(self, codigo):
        try:
            ruta = ruta_qr(codigo)
            if not os.path.exists(ruta):
                ruta = generar_qr(codigo)
            abrir_archivo(ruta)
        except Exception as e:
            self.result.configure(text=f"No se pudo abrir el QR: {e}", text_color=COLORS["danger"])
