from typing import List, Optional
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import BaseMessage, AIMessage, SystemMessage, HumanMessage
from langchain_core.outputs import ChatResult, ChatGeneration
from langchain_core.embeddings import Embeddings
from app.core.config import settings
import google.generativeai as genai

import logging

logger = logging.getLogger("axonai.llm")

class GeminiEmbeddingsWrapper(Embeddings):
    """Wrapper around Google Gemini embeddings ensuring configured output dimensionality."""
    def __init__(self, model: str, api_key: str, dimension: int = 1536):
        self.model = model
        self.dimension = dimension
        genai.configure(api_key=api_key)

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        try:
            res = genai.embed_content(
                model=self.model,
                content=texts,
                output_dimensionality=self.dimension
            )
            return res["embedding"]
        except Exception as e:
            logger.error(f"[Embed Error] Failed to embed documents: {e}")
            return [[0.0] * self.dimension for _ in texts]

    def embed_query(self, text: str) -> List[float]:
        try:
            res = genai.embed_content(
                model=self.model,
                content=text,
                output_dimensionality=self.dimension
            )
            return res["embedding"]
        except Exception as e:
            logger.error(f"[Embed Error] Failed to embed query: {e}")
            return [0.0] * self.dimension

class GeminiChatWrapper(BaseChatModel):
    """Direct REST wrapper for Google Gemini models bypassing gRPC hangs on Windows."""
    model_name: str
    temperature: float = 0.3
    api_key: str

    def __init__(self, model_name: str, api_key: str, temperature: float = 0.3, **kwargs):
        super().__init__(model_name=model_name, api_key=api_key, temperature=temperature, **kwargs)
        genai.configure(api_key=self.api_key)

    @property
    def _llm_type(self) -> str:
        return "gemini-direct"

    def _generate(self, messages: List[BaseMessage], stop: Optional[List[str]] = None, **kwargs) -> ChatResult:
        try:
            model = genai.GenerativeModel(self.model_name)
            prompt_parts = []
            for msg in messages:
                if isinstance(msg, SystemMessage):
                    prompt_parts.append(f"System Instructions:\n{msg.content}\n")
                elif isinstance(msg, HumanMessage):
                    prompt_parts.append(f"User Query:\n{msg.content}\n")
                else:
                    prompt_parts.append(f"{msg.content}\n")
            
            full_prompt = "\n".join(prompt_parts)
            generation_config = genai.types.GenerationConfig(
                temperature=self.temperature,
                max_output_tokens=1500
            )
            res = model.generate_content(full_prompt, generation_config=generation_config)
            content = res.text if hasattr(res, "text") and res.text else "No response generated."
            gen = ChatGeneration(message=AIMessage(content=content))
            return ChatResult(generations=[gen])
        except Exception as e:
            err_str = str(e)
            logger.error(f"[LLM Error] Gemini generation failed: {err_str}")
            if "ResourceExhausted" in err_str or "429" in err_str:
                msg = "⚠️ High inference demand on the AI engine. Please wait 10 seconds and re-ask your question."
            else:
                msg = f"Inference engine notice: {err_str[:80]}. Please re-send your question."
            return ChatResult(generations=[ChatGeneration(message=AIMessage(content=msg))])

def get_llm(temperature: float = 0.2) -> BaseChatModel:
    """Returns the configured LLM instance (Gemini or OpenAI)."""
    if settings.LLM_PROVIDER.lower() == "gemini":
        return GeminiChatWrapper(
            model_name=settings.LLM_MODEL,
            api_key=settings.EFFECTIVE_GOOGLE_API_KEY,
            temperature=temperature
        )
    else:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=settings.LLM_MODEL,
            api_key=settings.OPENAI_API_KEY,
            temperature=temperature
        )

def get_embeddings() -> Embeddings:
    """Returns the configured Embeddings instance."""
    if settings.EMBEDDING_PROVIDER.lower() == "gemini":
        return GeminiEmbeddingsWrapper(
            model=settings.EMBEDDING_MODEL,
            api_key=settings.EFFECTIVE_GOOGLE_API_KEY,
            dimension=settings.EMBEDDING_DIMENSION
        )
    else:
        from langchain_openai import OpenAIEmbeddings
        return OpenAIEmbeddings(
            model=settings.EMBEDDING_MODEL,
            api_key=settings.OPENAI_API_KEY
        )
