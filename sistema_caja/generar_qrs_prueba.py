"""Genera QRs de prueba en assets/qrs/ (solo imágenes; NO los registra en la BD).
Para que sirvan, registra los productos desde la app con el mismo código."""
from core.qr_generator import generar_lote

if __name__ == "__main__":
    for codigo, ruta in generar_lote(10):
        print(f"{codigo}  ->  {ruta}")
