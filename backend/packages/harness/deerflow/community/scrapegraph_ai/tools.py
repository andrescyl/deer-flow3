import json
import os
from typing import Any, Dict, List

from langchain.tools import tool
from scrapegraphai.graphs import (
    SmartScraperGraph,
    DepthSearchGraph,
    SearchGraph,
)

from deerflow.config import get_app_config


def _get_tool_extra_config(tool_name: str) -> Dict[str, Any]:
    """
    Helper to read extra config for a tool from config.yaml via DeerFlow app config.

    Devuelve dict(tool_config.model_extra) o {} si no hay configuración.
    """
    cfg = get_app_config().get_tool_config(tool_name)
    if cfg is None or getattr(cfg, "model_extra", None) is None:
        return {}
    return dict(cfg.model_extra)


def _build_llm_config(extra: Dict[str, Any]) -> Dict[str, Any]:
    """
    Construye la sección 'llm' de Scrapegraph a partir de extra config y variables de entorno.
    """
    llm = extra.get("llm", {})

    # API key
    if "api_key" not in llm:
        api_key = (
            os.getenv("OPENAI_API_KEY")
            or os.getenv("SCRAPEGRAPH_OPENAI_API_KEY")
        )
        if api_key:
            llm["api_key"] = api_key

    # Modelo
    if "model" not in llm:
        llm["model"] = extra.get("model", "ollama/qwen3.5:9b-q4_K_M")

    # Tokens opcionales
    if "model_tokens" in extra and "model_tokens" not in llm:
        llm["model_tokens"] = extra["model_tokens"]

    return llm


@tool("web_search", parse_docstring=True)
def web_search_tool(
    query: str,
    max_results: int = 10,
) -> str:
    """
    Search the web for information using Scrapegraph-ai's SearchGraph.

    Use this tool to find current information, news, articles, and facts from
    the internet. It will search the web, scrape the top results, and generate
    a synthesized answer.

    Args:
        query: Search keywords describing what you want to find. Be specific for better results.
        max_results: Maximum number of results to consider. Default is 5.

    Returns:
        JSON string with the following structure (compatible with DeerFlow expectations):

        {
          "query": "<original query>",
          "total_results": <int>,
          "results": [
            {
              "title": "<string or empty>",
              "url": "<string or empty>",
              "content": "<short snippet or empty>"
            },
            ...
          ],
          "answer": "<synthesized answer text from SearchGraph>"
        }
    """
    try:
        extra = _get_tool_extra_config("web_search")

        # Permitir override de max_results desde config.yaml
        if "max_results" in extra:
            try:
                max_results = int(extra.get("max_results", max_results))
            except (TypeError, ValueError):
                pass

        llm_cfg = _build_llm_config(extra)

        graph_config: Dict[str, Any] = {
            "llm": llm_cfg,
            "max_results": max_results,
            "verbose": extra.get("verbose", False),
        }

        # Opcionales: search_engine, serper_api_key, storage_state, loader_kwargs, etc.
        if "search_engine" in extra:
            graph_config["search_engine"] = extra["search_engine"]
        if "serper_api_key" in extra:
            graph_config["serper_api_key"] = extra["serper_api_key"]
        if "storage_state" in extra:
            graph_config["storage_state"] = extra["storage_state"]
        if "loader_kwargs" in extra:
            graph_config["loader_kwargs"] = extra["loader_kwargs"]

        graph = SearchGraph(
            prompt=query,
            config=graph_config,
        )

        # answer es un str
        answer: str = graph.run()
        urls: List[str] = graph.get_considered_urls()

        # Para compatibilidad con DeerFlow, devolvemos una estructura con results[].
        results = [
            {
                "title": "",
                "url": url,
                "content": "",
            }
            for url in urls
        ]

        payload = {
            "query": query,
            "total_results": len(results),
            "results": results,
            "answer": answer,
        }

        return json.dumps(payload, indent=2, ensure_ascii=False)[:4096]
    except Exception as e:
        error_payload = {"error": str(e), "query": query}
        return json.dumps(error_payload, ensure_ascii=False)


