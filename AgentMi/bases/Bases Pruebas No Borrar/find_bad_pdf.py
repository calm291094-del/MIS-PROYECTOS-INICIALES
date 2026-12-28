# find_bad_pdf.py
from pathlib import Path

def check_pdf(file_path):
    try:
        import pypdf
        with open(file_path, 'rb') as f:
            reader = pypdf.PdfReader(f)
            # Si llega aquí, el PDF es válido
            return True, None
    except Exception as e:
        return False, str(e)

docs_dir = Path("./documentos")
bad_pdfs = []

for pdf in docs_dir.glob("*.pdf"):
    is_valid, error = check_pdf(pdf)
    if not is_valid:
        bad_pdfs.append((pdf.name, error))
        print(f"❌ PDF problemático: {pdf.name}")
        print(f"   Error: {error}")
    else:
        print(f"✅ PDF válido: {pdf.name}")

print(f"\n📊 Resumen: {len(bad_pdfs)} PDFs problemáticos encontrados")

if bad_pdfs:
    print("\n💡 Soluciones:")
    print("1. Eliminar o mover estos PDFs de la carpeta 'documentos/'")
    print("2. Convertirlos a formato PDF estándar usando un conversor online")
    print("3. Renombrarlos para que no sean procesados (ej: agregar '_' al inicio)")