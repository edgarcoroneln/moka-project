"""Certificado autofirmado para abrir la app por https en la red local -> .certs/ (fuera de git).

El navegador del celular solo deja usar la cámara en un sitio seguro (https o localhost). Por
http://<IP>:7860 la bloquea; con este certificado la app se abre en https://<IP>:7860. Como lo firma
la propia Mac, Safari avisa «Esta conexión no es privada» la primera vez: «Mostrar detalles» y
«visitar este sitio web». Solo sirve en tu red; no se sube a ningún lado.

Uso:
    uv run python scripts/certificado_local.py
    MOKA_HTTPS=1 GRADIO_SERVER_NAME=0.0.0.0 uv run python app/app.py
"""

from __future__ import annotations

import socket
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CARPETA = REPO / ".certs"


def ip_local() -> str:
    """IP de la Mac en el Wi-Fi (no envía nada: solo pregunta al sistema qué interfaz usaría)."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]


def main() -> None:
    CARPETA.mkdir(exist_ok=True)
    ip = ip_local()
    llave, cert = CARPETA / "moka.key", CARPETA / "moka.pem"
    subprocess.run(
        ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "30",
         "-keyout", str(llave), "-out", str(cert), "-subj", "/CN=moka-local",
         "-addext", f"subjectAltName=IP:{ip},IP:127.0.0.1,DNS:localhost"],
        check=True, capture_output=True)
    print(f"Listo: {cert.relative_to(REPO)} y {llave.relative_to(REPO)} (válidos 30 días).")
    print(f"Abre https://{ip}:7860 en el celular, con la Mac y el celular en el mismo Wi-Fi.")


if __name__ == "__main__":
    main()
