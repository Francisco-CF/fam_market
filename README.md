# 🛒 F.A.M Market — Caja + Seguridad

Dos sistemas **independientes** que comparten solo la base de datos MySQL `plazavea_db` (nombre interno conservado para no perder datos).

```
plazavea/
├── base_de_datos/schema.sql     ← referencia de las tablas (ambos las crean solos)
├── sistema_caja/                ← 🖥️ ESCRITORIO (puerto 5000 para el celular-escáner)
└── sistema_seguridad/           ← 📱 CELULAR + ARDUINO (puerto 5001)
```

## 🖥️ Sistema de Caja (`sistema_caja/`)
- Registrar productos y generar su QR (carpeta `assets/qrs/`).
- Venta: un celular (misma WiFi) escanea los productos → se agregan al carrito de la PC → se calcula el total → el cajero pulsa **COBRAR**.
- Inventario: lista de productos y reimpresión de QR.

```bash
cd sistema_caja
pip install -r requirements.txt
python main.py
```
En la pestaña **Venta** aparece un QR: escanéalo con el celular para abrir el escáner de caja.

## 📱 Sistema de Seguridad (`sistema_seguridad/`)
- El guardia escanea el QR de cada producto con su celular.
- ✅ Pagado → pase autorizado. 🚨 NO pagado → alerta roja en pantalla + alarma en el Arduino.
- Un producto que no existe en el sistema muestra aviso amarillo (sin alarma).

```bash
cd sistema_seguridad
pip install -r requirements.txt
python main.py
```
Arduino: cargar `arduino/alarma.ino` (buzzer en pin 8), cerrar el Monitor Serie y poner el puerto correcto en `config.py` (`ARDUINO_PORT`).

## Preparación común
1. Iniciar MySQL (XAMPP): usuario `root`, sin contraseña (editable en `config.py` de cada sistema).
2. Celulares y PC en la misma WiFi; permitir Python en el Firewall de Windows (redes privadas).
3. **Cámara del celular:** los navegadores solo la permiten en HTTPS. Ambos sistemas usan un certificado autofirmado
   (`USE_HTTPS = True`): el celular avisará de «conexión no segura» → *Avanzado → Continuar*. Solo la primera vez.
4. Si la Caja y la Seguridad están en PCs distintas, en `sistema_seguridad/config.py` pon en `DB_CONFIG["host"]` la IP de la PC con MySQL
   (y permite conexiones remotas al usuario de MySQL).

## Flujo de prueba
| Paso | Sistema | Acción |
|---|---|---|
| 1 | Caja → Productos y QR | Registrar "Leche" S/ 4.50 → se genera el QR (imprímelo) |
| 2 | Caja → Venta | Conectar el celular, escanear el QR → aparece en el carrito con el total |
| 3 | Seguridad | Escanear el QR **antes** de cobrar → 🚨 alarma |
| 4 | Caja | Pulsar COBRAR |
| 5 | Seguridad | Escanear de nuevo → ✅ pagado |

## Base de datos
- `producto` (código QR, nombre, precio, estado)
- `venta` (fecha, total) y `detalle_venta` (productos de cada venta)
- Seguridad considera "pagado" un producto que aparece en `detalle_venta` de una venta pagada.

## 🔧 Si Seguridad marca "NO PAGADO" un producto que ya se cobró
Seguridad ahora considera pagado un producto si está `estado='vendido'` **o** aparece en una venta pagada.
Si aun así falla, casi siempre es que Caja y Seguridad usan **servidores MySQL distintos**. Compruébalo:

1. Al iniciar, ambos programas imprimen `MySQL host:puerto · base · productos · vendidos`. Esos números deben ser **iguales**.
2. En el celular abre `https://IP-DE-LA-PC:5001/api/diagnostico` y compara con la Caja.
3. `host`, `port` y `database` deben ser idénticos en `sistema_caja/config.py` y `sistema_seguridad/config.py`.
   Si Seguridad corre en **otra PC**, `host` debe ser la IP de la PC con MySQL (no `127.0.0.1`).
