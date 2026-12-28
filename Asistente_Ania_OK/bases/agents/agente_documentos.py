"""
agente_documentos.py - Agente especializado en leer documentos
Lee archivos PDF, Excel, Word de la carpeta Documentos-Agente
"""

import os
import logging
from pathlib import Path
from datetime import datetime
import json
import re

# Intentar importar librerías para documentos (opcional)
try:
    import PyPDF2
    PDF_DISPONIBLE = True
except ImportError:
    PDF_DISPONIBLE = False
    print("⚠️ PyPDF2 no instalado. No se podrán leer PDFs.")

try:
    import openpyxl
    EXCEL_DISPONIBLE = True
except ImportError:
    EXCEL_DISPONIBLE = False
    print("⚠️ openpyxl no instalado. No se podrán leer Excel.")

try:
    import docx
    WORD_DISPONIBLE = True
except ImportError:
    WORD_DISPONIBLE = False
    print("⚠️ python-docx no instalado. No se podrán leer Word.")


class AgenteDocumentos:
    """
    Agente especializado en leer documentos
    
    Lee archivos de:
    - PDF (requiere PyPDF2)
    - Excel (requiere openpyxl)
    - Word (requiere python-docx)
    
    Los documentos deben estar en la carpeta 'Documentos-Agente'
    """
    
    def __init__(self, carpeta_documentos="Documentos-Agente"):
        """
        Inicializar el agente de documentos
        
        Args:
            carpeta_documentos: Carpeta donde buscar documentos
        """
        self.carpeta = Path(carpeta_documentos)
        self.nombre = "Document Agent"
        self.descripcion = "Especialista en leer documentos (PDF, Excel, Word)"
        
        # Logger
        self.logger = logging.getLogger("AgenteDocumentos")
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)
        
        # Crear carpeta si no existe
        self.carpeta.mkdir(exist_ok=True)
        
        # Índice de documentos
        self.indice = self._crear_indice()
        
        # Estadísticas
        self.estadisticas = {
            "mensajes_procesados": 0,
            "documentos_leidos": 0,
            "errores": 0,
            "ultima_consulta": None
        }
        
        self.logger.info(f"✅ AgenteDocumentos inicializado")
        self.logger.info(f"   - Carpeta: {self.carpeta.absolute()}")
        self.logger.info(f"   - PDF disponible: {PDF_DISPONIBLE}")
        self.logger.info(f"   - Excel disponible: {EXCEL_DISPONIBLE}")
        self.logger.info(f"   - Word disponible: {WORD_DISPONIBLE}")
        self.logger.info(f"   - Documentos encontrados: {len(self.indice)}")
    
    def _crear_indice(self):
        """
        Crear índice de todos los documentos en la carpeta
        
        Returns:
            list: Lista de documentos con metadata
        """
        indice = []
        
        # Extensiones soportadas
        extensiones = {
            '.pdf': 'PDF',
            '.xlsx': 'Excel',
            '.xls': 'Excel',
            '.docx': 'Word',
            '.doc': 'Word',
            '.txt': 'Texto',
            '.json': 'JSON',
            '.csv': 'CSV'
        }
        
        try:
            for archivo in self.carpeta.glob("*"):
                if archivo.is_file():
                    ext = archivo.suffix.lower()
                    if ext in extensiones:
                        tamano = archivo.stat().st_size
                        modificado = datetime.fromtimestamp(archivo.stat().st_mtime)
                        
                        indice.append({
                            "nombre": archivo.name,
                            "ruta": str(archivo),
                            "tipo": extensiones[ext],
                            "extension": ext,
                            "tamano": tamano,
                            "tamano_str": self._formatear_tamano(tamano),
                            "modificado": modificado.isoformat(),
                            "procesado": False
                        })
                        
                        self.logger.info(f"📄 Documento encontrado: {archivo.name} ({extensiones[ext]})")
            
            # Ordenar por nombre
            indice.sort(key=lambda x: x["nombre"])
            
        except Exception as e:
            self.logger.error(f"Error creando índice: {e}")
        
        return indice
    
    def _formatear_tamano(self, bytes):
        """Formatear tamaño de archivo"""
        for unidad in ['B', 'KB', 'MB', 'GB']:
            if bytes < 1024:
                return f"{bytes:.1f} {unidad}"
            bytes /= 1024
        return f"{bytes:.1f} GB"
    
    def _actualizar_indice(self):
        """Actualizar índice (buscar nuevos documentos)"""
        self.indice = self._crear_indice()
    
    def _leer_pdf(self, ruta):
        """Leer archivo PDF"""
        if not PDF_DISPONIBLE:
            return "No se puede leer PDF: PyPDF2 no instalado"
        
        try:
            texto = []
            with open(ruta, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                # Resumen básico
                texto.append(f"📄 Documento PDF: {Path(ruta).name}")
                texto.append(f"📄 Páginas: {len(pdf_reader.pages)}")
                texto.append("")
                
                # Leer primeras páginas (máximo 3)
                for i, page in enumerate(pdf_reader.pages[:3]):
                    page_text = page.extract_text()
                    if page_text:
                        # Limpiar y limitar texto
                        page_text = re.sub(r'\s+', ' ', page_text).strip()
                        if len(page_text) > 300:
                            page_text = page_text[:300] + "..."
                        texto.append(f"Página {i+1}: {page_text}")
                        texto.append("")
                
                if len(pdf_reader.pages) > 3:
                    texto.append(f"... y {len(pdf_reader.pages) - 3} páginas más")
            
            return "\n".join(texto)
            
        except Exception as e:
            self.logger.error(f"Error leyendo PDF {ruta}: {e}")
            return f"Error leyendo PDF: {e}"
    
    def _leer_excel(self, ruta):
        """Leer archivo Excel"""
        if not EXCEL_DISPONIBLE:
            return "No se puede leer Excel: openpyxl no instalado"
        
        try:
            texto = []
            workbook = openpyxl.load_workbook(ruta, read_only=True, data_only=True)
            
            texto.append(f"📊 Documento Excel: {Path(ruta).name}")
            texto.append(f"📊 Hojas: {len(workbook.sheetnames)}")
            texto.append("")
            
            # Leer primeras hojas (máximo 3)
            for sheet_name in workbook.sheetnames[:3]:
                sheet = workbook[sheet_name]
                texto.append(f"Hoja: {sheet_name}")
                
                # Leer primeras filas
                filas = []
                for i, row in enumerate(sheet.iter_rows(values_only=True)):
                    if i >= 5:  # Máximo 5 filas
                        break
                    # Filtrar celdas vacías
                    valores = [str(cell) for cell in row if cell is not None]
                    if valores:
                        filas.append(" | ".join(valores[:5]))  # Máximo 5 columnas
                
                if filas:
                    texto.extend(filas)
                else:
                    texto.append("  (Hoja vacía)")
                texto.append("")
            
            workbook.close()
            return "\n".join(texto)
            
        except Exception as e:
            self.logger.error(f"Error leyendo Excel {ruta}: {e}")
            return f"Error leyendo Excel: {e}"
    
    def _leer_word(self, ruta):
        """Leer archivo Word"""
        if not WORD_DISPONIBLE:
            return "No se puede leer Word: python-docx no instalado"
        
        try:
            texto = []
            doc = docx.Document(ruta)
            
            texto.append(f"📝 Documento Word: {Path(ruta).name}")
            texto.append(f"📝 Párrafos: {len(doc.paragraphs)}")
            texto.append("")
            
            # Leer primeros párrafos
            for i, paragraph in enumerate(doc.paragraphs[:10]):
                if paragraph.text.strip():
                    p_text = paragraph.text.strip()
                    if len(p_text) > 200:
                        p_text = p_text[:200] + "..."
                    texto.append(p_text)
            
            if len(doc.paragraphs) > 10:
                texto.append(f"... y {len(doc.paragraphs) - 10} párrafos más")
            
            return "\n".join(texto)
            
        except Exception as e:
            self.logger.error(f"Error leyendo Word {ruta}: {e}")
            return f"Error leyendo Word: {e}"
    
    def _leer_texto(self, ruta):
        """Leer archivo de texto"""
        try:
            with open(ruta, 'r', encoding='utf-8') as f:
                contenido = f.read()
            
            texto = [f"📄 Archivo de texto: {Path(ruta).name}"]
            texto.append("")
            
            # Limitar longitud
            if len(contenido) > 1000:
                texto.append(contenido[:1000] + "...")
                texto.append(f"\n(archivo truncado, total {len(contenido)} caracteres)")
            else:
                texto.append(contenido)
            
            return "\n".join(texto)
            
        except UnicodeDecodeError:
            # Intentar con otra codificación
            try:
                with open(ruta, 'r', encoding='latin-1') as f:
                    contenido = f.read()
                return f"📄 Archivo de texto (latin-1): {Path(ruta).name}\n\n{contenido[:1000]}"
            except:
                return f"No se pudo leer el archivo {Path(ruta).name}"
        except Exception as e:
            return f"Error leyendo archivo: {e}"
    
    def _leer_json(self, ruta):
        """Leer archivo JSON"""
        try:
            with open(ruta, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            texto = [f"📋 Archivo JSON: {Path(ruta).name}"]
            texto.append("")
            texto.append(json.dumps(data, indent=2, ensure_ascii=False)[:1000])
            
            return "\n".join(texto)
            
        except Exception as e:
            return f"Error leyendo JSON: {e}"
    
    def _leer_csv(self, ruta):
        """Leer archivo CSV"""
        try:
            import csv
            texto = [f"📊 Archivo CSV: {Path(ruta).name}"]
            texto.append("")
            
            with open(ruta, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                for i, row in enumerate(reader):
                    if i >= 10:  # Máximo 10 filas
                        texto.append("...")
                        break
                    texto.append(" | ".join(row[:5]))
            
            return "\n".join(texto)
            
        except Exception as e:
            return f"Error leyendo CSV: {e}"
    
    def _buscar_en_documentos(self, consulta):
        """
        Buscar en todos los documentos
        
        Args:
            consulta: Texto a buscar
            
        Returns:
            str: Resultados de la búsqueda
        """
        resultados = []
        consulta_lower = consulta.lower()
        
        for doc in self.indice:
            # Solo buscar en archivos que podamos leer
            if doc["tipo"] in ["PDF", "Excel", "Word", "Texto", "JSON", "CSV"]:
                try:
                    # Leer contenido según tipo
                    if doc["tipo"] == "PDF" and PDF_DISPONIBLE:
                        contenido = self._leer_pdf(doc["ruta"])
                    elif doc["tipo"] == "Excel" and EXCEL_DISPONIBLE:
                        contenido = self._leer_excel(doc["ruta"])
                    elif doc["tipo"] == "Word" and WORD_DISPONIBLE:
                        contenido = self._leer_word(doc["ruta"])
                    elif doc["tipo"] == "Texto":
                        contenido = self._leer_texto(doc["ruta"])
                    elif doc["tipo"] == "JSON":
                        contenido = self._leer_json(doc["ruta"])
                    elif doc["tipo"] == "CSV":
                        contenido = self._leer_csv(doc["ruta"])
                    else:
                        continue
                    
                    # Buscar consulta en contenido
                    if consulta_lower in contenido.lower():
                        resultados.append({
                            "documento": doc["nombre"],
                            "tipo": doc["tipo"],
                            "contenido": contenido[:300] + "..." if len(contenido) > 300 else contenido
                        })
                        
                except Exception as e:
                    self.logger.error(f"Error buscando en {doc['nombre']}: {e}")
        
        return resultados
    
    def procesar_mensaje(self, mensaje, contexto=None):
        """
        Procesar mensaje relacionado con documentos
        
        Args:
            mensaje: Texto del usuario
            contexto: Contexto adicional
            
        Returns:
            dict: Resultado con respuesta
        """
        self.estadisticas["mensajes_procesados"] += 1
        self.estadisticas["ultima_consulta"] = datetime.now().isoformat()
        
        mensaje_lower = mensaje.lower()
        
        # ===== COMANDOS ESPECIALES =====
        
        # Listar documentos
        if "lista" in mensaje_lower and "documento" in mensaje_lower:
            return self._comando_listar()
        
        # Actualizar índice
        elif "actualizar" in mensaje_lower and "documento" in mensaje_lower:
            self._actualizar_indice()
            return {
                "response": f"✅ Índice actualizado. {len(self.indice)} documentos encontrados.",
                "confidence": 0.9
            }
        
        # Buscar en documentos
        elif "buscar" in mensaje_lower and "documento" in mensaje_lower:
            # Extraer término de búsqueda
            termino = mensaje.replace("buscar", "").replace("en documentos", "").strip()
            if termino:
                return self._comando_buscar(termino)
        
        # Leer documento específico
        else:
            # Ver si menciona algún documento
            for doc in self.indice:
                if doc["nombre"].lower() in mensaje_lower:
                    return self._comando_leer(doc["nombre"])
        
        # Si no hay comando específico, dar ayuda
        return self._comando_ayuda()
    
    def _comando_listar(self):
        """Listar todos los documentos"""
        if not self.indice:
            return {
                "response": "📁 No hay documentos en la carpeta 'Documentos-Agente'.",
                "confidence": 0.9
            }
        
        respuesta = ["📁 **DOCUMENTOS DISPONIBLES**\n"]
        
        # Agrupar por tipo
        por_tipo = {}
        for doc in self.indice:
            tipo = doc["tipo"]
            if tipo not in por_tipo:
                por_tipo[tipo] = []
            por_tipo[tipo].append(doc)
        
        for tipo, docs in por_tipo.items():
            respuesta.append(f"\n**{tipo}** ({len(docs)}):")
            for doc in docs:
                respuesta.append(f"• {doc['nombre']} ({doc['tamano_str']})")
        
        return {
            "response": "\n".join(respuesta),
            "confidence": 0.9
        }
    
    def _comando_leer(self, nombre_documento):
        """Leer un documento específico"""
        for doc in self.indice:
            if doc["nombre"] == nombre_documento:
                
                self.estadisticas["documentos_leidos"] += 1
                
                # Leer según tipo
                if doc["tipo"] == "PDF" and PDF_DISPONIBLE:
                    contenido = self._leer_pdf(doc["ruta"])
                elif doc["tipo"] == "Excel" and EXCEL_DISPONIBLE:
                    contenido = self._leer_excel(doc["ruta"])
                elif doc["tipo"] == "Word" and WORD_DISPONIBLE:
                    contenido = self._leer_word(doc["ruta"])
                elif doc["tipo"] == "Texto":
                    contenido = self._leer_texto(doc["ruta"])
                elif doc["tipo"] == "JSON":
                    contenido = self._leer_json(doc["ruta"])
                elif doc["tipo"] == "CSV":
                    contenido = self._leer_csv(doc["ruta"])
                else:
                    contenido = f"No se puede leer {doc['tipo']}: librería no instalada"
                
                return {
                    "response": contenido,
                    "confidence": 0.8
                }
        
        return {
            "response": f"❌ Documento '{nombre_documento}' no encontrado.",
            "confidence": 0.7
        }
    
    def _comando_buscar(self, termino):
        """Buscar término en documentos"""
        if not termino:
            return {
                "response": "Especifica qué buscar. Ej: 'buscar presupuesto en documentos'",
                "confidence": 0.7
            }
        
        resultados = self._buscar_en_documentos(termino)
        
        if not resultados:
            return {
                "response": f"🔍 No se encontró '{termino}' en ningún documento.",
                "confidence": 0.8
            }
        
        respuesta = [f"🔍 **RESULTADOS PARA '{termino}'**\n"]
        
        for r in resultados[:3]:  # Máximo 3 resultados
            respuesta.append(f"\n**📄 {r['documento']}**")
            respuesta.append(r['contenido'])
        
        if len(resultados) > 3:
            respuesta.append(f"\n... y {len(resultados) - 3} resultados más")
        
        return {
            "response": "\n".join(respuesta),
            "confidence": 0.9
        }
    
    def _comando_ayuda(self):
        """Mostrar ayuda del agente"""
        ayuda = """
📚 **AGENTE DOCUMENTOS - AYUDA**

Puedes usar estos comandos:

• **Listar documentos**
  "lista documentos"
  "qué documentos hay"

• **Leer documento específico**
  "lee [nombre del archivo]"
  "muestra [nombre del archivo]"

• **Buscar en documentos**
  "buscar [palabra] en documentos"
  "encuentra [término]"

• **Actualizar índice**
  "actualiza documentos"
  "refresca lista"

📁 Los documentos deben estar en la carpeta 'Documentos-Agente'
"""
        return {
            "response": ayuda,
            "confidence": 0.9
        }
    
    def get_estadisticas(self):
        """Obtener estadísticas del agente"""
        return {
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "documentos_encontrados": len(self.indice),
            "mensajes_procesados": self.estadisticas["mensajes_procesados"],
            "documentos_leidos": self.estadisticas["documentos_leidos"],
            "errores": self.estadisticas["errores"],
            "pdf_disponible": PDF_DISPONIBLE,
            "excel_disponible": EXCEL_DISPONIBLE,
            "word_disponible": WORD_DISPONIBLE,
            "ultima_consulta": self.estadisticas["ultima_consulta"]
        }
    
    def get_confianza(self):
        """
        Calcular confianza del agente
        
        Returns:
            float: Confianza 0-1
        """
        if not self.indice:
            return 0.3  # Baja confianza si no hay documentos
        
        if self.estadisticas["mensajes_procesados"] > 0:
            tasa_exito = 1 - (self.estadisticas["errores"] / self.estadisticas["mensajes_procesados"])
            return min(0.9, 0.5 + tasa_exito * 0.4)
        
        return 0.6  # Confianza media