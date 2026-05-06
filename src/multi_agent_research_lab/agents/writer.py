from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.services.llm_client import LLMClient
from multi_agent_research_lab.core.schemas import ResearchQuery, AgentResult, AgentName
from multi_agent_research_lab.observability.tracing import trace_span

class WriterAgent(BaseAgent):
    name = "writer"

    def run(self, state: ResearchState) -> ResearchState:
        with trace_span(f"agent:{self.name}") as span:
            # Kiểm tra nếu chưa có phân tích thì không viết được
            if not state.analysis_notes:
                state.final_answer = "I don't have enough analysis to write the report."
                return state

            llm = LLMClient()
            
            # Prompt cho Writer
            writer_prompt = (
                f"You are a professional Technical Writer. Based on the following analysis, "
                f"write a final, polished report for the user query: '{state.request.query}'.\n\n"
                f"ANALYSIS NOTES:\n{state.analysis_notes}\n\n"
                "Requirements:\n"
                "1. Use a professional and engaging tone.\n"
                "2. Organize with clear headings.\n"
                "3. Include a summary/conclusion.\n"
                "4. If sources are available, mention them naturally."
            )
            
            response = llm.complete(
                system_prompt="You are an expert writer who specializes in clear and concise reports.",
                user_prompt=writer_prompt
            )
            
            # ĐÂY LÀ KẾT QUẢ CUỐI CÙNG
            state.final_answer = response.content

            # Ghi lại kết quả
            state.agent_results.append(AgentResult(
                agent=AgentName.WRITER,
                content="Generated final report.",
                metadata={}
            ))
            
        state.trace.append(span)
        return state


if __name__ == "__main__":
    writer = WriterAgent()
    state = ResearchState(request=ResearchQuery(query="What is the capital of Vietnam?"))
    state.analysis_notes = (
        "Source: Wikipedia - Hanoi is the capital of Vietnam. It has a history of over 1000 years.\n"
        "Source: Travel Guide - Hanoi is famous for the Old Quarter and Hoan Kiem Lake. "
        "It is the political center while Ho Chi Minh City is the economic center."
    )
    state = writer.run(state)
    print(state.final_answer)
    