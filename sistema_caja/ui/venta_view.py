import queue
import threading
import customtkinter as ctk
from PIL import Image
from tkinter import messagebox

from ui.styles import COLORS, FONTS
from core import carrito as cart
from core.qr_generator import generar_qr
from core.scanner import escanear_qr_una_vez


class VentaView(ctk.CTkFrame):
    """Caja: muestra el carrito (se llena desde el celular o la webcam) y cobra."""

    def __init__(self, master, url_movil):
        super().__init__(master, fg_color=COLORS["bg_primary"])
        self.url_movil = url_movil
        self._version = -1
        self._cola = queue.Queue()   # mensajes desde hilos (cámara) → interfaz
        self._img = None
        self._build()
        self._refrescar()

    # ------------------------------------------------------------ UI
    def _build(self):
        ctk.CTkLabel(self, text="Punto de Venta", font=FONTS["title"],
                     text_color=COLORS["text_primary"]).pack(pady=(25, 2))
        ctk.CTkLabel(self, text="Escanea los productos con el celular y cobra aquí.",
                     font=FONTS["body"], text_color=COLORS["text_muted"]).pack(pady=(0, 12))

        cont = ctk.CTkFrame(self, fg_color="transparent")
        cont.pack(fill="both", expand=True, padx=40, pady=(0, 5))
        cont.grid_columnconfigure(0, weight=3)
        cont.grid_columnconfigure(1, weight=1)
        cont.grid_rowconfigure(0, weight=1)

        # ---- Carrito ----
        izq = ctk.CTkFrame(cont, fg_color=COLORS["bg_card"], corner_radius=20,
                           border_width=1, border_color=COLORS["border"])
        izq.grid(row=0, column=0, sticky="nsew", padx=(0, 15))

        ctk.CTkLabel(izq, text="🧾  Compra actual", font=FONTS["subtitle"],
                     text_color=COLORS["text_primary"]).pack(anchor="w", padx=25, pady=(18, 5))
        self.lista = ctk.CTkScrollableFrame(izq, height=250, fg_color=COLORS["bg_secondary"],
                                            corner_radius=12)
        self.lista.pack(fill="both", expand=True, padx=20, pady=5)
        self.lista.grid_columnconfigure(0, weight=1)

        fila_total = ctk.CTkFrame(izq, fg_color="transparent")
        fila_total.pack(fill="x", padx=25, pady=(8, 0))
        self.lbl_cant = ctk.CTkLabel(fila_total, text="0 productos", font=FONTS["body"],
                                     text_color=COLORS["text_muted"])
        self.lbl_cant.pack(side="left")
        self.lbl_total = ctk.CTkLabel(fila_total, text="S/ 0.00", font=FONTS["total"],
                                      text_color=COLORS["success"])
        self.lbl_total.pack(side="right")

        manual = ctk.CTkFrame(izq, fg_color="transparent")
        manual.pack(fill="x", padx=25, pady=(8, 0))
        self.entry = ctk.CTkEntry(manual, height=40, font=FONTS["body"],
                                  placeholder_text="Código manual",
                                  fg_color=COLORS["bg_secondary"], border_color=COLORS["border"])
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Return>", lambda e: self._agregar_manual())
        ctk.CTkButton(manual, text="Agregar", width=80, height=40, fg_color=COLORS["bg_secondary"],
                      hover_color=COLORS["border"], command=self._agregar_manual
                      ).pack(side="left", padx=(8, 0))
        ctk.CTkButton(manual, text="📷 Webcam PC", width=120, height=40,
                      fg_color=COLORS["bg_secondary"], hover_color=COLORS["border"],
                      command=self._webcam).pack(side="left", padx=(8, 0))

        botones = ctk.CTkFrame(izq, fg_color="transparent")
        botones.pack(fill="x", padx=25, pady=(12, 20))
        botones.grid_columnconfigure(0, weight=3)
        botones.grid_columnconfigure(1, weight=1)
        ctk.CTkButton(botones, text="💳  COBRAR", font=FONTS["button"], height=52,
                      fg_color=COLORS["success"], hover_color=COLORS["success_hover"],
                      command=self._cobrar).grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ctk.CTkButton(botones, text="🗑  Vaciar", font=FONTS["body"], height=52,
                      fg_color=COLORS["bg_secondary"], hover_color=COLORS["danger"],
                      command=self._vaciar).grid(row=0, column=1, sticky="ew")

        # ---- Conexión del celular ----
        der = ctk.CTkFrame(cont, fg_color=COLORS["bg_card"], corner_radius=20,
                           border_width=1, border_color=COLORS["border"])
        der.grid(row=0, column=1, sticky="nsew")
        ctk.CTkLabel(der, text="📱  Conectar celular", font=FONTS["subtitle"],
                     text_color=COLORS["text_primary"]).pack(pady=(18, 4))
        ctk.CTkLabel(der, text="Misma WiFi · escanea este QR", font=("Segoe UI", 11),
                     text_color=COLORS["text_muted"]).pack()
        try:
            img = Image.open(generar_qr(self.url_movil, "acceso_celular.png")).resize((190, 190))
            self._img = ctk.CTkImage(light_image=img, dark_image=img, size=(190, 190))
            ctk.CTkLabel(der, image=self._img, text="").pack(pady=10)
        except Exception:
            pass
        ctk.CTkLabel(der, text=self.url_movil, font=("Consolas", 11), wraplength=190,
                     text_color=COLORS["accent"]).pack(padx=10)
        ctk.CTkLabel(der, text="Si el celular avisa de «conexión no segura»,\nacepta continuar (es tu propia PC).",
                     font=("Segoe UI", 10), text_color=COLORS["text_muted"],
                     wraplength=190).pack(padx=10, pady=(10, 0))

        self.result = ctk.CTkLabel(self, text="", font=FONTS["result"],
                                   text_color=COLORS["text_primary"], wraplength=800)
        self.result.pack(pady=(4, 10))

    # ------------------------------------------------------ Acciones
    def _msg(self, texto, estado):
        self.result.configure(text=texto, text_color=COLORS[estado])

    def _agregar_manual(self):
        codigo = self.entry.get().strip()
        if not codigo:
            return
        try:
            estado, msg = cart.agregar_por_codigo(codigo)
        except Exception as e:
            estado, msg = "danger", f"Error de base de datos: {e}"
        self._msg(msg, estado)
        if estado == "success":
            self.entry.delete(0, "end")

    def _webcam(self):
        self._msg("Abriendo cámara de la PC...", "text_primary")
        threading.Thread(target=self._webcam_hilo, daemon=True).start()

    def _webcam_hilo(self):
        codigo = escanear_qr_una_vez()
        if not codigo:
            self._cola.put(("warning", "No se detectó ningún QR."))
            return
        try:
            self._cola.put(cart.agregar_por_codigo(codigo))
        except Exception as e:
            self._cola.put(("danger", f"Error de base de datos: {e}"))

    def _quitar(self, codigo):
        cart.carrito.quitar(codigo)

    def _vaciar(self):
        if cart.carrito.snapshot()["cantidad"] and messagebox.askyesno("Vaciar", "¿Vaciar la compra actual?"):
            cart.carrito.vaciar()
            self._msg("Carrito vaciado.", "warning")

    def _cobrar(self):
        snap = cart.carrito.snapshot()
        if not snap["cantidad"]:
            return self._msg("El carrito está vacío.", "warning")
        if not messagebox.askyesno("Cobrar", f"Total a cobrar: S/ {snap['total']:.2f}\n¿Confirmar el pago?"):
            return
        try:
            estado, msg = cart.cobrar()
        except Exception as e:
            estado, msg = "danger", f"Error de base de datos: {e}"
        self._msg(msg, estado)

    # ------------------------------------------------------ Refresco
    def _refrescar(self):
        try:
            while True:
                estado, msg = self._cola.get_nowait()
                self._msg(msg, estado)
        except queue.Empty:
            pass

        snap = cart.carrito.snapshot()
        if snap["version"] != self._version:
            self._version = snap["version"]
            self._dibujar(snap)
        self.after(500, self._refrescar)

    def _dibujar(self, snap):
        for w in self.lista.winfo_children():
            w.destroy()
        if not snap["items"]:
            ctk.CTkLabel(self.lista, text="Esperando productos...\nEscanéalos con el celular.",
                         font=FONTS["body"], text_color=COLORS["text_muted"]).grid(row=0, column=0, pady=40)
        for i, it in enumerate(snap["items"]):
            ctk.CTkLabel(self.lista, text=it["nombre"], font=FONTS["body"], anchor="w",
                         text_color=COLORS["text_primary"]).grid(row=i, column=0, sticky="ew", padx=8, pady=4)
            ctk.CTkLabel(self.lista, text=f"S/ {it['precio']:.2f}", font=FONTS["body"],
                         text_color=COLORS["text_muted"]).grid(row=i, column=1, padx=8)
            ctk.CTkButton(self.lista, text="✖", width=30, height=26, fg_color=COLORS["border"],
                          hover_color=COLORS["danger"],
                          command=lambda c=it["codigo"]: self._quitar(c)).grid(row=i, column=2, padx=4)
        n = snap["cantidad"]
        self.lbl_cant.configure(text=f"{n} producto{'s' if n != 1 else ''}")
        self.lbl_total.configure(text=f"S/ {snap['total']:.2f}")
