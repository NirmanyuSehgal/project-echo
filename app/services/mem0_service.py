from mem0 import Memory
from app.core.config import settings

config = {
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "collection_name": "echo_user_memories",
            "path": "./mem0_data"
        }
    },
    "llm": {
        "provider": "groq",
        "config": {
            "api_key": settings.groq_api_key,
            "model": "llama-3.3-70b-versatile"
        }
    }
}

class Mem0Service:
    def __init__(self):
        # Instantiate memory client only if the keys are available
        self.m = None
        if settings.groq_api_key:
            try:
                self.m = Memory.from_config(config_dict=config)
            except Exception as e:
                print(f"Error initializing Mem0: {e}")
                self.m = None
        
    async def add_memory(self, user_id: str, context: str):
        if not self.m:
            return
        
        try:
            self.m.add(messages=[{"role": "user", "content": context}], user_id=str(user_id))
        except Exception as e:
            print(f"Error adding memory: {e}")
        
    async def get_memories(self, user_id: str, query: str) -> str:
        if not self.m:
            return ""
            
        try:
            results = self.m.search(query, user_id=str(user_id), limit=5)
            # results format is typically [{'memory': 'User likes coffee', ...}]
            history_context = "\n".join([r.get("memory", "") for r in results])
            return history_context
        except Exception as e:
            print(f"Error fetching memories: {e}")
            return ""

    async def get_all_memories(self, user_id: str) -> list:
        if not self.m:
            return []
            
        try:
            # get_all returns all memories for a user
            results = self.m.get_all(user_id=str(user_id))
            return results
        except Exception as e:
            print(f"Error fetching all memories: {e}")
            return []

mem0_service = Mem0Service()
