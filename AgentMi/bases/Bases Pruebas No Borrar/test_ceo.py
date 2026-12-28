# test_ceo.py
import asyncio
from AgentTrabajadores.ceo_agent import CEOAgent

async def test():
    ceo = CEOAgent()
    result = await ceo.process_message("Hola, ¿cómo estás?", "test_user")
    print(f"Respuesta: {result['response']}")

asyncio.run(test())