# Ania_Chatbot_Console.py - Versión solo consola
import os
import sys

print("🤖 Ania Chatbot - Modo Consola")
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(current_dir, 'clases'))

from JsonLoader import JsonLoader
from EnhancedChatbot import EnhancedChatbot

# Cargar conocimiento
loader = JsonLoader()
knowledge_base = loader.load_all_knowledge_optimized(max_files=100)

# Inicializar chatbot
chatbot = EnhancedChatbot()
chatbot.load_knowledge(knowledge_base)

print(f"✅ Chatbot cargado: {len(knowledge_base)} tags")

# Bucle principal
while True:
    try:
        user_input = input("\nTú: ").strip()
        
        if user_input.lower() in ['salir', 'exit', 'quit']:
            print("Ania: ¡Hasta pronto! ✨")
            break
        
        if user_input.lower() == '/ayuda':
            print("""
Comandos:
/ayuda - Muestra esta ayuda
/tags - Lista tags disponibles
/estadisticas - Muestra estadísticas
/salir - Salir del programa
            """)
            continue
        
        if user_input.lower() == '/tags':
            tags = list(knowledge_base.keys())
            print(f"📋 Tags ({len(tags)}):")
            for i, tag in enumerate(tags[:20], 1):
                print(f"  {i}. {tag}")
            if len(tags) > 20:
                print(f"  ... y {len(tags)-20} más")
            continue
        
        if user_input.lower() == '/estadisticas':
            stats = chatbot.get_knowledge_stats()
            print(f"""
📊 Estadísticas:
• Tags únicos: {stats.get('unique_tags', 0)}
• Patrones: {stats.get('total_patterns', 0)}
• Respuestas: {stats.get('total_responses', 0)}
            """)
            continue
        
        # Obtener respuesta
        response = chatbot.get_response(user_input)
        print(f"Ania: {response}")
        
    except KeyboardInterrupt:
        print("\nAnia: ¡Nos vemos! 😊")
        break
    except Exception as e:
        print(f"Ania: ❌ Error: {e}")