from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.services.llm_client import LLMClient
from multi_agent_research_lab.core.schemas import ResearchQuery, AgentResult, AgentName
from multi_agent_research_lab.observability.tracing import trace_span

class AnalystAgent(BaseAgent):
    name = "analyst"

    def run(self, state: ResearchState) -> ResearchState:
        with trace_span(f"agent:{self.name}") as span:
            # Nếu chưa có ghi chú nghiên cứu, báo lỗi hoặc bỏ qua
            if not state.research_notes:
                state.analysis_notes = "No research notes available to analyze."
                return state

            llm = LLMClient()
            
            # Prompt phân tích chuyên sâu
            analysis_prompt = (
                f"You are a senior Analyst. Below are the research notes collected for the query: '{state.request.query}'.\n\n"
                f"RESEARCH NOTES:\n{state.research_notes}\n\n"
                "Your task:\n"
                "1. Extract 3-5 key insights.\n"
                "2. Identify any contradictions or gaps in the information.\n"
                "3. Provide a structured summary that will help a writer create a final report."
            )
            
            response = llm.complete(
                system_prompt="You are a meticulous analyst. Your goal is to turn raw data into actionable insights.",
                user_prompt=analysis_prompt
            )
            
            # Lưu kết quả vào state
            state.analysis_notes = response.content

            # Ghi lại kết quả
            state.agent_results.append(AgentResult(
                agent=AgentName.ANALYST,
                content="Analyzed research notes.",
                metadata={}
            ))
            
        state.trace.append(span)
        return state

if __name__ == "__main__":
    analyst = AnalystAgent()
    # 1. Khởi tạo state
    state = ResearchState(request=ResearchQuery(query="What is the capital of Vietnam?"))
    
    # 2. Giả lập dữ liệu mà Researcher đáng lẽ sẽ tìm được
    state.research_notes = (
        "Source: Wikipedia - Hanoi is the capital of Vietnam. It has a history of over 1000 years.\n"
        "Source: Travel Guide - Hanoi is famous for the Old Quarter and Hoan Kiem Lake. "
        "It is the political center while Ho Chi Minh City is the economic center."
    )
    
    # 3. Chạy Analyst
    state = analyst.run(state)
    
    # 4. In kết quả phân tích
    print("--- ANALYSIS RESULTS ---")
    print(state.analysis_notes)

