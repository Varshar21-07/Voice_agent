import requests
from config import ANTHROPIC_API_KEY, LLM_PROVIDER, OLLAMA_MODEL, OLLAMA_HOST


class AIProcessor:
    def __init__(self, model=None, max_tokens=1024):
        self.max_tokens = max_tokens
        self.conversation_history = []
        self.llm_provider = LLM_PROVIDER

        if self.llm_provider == "anthropic":
            if not ANTHROPIC_API_KEY:
                raise ValueError("ANTHROPIC_API_KEY required for Anthropic provider")
            import anthropic
            self.client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
            self.model = model or "claude-3-5-sonnet-20241022"
        else:
            self.model = model or OLLAMA_MODEL
            self.ollama_host = OLLAMA_HOST

    def process(self, user_input):
        self.conversation_history.append({
            "role": "user",
            "content": user_input
        })

        if self.llm_provider == "anthropic":
            response = self._anthropic_process()
        else:
            response = self._ollama_process()

        self.conversation_history.append({
            "role": "assistant",
            "content": response
        })

        return response

    def _anthropic_process(self):
        messages = self._build_messages()
        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            messages=messages
        )
        return response.content[0].text

    def _ollama_process(self):
        messages = [{"role": msg["role"], "content": msg["content"]}
                   for msg in self.conversation_history]

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False
        }

        response = requests.post(
            f"{self.ollama_host}/api/chat",
            json=payload
        )
        response.raise_for_status()
        return response.json()["message"]["content"]

    def _build_messages(self):
        return self.conversation_history[-10:]

    def clear_history(self):
        self.conversation_history = []

    def get_history(self):
        return self.conversation_history.copy()