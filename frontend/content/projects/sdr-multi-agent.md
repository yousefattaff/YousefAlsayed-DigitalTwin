---
title: SDR Multi-Agent
slug: sdr-multi-agent
type: project
order: 5
category: B2B OUTBOUND SALES PIPELINE
role: AI Automation Engineer
highlight: Fail-closed guardrails · dry-run HTML · 16/16 tests
summary: Researches a prospect company via parallel Tavily searches, generates three style-differentiated cold emails, evaluates the winner, and sends via SendGrid or safe HTML dry-run.
status: active
featured: true
technologies:
  - Python
  - OpenAI Agents SDK
  - Groq
  - OpenRouter
  - Tavily
  - SendGrid
  - Langfuse
links:
  repository: https://github.com/yousefattaff/SDR_Multi_Agent
media:
  image: /projects/sdr-multi-agent-real.png
what_it_does: Validates company inputs with fail-closed guardrails, runs fault-tolerant parallel research, drafts and scores three emails via structured EmailDraft schemas, and delivers safely.
architecture:
  - "Fail-closed input guardrail rejects personal names before any research or email spend."
  - "Three fault-tolerant parallel Tavily web searches gather company context."
  - "Professional, witty, and concise agents output structured EmailDraft objects parsed across think tags."
  - "Sales Manager picks the best draft for SendGrid delivery or safe dry-run email_preview.html."
key_features:
  - "Fail-closed guardrail_against_name blocks personal targets and upstream failures safely."
  - "Safe --dry-run renders email_preview.html alongside run_report.json and --check preflight validation."
  - "Strict SendGrid HTTP 400+ status verification and 16 of 16 Pytest unit tests pass."
---

SDR Multi-Agent is a B2B outbound sales pipeline built with the OpenAI Agents SDK, Groq, OpenRouter, Tavily, and SendGrid. It combines fail-closed personal-name guardrails, fault-tolerant three-way parallel Tavily search, balanced-brace structured `EmailDraft` parsing, safe `--dry-run` HTML preview generation, and 16 passing Pytest tests.

# What input does the sales workflow accept? (en)

The SDR workflow expects a B2B company prospect. Its fail-closed personal-name guardrail halts execution safely before any research or email generation if a personal name is supplied or validation cannot complete. Valid targets trigger three fault-tolerant parallel Tavily searches.

# How are the email drafts selected and delivered? (en)

Three specialist agents produce professional, witty, and concise structured EmailDraft candidates parsed safely across reasoning tags. A Sales Manager selects one for SendGrid delivery with strict HTTP 400+ failure detection, or writes a safe local email_preview.html in dry-run mode alongside run_report.json, verified by 16 Pytest tests.

# إيه المدخلات اللي workflow المبيعات بيقبلها؟ (ar)

نظام SDR Multi-Agent بيشتغل مع أسماء الشركات B2B. طبقة الحماية fail-closed بترفض أسماء الأشخاص أو أي فشل في الفحص قبل ما يبدأ البحث أو كتابة الإيميلات. بعدها بتشتغل 3 عمليات بحث متوازية ومحصّنة على Tavily.

# بيختار ويبعت الرسالة إزاي؟ (ar)

ثلاثة agents بيكتبوا مسودات professional و witty و concise بصيغة EmailDraft منظمة، والمدير بيختار الأفضل للإرسال عبر SendGrid مع فحص صارم لأكواد الخطأ، أو بيطلع ملف email_preview.html في وضع dry-run مع تقرير run_report.json و 16 اختبار Pytest ناجح.
