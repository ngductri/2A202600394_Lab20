"""Search client abstraction for ResearcherAgent."""

from multi_agent_research_lab.core.errors import StudentTodoError
from multi_agent_research_lab.core.schemas import SourceDocument


import os
from tavily import TavilyClient
from multi_agent_research_lab.core.schemas import SourceDocument
from dotenv import load_dotenv
load_dotenv() # Load API Key từ .env

class SearchClient:
    def __init__(self):
        # Lấy API Key từ .env
        api_key = os.getenv("TAVILY_API_KEY")
        self.client = TavilyClient(api_key=api_key) if api_key else None

    def search(self, query: str, max_results: int = 5) -> list[SourceDocument]:
        if not self.client:
            # Nếu không có API Key, trả về dữ liệu mẫu (Mock) để không bị lỗi code
            return [
                SourceDocument(
                    title="Mock Result for " + query,
                    url="https://example.com",
                    snippet="Đây là dữ liệu mẫu vì chưa cấu hình TAVILY_API_KEY."
                )
            ]

        # Thực hiện tìm kiếm thực tế
        response = self.client.search(query=query, max_results=max_results)
        
        results = []
        for res in response.get("results", []):
            results.append(
                SourceDocument(
                    title=res.get("title", "No Title"),
                    url=res.get("url"),
                    snippet=res.get("content", ""),
                    metadata={"score": res.get("score")}
                )
            )
        return results


if __name__ == "__main__":

    
    search_client = SearchClient()
    results = search_client.search("FastAPI", max_results=2)
    for result in results:
        print(f"\nTitle: {result.title}")
        print(f"URL: {result.url}")
        print(f"Snippet: {result.snippet[:100]}...")
