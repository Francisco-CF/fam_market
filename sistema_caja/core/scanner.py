import os
import cv2
from pyzbar.pyzbar import decode


def escanear_qr_una_vez(timeout_frames=300):
    """Abre la webcam de la PC y devuelve el primer QR detectado (o None)."""
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW) if os.name == "nt" else cv2.VideoCapture(0)
    if not cap.isOpened():
        return None

    frames = 0
    while frames < timeout_frames:
        ret, frame = cap.read()
        if not ret:
            break
        for code in decode(frame):
            resultado = code.data.decode("utf-8")
            x, y, w, h = code.rect
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 3)
            cv2.imshow("QR Detectado", frame)
            cv2.waitKey(600)
            cap.release()
            cv2.destroyAllWindows()
            return resultado
        cv2.imshow("Escaner QR - Presiona Q para cancelar", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
        frames += 1

    cap.release()
    cv2.destroyAllWindows()
    return None
