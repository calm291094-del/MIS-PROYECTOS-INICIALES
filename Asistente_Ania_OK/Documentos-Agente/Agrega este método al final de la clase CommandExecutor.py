# Agrega este método a bases/agent_charlie/command_executor.py
# (dentro de la clase CommandExecutor, al final)

    def get_last_response_text(self):
        """Obtener la última respuesta en texto plano (para voz)"""
        if hasattr(self, '_last_response'):
            return self._clean_for_speech(self._last_response)
        return ""
    
    def _clean_for_speech(self, text):
        """Limpiar texto para hacerlo más natural al hablar"""
        import re
        text = re.sub(r'[😊😂🥹😍🤔😴🎉✨☕🎌🧟💝⚡🌟✅❌⚠️🔊🔇🤖👤📊🎯📖⚙️💾🗑️📤🔄]', '', text)
        text = text.replace('*', '')
        text = text.replace(':', ',')
        text = text.replace('_', ' ')
        text = re.sub(r'\s+', ' ', text)
        return text.strip()