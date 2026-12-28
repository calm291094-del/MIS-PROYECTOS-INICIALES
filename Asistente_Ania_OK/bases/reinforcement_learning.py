"""
bases/reinforcement_learning.py
Sistema de aprendizaje por refuerzo para mejorar las respuestas de Ania.
"""

import json
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict, Counter
import random
import logging

class ReinforcementLearning:
    """
    Sistema de aprendizaje por refuerzo para optimizar respuestas y comportamientos.
    """
    
    def __init__(self, data_dir):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # Archivos de datos
        self.q_table_file = self.data_dir / "q_table.json"
        self.rewards_file = self.data_dir / "rewards_history.json"
        self.policy_file = self.data_dir / "learned_policy.json"
        
        # Tabla Q para aprendizaje
        self.q_table = self._load_q_table()
        
        # Historial de recompensas
        self.rewards_history = self._load_rewards()
        
        # Política aprendida
        self.policy = self._load_policy()
        
        # Parámetros de aprendizaje
        self.learning_rate = 0.1
        self.discount_factor = 0.95
        self.exploration_rate = 0.2
        self.exploration_decay = 0.995
        
        # Logger
        self.logger = logging.getLogger("ReinforcementLearning")
        
        print(f"✅ ReinforcementLearning: {len(self.q_table)} estados aprendidos")
    
    def _load_q_table(self):
        """Cargar tabla Q"""
        default_q = {}
        if self.q_table_file.exists():
            try:
                with open(self.q_table_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    # Convertir claves de string a tuplas si es necesario
                    for key, value in loaded.items():
                        if ',' in key:
                            # Era una tupla
                            parts = key.strip('()').split(',')
                            tuple_key = tuple(p.strip() for p in parts)
                            default_q[tuple_key] = value
                        else:
                            default_q[key] = value
                    return default_q
            except Exception as e:
                self.logger.error(f"Error cargando Q-table: {e}")
                return default_q
        return default_q
    
    def _load_rewards(self):
        """Cargar historial de recompensas"""
        default_rewards = {
            "metadata": {
                "total_rewards": 0,
                "average_reward": 0,
                "last_update": None
            },
            "history": [],
            "by_intent": defaultdict(float),
            "by_agent": defaultdict(float)
        }
        
        if self.rewards_file.exists():
            try:
                with open(self.rewards_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return default_rewards
        return default_rewards
    
    def _load_policy(self):
        """Cargar política aprendida"""
        default_policy = {
            "metadata": {
                "version": "1.0",
                "last_updated": None,
                "states_learned": 0
            },
            "best_actions": {},
            "action_probabilities": {},
            "state_values": {}
        }
        
        if self.policy_file.exists():
            try:
                with open(self.policy_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return default_policy
        return default_policy
    
    def get_state(self, context):
        """
        Obtener representación del estado actual
        
        Args:
            context: Contexto de la interacción
            
        Returns:
            str: Representación del estado
        """
        # Extraer características relevantes
        features = []
        
        # Tema principal
        topic = context.get("topic", "general")
        features.append(f"topic:{topic}")
        
        # Emoción del usuario
        emotion = context.get("user_emotion", "neutral")
        features.append(f"emotion:{emotion}")
        
        # Hora del día
        hour = datetime.now().hour
        if hour < 6:
            time_block = "madrugada"
        elif hour < 12:
            time_block = "mañana"
        elif hour < 18:
            time_block = "tarde"
        else:
            time_block = "noche"
        features.append(f"time:{time_block}")
        
        # Turno de conversación
        turn = context.get("turn_count", 0)
        if turn < 3:
            turn_phase = "inicio"
        elif turn < 10:
            turn_phase = "media"
        else:
            turn_phase = "larga"
        features.append(f"phase:{turn_phase}")
        
        # Agente que respondió antes
        last_agent = context.get("last_agent", "none")
        features.append(f"last_agent:{last_agent}")
        
        # Crear clave de estado
        state_key = "|".join(features)
        
        return state_key
    
    def get_possible_actions(self, context):
        """
        Obtener acciones posibles desde un estado
        
        Returns:
            list: Lista de acciones posibles
        """
        actions = []
        
        # Agentes disponibles
        available_agents = context.get("available_agents", [])
        for agent in available_agents:
            actions.append(f"use_agent:{agent}")
        
        # Tipos de respuesta
        actions.append("response:traditional")
        actions.append("response:emotional")
        
        # Comportamientos especiales
        if context.get("topic") in ["anime", "cafe", "zombie"]:
            actions.append("behavior:recommend")
            actions.append("behavior:analyze")
        
        if context.get("user_emotion") in ["triste", "ansioso"]:
            actions.append("behavior:comfort")
        
        # Acción por defecto
        if not actions:
            actions.append("response:default")
        
        return actions
    
    def select_action(self, state, possible_actions, force_explore=False):
        """
        Seleccionar acción usando política epsilon-greedy
        
        Args:
            state: Estado actual
            possible_actions: Lista de acciones posibles
            force_explore: Forzar exploración (ignorar Q-table)
            
        Returns:
            str: Acción seleccionada
        """
        if not possible_actions:
            return "response:default"
        
        # Exploración
        if force_explore or random.random() < self.exploration_rate:
            action = random.choice(possible_actions)
            self.logger.debug(f"Explorando: {action}")
            return action
        
        # Explotación: mejor acción según Q-table
        q_values = {}
        for action in possible_actions:
            state_action = (state, action)
            q_values[action] = self.q_table.get(state_action, 0.0)
        
        # Elegir acción con mayor Q-value
        best_action = max(q_values, key=q_values.get)
        self.logger.debug(f"Explotando: {best_action} (Q={q_values[best_action]:.3f})")
        
        return best_action
    
    def learn(self, state, action, reward, next_state, possible_next_actions):
        """
        Actualizar Q-table usando la ecuación de Bellman
        
        Args:
            state: Estado anterior
            action: Acción tomada
            reward: Recompensa obtenida
            next_state: Nuevo estado
            possible_next_actions: Acciones posibles en el nuevo estado
        """
        state_action = (state, action)
        
        # Obtener Q-value actual
        current_q = self.q_table.get(state_action, 0.0)
        
        # Calcular máximo Q-value para el siguiente estado
        next_q_values = [
            self.q_table.get((next_state, a), 0.0) 
            for a in possible_next_actions
        ]
        max_next_q = max(next_q_values) if next_q_values else 0.0
        
        # Ecuación de Bellman
        new_q = current_q + self.learning_rate * (
            reward + self.discount_factor * max_next_q - current_q
        )
        
        # Actualizar Q-table
        self.q_table[state_action] = new_q
        
        # Registrar recompensa
        self._record_reward(state, action, reward)
        
        # Decaer exploración
        self.exploration_rate *= self.exploration_decay
        self.exploration_rate = max(0.05, self.exploration_rate)
    
    def _record_reward(self, state, action, reward):
        """Registrar recompensa en historial"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "state": state,
            "action": action,
            "reward": reward,
            "exploration_rate": self.exploration_rate
        }
        
        self.rewards_history["history"].append(entry)
        self.rewards_history["metadata"]["total_rewards"] += 1
        
        # Actualizar promedio
        total = self.rewards_history["metadata"]["total_rewards"]
        current_avg = self.rewards_history["metadata"]["average_reward"]
        new_avg = current_avg + (reward - current_avg) / total
        self.rewards_history["metadata"]["average_reward"] = new_avg
        self.rewards_history["metadata"]["last_update"] = datetime.now().isoformat()
        
        # Actualizar por intención
        if "topic:" in state:
            for part in state.split("|"):
                if part.startswith("topic:"):
                    intent = part.replace("topic:", "")
                    self.rewards_history["by_intent"][intent] = \
                        self.rewards_history["by_intent"].get(intent, 0) + reward
        
        # Actualizar por agente
        if "use_agent:" in action:
            agent = action.replace("use_agent:", "")
            self.rewards_history["by_agent"][agent] = \
                self.rewards_history["by_agent"].get(agent, 0) + reward
        
        # Limitar historial
        if len(self.rewards_history["history"]) > 1000:
            self.rewards_history["history"] = self.rewards_history["history"][-1000:]
        
        self._save_rewards()
    
    def get_reward(self, interaction_data):
        """
        Calcular recompensa para una interacción
        
        Args:
            interaction_data: Datos de la interacción
            
        Returns:
            float: Recompensa calculada (0-1)
        """
        reward = 0.5  # Recompensa base
        
        # Factores positivos
        if interaction_data.get("user_emotion_change") in ["positivo", "mejor"]:
            reward += 0.2
        
        if interaction_data.get("conversation_continued"):
            reward += 0.1
        
        if interaction_data.get("user_reacted_positively"):
            reward += 0.2
        
        if interaction_data.get("topic_matched"):
            reward += 0.1
        
        if interaction_data.get("agent_collaborated"):
            reward += 0.1
        
        # Factores negativos
        if interaction_data.get("user_emotion_change") in ["negativo", "peor"]:
            reward -= 0.3
        
        if interaction_data.get("conversation_ended"):
            reward -= 0.2
        
        if interaction_data.get("user_repeated"):
            reward -= 0.1
        
        if interaction_data.get("agent_failed"):
            reward -= 0.2
        
        # Normalizar entre 0 y 1
        reward = max(0.0, min(1.0, reward))
        
        return reward
    
    def update_policy(self):
        """Actualizar la política basada en Q-table"""
        # Encontrar mejor acción para cada estado
        best_actions = {}
        state_values = {}
        
        # Agrupar por estado
        states_actions = defaultdict(list)
        for (state, action), q_value in self.q_table.items():
            states_actions[state].append((action, q_value))
        
        for state, actions in states_actions.items():
            if actions:
                # Mejor acción
                best_action = max(actions, key=lambda x: x[1])
                best_actions[state] = best_action[0]
                
                # Valor del estado (promedio ponderado)
                values = [q for _, q in actions]
                state_values[state] = sum(values) / len(values)
        
        self.policy["best_actions"] = best_actions
        self.policy["state_values"] = state_values
        self.policy["metadata"]["last_updated"] = datetime.now().isoformat()
        self.policy["metadata"]["states_learned"] = len(best_actions)
        
        # Calcular probabilidades de acción
        action_counts = defaultdict(int)
        for action in best_actions.values():
            action_counts[action] += 1
        
        total = len(best_actions)
        if total > 0:
            self.policy["action_probabilities"] = {
                action: count / total 
                for action, count in action_counts.items()
            }
        
        self._save_policy()
    
    def get_recommended_action(self, state, possible_actions):
        """
        Obtener acción recomendada según la política aprendida
        
        Args:
            state: Estado actual
            possible_actions: Acciones posibles
            
        Returns:
            tuple: (acción, confianza)
        """
        if state in self.policy["best_actions"]:
            best_action = self.policy["best_actions"][state]
            if best_action in possible_actions:
                confidence = self.policy["state_values"].get(state, 0.5)
                return best_action, confidence
        
        # Si no hay política para este estado, usar Q-table
        q_values = {}
        for action in possible_actions:
            state_action = (state, action)
            q_values[action] = self.q_table.get(state_action, 0.0)
        
        if q_values:
            best_action = max(q_values, key=q_values.get)
            confidence = q_values[best_action]
            return best_action, confidence
        
        return random.choice(possible_actions) if possible_actions else "response:default", 0.3
    
    def get_statistics(self):
        """Obtener estadísticas de aprendizaje"""
        return {
            "states_learned": len(self.q_table),
            "exploration_rate": self.exploration_rate,
            "total_rewards": self.rewards_history["metadata"]["total_rewards"],
            "average_reward": self.rewards_history["metadata"]["average_reward"],
            "policy_states": self.policy["metadata"]["states_learned"],
            "best_actions_distribution": self.policy.get("action_probabilities", {}),
            "top_intents": sorted(
                self.rewards_history.get("by_intent", {}).items(),
                key=lambda x: x[1],
                reverse=True
            )[:5],
            "top_agents": sorted(
                self.rewards_history.get("by_agent", {}).items(),
                key=lambda x: x[1],
                reverse=True
            )[:5]
        }
    
    def _save_q_table(self):
        """Guardar tabla Q"""
        try:
            # Convertir tuplas a strings para JSON
            serializable = {}
            for key, value in self.q_table.items():
                if isinstance(key, tuple):
                    serializable[str(key)] = value
                else:
                    serializable[key] = value
            
            with open(self.q_table_file, 'w', encoding='utf-8') as f:
                json.dump(serializable, f, indent=2)
        except Exception as e:
            self.logger.error(f"Error guardando Q-table: {e}")
    
    def _save_rewards(self):
        """Guardar historial de recompensas"""
        try:
            with open(self.rewards_file, 'w', encoding='utf-8') as f:
                json.dump(self.rewards_history, f, indent=2)
        except Exception as e:
            self.logger.error(f"Error guardando rewards: {e}")
    
    def _save_policy(self):
        """Guardar política aprendida"""
        try:
            with open(self.policy_file, 'w', encoding='utf-8') as f:
                json.dump(self.policy, f, indent=2)
        except Exception as e:
            self.logger.error(f"Error guardando policy: {e}")
    
    def save_all(self):
        """Guardar todos los datos"""
        self._save_q_table()
        self._save_rewards()
        self._save_policy()