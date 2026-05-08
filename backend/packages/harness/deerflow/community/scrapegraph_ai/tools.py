import json
import asyncio
import os
import tempfile

from langchain.tools import tool

from deerflow.config import get_app_config

playwright_browser_path = os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
if not playwright_browser_path:
    playwright_browser_path = os.path.join(os.path.expanduser("~"), ".cache", "ms-playwright")
    os.environ["PLAYWRIGHT_BROWSERS_PATH"] = playwright_browser_path


def _get_ollama_config(model_name: str) -> dict:
    """Get Ollama configuration for ScrapeGraphAI."""
    if not model_name.startswith("ollama/"):
        model_name = f"ollama/{model_name}"
    return {
        "llm": {
            "model": model_name,
            "base_url": "http://host.docker.internal:11434",
            "model_tokens": 8192,
        },
        "embeddings": {
            "model": "ollama/nomic-embed-text",
            "base_url": "http://host.docker.internal:11434",
        },
        "verbose": False,
        "headless": True,
    }


@tool("web_search", parse_docstring=True)
def web_search_tool(query: str) -> str:
    """Search the web.

    Args:
        query: The query to search for.
    """
    try:
        from scrapegraphai.graphs import SearchGraph

        config = get_app_config().get_tool_config("web_search")
        model = "qwen3:14b-q4_K_M"
        max_results = 10

        if config is not None:
            model = config.model_extra.get("model", model) if config.model_extra else model
            max_results = config.model_extra.get("max_results", max_results) if config.model_extra else max_results

        graph_config = _get_ollama_config(model)

        graph = SearchGraph(
            prompt=f"Extract useful information about: {query}",
            config=graph_config,
        )

        result = asyncio.run(graph.run())

        if isinstance(result, dict):
            return json.dumps(result, indent=2, ensure_ascii=False)
        return str(result)

    except Exception as e:
        error_msg = str(e)
        if "404" in error_msg or "not found" in error_msg.lower():
            return f"Error: Model not found in Ollama. Please run 'ollama pull <model>' to install it, or update config.yaml to use an available model."
        return f"Error: {error_msg}"


@tool("web_fetch", parse_docstring=True)
def web_fetch_tool(url: str) -> str:
    """Fetch the contents of a web page at a given URL.
    Only fetch EXACT URLs that have been provided directly by the user or have been returned in results from the web_search and web_fetch tools.
    This tool can NOT access content that requires authentication, such as private Google Docs or pages behind login walls.
    Do NOT add www. to URLs that do NOT have them.
    URLs must include the schema: https://example.com is a valid URL while example.com is an invalid URL.

    Args:
        url: The URL to fetch the contents of.
    """
    try:
        from scrapegraphai.graphs import SmartScraperGraph

        config = get_app_config().get_tool_config("web_fetch")
        model = "gemma4:e4b"

        if config is not None:
            model = config.model_extra.get("model", model) if config.model_extra else model

        graph_config = _get_ollama_config(model)

        graph = SmartScraperGraph(
            prompt="Extract all useful information from this webpage",
            source=url,
            config=graph_config,
        )

        result = asyncio.run(graph.run())

        if isinstance(result, dict):
            return json.dumps(result, indent=2, ensure_ascii=False)
        return str(result)

    except Exception as e:
        error_msg = str(e)
        if "404" in error_msg or "not found" in error_msg.lower():
            return f"Error: Model not found in Ollama. Please run 'ollama pull <model>' to install it, or update config.yaml to use an available model."
        return f"Error: {error_msg}"