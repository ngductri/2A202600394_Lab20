from langgraph.graph import StateGraph, END
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.agents.researcher import ResearcherAgent
from multi_agent_research_lab.agents.analyst import AnalystAgent
from multi_agent_research_lab.agents.writer import WriterAgent
from multi_agent_research_lab.agents.critic import CriticAgent
from multi_agent_research_lab.agents.supervisor import SupervisorAgent
from multi_agent_research_lab.core.schemas import ResearchQuery

class MultiAgentWorkflow:
    def __init__(self):
        # Khởi tạo các agent
        self.researcher = ResearcherAgent()
        self.analyst = AnalystAgent()
        self.writer = WriterAgent()
        self.critic = CriticAgent()
        self.supervisor = SupervisorAgent()

    def build(self):
        workflow = StateGraph(ResearchState)

        # 1. Thêm các Node
        workflow.add_node("supervisor_node", self.supervisor.run)
        workflow.add_node("researcher_node", self.researcher.run)
        workflow.add_node("analyst_node", self.analyst.run)
        workflow.add_node("writer_node", self.writer.run)
        workflow.add_node("critic_node", self.critic.run)

        # 2. Hàm Router của Sếp (Supervisor)
        def supervisor_router(state: ResearchState):
            # Lấy quyết định mới nhất của Sếp từ agent_results
            last_result = state.agent_results[-1]
            decision = last_result.metadata.get("next_step", "FINISH")
            
            if "RESEARCHER" in decision: return "to_researcher"
            if "ANALYST" in decision: return "to_analyst"
            if "WRITER" in decision: return "to_writer"
            if "CRITIC" in decision: return "to_critic"
            return "end"

        # 3. Thiết lập luồng đi
        workflow.set_entry_point("supervisor_node") # Luôn bắt đầu bằng việc hỏi Sếp

        # Sếp điều hướng đi các nơi
        workflow.add_conditional_edges(
            "supervisor_node",
            supervisor_router,
            {
                "to_researcher": "researcher_node",
                "to_analyst": "analyst_node",
                "to_writer": "writer_node",
                "to_critic": "critic_node",
                "end": END
            }
        )

        # Mọi Agent làm xong đều phải quay lại hỏi Sếp tiếp theo làm gì
        workflow.add_edge("researcher_node", "supervisor_node")
        workflow.add_edge("analyst_node", "supervisor_node")
        workflow.add_edge("writer_node", "supervisor_node")
        workflow.add_edge("critic_node", "supervisor_node")

        return workflow.compile()


    def run(self, state: ResearchState) -> ResearchState:
        """Chạy toàn bộ quy trình."""
        app = self.build()
        
        # Chạy đồ thị với input state ban đầu
        # LangGraph trả về dict, chúng ta cần ép kiểu lại về ResearchState
        final_output = app.invoke(state)
        
        # Nếu output là dict, Pydantic sẽ tự chuyển về ResearchState
        return ResearchState(**final_output)

if __name__ == "__main__":
    # Tạo state ban đầu
    state = ResearchState(request=ResearchQuery(query="What is the capital of Vietnam?"))
    
    # Khởi tạo và chạy workflow
    workflow = MultiAgentWorkflow()
    result = workflow.run(state)
    
    # In kết quả cuối cùng
    print("\n--- FINAL REPORT ---")
    print(result.final_answer)
