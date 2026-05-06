"""Researcher agent skeleton."""
import time
from langchain_core.language_models import LLM
from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.errors import StudentTodoError
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.services.llm_client import LLMClient
from multi_agent_research_lab.services.search_client import SearchClient
from multi_agent_research_lab.core.schemas import ResearchQuery, AgentResult, AgentName
from multi_agent_research_lab.observability.tracing import trace_span
from concurrent.futures import ThreadPoolExecutor # Thêm đa luồng
import logging # Thêm ở đầu file
logger = logging.getLogger(__name__)

class ResearcherAgent(BaseAgent):
    """Collects sources and creates concise research notes."""

    name = "researcher"

    def run(self, state: ResearchState) -> ResearchState:
        with trace_span(f"agent:{self.name}") as span:
            logger.info(f"Researcher starting work on query: {state.request.query}")
            llm = LLMClient()
            search = SearchClient()
            
            # --- PHASE 1: GENERATE QUERIES ---
            query_gen_prompt = (
                f"Based on the user query: '{state.request.query}', generate exactly 3 short search queries. "
                "Output ONLY the queries, separated by commas."
            )
            response = llm.complete(system_prompt="Query generator.", user_prompt=query_gen_prompt)
            search_queries = [q.strip() for q in response.content.split(",") if q.strip()]

            # --- PHASE 2: PARALLEL SEARCH (Nâng cấp Tốc độ) ---
            logger.info(f"Running parallel search for {len(search_queries)} queries...")
            all_results = []
            with ThreadPoolExecutor(max_workers=3) as executor:
                # Chạy song song các lệnh search
                futures = [executor.submit(search.search, q, max_results=2) for q in search_queries]
                for future in futures:
                    all_results.extend(future.result())

            state.sources = all_results
            state.research_notes = "\n\n".join([f"Source: {r.title}\n{r.snippet}" for r in all_results])

            # --- PHASE 3: DEEP REFLECTION (Nâng cấp Trí tuệ) ---
            reflection_prompt = (
                f"Look at the research notes gathered for: '{state.request.query}'.\n"
                f"NOTES: {state.research_notes}\n\n"
                "Is this information sufficient to write a high-quality report? "
                "If YES, start with 'YES'. If NO, list what is missing."
            )
            reflection = llm.complete(system_prompt="You are a self-critical researcher.", user_prompt=reflection_prompt)
            
            logger.info(f"Researcher Reflection: {reflection.content[:100]}...")
            
            # Ghi lại kết quả
            state.agent_results.append(AgentResult(
                agent=AgentName.RESEARCHER,
                content=f"Reflection: {reflection.content}. Found {len(all_results)} sources.",
                metadata={"reflection": reflection.content}
            ))
            
        state.trace.append(span)
        return state


if __name__ == "__main__":
    researcher = ResearcherAgent()
    state = ResearchState(request=ResearchQuery(query="What is the capital of Vietnam?"))
    state = researcher.run(state)
    print(state.sources)
    print(state.research_notes)