@tool("web_fetch", parse_docstring=True)
def web_fetch_tool(
    url: str,
    prompt: str = "Extract the main article content and key structured fields from this page.",
) -> str:
    """
    Fetch the contents of a web page at a given URL using Scrapegraph-ai's SmartScraperGraph.

    Only fetch EXACT URLs that have been provided directly by the user or have been
    returned in results from the web_search and web_fetch tools. This tool can NOT
    access content that requires authentication, such as private Google Docs or
    pages behind login walls. Do NOT add www. to URLs that do NOT have them.
    URLs must include the schema: https://example.com is a valid URL while example.com is invalid.

    Args:
        url: The URL to fetch the contents of.
        prompt: Optional natural language instruction describing what to extract.

    Returns:
        JSON string with the following structure:

        {
          "url": "<requested url>",
          "prompt": "<prompt used>",
          "data": { ... SmartScraperGraph output ... }
        }
    """
    try:
        extra = _get_tool_extra_config("web_fetch")
        llm_cfg = _build_llm_config(extra)

        graph_config: Dict[str, Any] = {
            "llm": llm_cfg,
            "verbose": extra.get("verbose", False),
            "headless": extra.get("headless", True),
        }

        # Passthrough de otros flags útiles de Scrapegraph si se configuran
        for key in ("loader_kwargs", "browser_base", "storage_state"):
            if key in extra:
                graph_config[key] = extra[key]

        graph = SmartScraperGraph(
            prompt=prompt,
            source=url,
            config=graph_config,
        )

        result = graph.run()  # típicamente dict o lista de dicts

        payload = {
            "url": url,
            "prompt": prompt,
            "data": result,
        }

        text = json.dumps(payload, indent=2, ensure_ascii=False)
        return text[:4096]
    except Exception as e:
        error_payload = {"error": str(e), "url": url}
        return json.dumps(error_payload, ensure_ascii=False)


@tool("web_crawl", parse_docstring=True)
def web_crawl_tool(
    url: str,
    prompt: str,
    depth: int = 1,
    only_inside_links: bool = True,
) -> str:
    """
    Crawl a website starting from a given URL using Scrapegraph-ai's DepthSearchGraph
    and answer the given prompt based on multi-page content.

    Args:
        url: Root URL to start crawling from.
        prompt: Research question or extraction instruction.
        depth: Link depth to follow from the root URL (>=1).
        only_inside_links: If True, only follow links inside the same domain.

    Returns:
        A plain text answer synthesized from the crawled pages (truncated to 4096 chars).
    """
    try:
        extra = _get_tool_extra_config("web_crawl")
        llm_cfg = _build_llm_config(extra)

        effective_depth = extra.get("depth", depth)
        try:
            effective_depth = int(effective_depth)
        except (TypeError, ValueError):
            effective_depth = depth

        graph_config: Dict[str, Any] = {
            "llm": llm_cfg,
            "verbose": extra.get("verbose", False),
            "depth": effective_depth,
            "only_inside_links": extra.get(
                "only_inside_links",
                only_inside_links,
            ),
        }

        # Passthrough opcional de más parámetros
        for key in ("loader_kwargs", "browser_base", "storage_state", "force", "cut"):
            if key in extra:
                graph_config[key] = extra[key]

        graph = DepthSearchGraph(
            prompt=prompt,
            source=url,
            config=graph_config,
        )

        answer = graph.run()
        if not isinstance(answer, str):
            answer = str(answer)

        return answer[:4096]
    except Exception as e:
        return f"Error: {str(e)}"



# De aquí para abajo es lo creado con opencode, no funciona.

# import json
# import os
# import asyncio
# from concurrent.futures import ThreadPoolExecutor
# from functools import partial

# from langchain.tools import tool

# from deerflow.config import get_app_config

# playwright_browser_path = os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
# if not playwright_browser_path:
#     playwright_browser_path = os.path.join(os.path.expanduser("~"), ".cache", "ms-playwright")
#     os.environ["PLAYWRIGHT_BROWSERS_PATH"] = playwright_browser_path

# _executor = ThreadPoolExecutor(max_workers=2)


# def _get_ollama_config(model_name: str) -> dict:
#     """Get Ollama configuration for ScrapeGraphAI.
    
#     Uses DuckDuckGo's auto-embeddings (no separate embeddings config needed).
#     ScrapeGraphAI v1.76+ can auto-generate embeddings when not provided.
#     """
#     if not model_name.startswith("ollama/"):
#         model_name = f"ollama/{model_name}"
    
