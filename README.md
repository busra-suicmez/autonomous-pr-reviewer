# 🤖 Autonomous PR Reviewer (Multi-Agent Code & Security Auditor)

GitHub Pull Request'lerini açıldığı anda gerçek zamanlı olarak dinleyen, **LangGraph** tabanlı çoklu yapay zeka ajanları ile güvenlik açıklarını (OWASP Top 10) ve kod kalitesi sorunlarını analiz edip doğrudan PR üzerine çözüm önerili rapor bırakan otonom kod denetim sistemi.

## 🏗️ Sistem Mimarisi

```text
GitHub Webhook (HMAC-SHA256)
       │
       ▼
FastAPI Webhook Gateway ──► Redis Message Broker ──► Celery Async Worker
                                                            │
                                                            ▼
                                              LangGraph Multi-Agent Workflow
                                              ├── 🛡️ AppSec Security Agent
                                              ├── 🧹 Clean Code & Architect Agent
                                              └── 📋 Lead Reviewer Synthesizer
                                                            │
                                 ┌──────────────────────────┴──────────────────────────┐
                                 ▼                                                     ▼
                    PostgreSQL (Audit Logs)                               GitHub REST API (PR Comment)## 🚀 Öne Çıkan Özellikler

* **Olay Güdümlü (Event-Driven) Asenkron Mimari:** GitHub Webhook isteklerini `HMAC-SHA256` imza doğrulamasıyla karşılar, HTTP yanıt süresini bloklamamak için inceleme görevlerini **Redis + Celery** kuyruğuna aktarır.
* **Çok Ajanlı Denetim (Multi-Agent Orchestration):**
  * **AppSec Agent:** SQL Injection, XSS, açıkta bırakılmış sırlar ve yetkilendirme açıklarını tespit eder.
  * **Clean Code Agent:** SOLID prensipleri, performans darboğazları (N+1 sorgular) ve hata yönetimini değerlendirir.
  * **Lead Reviewer Agent:** Bulguları yapılandırılmış Markdown raporuna dönüştürerek PR altına yorum olarak gönderir.
* **Denetim Kayıtları (Audit Trail):** Yapılan her inceleme durumu (`processing`, `completed`, `failed`) ve özeti **PostgreSQL** veritabanında saklanır.

## 🛠️ Teknoloji Yığını

* **Backend & API:** Python 3.11+, FastAPI, Uvicorn, Pydantic
* **AI & Agent Orchestration:** LangGraph, LangChain, Google Gemini API (`gemini-3.5-flash-lite`)
* **Asenkron Kuyruk & Önbellek:** Celery, Redis
* **Veritabanı & Altyapı:** PostgreSQL, SQLAlchemy, Docker & Docker Compose
