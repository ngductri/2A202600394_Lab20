import time
from multi_agent_research_lab.core.schemas import BenchmarkMetrics
from multi_agent_research_lab.graph.workflow import MultiAgentWorkflow
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.core.schemas import ResearchQuery

class Benchmarker:
    """Module chuyên dụng để đo lường hiệu năng của hệ thống Multi-Agent."""
    
    def run_full_benchmark(self, query: str) -> BenchmarkMetrics:
        """Chạy một lượt nghiên cứu đầy đủ và trả về các chỉ số đo lường."""
        start_time = time.perf_counter()
        
        state = ResearchState(request=ResearchQuery(query=query))
        workflow = MultiAgentWorkflow()
        result = workflow.run(state)
        
        duration = time.perf_counter() - start_time
        
        # Tính toán chi phí ước tính (giả sử)
        estimated_cost = len(result.agent_results) * 0.001 
        
        return BenchmarkMetrics(
            run_name=f"Research: {query[:30]}",
            latency_seconds=duration,
            estimated_cost_usd=estimated_cost,
            quality_score=8.5, # Có thể tích hợp LLM Evaluator vào đây
            notes=f"Processed {len(result.sources)} sources."
        )
