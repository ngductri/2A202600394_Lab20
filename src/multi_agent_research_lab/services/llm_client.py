# """LLM client abstraction.

# Production note: agents should depend on this interface instead of importing an SDK directly.
# """

from dataclasses import dataclass

from multi_agent_research_lab.core.errors import StudentTodoError
from langchain_ollama import ChatOllama
import os
from ollama import Client


@dataclass(frozen=True)
class LLMResponse:
    content: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    cost_usd: float | None = None



# class LLMClient:
#     def __init__(self):
#         self.ollama_model = ChatOllama(
#             model="qwen3-vl:4b", # Hoặc model bạn đã pull về
#             temperature=0,
#             num_gpu=1
#         )
#         self.gemini_model = 


#     def complete(self, system_prompt: str, user_prompt: str) -> LLMResponse:
#         messages = [
#             ("system", system_prompt),
#             ("human", user_prompt),
#         ]
#         response = self.model.invoke(messages)
#         return LLMResponse(content=response.content)



# # client = Client(
# #     host="https://ollama.com",
# #     headers={'Authorization': 'Bearer ' + os.environ.get('OLLAMA_API_KEY')}
# # )

# # messages = [
# #   {
# #     'role': 'user',
# #     'content': 'Why is the sky blue?',
# #   },
# # ]

# # for part in client.chat('gpt-oss:120b', messages=messages, stream=True):
# #   print(part['message']['content'], end='', flush=True)


import os
from langchain_ollama import ChatOllama
from langchain_google_genai import ChatGoogleGenerativeAI
from multi_agent_research_lab.core.errors import StudentTodoError

# ... (giữ nguyên LLMResponse dataclass)

class LLMClient:
    def __init__(self):
        # Lấy cấu hình từ môi trường
        google_key = os.getenv("GOOGLE_API_KEY")
        
        if google_key:
            # Ưu tiên dùng Gemini nếu có Key (vì tốc độ nhanh hơn)
            self.model = ChatGoogleGenerativeAI(
                model="gemini-3-flash-preview",
                google_api_key=google_key,
                temperature=0
            )
            print("Using Gemini API for LLM.")
        else:
            # Ngược lại dùng Ollama
            self.model = ChatOllama(
                model="qwen3-vl:4b", 
                temperature=0,
                num_gpu=1
            )
            print("Using Ollama (local) for LLM.")

    def complete(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        messages = [
            ("system", system_prompt),
            ("human", user_prompt),
        ]
        response = self.model.invoke(messages)
        
        # KIỂM TRA VÀ CHUYỂN ĐỔI CONTENT
        content = response.content
        if isinstance(content, list):
            # Nếu là list, nối các phần text lại với nhau
            content = "".join([part if isinstance(part, str) else part.get("text", "") for part in content])
            
        return LLMResponse(content=content)




# if __name__ == "__main__":
#     llm_client = LLMClient()
#     response = llm_client.complete(
#         system_prompt="You are a helpful assistant.",
#         user_prompt="What is the capital of Vietnam?"
#     )
#     print(response)


