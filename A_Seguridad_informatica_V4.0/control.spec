Package: cysec-auditor
Version: 3.0.0
Section: utils
Priority: optional
Architecture: all
Depends: 
 python3 (>= 3.8),
 python3-tk,
 python3-pil,
 python3-pil.imagetk,
 python3-matplotlib,
 python3-psutil,
 python3-schedule,
 python3-requests,
 python3-cryptography,
 python3-pip,
 fonts-liberation,
 libgtk-3-0,
 libnotify-bin
Recommends: 
 zenity,
 xdg-utils,
 policykit-1
Suggests: 
 nmap (>= 7.80),
 wireshark,
 net-tools
Maintainer: Carlos Andrés Lorenzo Marro <klorenzo29@nauta.cu>
Homepage: https://github.com/tuusuario/cysec-auditor
Description: CySec Auditor - Sistema de Auditoría de Seguridad Informática
 CySec Auditor es una herramienta profesional de auditoría de seguridad
 que permite realizar análisis completos de sistemas, redes y cumplimiento.
 .
 Características principales:
  * Dashboard interactivo con métricas en tiempo real
  * Auditoría completa de sistemas y redes
  * Escaneo avanzado de vulnerabilidades
  * Generación de informes profesionales
  * Cumplimiento NIST y GDPR
  * Monitoreo automático y alertas
 .
 La aplicación está diseñada para ser utilizada por profesionales de
 seguridad informática, auditores y administradores de sistemas.
 .
 Incluye herramientas para:
  - Escaneo de puertos y servicios
  - Análisis de configuración de seguridad
  - Verificación de políticas de contraseñas
  - Inventario de software instalado
  - Detección de vulnerabilidades
  - Generación de reportes ejecutivos y técnicos
 .
 Licencia: Propietaria (uso autorizado)
Build-Depends: debhelper (>= 10), python3-all, dh-python
Standards-Version: 4.5.0
Vcs-Browser: https://github.com/tuusuario/cysec-auditor
Vcs-Git: https://github.com/tuusuario/cysec-auditor.git
Rules-Requires-Root: no

# Sección de changelog (opcional)
# -- Carlos Andrés Lorenzo Marro <klorenzo29@nauta.cu>  Thu, 10 Jan 2026 16:30:00 +0000
# 
# cysec-auditor (3.0.0) stable; urgency=medium
# 
#   * Versión inicial de CySec Auditor v3.0
#   * Interfaz gráfica completa con tema hacker
#   * Sistema de alertas y notificaciones
#   * Escaneo de red avanzado
#   * Generación de múltiples tipos de informes
#   * Monitoreo automático programado
#   * Herramientas de protección y configuración
#   * Cumplimiento con estándares NIST y GDPR
# 
#  -- Carlos Andrés Lorenzo Marro <klorenzo29@nauta.cu>  Sat, 10 Jan 2026