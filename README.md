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
                    PostgreSQL (Audit Logs)                               GitHub REST API (PR Comment)
