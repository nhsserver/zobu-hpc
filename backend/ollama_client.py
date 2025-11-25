import aiohttp
import logging
from typing import Optional, List

logger = logging.getLogger(__name__)

class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.model = "llama3.1:8b"  # Default model

    async def check_status(self) -> bool:
        """Check if Ollama server is running"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.base_url}/api/tags", timeout=aiohttp.ClientTimeout(total=3)) as response:
                    return response.status == 200
        except Exception as e:
            logger.warning(f"Ollama connection failed: {e}")
            return False

    async def generate(self, prompt: str, system_prompt: Optional[str] = None, context: Optional[List[str]] = None) -> str:
        """Generate response using Ollama"""
        try:
            # Build full prompt with context
            full_prompt = ""
            if context:
                full_prompt = "Context from documentation:\n"
                for idx, ctx in enumerate(context, 1):
                    full_prompt += f"[{idx}] {ctx[:500]}...\n\n"
                full_prompt += f"\nQuestion: {prompt}"
            else:
                full_prompt = prompt

            payload = {
                "model": self.model,
                "prompt": full_prompt,
                "stream": False
            }

            if system_prompt:
                payload["system"] = system_prompt

            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/api/generate",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=60)
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result.get("response", "No response from AI")
                    else:
                        logger.error(f"Ollama API error: {response.status}")
                        return "AI service temporarily unavailable. Please try again."
        except Exception as e:
            logger.error(f"Ollama generate error: {e}")
            return f"AI service error: Using mock response for development. Original query: {prompt[:100]}"

# Global instance
ollama_client = OllamaClient()


