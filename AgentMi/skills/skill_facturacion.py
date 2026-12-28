# skills/skill_facturacion.py
# Genera facturas en formato CSV o TXT, las guarda en data/facturas/

import csv
from pathlib import Path
from datetime import datetime
from .skill_utils import DATA_FOLDER, formatear_moneda

FACTURAS_DIR = DATA_FOLDER / "facturas"
FACTURAS_DIR.mkdir(exist_ok=True)

def generar_factura(mensaje: str) -> str:
    """
    Uso: "genera factura para Cliente XYZ con concepto 'servicio técnico' por 3500 CUP"
    o "factura cliente Pepe, concepto reparación PC, monto 5000"
    """
    # Parseo simple
    lineas = mensaje.split(",")
    cliente = ""
    concepto = ""
    monto = None
    
    for parte in lineas:
        parte = parte.strip()
        if "cliente" in parte.lower():
            cliente = parte.split("cliente")[-1].strip()
        elif "concepto" in parte.lower():
            concepto = parte.split("concepto")[-1].strip()
        elif "monto" in parte.lower():
            try:
                monto = float(parte.split("monto")[-1].strip().split()[0])
            except:
                pass
    
    # Si no encontró con comas, intentar extraer números sueltos
    if monto is None:
        import re
        nums = re.findall(r'\d+', mensaje)
        if nums:
            monto = float(nums[0])
    if not cliente:
        cliente = "Cliente sin especificar"
    if not concepto:
        concepto = "Concepto no detallado"
    
    if monto is None:
        return "❌ No pude identificar el monto. Ejemplo: 'factura cliente Pancho concepto cemento monto 12500'"
    
    # Número de factura secuencial
    facturas_existentes = list(FACTURAS_DIR.glob("factura_*.csv"))
    num = len(facturas_existentes) + 1
    fecha = datetime.now().strftime("%Y-%m-%d")
    archivo = FACTURAS_DIR / f"factura_{num:04d}.csv"
    
    # Escribir CSV
    with open(archivo, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Factura No.", f"FAC-{num:04d}"])
        writer.writerow(["Fecha", fecha])
        writer.writerow(["Cliente", cliente])
        writer.writerow(["Concepto", concepto])
        writer.writerow(["Monto", formatear_moneda(monto)])
        writer.writerow(["Total", formatear_moneda(monto)])
    
    return f"✅ Factura generada: {archivo.name}\nCliente: {cliente}\nConcepto: {concepto}\nTotal: {formatear_moneda(monto)}"

skill_facturacion = generar_factura