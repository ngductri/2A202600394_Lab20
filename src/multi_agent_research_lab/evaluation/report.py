from pathlib import Path
from multi_agent_research_lab.core.state import ResearchState

class ReportGenerator:
    """Hỗ trợ xuất báo cáo nghiên cứu ra các định dạng khác nhau."""
    
    def __init__(self, output_dir: str = "reports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_markdown(self, state: ResearchState, filename: str = "final_report.md") -> Path:
        """Xuất báo cáo cuối cùng ra file Markdown."""
        output_path = self.output_dir / filename
        
        content = [
            f"# Báo cáo nghiên cứu: {state.request.query}",
            "\n## 1. Kết quả cuối cùng",
            state.final_answer or "Chưa có kết quả.",
            "\n## 2. Nguồn tham khảo",
        ]
        
        for source in state.sources:
            content.append(f"- [{source.title}]({source.url}): {source.snippet[:100]}...")
            
        content.append("\n## 3. Nhật ký Agent")
        for res in state.agent_results:
            content.append(f"- **{res.agent.upper()}**: {res.content}")
            
        output_path.write_text("\n".join(content), encoding="utf-8")
        return output_path
