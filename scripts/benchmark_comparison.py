import time
import os
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.core.schemas import ResearchQuery
from multi_agent_research_lab.services.llm_client import LLMClient
from multi_agent_research_lab.graph.workflow import MultiAgentWorkflow

console = Console()

def evaluate_report(report_content: str, source_count: int):
    """Sử dụng AI để chấm điểm báo cáo một cách khách quan."""
    llm = LLMClient()
    eval_prompt = (
        f"Rate the following report on a scale of 1-10 for 'Factuality' and 'Depth'.\n"
        f"Source Count: {source_count}\n"
        f"REPORT: {report_content[:1000]}...\n\n"
        "Output ONLY in this format: Score: [X]/10, Reason: [Short reason]"
    )
    response = llm.complete(system_prompt="You are an unbiased judge.", user_prompt=eval_prompt)
    return response.content

def run_single_agent(query: str):
    start_time = time.perf_counter()
    llm = LLMClient()
    response = llm.complete(
        system_prompt="You are a helpful assistant.",
        user_prompt=f"Write a comprehensive report about: {query}"
    )
    duration = time.perf_counter() - start_time
    score = evaluate_report(response.content, 0)
    return {
        "content": response.content,
        "time": duration,
        "sources": 0,
        "score": score
    }

def run_basic_multi_agent(query: str):
    from multi_agent_research_lab.agents.researcher import ResearcherAgent
    from multi_agent_research_lab.agents.analyst import AnalystAgent
    from multi_agent_research_lab.agents.writer import WriterAgent
    
    start_time = time.perf_counter()
    state = ResearchState(request=ResearchQuery(query=query))
    
    state = ResearcherAgent().run(state)
    state = AnalystAgent().run(state)
    state = WriterAgent().run(state)
    
    duration = time.perf_counter() - start_time
    score = evaluate_report(state.final_answer, len(state.sources))
    return {
        "content": state.final_answer,
        "time": duration,
        "sources": len(state.sources),
        "score": score
    }

def run_reflection_multi_agent(query: str):
    start_time = time.perf_counter()
    state = ResearchState(request=ResearchQuery(query=query))
    workflow = MultiAgentWorkflow()
    result = workflow.run(state)
    duration = time.perf_counter() - start_time
    score = evaluate_report(result.final_answer, len(result.sources))
    return {
        "content": result.final_answer,
        "time": duration,
        "sources": len(result.sources),
        "score": score,
        "iterations": len([r for r in result.agent_results if r.agent == "critic"])
    }

def main():
    query = "Tình hình phát triển chip bán dẫn tại Việt Nam năm 2024-2025"
    
    console.print(Panel(f"[bold blue]SIÊU BENCHMARK CÓ ĐỐI CHỨNG[/bold blue]\nQuery: {query}", expand=False))
    
    res_single = run_single_agent(query)
    res_basic = run_basic_multi_agent(query)
    res_refl = run_reflection_multi_agent(query)
    
    table = Table(title="Kết Quả Đối Chứng Thực Tế")
    table.add_column("Tiêu chí", style="cyan")
    table.add_column("Single Agent", style="magenta")
    table.add_column("Basic Multi", style="blue")
    table.add_column("Reflection Multi", style="green")
    
    table.add_row("Thời gian", f"{res_single['time']:.1f}s", f"{res_basic['time']:.1f}s", f"{res_refl['time']:.1f}s")
    table.add_row("Số nguồn dẫn (Evidence)", str(res_single['sources']), str(res_basic['sources']), str(res_refl['sources']))
    table.add_row("AI Chấm điểm (Bằng chứng)", res_single['score'], res_basic['score'], res_refl['score'])
    table.add_row("Số vòng kiểm duyệt", "0", "0", str(res_refl['iterations']))
    
    console.print(table)

if __name__ == "__main__":
    main()
