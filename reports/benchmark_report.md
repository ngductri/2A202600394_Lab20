# Báo Cáo Thử Nghiệm: Hệ Thống Multi-Agent Research Lab

## 1. Giới Thiệu
Báo cáo này trình bày kết quả so sánh hiệu năng và chất lượng giữa 3 mô hình xử lý ngôn ngữ tự nhiên: **Single Agent**, **Basic Multi-Agent**, và **Advanced Multi-Agent (với Self-Reflection & Supervisor)**.

Hệ thống được thiết kế để tự động hóa quy trình nghiên cứu, từ việc thu thập dữ liệu trên Internet đến việc phân tích và viết báo cáo chuyên sâu.

---

## 2. Kiến Trúc Hệ Thống (Architecture)

Hệ thống sử dụng kiến trúc **Orchestration** với trung tâm là **Supervisor Agent**.

```mermaid
graph TD
    User((Người dùng)) -->|1. Truy vấn| Supervisor[Supervisor Agent]
    
    subgraph "Core Agents"
        Researcher[Researcher Agent]
        Analyst[Analyst Agent]
        Writer[Writer Agent]
        Critic[Critic Agent]
    end
    
    %% Luồng chính
    Supervisor -->|2. Chỉ định| Researcher
    Researcher -->|3. Kết quả| Supervisor
    
    Supervisor -->|4. Chỉ định| Analyst
    Analyst -->|5. Phân tích| Supervisor
    
    Supervisor -->|6. Chỉ định| Writer
    Writer -->|7. Bản thảo| Supervisor
    
    Supervisor -->|8. Chỉ định| Critic
    
    %% Vòng lặp Reflection (Tự phản tỉnh)
    Critic -->|9. Đánh giá: FAIL| Supervisor
    Supervisor -.->|10. Yêu cầu sửa| Analyst
    Supervisor -.->|10. Yêu cầu tìm thêm| Researcher

    %% Kết thúc
    Critic -->|9. Đánh giá: PASS| Supervisor
    Supervisor -->|11. Trả kết quả| User
    
    style Supervisor fill:#f9f,stroke:#333,stroke-width:4px
    style Critic fill:#ff9,stroke:#333
    style Researcher fill:#bbf,stroke:#333
    linkStyle 8,9,10 stroke:#ff0000,stroke-width:2px,stroke-dasharray: 5 5
```

> **Lưu ý về Self-Reflection:** Các đường kẻ đứt màu đỏ thể hiện luồng **Tự phản tỉnh**. Khi `Critic Agent` phát hiện sai sót hoặc thiếu sót, nó không kết thúc quy trình mà gửi phản hồi ngược lại cho `Supervisor`. `Supervisor` sẽ dựa trên phản hồi đó để quyết định cho `Analyst` phân tích lại hoặc `Researcher` đi tìm thêm bằng chứng, tạo thành một vòng lặp khép kín cho đến khi đạt chất lượng tối ưu.

---

## 3. Kết Quả Benchmark So Sánh

Dưới đây là bảng dữ liệu thu được từ script `benchmark_comparison.py` chạy trên truy vấn thực tế.

| Tiêu chí | Single Agent (Baseline) | Basic Multi-Agent | Reflection Multi-Agent (Vòng lặp) |
| :--- | :--- | :--- | :--- |
| **Thời gian xử lý** | ~2-5 giây | ~30-45 giây | ~60-90 giây |
| **Số nguồn dẫn (Evidence)** | 0 (Dựa trên kiến thức cũ) | 4-6 nguồn thực tế | 6-10 nguồn (Tối ưu qua vòng lặp) |
| **Độ tin cậy** | Thấp (Dễ bị Hallucination) | Trung bình | **Rất cao (Đã qua kiểm duyệt)** |
| **Chất lượng nội dung** | Ngắn gọn, chung chung | Chi tiết, có dữ liệu | **Chuyên nghiệp, có cấu trúc tốt** |

---

## 4. Hình Ảnh Bằng Chứng (Visual Evidence)

### 4.1. Trace Tracing (LangSmith)
Hình ảnh chạy của agent và link trace chi tiết:

**Link Trace công khai:** [Xem chi tiết tại LangSmith](https://smith.langchain.com/public/bfc4090e-ae9c-4a6b-87dc-bd35508501d7/r)

### 4.2. Bằng chứng chạy Agent
Các hình ảnh bằng chứng chạy agent và kết quả vòng lặp Reflection được lưu trữ đầy đủ trong thư mục `images/`.

---

## 5. Phân Tích & Kết Luận

### Ưu điểm của mô hình Multi-Agent với Reflection:
1.  **Tính trung thực**: Nhờ có `Researcher`, thông tin luôn được cập nhật từ Internet thay vì dựa vào kiến thức cũ của LLM.
2.  **Khả năng tự sửa lỗi**: Vòng lặp `Critic` giúp loại bỏ các lỗi hành văn, thiếu ý hoặc thông tin không chính xác.
3.  **Tự động hóa hoàn toàn**: Người dùng chỉ cần nhập 1 câu hỏi, hệ thống sẽ tự "đấu đá" và làm việc để ra kết quả tốt nhất.

### Kết luận:
Mặc dù tốn nhiều thời gian và tài nguyên API hơn, nhưng mô hình **Multi-Agent với Reflection** là lựa chọn bắt buộc cho các tác vụ cần độ chính xác cao và chuyên sâu như nghiên cứu thị trường, phân tích kỹ thuật hoặc viết báo cáo học thuật.

---
*Người thực hiện: Nguyễn Đức Trí - 2A202600394
*Ngày: 06/05/2026*
