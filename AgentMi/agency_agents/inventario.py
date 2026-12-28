# AgentTrabajadores/inventario.py
"""
Sistema de inventario de hardware y software para la UP Servicios Internos.
Permite llevar el control detallado de cada componente y detectar cambios.
"""
import json
import hashlib
import subprocess
import platform
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field, asdict
import re

@dataclass
class ComponenteHardware:
    """Representa un componente de hardware individual"""
    tipo: str  # motherboard, cpu, ram, disco, mouse, teclado, etc.
    fabricante: str
    modelo: str
    numero_serie: str = ""
    capacidad: str = ""  # Para RAM, discos
    velocidad: str = ""  # Para CPU, RAM
    descripcion: str = ""

@dataclass
class SoftwareInstalado:
    """Software instalado en una computadora"""
    nombre: str
    version: str
    fecha_instalacion: Optional[str] = None
    es_autorizado: bool = True  # Si está en la lista de autorizados
    licencia: str = ""

@dataclass
class EquipoInformatico:
    """Representa una computadora o servidor en la red"""
    # Identificación
    id_inventario: str  # Número de inventario de la entidad
    nombre_equipo: str
    direccion_ip: str
    direccion_mac: str
    ubicacion: str  # Departamento, oficina
    responsable: str  # Persona a cargo

    # Hardware
    tipo: str  # "Servidor", "PC Escritorio", "Laptop"
    fabricante: str
    modelo: str
    numero_serie: str
    componentes: List[ComponenteHardware] = field(default_factory=list)

    # Software
    sistema_operativo: str = ""
    antivirus: Dict[str, Any] = field(default_factory=dict)
    software_instalado: List[SoftwareInstalado] = field(default_factory=list)
    software_autorizado: List[str] = field(default_factory=list)

    # Estado actual
    conectado: bool = False
    estado_antivirus: str = "desconocido"  # actualizado, desactualizado, no instalado
    ultima_actualizacion_antivirus: Optional[str] = None
    tiene_ups: bool = False
    estado_general: str = "operativo"

    # Historial y control
    historial_cambios: List[Dict] = field(default_factory=list)
    expediente_tecnico: str = ""  # Ruta al archivo de expediente
    ultima_revision: Optional[str] = None

    def to_dict(self) -> Dict:
        """Convierte a diccionario para JSON"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict) -> 'EquipoInformatico':
        """Crea desde diccionario"""
        # Reconstruir componentes
        componentes = []
        for comp in data.get('componentes', []):
            if isinstance(comp, dict):
                componentes.append(ComponenteHardware(**comp))
            else:
                componentes.append(comp)

        software = []
        for sw in data.get('software_instalado', []):
            if isinstance(sw, dict):
                software.append(SoftwareInstalado(**sw))
            else:
                software.append(sw)

        return cls(
            id_inventario=data['id_inventario'],
            nombre_equipo=data['nombre_equipo'],
            direccion_ip=data['direccion_ip'],
            direccion_mac=data['direccion_mac'],
            ubicacion=data['ubicacion'],
            responsable=data['responsable'],
            tipo=data['tipo'],
            fabricante=data['fabricante'],
            modelo=data['modelo'],
            numero_serie=data['numero_serie'],
            componentes=componentes,
            sistema_operativo=data.get('sistema_operativo', ''),
            antivirus=data.get('antivirus', {}),
            software_instalado=software,
            software_autorizado=data.get('software_autorizado', []),
            conectado=data.get('conectado', False),
            estado_antivirus=data.get('estado_antivirus', 'desconocido'),
            ultima_actualizacion_antivirus=data.get('ultima_actualizacion_antivirus'),
            tiene_ups=data.get('tiene_ups', False),
            estado_general=data.get('estado_general', 'operativo'),
            historial_cambios=data.get('historial_cambios', []),
            expediente_tecnico=data.get('expediente_tecnico', ''),
            ultima_revision=data.get('ultima_revision')
        )

    def generar_hash_inventario(self) -> str:
        """Genera un hash único del equipo basado en su hardware y software"""
        datos = f"{self.nombre_equipo}|{self.fabricante}|{self.modelo}|{self.numero_serie}"
        for comp in self.componentes:
            datos += f"|{comp.tipo}|{comp.numero_serie}"
        for sw in self.software_instalado:
            datos += f"|{sw.nombre}|{sw.version}"
        return hashlib.md5(datos.encode()).hexdigest()[:8]

    def comparar_con(self, otro: 'EquipoInformatico') -> Dict:
        """Compara este equipo con otro para detectar cambios"""
        cambios = {
            "equipo": self.nombre_equipo,
            "fecha_comparacion": datetime.now().isoformat(),
            "cambios_hardware": [],
            "cambios_software": [],
            "cambios_configuracion": []
        }

        # Comparar componentes hardware por número de serie
        comp_actuales = {c.tipo: c for c in self.componentes}
        comp_anteriores = {c.tipo: c for c in otro.componentes}

        for tipo, comp_actual in comp_actuales.items():
            if tipo in comp_anteriores:
                if comp_actual.numero_serie != comp_anteriores[tipo].numero_serie:
                    cambios["cambios_hardware"].append({
                        "tipo": tipo,
                        "anterior_numero_serie": comp_anteriores[tipo].numero_serie,
                        "actual_numero_serie": comp_actual.numero_serie,
                        "anterior_modelo": comp_anteriores[tipo].modelo,
                        "actual_modelo": comp_actual.modelo
                    })
            else:
                cambios["cambios_hardware"].append({
                    "tipo": tipo,
                    "accion": "nuevo_componente",
                    "numero_serie": comp_actual.numero_serie
                })

        # Detectar componentes eliminados
        for tipo, comp_anterior in comp_anteriores.items():
            if tipo not in comp_actuales:
                cambios["cambios_hardware"].append({
                    "tipo": tipo,
                    "accion": "eliminado",
                    "numero_serie": comp_anterior.numero_serie
                })

        # Comparar software instalado
        sw_actuales = {s.nombre: s.version for s in self.software_instalado}
        sw_anteriores = {s.nombre: s.version for s in otro.software_instalado}

        for nombre, version in sw_actuales.items():
            if nombre in sw_anteriores:
                if version != sw_anteriores[nombre]:
                    cambios["cambios_software"].append({
                        "nombre": nombre,
                        "anterior_version": sw_anteriores[nombre],
                        "actual_version": version,
                        "accion": "version_actualizada"
                    })
            else:
                cambios["cambios_software"].append({
                    "nombre": nombre,
                    "version": version,
                    "accion": "instalado"
                })

        for nombre, version in sw_anteriores.items():
            if nombre not in sw_actuales:
                cambios["cambios_software"].append({
                    "nombre": nombre,
                    "version": version,
                    "accion": "desinstalado"
                })

        return cambios

class GestorInventario:
    """Gestiona el inventario de equipos informáticos de la entidad"""
    def __init__(self, data_dir: Path = Path("./data/inventario")):
        self.data_dir = data_dir
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.equipos: Dict[str, EquipoInformatico] = {}
        self._cargar_inventario()

    def _cargar_inventario(self):
        """Carga el inventario desde archivos JSON"""
        archivo_inventario = self.data_dir / "inventario_completo.json"
        if archivo_inventario.exists():
            try:
                with open(archivo_inventario, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                for ip, equipo_data in data.items():
                    self.equipos[ip] = EquipoInformatico.from_dict(equipo_data)
                print(f"📦 Inventario cargado: {len(self.equipos)} equipos")
            except Exception as e:
                print(f"⚠️ Error cargando inventario: {e}")

    def guardar_inventario(self):
        """Guarda el inventario completo"""
        archivo_inventario = self.data_dir / "inventario_completo.json"
        data = {ip: equipo.to_dict() for ip, equipo in self.equipos.items()}
        with open(archivo_inventario, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def registrar_equipo(self, equipo: EquipoInformatico):
        """Registra o actualiza un equipo en el inventario"""
        self.equipos[equipo.direccion_ip] = equipo
        self.guardar_inventario()
        # Crear expediente técnico individual
        expediente_path = self.data_dir / f"expediente_{equipo.nombre_equipo.replace(' ', '_')}.json"
        with open(expediente_path, 'w', encoding='utf-8') as f:
            json.dump(equipo.to_dict(), f, indent=2, ensure_ascii=False)
        equipo.expediente_tecnico = str(expediente_path)

    def obtener_equipo(self, ip: str) -> Optional[EquipoInformatico]:
        """Obtiene un equipo por IP"""
        return self.equipos.get(ip)

    def obtener_equipo_por_inventario(self, id_inventario: str) -> Optional[EquipoInformatico]:
        """Obtiene un equipo por número de inventario"""
        for equipo in self.equipos.values():
            if equipo.id_inventario == id_inventario:
                return equipo
        return None

    def obtener_todos(self) -> Dict[str, EquipoInformatico]:
        """Retorna todos los equipos registrados"""
        return self.equipos

    def generar_reporte_cambios(self, ip: str) -> Dict:
        """Genera un reporte de cambios para un equipo comparando con su historial"""
        equipo_actual = self.equipos.get(ip)
        if not equipo_actual:
            return {"error": f"Equipo {ip} no encontrado"}

        # Buscar revisión anterior
        archivo_historial = self.data_dir / f"historial_{equipo_actual.nombre_equipo}.json"
        if not archivo_historial.exists():
            return {"mensaje": "No hay historial previo para este equipo", "cambios": {}}

        with open(archivo_historial, 'r', encoding='utf-8') as f:
            historial = json.load(f)

        cambios = {}
        for fecha, estado_anterior_data in historial.items():
            try:
                equipo_anterior = EquipoInformatico.from_dict(estado_anterior_data)
                cambios[fecha] = equipo_actual.comparar_con(equipo_anterior)
            except:
                continue

        # Guardar el estado actual en el historial
        historial[datetime.now().isoformat()] = equipo_actual.to_dict()
        with open(archivo_historial, 'w', encoding='utf-8') as f:
            json.dump(historial, f, indent=2, ensure_ascii=False)

        return {"equipo": equipo_actual.nombre_equipo, "comparaciones": cambios}