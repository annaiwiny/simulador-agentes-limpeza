"""Inicia a interface: python iniciar.py [porta]"""
import sys, webbrowser, threading
from src.servidor import iniciar

if __name__ == "__main__":
    porta = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    threading.Timer(1.0, lambda: webbrowser.open(f"http://127.0.0.1:{porta}")).start()
    iniciar(porta)
