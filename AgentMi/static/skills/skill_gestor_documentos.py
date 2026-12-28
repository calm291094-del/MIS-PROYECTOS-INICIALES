# skills/skill_gestor_documentos.py
# Busca y extrae texto de documentos en la carpeta documentos/

import os
from pathlib import Path

DOCS_FOLDER = Path("./documentos")

def buscar_en_documentos(mensaje: str) -> str:
    """
    Uso: "busca en documentos 'contrato'"
    "lista documentos"
    "extrae texto de documento.pdf"
    """
    mensaje = mensaje.lower()
    if "lista" in mensaje and "documentos" in mensaje:
        if not DOCS_FOLDER.exists():
            return "La carpeta 'documentos/' no existe."
        archivos = list(DOCS_FOLDER.glob("*"))
        if not archivos:
            return "No hay documentos en la carpeta."
        return "📄 Documentos disponibles:\n" + "\n".join(f"- {a.name}" for a in archivos)
    
    if "busca" in mensaje or "buscar" in mensaje:
        # extraer texto entre comillas o después de "busca"
        import re
        query_match = re.search(r'[\'"](.*?)[\'"]', mensaje)
        if not query_match:
            # busca la palabra después de "busca"
            partes = mensaje.split()
            idx = partes.index("busca") if "busca" in partes else (partes.index("buscar") if "buscar" in partes else -1)
            if idx != -1 and idx+1 < len(partes):
                query = partes[idx+1]
            else:
                return "Indica qué buscar. Ejemplo: 'busca en documentos vigencia'"
        else:
            query = query_match.group(1)
        
        resultados = []
        for filepath in DOCS_FOLDER.glob("*"):
            if filepath.suffix.lower() in ['.txt', '.pdf', '.docx']:
                try:
                    texto = extraer_texto_simple(filepath)
                    if query.lower() in texto.lower():
                        resultados.append(filepath.name)
                except:
                    continue
        if resultados:
            return f"🔍 Encontrado '{query}' en: " + ", ".join(resultados)
        else:
            return f"No se encontró '{query}' en ningún documento."
    
    if "extrae" in mensaje:
        # extraer nombre de archivo
        nombre = mensaje.split("extrae")[-1].strip()
        if not nombre:
            return "Especifica el documento a extraer."
        archivo = DOCS_FOLDER / nombre
        if not archivo.exists():
            return f"El archivo '{nombre}' no existe."
        texto = extraer_texto_simple(archivo)
        if texto:
            return f"📑 Contenido de {nombre}:\n{texto[:1000]}{'...' if len(texto)>1000 else ''}"
        else:
            return f"No se pudo extraer texto de {nombre}."
    
    return "Comandos: 'lista documentos', 'busca en documentos X', 'extrae texto de archivo.pdf'"

def extraer_texto_simple(ruta):
    """Extrae texto de TXT y PDF (básico) sin dependencias pesadas"""
    ext = ruta.suffix.lower()
    if ext == '.txt':
        return ruta.read_text(encoding='utf-8', errors='ignore')
    elif ext == '.pdf':
        # Intentar con pypdf si está instalado; si no, aviso
        try:
            import pypdf
            reader = pypdf.PdfReader(ruta)
            text = ""
            for page in reader.pages:
                text += page.extract_text() or ""
            return text
        except ImportError:
            return "[Para leer PDF necesitas instalar pypdf: pip install pypdf]"
    elif ext == '.docx':
        try:
            from docx import Document
            doc = Document(ruta)
            return "\n".join(p.text for p in doc.paragraphs)
        except ImportError:
            return "[Para leer DOCX necesitas python-docx]"
    else:
        return ""

skill_gestor_documentos = buscar_en_documentos