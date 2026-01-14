from django.apps import AppConfig


class ApiConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'api'

    def ready(self):
        # Import inside ready to avoid circular imports
        try:
            from .services.vector_store import VectorStoreService
            from .services.llm import LLMService
            
            # Pre-initialize services to load models into memory early
            # This only runs once when the Django server starts
            VectorStoreService()
            LLMService()
        except Exception:
            # Avoid crashing if models are not yet downloaded or settings are incomplete
            pass
