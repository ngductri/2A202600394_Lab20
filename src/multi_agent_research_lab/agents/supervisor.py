from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.services.llm_client import LLMClient
from multi_agent_research_lab.core.schemas import AgentResult, AgentName
from multi_agent_research_lab.observability.tracing import trace_span

class SupervisorAgent(BaseAgent):
    name = "supervisor"

    def run(self, state: ResearchState) -> ResearchState:
        with trace_span(f"agent:{self.name}") as span:
            llm = LLMClient()
            
            # Supervisor nhìn vào State để quyết định
            decision_prompt = (
                f"You are the Research Supervisor. Current Progress:\n"
                f"- Sources found: {len(state.sources)}\n"
                f"- Analysis done: {'Yes' if state.analysis_notes else 'No'}\n"
                f"- Report written: {'Yes' if state.final_answer else 'No'}\n"
                f"- Approved by Critic: {'Yes' if state.is_approved else 'No'}\n\n"
                "Based on this, who should work next? Options: RESEARCHER, ANALYST, WRITER, CRITIC, or FINISH.\n"
                "Output ONLY the name of the next agent."
            )
            
            response = llm.complete(
                system_prompt="You are an efficient manager. You coordinate a team of AI agents.",
                user_prompt=decision_prompt
            )
            
            # Lưu quyết định vào một field tạm thời (chúng ta sẽ dùng field này để điều hướng trong LangGraph)
            next_step = response.content.strip().upper()
            state.analysis_notes = f"SUPERVISOR DECISION: {next_step}\n" + (state.analysis_notes or "")
            
            # Ghi lại kết quả
            state.agent_results.append(AgentResult(
                agent=AgentName.SUPERVISOR,
                content=f"Decision: {next_step}",
                metadata={"next_step": next_step}
            ))
            
        state.trace.append(span)
        return state
