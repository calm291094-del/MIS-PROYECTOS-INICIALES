    def execute(self, command_text):
        """Encuentra y ejecuta el comando más parecido."""
        best_match = None
        best_score = 0
        
        for cmd in self.commands:
            score = fuzz.ratio(command_text, cmd)
            if score > best_score and score > 60:
                best_score = score
                best_match = cmd
        
        if best_match:
            response = self.commands[best_match](command_text)
            self._last_response = response  # ← GUARDAR para voz
            return response
        
        fallback = f"No entendí '{command_text}'. ¿Puedes repetirlo?"
        self._last_response = fallback  # ← GUARDAR para voz
        return fallback