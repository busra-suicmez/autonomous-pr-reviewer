from typing import TypedDict, Optional
from langgraph.graph import StateGraph, START, END
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
from app.core.config import settings


class ReviewState(TypedDict, total=False):
    diff_content: Optional[str]
    diff: Optional[str]
    code_diff: Optional[str]
    security_report: str
    quality_report: str
    final_review: str


def _get_diff(state: ReviewState) -> str:
    return (
        state.get("diff_content")
        or state.get("diff")
        or state.get("code_diff")
        or ""
    )


def _extract_text(content) -> str:
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and "text" in item:
                parts.append(str(item["text"]))
        return "\n".join(parts).strip()
    return str(content).strip()


def _get_llm() -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=settings.GEMINI_API_KEY,
        temperature=0.2,
    )


def security_agent(state: ReviewState) -> dict:
    diff = _get_diff(state)
    if not diff.strip():
        return {"security_report": "İncelenecek kod değişikliği bulunamadı."}

    llm = _get_llm()
    messages = [
        SystemMessage(
            content=(
                "Sen kıdemli bir Uygulama Güvenliği (AppSec) uzmanısın. Verilen GitHub Pull Request "
                "diff içeriğini incele; SQL Injection, XSS, açıkta bırakılmış API anahtarları/parolalar, "
                "güvensiz deserialization ve yetkilendirme açıklarını tespit et. "
                "Bulgularını Türkçe, madde madde ve çözüm önerisiyle yaz. Açık yoksa 'Güvenlik açığı tespit edilmedi.' yaz."
            )
        ),
        HumanMessage(content=f"PR Diff:\n```diff\n{diff[:12000]}\n```"),
    ]
    response = llm.invoke(messages)
    return {"security_report": _extract_text(response.content)}


def quality_agent(state: ReviewState) -> dict:
    diff = _get_diff(state)
    if not diff.strip():
        return {"quality_report": "İncelenecek kod değişikliği bulunamadı."}

    llm = _get_llm()
    messages = [
        SystemMessage(
            content=(
                "Sen kıdemli bir Yazılım Mimarı ve Clean Code denetçisisin. Verilen GitHub Pull Request "
                "diff içeriğini okunabilirlik, performans darboğazları (N+1 sorgular vb.), hata yönetimi "
                "ve SOLID prensipleri açısından değerlendir. Kısa, net ve Türkçe öneriler sun."
            )
        ),
        HumanMessage(content=f"PR Diff:\n```diff\n{diff[:12000]}\n```"),
    ]
    response = llm.invoke(messages)
    return {"quality_report": _extract_text(response.content)}


def lead_reviewer_agent(state: ReviewState) -> dict:
    security_report = state.get("security_report", "Rapor yok.")
    quality_report = state.get("quality_report", "Rapor yok.")

    final_review = (
        "## 🤖 Otonom PR İnceleme Raporu\n\n"
        "### 🛡️ Güvenlik Denetimi (AppSec Agent)\n"
        f"{security_report}\n\n"
        "---\n\n"
        "### 🧹 Kod Kalitesi ve Mimari (Clean Code Agent)\n"
        f"{quality_report}\n\n"
        "---\n"
        "*Bu inceleme **Autonomous PR Reviewer** (LangGraph + Gemini) tarafından otomatik oluşturulmuştur.*"
    )
    return {"final_review": final_review}


def build_review_graph():
    workflow = StateGraph(ReviewState)

    workflow.add_node("security_agent", security_agent)
    workflow.add_node("quality_agent", quality_agent)
    workflow.add_node("lead_reviewer", lead_reviewer_agent)

    workflow.add_edge(START, "security_agent")
    workflow.add_edge("security_agent", "quality_agent")
    workflow.add_edge("quality_agent", "lead_reviewer")
    workflow.add_edge("lead_reviewer", END)

    return workflow.compile()


review_graph = build_review_graph()
