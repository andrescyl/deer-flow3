import json
import os
import asyncio
from concurrent.futures import ThreadPoolExecutor
from functools import partial

from langchain.tools import tool

from deerflow.config import get_app_config

playwright_browser_path = os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
if not playwright_browser_path:
    playwright_browser_path = os.path.join(os.path.expanduser("~"), ".cache", "ms-playwright")
    os.environ["PLAYWRIGHT_BROWSERS_PATH"] = playwright_browser_path

_executor = ThreadPoolExecutor(max_workers=2)


def _get_ollama_config(model_name: str) -> dict:
    """Get Ollama configuration for ScrapeGraphAI.
    
    Uses DuckDuckGo's auto-embeddings (no separate embeddings config needed).
    ScrapeGraphAI v1.76+ can auto-generate embeddings when not provided.
    """
    if not model_name.startswith("ollama/"):
        model_name = f"ollama/{model_name}"
    
    from langchain_ollama import ChatOllama
    
    # ScrapeGraphAI v1.76+ needs LangChain model instances
    llm_model = ChatOllama(
        model=model_name,
        base_url="http://host.docker.internal:11434",
        model_tokens=8192,
    )
    
    # Omit embeddings - DuckDuckGo provides auto-generated embeddings
    config = {
        "llm": llm_model,
        "headless": True,
    }
    
    return config


def _run_search_graph(query: str, model: str) -> str:
    """Run search graph in a thread to avoid event loop conflicts."""
    from scrapegraphai.graphs import SearchGraph

    graph_config = _get_ollama_config(model)
    graph = SearchGraph(
        prompt=f"Extract useful information about: {query}",
        config=graph_config,
    )

    loop = asyncio.new_event_loop()
    try:
        result = loop.run_until_complete(graph.run())
    finally:
        loop.close()

    if isinstance(result, dict):
        return json.dumps(result, indent=2, ensure_ascii=False)
    return str(result)


def _run_smart_scraper(url: str, model: str) -> str:
    """Run smart scraper in a thread to avoid event loop conflicts."""
    from scrapegraphai.graphs import SmartScraperGraph

    graph_config = _get_ollama_config(model)
    graph = SmartScraperGraph(
        prompt="Extract all useful information from this webpage",
        source=url,
        config=graph_config,
    )

    loop = asyncio.new_event_loop()
    try:
        result = loop.run_until_complete(graph.run())
    finally:
        loop.close()

    if isinstance(result, dict):
        return json.dumps(result, indent=2, ensure_ascii=False)
    return str(result)


@tool("web_search", parse_docstring=True)
def web_search_tool(query: str) -> str:
    """Search the web.

    Args:
        query: The query to search for.
    """
    try:
        config = get_app_config().get_tool_config("web_search")
        model = "qwen3.5:9b-q4_K_M"
        max_results = 10

        if config is not None:
            model = config.model_extra.get("model", model) if config.model_extra else model
            max_results = config.model_extra.get("max_results", max_results) if config.model_extra else max_results

        run_func = partial(_run_search_graph, query, model)
        result = _executor.submit(run_func).result(timeout=120)

        return result

    except Exception as e:
        error_msg = str(e)
        if "404" in error_msg or "not found" in error_msg.lower():
            return f"Error: Model not found in Ollama. Please run 'ollama pull <model>' to install it, or update config.yaml to use an available model."
        if "timeout" in error_msg.lower():
            return f"Error: Search timed out. Try a simpler query or check Ollama is running."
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
        config = get_app_config().get_tool_config("web_fetch")
        model = "qwen3.5:9b-q4_K_M"

        if config is not None:
            model = config.model_extra.get("model", model) if config.model_extra else model

        run_func = partial(_run_smart_scraper, url, model)
        result = _executor.submit(run_func).result(timeout=120)

        return result

    except Exception as e:
        error_msg = str(e)
        if "404" in error_msg or "not found" in error_msg.lower():
            return f"Error: Model not found in Ollama. Please run 'ollama pull <model>' to install it, or update config.yaml to use an available model."
        if "timeout" in error_msg.lower():
            return f"Error: Fetch timed out. The page may be too large or slow to respond."
        return f"Error: {error_msg}"