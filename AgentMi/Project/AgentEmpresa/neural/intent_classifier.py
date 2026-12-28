# neural/intent_classifier.py
"""
Clasificador de intenciones usando TensorFlow/Keras
Guarda y carga modelo .h5
Aprende continuamente de interacciones
"""

import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from pathlib import Path
import json
import pickle
from typing import List, Dict, Tuple, Any
from datetime import datetime
import random

# Configurar para evitar warnings innecesarios
tf.get_logger().setLevel('ERROR')


class NeuralIntentClassifier:
    """
    Red neuronal para clasificar intenciones del usuario.
    Modelo guardado en .h5, aprende continuamente.
    """
    
    def __init__(self, model_path: str = "./neural/models/intent_model.h5"):
        self.model_path = Path(model_path)
        self.model_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Intenciones soportadas
        self.intents = [
            "saludo", "despedida", "pregunta_personal", "consulta_cafe",
            "consulta_anime", "consulta_zombie", "consulta_astronomia",
            "consulta_tecnologia", "consulta_ciberseguridad", "consulta_legal_cuba",
            "consulta_economia", "consulta_documentos", "feedback", "ayuda",
            "conversacion_general", "desconocido"
        ]
        
        self.intent_to_idx = {intent: i for i, intent in enumerate(self.intents)}
        self.idx_to_intent = {i: intent for i, intent in enumerate(self.intents)}
        
        # Vocabulario para texto simple (fallback sin embeddings)
        self.vocab = {}
        self.vocab_size = 5000
        self.max_sequence_len = 50
        
        # Embeddings (para búsqueda semántica)
        self.use_embeddings = False
        self.embedding_model = None
        
        # Cargar o crear modelo
        self.model = self._load_or_create_model()
        
        # Cargar tokenizador si existe
        self.tokenizer = self._load_tokenizer()
        
        # Historial de entrenamiento
        self.training_history = []
        self._load_history()
    
    def _load_or_create_model(self) -> keras.Model:
        """Carga modelo .h5 existente o crea uno nuevo"""
        if self.model_path.exists():
            try:
                model = keras.models.load_model(self.model_path)
                print("🧠 Modelo neuronal cargado desde:", self.model_path)
                return model
            except Exception as e:
                print(f"⚠️ Error cargando modelo: {e}. Creando nuevo...")
        
        # Crear nuevo modelo
        return self._create_model()
    
    def _create_model(self) -> keras.Model:
        """Crea una nueva red neuronal"""
        # Arquitectura del modelo
        model = keras.Sequential([
            layers.Input(shape=(self.max_sequence_len,)),
            layers.Embedding(self.vocab_size, 128, input_length=self.max_sequence_len),
            layers.Bidirectional(layers.LSTM(64, return_sequences=True)),
            layers.Bidirectional(layers.LSTM(32)),
            layers.Dropout(0.5),
            layers.Dense(64, activation='relu'),
            layers.Dropout(0.3),
            layers.Dense(len(self.intents), activation='softmax')
        ])
        
        model.compile(
            optimizer='adam',
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        print("🧠 Nuevo modelo neuronal creado")
        return model
    
    def _load_tokenizer(self):
        """Carga tokenizador guardado"""
        tokenizer_path = self.model_path.parent / "tokenizer.pkl"
        if tokenizer_path.exists():
            try:
                with open(tokenizer_path, 'rb') as f:
                    return pickle.load(f)
            except:
                pass
        return None
    
    def _save_tokenizer(self):
        """Guarda tokenizador"""
        tokenizer_path = self.model_path.parent / "tokenizer.pkl"
        if self.tokenizer:
            with open(tokenizer_path, 'wb') as f:
                pickle.dump(self.tokenizer, f)
    
    def _load_history(self):
        """Carga historial de entrenamiento"""
        history_path = self.model_path.parent / "training_history.json"
        if history_path.exists():
            try:
                with open(history_path, 'r', encoding='utf-8') as f:
                    self.training_history = json.load(f)
            except:
                pass
    
    def _save_history(self):
        """Guarda historial de entrenamiento"""
        history_path = self.model_path.parent / "training_history.json"
        with open(history_path, 'w', encoding='utf-8') as f:
            json.dump(self.training_history[-50:], f, indent=2, ensure_ascii=False)
    
    def _text_to_sequence(self, text: str) -> np.ndarray:
        """Convierte texto a secuencia de números"""
        import re
        text = text.lower()
        # Tokenización simple (fallback sin tokenizador entrenado)
        words = re.findall(r'\w+', text)[:self.max_sequence_len]
        
        if self.tokenizer:
            # Usar tokenizador si existe
            seq = self.tokenizer.texts_to_sequences([text])[0]
            seq = seq[:self.max_sequence_len]
            padded = np.zeros(self.max_sequence_len)
            padded[:len(seq)] = seq[:self.max_sequence_len]
            return padded
        else:
            # Tokenización simple
            padded = np.zeros(self.max_sequence_len)
            for i, word in enumerate(words):
                # Hash simple para simular embedding
                padded[i] = hash(word) % self.vocab_size
            return padded
    
    def train_on_example(self, text: str, intent: str, epochs: int = 5):
        """
        Entrena con un ejemplo específico
        Aprende continuamente de interacciones
        """
        if intent not in self.intent_to_idx:
            print(f"⚠️ Intención '{intent}' no reconocida")
            return
        
        # Preparar datos
        X = np.array([self._text_to_sequence(text)])
        y = np.zeros((1, len(self.intents)))
        y[0, self.intent_to_idx[intent]] = 1
        
        # Entrenar por pocas épocas (aprendizaje incremental)
        history = self.model.fit(
            X, y,
            epochs=epochs,
            verbose=0,
            batch_size=1
        )
        
        # Guardar historial
        self.training_history.append({
            "timestamp": datetime.now().isoformat(),
            "text": text[:100],
            "intent": intent,
            "loss": float(history.history['loss'][-1])
        })
        self._save_history()
        
        # Guardar modelo actualizado
        self.save_model()
        
        print(f"📚 Entrenamiento neuronal: '{text[:30]}...' → {intent}")
    
    def train_batch(self, examples: List[Tuple[str, str]], epochs: int = 10):
        """
        Entrena con un lote de ejemplos
        """
        X = np.array([self._text_to_sequence(text) for text, _ in examples])
        y = np.zeros((len(examples), len(self.intents)))
        
        for i, (_, intent) in enumerate(examples):
            if intent in self.intent_to_idx:
                y[i, self.intent_to_idx[intent]] = 1
        
        history = self.model.fit(
            X, y,
            epochs=epochs,
            validation_split=0.1,
            verbose=1,
            batch_size=8
        )
        
        self.save_model()
        return history.history
    
    def predict(self, text: str) -> Tuple[str, float]:
        """
        Predice la intención del texto
        Retorna (intencion, confianza)
        """
        if not text or len(text.strip()) < 2:
            return "desconocido", 0.5
        
        X = np.array([self._text_to_sequence(text)])
        predictions = self.model.predict(X, verbose=0)[0]
        
        best_idx = np.argmax(predictions)
        confidence = float(predictions[best_idx])
        
        return self.idx_to_intent[best_idx], confidence
    
    def predict_with_embedding_fallback(self, text: str, embedding_model=None) -> Tuple[str, float]:
        """
        Predice usando embeddings si está disponible (más preciso)
        """
        # Primero intentar con red neuronal
        intent, confidence = self.predict(text)
        
        # Si confianza baja y hay embedding model, usar similaridad
        if confidence < 0.6 and embedding_model:
            try:
                from sentence_transformers import SentenceTransformer, util
                if not self.use_embeddings:
                    self.embedding_model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
                    self.use_embeddings = True
                
                # Ejemplos de referencia por intención
                reference_examples = {
                    "saludo": ["hola", "buenos días", "hey", "qué tal"],
                    "consulta_cafe": ["café", "espresso", "capuchino", "barista"],
                    "consulta_anime": ["anime", "isekai", "overlord", "rimuru"],
                    "consulta_zombie": ["zombie", "apocalipsis", "walking dead"],
                    # ... más ejemplos
                }
                
                text_embedding = self.embedding_model.encode(text, convert_to_tensor=True)
                
                best_intent = intent
                best_score = confidence
                
                for ref_intent, examples in reference_examples.items():
                    for ex in examples:
                        ex_embedding = self.embedding_model.encode(ex, convert_to_tensor=True)
                        score = util.cos_sim(text_embedding, ex_embedding).item()
                        if score > best_score:
                            best_score = score
                            best_intent = ref_intent
                
                return best_intent, best_score
                
            except ImportError:
                pass
        
        return intent, confidence
    
    def save_model(self):
        """Guarda el modelo como .h5"""
        self.model.save(self.model_path)
        self._save_tokenizer()
        print(f"💾 Modelo neuronal guardado: {self.model_path}")
    
    def get_model_info(self) -> Dict:
        """Información del modelo"""
        return {
            "path": str(self.model_path),
            "exists": self.model_path.exists(),
            "intents": len(self.intents),
            "intent_list": self.intents,
            "training_samples": len(self.training_history),
            "model_summary": str(self.model.summary())
        }


# Función para inicializar el clasificador global
_intent_classifier = None

def get_intent_classifier() -> NeuralIntentClassifier:
    """Singleton para obtener el clasificador"""
    global _intent_classifier
    if _intent_classifier is None:
        _intent_classifier = NeuralIntentClassifier()
    return _intent_classifier