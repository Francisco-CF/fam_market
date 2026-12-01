import os
import customtkinter as ctk
from PIL import Image
from ui.styles import COLORS, FONTS, APP_NAME
from ui.productos_view import ProductosView
from ui.venta_view import VentaView
from ui.inventario_view import InventarioView


class MainWindow(ctk.CTk):
    def __init__(self, url_movil):
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("green")

        self.url_movil = url_movil
        self.title(APP_NAME)
        self.geometry("1200x750")
        self.configure(fg_color=COLORS["bg_primary"])
        self.resizable(False, False)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_content()

    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=260, corner_radius=0, fg_color=COLORS["bg_secondary"])
        sidebar.grid(row=0, column=0, sticky="nsw")
        sidebar.grid_propagate(False)

        # Toldo de rayas amarillo/verde (el detalle del logo)
        toldo = ctk.CTkFrame(sidebar, height=10, corner_radius=0, fg_color="transparent")
        toldo.pack(fill="x")
        for i in range(13):
            ctk.CTkFrame(toldo, width=20, height=10, corner_radius=0,
                         fg_color=COLORS["accent"] if i % 2 == 0 else COLORS["green"]
                         ).pack(side="left", fill="y", expand=True)

        ruta_logo = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "logo.png")
        try:
            img = Image.open(ruta_logo)
            self._logo = ctk.CTkImage(light_image=img, dark_image=img, size=(170, 170))
            ctk.CTkLabel(sidebar, image=self._logo, text="").pack(pady=(28, 6))
        except Exception:
            ctk.CTkLabel(sidebar, text="F.A.M\nMarket", font=("Segoe UI", 28, "bold"),
                         text_color=COLORS["accent"]).pack(pady=(40, 5))
        ctk.CTkLabel(sidebar, text="Sistema de Caja", font=FONTS["subtitle"],
                     text_color=COLORS["accent"]).pack(pady=(0, 30))

        self.nav_buttons = {}
        for key, label, icon in [
            ("venta", "Venta", "💳"),
            ("productos", "Productos y QR", "📝"),
            ("inventario", "Inventario", "📦"),
        ]:
            btn = ctk.CTkButton(sidebar, text=f"  {icon}   {label}", font=FONTS["button"],
                                anchor="w", height=48, corner_radius=10,
                                fg_color="transparent", hover_color=COLORS["hover_soft"],
                                text_color=COLORS["text_primary"],
                                command=lambda k=key: self.show_view(k))
            btn.pack(fill="x", padx=20, pady=6)
            self.nav_buttons[key] = btn

        ctk.CTkLabel(sidebar, text="F.A.M Market · v2.1", font=("Segoe UI", 10),
                     text_color=COLORS["text_muted"]).pack(side="bottom", pady=20)

    def _build_content(self):
        content = ctk.CTkFrame(self, corner_radius=0, fg_color=COLORS["bg_primary"])
        content.grid(row=0, column=1, sticky="nsew")
        content.grid_rowconfigure(0, weight=1)
        content.grid_columnconfigure(0, weight=1)

        self.views = {
            "venta": VentaView(content, self.url_movil),
            "productos": ProductosView(content),
            "inventario": InventarioView(content),
        }
        for v in self.views.values():
            v.grid(row=0, column=0, sticky="nsew")
        self.show_view("venta")

    def show_view(self, key):
        for k, btn in self.nav_buttons.items():
            activo = k == key
            btn.configure(fg_color=COLORS["accent"] if activo else "transparent",
                          hover_color=COLORS["accent_hover"] if activo else COLORS["hover_soft"],
                          text_color=COLORS["accent_text"] if activo else COLORS["text_primary"])
        view = self.views[key]
        view.tkraise()
        if hasattr(view, "on_show"):
            view.on_show()
