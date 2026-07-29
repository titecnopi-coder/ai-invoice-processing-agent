"""
extractor.py
------------
Version 1 (minima): abrir un PDF y devolver su texto plano.
Todavia SIN manejo de errores -> lo agregamos en el siguiente paso a proposito.
"""

import pdfplumber


def extraer_texto_pdf(ruta_pdf: str) -> str:
    """Abre un PDF y devuelve todo su texto como un solo string."""
    with pdfplumber.open(ruta_pdf) as pdf:
        texto_completo = ""
        for pagina in pdf.pages:
            texto_completo += pagina.extract_text()
        return texto_completo
