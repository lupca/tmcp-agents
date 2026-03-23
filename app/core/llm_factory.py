import os
import json
import logging

logger = logging.getLogger(__name__)


def get_ollama_llm(temperature: float = 0, model: str = "qwen3:4b-instruct-2507-q4_K_M", base_url: str | None = None):
    """Create an Ollama LLM instance.

    Centralizes LLM creation so all modules share the same config.
    """
    from langchain_ollama import ChatOllama

    ollama_base_url = base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    env_model = os.getenv("OLLAMA_MODEL", model)
    return ChatOllama(model=env_model, temperature=temperature, base_url=ollama_base_url)


def get_gemini_llm(temperature: float = 0, model: str = "gemini-2.0-flash", api_key: str | None = None):
    """Create a Google Gemini LLM instance."""
    from langchain_google_genai import ChatGoogleGenerativeAI

    key = api_key or os.getenv("GOOGLE_API_KEY", "")
    if not key:
        raise ValueError("Gemini API key not provided and GOOGLE_API_KEY env var is not set")
    return ChatGoogleGenerativeAI(model=model, temperature=temperature, google_api_key=key)


def get_default_fallback_llm(temperature: float = 0):
    """Determine the best fallback LLM based on environment."""
    if os.getenv("GOOGLE_API_KEY"):
        logger.info("Falling back to default Gemini LLM (via GOOGLE_API_KEY)")
        return get_gemini_llm(temperature=temperature)
    
    logger.info("Falling back to default Ollama LLM (localhost)")
    return get_ollama_llm(temperature=temperature)


async def get_llm_from_config(workspace_id: str, temperature: float = 0):
    """Fetch the user's default LLM config from PocketBase and create the LLM.

    Falls back to Gemini (if API key exists) or Ollama if no config is found.
    """
    if not workspace_id:
        logger.info("No workspace_id provided, using default fallback LLM")
        return get_default_fallback_llm(temperature=temperature)

    try:
        from app.tools.mcp_bridge import execute_mcp_tool, parse_mcp_result

        result = await execute_mcp_tool("list_records", {
            "collection": "llm_configs",
            "filter": f'workspace_id = "{workspace_id}" && is_default = true',
            "per_page": 1,
        })
        data, err = parse_mcp_result(result)

        if err or not data or not data.get("items"):
            logger.info(f"No LLM config found for workspace {workspace_id}, using default fallback")
            return get_default_fallback_llm(temperature=temperature)

        config = data["items"][0]
        provider = config.get("provider", "ollama")
        model_name = config.get("model_name", "")

        if provider == "gemini":
            api_key = config.get("api_key", "")
            logger.info(f"Using Gemini model from DB: {model_name}")
            return get_gemini_llm(temperature=temperature, model=model_name, api_key=api_key)
        else:
            base_url = config.get("base_url", "")
            logger.info(f"Using Ollama model from DB: {model_name} at {base_url or 'default'}")
            return get_ollama_llm(temperature=temperature, model=model_name, base_url=base_url or None)

    except Exception as e:
        logger.warning(f"Failed to fetch LLM config from DB: {e}. Falling back to default.")
        return get_default_fallback_llm(temperature=temperature)

