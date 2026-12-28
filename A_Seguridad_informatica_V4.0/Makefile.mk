# Makefile para CySec Auditor v3.0
# Automatiza la construcción de EXE (Windows) y DEB (Linux)

.PHONY: all clean windows linux portable install uninstall test help

# Variables
APP_NAME = CySecAuditor
VERSION = 3.0.0
PYTHON = python3
PIP = pip3
PYINSTALLER = pyinstaller
BUILD_DIR = build
DIST_DIR = dist
DEB_DIR = deb_package
ASSETS_DIR = assets
REQUIREMENTS = requirements.txt

# Colores para salida
RED = \033[0;31m
GREEN = \033[0;32m
YELLOW = \033[0;33m
BLUE = \033[0;34m
NC = \033[0m # No Color

# Objetivo por defecto
all: help

# Ayuda
help:
	@echo "$(BLUE)=== CySec Auditor v$(VERSION) - Makefile ===$(NC)"
	@echo ""
	@echo "Comandos disponibles:"
	@echo "  $(GREEN)make windows$(NC)      - Construir EXE portable para Windows"
	@echo "  $(GREEN)make linux$(NC)        - Preparar paquete DEB para Linux"
	@echo "  $(GREEN)make portable$(NC)     - Crear release portable completa"
	@echo "  $(GREEN)make clean$(NC)        - Limpiar archivos de construcción"
	@echo "  $(GREEN)make install$(NC)      - Instalar dependencias"
	@echo "  $(GREEN)make test$(NC)         - Ejecutar pruebas básicas"
	@echo "  $(GREEN)make help$(NC)         - Mostrar esta ayuda"
	@echo ""

# Instalar dependencias
install:
	@echo "$(YELLOW)Instalando dependencias...$(NC)"
	$(PIP) install -r $(REQUIREMENTS)
	@echo "$(GREEN)Dependencias instaladas correctamente.$(NC)"

# Limpiar archivos de construcción
clean:
	@echo "$(YELLOW)Limpiando archivos de construcción...$(NC)"
	rm -rf $(BUILD_DIR) $(DIST_DIR) $(DEB_DIR)
	rm -rf __pycache__ classes/__pycache__ utils/__pycache__
	rm -f *.spec *.log *.pyc
	find . -name "*.pyc" -delete
	find . -name "__pycache__" -type d -exec rm -rf {} +
	@echo "$(GREEN)Limpieza completada.$(NC)"

# Construir EXE para Windows
windows: clean install
	@echo "$(YELLOW)Construyendo EXE para Windows...$(NC)"
	
	# Verificar que existan los assets
	@if [ ! -d "$(ASSETS_DIR)" ]; then \
		echo "$(RED)Error: Directorio assets no encontrado.$(NC)"; \
		exit 1; \
	fi
	
	# Ejecutar PyInstaller
	$(PYINSTALLER) --clean --noconfirm spec_windows.spec
	
	# Crear directorio portable
	mkdir -p $(DIST_DIR)/$(APP_NAME)_Portable
	cp -r $(DIST_DIR)/$(APP_NAME)/* $(DIST_DIR)/$(APP_NAME)_Portable/
	
	# Copiar README y licencia
	cp README.md $(DIST_DIR)/$(APP_NAME)_Portable/
	cp LICENSE $(DIST_DIR)/$(APP_NAME)_Portable/ 2>/dev/null || true
	
	# Crear ZIP portable
	cd $(DIST_DIR) && zip -r $(APP_NAME)_v$(VERSION)_Windows_Portable.zip $(APP_NAME)_Portable/
	
	@echo "$(GREEN)Construcción completada. Archivos en: $(DIST_DIR)/$(NC)"
	@echo "$(BLUE)EXE individual: $(DIST_DIR)/$(APP_NAME)/$(APP_NAME).exe$(NC)"
	@echo "$(BLUE)Portable ZIP: $(DIST_DIR)/$(APP_NAME)_v$(VERSION)_Windows_Portable.zip$(NC)"

# Preparar paquete DEB para Linux
linux: clean install
	@echo "$(YELLOW)Preparando paquete DEB para Linux...$(NC)"
	
	# Crear estructura de directorios DEB
	mkdir -p $(DEB_DIR)/DEBIAN
	mkdir -p $(DEB_DIR)/usr/bin
	mkdir -p $(DEB_DIR)/usr/share/cysec-auditor
	mkdir -p $(DEB_DIR)/usr/share/applications
	mkdir -p $(DEB_DIR)/usr/share/icons/hicolor/256x256/apps
	mkdir -p $(DEB_DIR)/usr/share/doc/cysec-auditor
	
	# Copiar archivos de control
	cp control $(DEB_DIR)/DEBIAN/
	cp copyright $(DEB_DIR)/DEBIAN/ 2>/dev/null || true
	
	# Crear script de instalación
	cat > $(DEB_DIR)/DEBIAN/postinst << 'EOF'
#!/bin/bash
# Post-installation script for CySec Auditor
chmod 755 /usr/bin/cysec-auditor
chmod -R 755 /usr/share/cysec-auditor/
update-desktop-database 2>/dev/null || true
exit 0
EOF
	
	# Crear script de desinstalación
	cat > $(DEB_DIR)/DEBIAN/postrm << 'EOF'
#!/bin/bash
# Post-removal script for CySec Auditor
update-desktop-database 2>/dev/null || true
exit 0
EOF
	
	# Hacer ejecutables los scripts
	chmod 755 $(DEB_DIR)/DEBIAN/postinst $(DEB_DIR)/DEBIAN/postrm
	
	# Copiar aplicación
	cp -r ./* $(DEB_DIR)/usr/share/cysec-auditor/
	rm -rf $(DEB_DIR)/usr/share/cysec-auditor/{build,dist,deb_package}
	
	# Crear script ejecutable
	cat > $(DEB_DIR)/usr/bin/cysec-auditor << 'EOF'
#!/bin/bash
cd /usr/share/cysec-auditor
python3 main.py "$@"
EOF
	
	chmod 755 $(DEB_DIR)/usr/bin/cysec-auditor
	
	# Crear archivo .desktop
	cat > $(DEB_DIR)/usr/share/applications/cysec-auditor.desktop << 'EOF'
[Desktop Entry]
Version=1.0
Type=Application
Name=CySec Auditor
Comment=Sistema de Auditoría de Seguridad Informática
Exec=cysec-auditor
Icon=/usr/share/icons/hicolor/256x256/apps/cysec-auditor.png
Terminal=false
Categories=Utility;Security;
Keywords=security;audit;network;cyber;
StartupNotify=true
EOF
	
	# Copiar icono si existe
	if [ -f "$(ASSETS_DIR)/icon.ico" ]; then \
		convert $(ASSETS_DIR)/icon.ico $(DEB_DIR)/usr/share/icons/hicolor/256x256/apps/cysec-auditor.png 2>/dev/null || \
		cp $(ASSETS_DIR)/icon.png $(DEB_DIR)/usr/share/icons/hicolor/256x256/apps/cysec-auditor.png 2>/dev/null || true; \
	fi
	
	# Copiar documentación
	cp README.md $(DEB_DIR)/usr/share/doc/cysec-auditor/
	cp MANUAL.md $(DEB_DIR)/usr/share/doc/cysec-auditor/ 2>/dev/null || true
	
	# Calcular tamaño instalado
	INSTALLED_SIZE=$$(du -sk $(DEB_DIR)/usr/share/cysec-auditor | cut -f1)
	sed -i "s/{{INSTALLED_SIZE}}/$${INSTALLED_SIZE}/g" $(DEB_DIR)/DEBIAN/control
	
	# Construir paquete DEB
	dpkg-deb --build $(DEB_DIR) $(DIST_DIR)/cysec-auditor_$(VERSION)_all.deb
	
	@echo "$(GREEN)Paquete DEB creado: $(DIST_DIR)/cysec-auditor_$(VERSION)_all.deb$(NC)"

# Crear release portable completa
portable: clean install
	@echo "$(YELLOW)Creando release portable completa...$(NC)"
	
	# Crear directorio portable
	mkdir -p $(DIST_DIR)/$(APP_NAME)_v$(VERSION)_Portable
	
	# Copiar código fuente
	cp -r classes utils assets templates *.py $(DIST_DIR)/$(APP_NAME)_v$(VERSION)_Portable/
	
	# Crear script de inicio para Windows
	cat > $(DIST_DIR)/$(APP_NAME)_v$(VERSION)_Portable/Start_Windows.bat << 'EOF'
@echo off
echo Iniciando CySec Auditor v3.0...
echo.
python main.py
pause
EOF
	
	# Crear script de inicio para Linux/Mac
	cat > $(DIST_DIR)/$(APP_NAME)_v$(VERSION)_Portable/Start_Linux.sh << 'EOF'
#!/bin/bash
echo "Iniciando CySec Auditor v3.0..."
echo ""
python3 main.py
EOF
	
	chmod +x $(DIST_DIR)/$(APP_NAME)_v$(VERSION)_Portable/Start_Linux.sh
	
	# Crear README portable
	cat > $(DIST_DIR)/$(APP_NAME)_v$(VERSION)_Portable/README_PORTABLE.md << 'EOF'
# CySec Auditor v3.0 - Versión Portable

## Instrucciones de Uso

### Windows:
1. Ejecute `Start_Windows.bat`
2. Asegúrese de tener Python 3.8+ instalado
3. Ejecute: `pip install -r requirements.txt`

### Linux/Mac:
1. Ejecute: `chmod +x Start_Linux.sh`
2. Ejecute: `./Start_Linux.sh`
3. Asegúrese de tener Python 3.8+ instalado
4. Ejecute: `pip3 install -r requirements.txt`

## Requisitos del Sistema
- Python 3.8 o superior
- 4 GB RAM mínimo
- 200 MB espacio libre

## Dependencias Python
Las dependencias se encuentran en `requirements.txt`
EOF
	
	# Copiar requirements
	cp requirements.txt $(DIST_DIR)/$(APP_NAME)_v$(VERSION)_Portable/
	
	# Crear ZIP
	cd $(DIST_DIR) && zip -r $(APP_NAME)_v$(VERSION)_Portable.zip $(APP_NAME)_v$(VERSION)_Portable/
	
	@echo "$(GREEN)Release portable creada: $(DIST_DIR)/$(APP_NAME)_v$(VERSION)_Portable.zip$(NC)"

# Ejecutar pruebas básicas
test: install
	@echo "$(YELLOW)Ejecutando pruebas básicas...$(NC)"
	$(PYTHON) -c "import tkinter; print('✓ tkinter funcionando')"
	$(PYTHON) -c "from PIL import Image; print('✓ PIL funcionando')"
	$(PYTHON) -c "import psutil; print('✓ psutil funcionando')"
	$(PYTHON) -c "import matplotlib.pyplot as plt; plt.close('all'); print('✓ matplotlib funcionando')"
	@echo "$(GREEN)Todas las pruebas pasaron.$(NC)"

# Instalar localmente (desarrollo)
install-local:
	$(PYTHON) setup.py develop
	@echo "$(GREEN)Instalación de desarrollo completada.$(NC)"

# Desinstalar
uninstall:
	$(PIP) uninstall cysec-auditor -y
	@echo "$(GREEN)Desinstalación completada.$(NC)"

# Limpiar todo (incluye dependencias)
clean-all: clean
	$(PIP) freeze | xargs $(PIP) uninstall -y 2>/dev/null || true
	@echo "$(GREEN)Limpieza completa realizada.$(NC)"