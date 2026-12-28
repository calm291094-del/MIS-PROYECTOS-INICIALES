#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Setup para CySec Auditor v3.0
Paquete multiplataforma para Windows EXE y Linux DEB
"""

import os
import sys
import subprocess
from setuptools import setup, find_packages
from pathlib import Path

# Configuración básica
VERSION = "3.0.0"
AUTHOR = "Carlos Andrés Lorenzo Marro"
EMAIL = "klorenzo29@nauta.cu"
DESCRIPTION = "Sistema de Auditoría de Seguridad Informática"
LONG_DESCRIPTION = Path("README.md").read_text(encoding="utf-8") if Path("README.md").exists() else DESCRIPTION
URL = "https://github.com/tuusuario/cysec-auditor"
LICENSE = "Proprietary"

# Requerimientos base
REQUIREMENTS = [
    "tk>=8.6",
    "Pillow>=9.0.0",
    "psutil>=5.9.0",
    "matplotlib>=3.5.0",
    "schedule>=1.1.0",
    "pypiwin32==223; platform_system=='Windows'",
    "win10toast==0.9; platform_system=='Windows'",
]

# Configuración de setup
setup(
    name="cysec-auditor",
    version=VERSION,
    author=AUTHOR,
    author_email=EMAIL,
    description=DESCRIPTION,
    long_description=LONG_DESCRIPTION,
    long_description_content_type="text/markdown",
    url=URL,
    license=LICENSE,
    packages=find_packages(include=['classes', 'utils', 'assets']),
    package_data={
        '': ['*.txt', '*.md', '*.json', '*.ico', '*.png'],
        'assets': ['*'],
        'templates': ['*'],
    },
    include_package_data=True,
    install_requires=REQUIREMENTS,
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Environment :: X11 Applications",
        "Environment :: Win32 (MS Windows)",
        "Intended Audience :: System Administrators",
        "Intended Audience :: Information Technology",
        "Topic :: Security",
        "Topic :: System :: Networking :: Monitoring",
        "License :: Other/Proprietary License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: Microsoft :: Windows",
        "Operating System :: POSIX :: Linux",
        "Natural Language :: Spanish",
    ],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "cysec-auditor=main:main",
        ],
        "gui_scripts": [
            "cysec-auditor-gui=main:main",
        ]
    },
    scripts=[
        "scripts/cysec-auditor",
        "scripts/cysec-auditor.bat",
    ],
    options={
        'bdist_wheel': {
            'universal': True
        },
        'build_exe': {
            'packages': ['tkinter', 'PIL', 'psutil', 'matplotlib', 'schedule'],
            'include_files': ['assets/', 'templates/'],
            'excludes': ['test', 'unittest', 'pydoc'],
            'optimize': 2,
        }
    },
)