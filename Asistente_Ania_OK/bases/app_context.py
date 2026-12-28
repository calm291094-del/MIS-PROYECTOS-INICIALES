# bases/app_context.py
class AppContext:
    """Contenedor de todas las dependencias para evitar referencias circulares."""
    def __init__(self):
        self.level_system = None
        self.diary_system = None
        self.mission_system = None
        self.chat_system = None
        self.task_manager = None
        self.agent_orchestrator = None
        self.emotional_intelligence = None
        self.emotional_persistence = None
        self.reinforcement_learning = None
        self.nlp_processor = None
        self.video_manager = None
        self.avatar_window = None
        self.config = {}
        self.data_dir = None
        self.event_bus = None

    def register(self, name, instance):
        setattr(self, name, instance)

    def get(self, name):
        return getattr(self, name, None)