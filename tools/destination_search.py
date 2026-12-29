from typing import Any
import json

from crewai.tools import BaseTool
from pydantic import BaseModel
from tavily import TavilyClient


def search_destination(destination: str, intent: str, api_key: str) -> dict:
    if not api_key:
        return {"error": "Live destination search is not configured."}
    try:
        res = TavilyClient(api_key=api_key).search(
            query=f"{intent} in {destination} travel guide"[:380], max_results=5,
            search_depth="basic", timeout=20)
    except Exception:  # never echo provider errors: they may contain request details
        return {"error": "Live destination search is temporarily unavailable."}
    hits = [{"title": h.get("title", "Source"), "summary": h.get("content", "")[:500], "url": h["url"]}
            for h in res.get("results", []) if str(h.get("url", "")).startswith("http")]
    return {"results": hits} if hits else {"error": "No search results found."}


class SearchInput(BaseModel):
    destination: str
    intent: str = "top attractions"


class DestinationSearchTool(BaseTool):
    name: str = "DestinationSearchTool"
    description: str = "Search the web for attractions, landmarks, restaurants and travel information."
    args_schema: type[BaseModel] = SearchInput
    store: Any  # Any keeps the same dict; a dict annotation would copy it
    api_key: str

    def _run(self, destination: str, intent: str = "top attractions") -> str:
        result = search_destination(destination, intent, self.api_key)
        self.store.setdefault("sources", []).extend(result.get("results", []))
        return json.dumps(result)
