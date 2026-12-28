
import nltk
import os
import sys

# Configurar NLTK para modo EXE
if getattr(sys, 'frozen', False):
    # Si estamos en un EXE
    nltk_data_dir = os.path.join(sys._MEIPASS, 'nltk_data')
    if not os.path.exists(nltk_data_dir):
        nltk_data_dir = os.path.join(os.path.dirname(sys.executable), 'nltk_data')
else:
    nltk_data_dir = None

# Configurar path de datos NLTK
if nltk_data_dir and os.path.exists(nltk_data_dir):
    nltk.data.path.append(nltk_data_dir)
