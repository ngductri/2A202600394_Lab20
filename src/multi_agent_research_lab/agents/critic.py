from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.services.llm_client import LLMClient
from multi_agent_research_lab.core.schemas import AgentResult, AgentName
from multi_agent_research_lab.observability.tracing import trace_span

class CriticAgent(BaseAgent):
    name = "critic"

    def run(self, state: ResearchState) -> ResearchState:
        with trace_span(f"agent:{self.name}") as span:
            llm = LLMClient()
            
            critic_prompt = (
                f"You are a Quality Assurance expert. Review the following AI report:\n\n"
                f"REPORT: {state.final_answer}\n\n"
                "Criteria:\n"
                "1. Is the report accurate and detailed?\n"
                "2. Does it answer the user's query directly?\n"
                "3. Are there any hallucinations or vague parts?\n\n"
                "Output your review in this format:\n"
                "Status: [PASS or FAIL]\n"
                "Feedback: [Your detailed feedback here]"
            )
            
            response = llm.complete(
                system_prompt="You are a strict critic. Only give PASS if the report is exceptional.",
                user_prompt=critic_prompt
            )
            
            # Lưu feedback vào analyst_notes (hoặc bạn có thể thêm field critic_feedback vào State)
            state.analysis_notes = response.content

            # 4. Kiểm tra chữ "FAIL"
            if "PASS" in response.content.upper():
                state.is_approved = True
            else:
                state.is_approved = False
            
            # Ghi lại kết quả
            state.agent_results.append(AgentResult(
                agent=AgentName.CRITIC,
                content=f"Critique finished. Result: {'PASS' if state.is_approved else 'FAIL'}",
                metadata={"approved": state.is_approved}
            ))
            
        state.trace.append(span)
        return state
