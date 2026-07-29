"""
pdf_generator.py
-----------------
Genera facturas PDF FICTICIAS (proveedores y empresas inventados, sin datos reales)
para probar el pipeline de extracción y validación.

Incluye a propósito:
- Facturas válidas.
- Facturas con NIT faltante.
- Facturas con fecha inválida.
- Facturas con IVA incoherente (no corresponde al 19% del subtotal).
- Facturas con total <= 0.
- Una factura duplicada (mismo número de factura repetido).

Esto simula un lote real de trabajo, donde la mayoría de facturas están bien
pero algunas traen errores que el validador debe detectar.
"""

from fpdf import FPDF
import os
import random
from datetime import datetime, timedelta

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "facturas_pdf")

PROVEEDORES_FICTICIOS = [
    {"nombre": "Suministros Andinos SAS", "nit": "900123456-7"},
    {"nombre": "TecnoOffice Ltda", "nit": "800987654-3"},
    {"nombre": "Distribuciones El Roble SAS", "nit": "901234567-1"},
    {"nombre": "Papelería Central SAS", "nit": "890111222-9"},
]

PRODUCTOS_FICTICIOS = [
    ("Resmas de papel tamaño carta", 45000),
    ("Licencia software ofimática (anual)", 320000),
    ("Mantenimiento de equipos de cómputo", 210000),
    ("Sillas ergonómicas de oficina", 480000),
    ("Servicio de mensajería mensual", 95000),
]

IVA_RATE = 0.19


def generar_factura_pdf(
    numero_factura: str,
    nit: str,
    nombre_proveedor: str,
    fecha_str: str,
    subtotal: float,
    iva: float,
    total: float,
    ruta_salida: str,
):
    """Crea un PDF de una sola factura con formato simple pero realista."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "FACTURA DE VENTA", ln=True, align="C")
    pdf.ln(5)

    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 8, f"Proveedor: {nombre_proveedor}", ln=True)
    pdf.cell(0, 8, f"NIT: {nit if nit else 'NO REGISTRADO'}", ln=True)
    pdf.cell(0, 8, f"Numero de factura: {numero_factura}", ln=True)
    pdf.cell(0, 8, f"Fecha: {fecha_str}", ln=True)
    pdf.ln(5)

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 8, "Detalle:", ln=True)
    pdf.set_font("Helvetica", "", 11)
    producto, _ = random.choice(PRODUCTOS_FICTICIOS)
    pdf.cell(0, 8, f"- {producto}", ln=True)
    pdf.ln(5)

    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 8, f"Subtotal: ${subtotal:,.0f}", ln=True)
    pdf.cell(0, 8, f"IVA (19%): ${iva:,.0f}", ln=True)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, f"TOTAL: ${total:,.0f}", ln=True)

    pdf.output(ruta_salida)


def generar_lote_facturas():
    """Genera un lote de facturas ficticias: válidas + con errores intencionales."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    facturas_a_generar = []

    # --- 1. Facturas válidas (5) ---
    for i in range(1, 6):
        proveedor = random.choice(PROVEEDORES_FICTICIOS)
        subtotal = random.choice([200000, 350000, 500000, 750000])
        iva = round(subtotal * IVA_RATE)
        total = subtotal + iva
        fecha = (datetime(2025, 6, 1) + timedelta(days=i)).strftime("%d/%m/%Y")
        facturas_a_generar.append({
            "archivo": f"factura_{i:03d}_valida.pdf",
            "numero_factura": f"FAC-{1000 + i}",
            "nit": proveedor["nit"],
            "nombre_proveedor": proveedor["nombre"],
            "fecha_str": fecha,
            "subtotal": subtotal,
            "iva": iva,
            "total": total,
        })

    # --- 2. Factura con NIT faltante ---
    proveedor = random.choice(PROVEEDORES_FICTICIOS)
    subtotal = 300000
    iva = round(subtotal * IVA_RATE)
    facturas_a_generar.append({
        "archivo": "factura_006_sin_nit.pdf",
        "numero_factura": "FAC-2001",
        "nit": "",
        "nombre_proveedor": proveedor["nombre"],
        "fecha_str": "10/06/2025",
        "subtotal": subtotal,
        "iva": iva,
        "total": subtotal + iva,
    })

    # --- 3. Factura con fecha inválida ---
    proveedor = random.choice(PROVEEDORES_FICTICIOS)
    subtotal = 400000
    iva = round(subtotal * IVA_RATE)
    facturas_a_generar.append({
        "archivo": "factura_007_fecha_invalida.pdf",
        "numero_factura": "FAC-2002",
        "nit": proveedor["nit"],
        "nombre_proveedor": proveedor["nombre"],
        "fecha_str": "31/13/2025",  # mes 13 no existe
        "subtotal": subtotal,
        "iva": iva,
        "total": subtotal + iva,
    })

    # --- 4. Factura con IVA incoherente ---
    proveedor = random.choice(PROVEEDORES_FICTICIOS)
    subtotal = 500000
    iva_incorrecto = 40000  # debería ser ~95000
    facturas_a_generar.append({
        "archivo": "factura_008_iva_incoherente.pdf",
        "numero_factura": "FAC-2003",
        "nit": proveedor["nit"],
        "nombre_proveedor": proveedor["nombre"],
        "fecha_str": "12/06/2025",
        "subtotal": subtotal,
        "iva": iva_incorrecto,
        "total": subtotal + iva_incorrecto,
    })

    # --- 5. Factura con total <= 0 ---
    proveedor = random.choice(PROVEEDORES_FICTICIOS)
    facturas_a_generar.append({
        "archivo": "factura_009_total_cero.pdf",
        "numero_factura": "FAC-2004",
        "nit": proveedor["nit"],
        "nombre_proveedor": proveedor["nombre"],
        "fecha_str": "13/06/2025",
        "subtotal": 0,
        "iva": 0,
        "total": 0,
    })

    # --- 6. Factura duplicada (mismo numero_factura que FAC-1001) ---
    proveedor = random.choice(PROVEEDORES_FICTICIOS)
    subtotal = 200000
    iva = round(subtotal * IVA_RATE)
    facturas_a_generar.append({
        "archivo": "factura_010_duplicada.pdf",
        "numero_factura": "FAC-1001",  # duplica la primera factura válida
        "nit": proveedor["nit"],
        "nombre_proveedor": proveedor["nombre"],
        "fecha_str": "14/06/2025",
        "subtotal": subtotal,
        "iva": iva,
        "total": subtotal + iva,
    })

    for f in facturas_a_generar:
        ruta = os.path.join(OUTPUT_DIR, f["archivo"])
        generar_factura_pdf(
            numero_factura=f["numero_factura"],
            nit=f["nit"],
            nombre_proveedor=f["nombre_proveedor"],
            fecha_str=f["fecha_str"],
            subtotal=f["subtotal"],
            iva=f["iva"],
            total=f["total"],
            ruta_salida=ruta,
        )
        print(f"Generada: {f['archivo']}")

    print(f"\nTotal de facturas generadas: {len(facturas_a_generar)}")
    print(f"Ubicacion: {os.path.abspath(OUTPUT_DIR)}")


if __name__ == "__main__":
    generar_lote_facturas()
