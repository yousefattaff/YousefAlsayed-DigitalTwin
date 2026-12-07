---
title: Advanced Engineering Team
slug: advanced-engineering-team
type: project
order: 4
category: MULTI-AGENT AI SQUAD
role: Lead AI Engineer
highlight: 4 CrewAI agents · hardened Docker · 18/18 tests
summary: Four CrewAI agents turn a spec into architecture, Python modules, a Gradio UI, and Pytest tests inside a hardened network-isolated Docker sandbox.
status: active
featured: true
technologies:
  - Python
  - CrewAI
  - Groq
  - Llama 3.3
  - Qwen3
  - Llama 4 Scout
  - Docker
  - Gradio
  - Langfuse
links:
  repository: https://github.com/yousefattaff/advanced_engineering_team
media:
  image: /projects/advanced-engineering-team-real.png
what_it_does: Coordinates four specialized agents via CrewAI task callbacks and executes generated backend code and QA suites inside an isolated Docker sandbox.
architecture:
  - "Engineering Lead (Llama 3.3 70B) writes the system design specification."
  - "Backend Engineer (Qwen3 32B) generates modular Python and validates it in Docker."
  - "Frontend Engineer (Llama 4 Scout) builds the Gradio demo and post-processes imports cleanly."
  - "QA Engineer (Llama 3.3 70B) writes Pytest tests and runs them inside hardened Docker containers."
key_features:
  - "Hardened DockerCodeExecutor enforces network-none isolation, CPU/memory/PID caps, and read-only /workspace:ro."
  - "Native CrewAI task_callback RunTracer records per-stage run_report.json plus optional LiteLLM Langfuse OTel tracing."
  - "Ships with --check, --dry-run, and --run-tests CLI modes and passes 18 of 18 Pytest tests."
---

Advanced Engineering Team is a four-agent CrewAI software engineering squad powered by Groq models that produces designed, tested, runnable Python and Gradio applications. It features hardened Docker sandboxing, native CrewAI task_callback tracing (`run_report.json`), optional LiteLLM Langfuse OpenTelemetry tracing, and 18 passing Pytest tests.

# Which agents and models are involved? (en)

The Lead and QA agents use Llama 3.3 70B, the Backend agent uses Qwen3 32B, and the Frontend agent uses Llama 4 Scout. CrewAI coordinates them through Groq with post-processing cleanup, native task_callback reporting into run_report.json, CLI check and dry-run modes, and 18 passing Pytest tests.

# What can run inside Docker? (en)

The Backend and QA agents execute generated Python modules and tests inside a hardened DockerCodeExecutor using `--network=none`, strict CPU, memory, and PID limits, and read-only `/workspace:ro` mounts. LiteLLM Langfuse OpenTelemetry tracing activates automatically when keys are configured.

# الـ agents والموديلات في المشروع إيه؟ (ar)

الـ Lead والـ QA بيستخدموا Llama 3.3 70B، والـ Backend بيستخدم Qwen3 32B، والـ Frontend بيستخدم Llama 4 Scout. CrewAI بينسّق العمل عبر Groq مع تتبع عبر task_callback داخل run_report.json وأوضاع CLI و 18 اختبار Pytest ناجح.

# إيه اللي ممكن يشتغل في Docker؟ (ar)

وكيل الـ Backend والـ QA بيشغّلوا كود Python والاختبارات جوه DockerCodeExecutor معزول بـ `--network=none` وحدود ذاكرة ومعالج وقراءة فقط `/workspace:ro`. وتتبع Langfuse عبر LiteLLM بيشتغل تلقائياً لما المفاتيح تتضبط.