#     from langchain_ollama import ChatOllama
    
#     # ScrapeGraphAI v1.76+ needs LangChain model instances
#     llm_model = ChatOllama(
#         model=model_name,
#         base_url="http://host.docker.internal:11434",
#         model_tokens=8192,
#     )
    
#     # Omit embeddings - DuckDuckGo provides auto-generated embeddings
#     config = {
#         "llm": llm_model,
#         "headless": True,
#     }
    
#     return config


# def _run_search_graph(query: str, model: str) -> str:
#     """Run search graph in a thread to avoid event loop conflicts."""
#     from scrapegraphai.graphs import SearchGraph

#     graph_config = _get_ollama_config(model)
#     graph = SearchGraph(
#         prompt=f"Extract useful information about: {query}",
#         config=graph_config,
#     )

#     loop = asyncio.new_event_loop()
#     try:
#         result = loop.run_until_complete(graph.run())
#     finally:
#         loop.close()

#     if isinstance(result, dict):
#         return json.dumps(result, indent=2, ensure_ascii=False)
#     return str(result)


# def _run_smart_scraper(url: str, model: str) -> str:
#     """Run smart scraper in a thread to avoid event loop conflicts."""
#     from scrapegraphai.graphs import SmartScraperGraph

#     graph_config = _get_ollama_config(model)
#     graph = SmartScraperGraph(
#         prompt="Extract all useful information from this webpage",
#         source=url,
#         config=graph_config,
#     )

#     loop = asyncio.new_event_loop()
#     try:
#         result = loop.run_until_complete(graph.run())
#     finally:
#         loop.close()

#     if isinstance(result, dict):
#         return json.dumps(result, indent=2, ensure_ascii=False)
#     return str(result)


# @tool("web_search", parse_docstring=True)
# def web_search_tool(query: str) -> str:
#     """Search the web.

#     Args:
#         query: The query to search for.
#     """
#     try:
#         config = get_app_config().get_tool_config("web_search")
#         model = "qwen3.5:9b-q4_K_M"
#         max_results = 10

#         if config is not None:
#             model = config.model_extra.get("model", model) if config.model_extra else model
#             max_results = config.model_extra.get("max_results", max_results) if config.model_extra else max_results

#         run_func = partial(_run_search_graph, query, model)
#         result = _executor.submit(run_func).result(timeout=120)

#         return result

#     except Exception as e:
#         error_msg = str(e)
#         if "404" in error_msg or "not found" in error_msg.lower():
#             return f"Error: Model not found in Ollama. Please run 'ollama pull <model>' to install it, or update config.yaml to use an available model."
#         if "timeout" in error_msg.lower():
#             return f"Error: Search timed out. Try a simpler query or check Ollama is running."
#         return f"Error: {error_msg}"


# @tool("web_fetch", parse_docstring=True)
# def web_fetch_tool(url: str) -> str:
#     """Fetch the contents of a web page at a given URL.
#     Only fetch EXACT URLs that have been provided directly by the user or have been returned in results from the web_search and web_fetch tools.
#     This tool can NOT access content that requires authentication, such as private Google Docs or pages behind login walls.
#     Do NOT add www. to URLs that do NOT have them.
#     URLs must include the schema: https://example.com is a valid URL while example.com is an invalid URL.

#     Args:
#         url: The URL to fetch the contents of.
#     """
#     try:
#         config = get_app_config().get_tool_config("web_fetch")
#         model = "qwen3.5:9b-q4_K_M"

#         if config is not None:
#             model = config.model_extra.get("model", model) if config.model_extra else model

#         run_func = partial(_run_smart_scraper, url, model)
#         result = _executor.submit(run_func).result(timeout=120)

#         return result

#     except Exception as e:
#         error_msg = str(e)
#         if "404" in error_msg or "not found" in error_msg.lower():
#             return f"Error: Model not found in Ollama. Please run 'ollama pull <model>' to install it, or update config.yaml to use an available model."
#         if "timeout" in error_msg.lower():
#             return f"Error: Fetch timed out. The page may be too large or slow to respond."
#         return f"Error: {error_msg}"