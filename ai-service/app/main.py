import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import chromadb
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
app = FastAPI(title="AI健康助手微服务")

app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)

client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection("health_kb")

def load_knowledge():
    if collection.count() > 0:
        return
    docs, ids = [], []
    kb_dir = os.path.join(os.path.dirname(__file__), "..", "knowledge")
    for fname in os.listdir(kb_dir):
        with open(os.path.join(kb_dir, fname), encoding="utf-8") as f:
            for i, para in enumerate(f.read().split("\n\n")):
                para = para.strip()
                if para:
                    ids.append(f"{fname}-{i}")
                    docs.append(para)
    collection.add(documents=docs, ids=ids)

load_knowledge()

_api_key = os.getenv("LLM_API_KEY") or "sk-placeholder"
llm = OpenAI(
    api_key=_api_key,
    base_url=os.getenv("LLM_BASE_URL") or "https://api.deepseek.com/v1",
)

class ChatRequest(BaseModel):
    question: str
    history: list[dict] = []

@app.get("/health")
def health():
    return {"status": "ok", "kb_count": collection.count()}

@app.post("/chat")
def chat(req: ChatRequest):
    res = collection.query(query_texts=[req.question], n_results=3)
    context = "\n".join(res["documents"][0]) if res["documents"] else ""

    # 没有配置真实 key 时，用模拟回答先跑通链路
    api_key = os.getenv("LLM_API_KEY", "")
    if not api_key or api_key == "sk-placeholder":
        return {
            "answer": f"【模拟回答】根据知识库：{context[:200]}……建议咨询医生。",
            "sources": res["documents"][0] if res["documents"] else [],
        }

    system = (
        "你是社区养老健康助手，只做健康科普与咨询辅助，不做临床诊断。"
        "请严格依据以下知识库内容回答，知识库没有的内容明确说“建议咨询医生”，"
        "遇到胸痛、呼吸困难、意识模糊等危急症状，必须提示立即就医或拨打120。"
        "回答要通俗、简短、适合老年人阅读。\n知识库：\n" + context
    )
    messages = [{"role": "system", "content": system}] + req.history + [
        {"role": "user", "content": req.question}
    ]
    resp = llm.chat.completions.create(
        model=os.getenv("LLM_MODEL", "deepseek-chat"),
        messages=messages, temperature=0.3,
    )
    return {"answer": resp.choices[0].message.content, "sources": res["documents"][0] if res["documents"] else []}