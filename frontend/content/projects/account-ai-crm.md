---
title: AccountAI CRM
slug: account-ai-crm
type: project
order: 1
category: N8N MULTI-AGENT CRM AUTOMATION
role: AI Automation Engineer
highlight: 11 n8n Workflows · Supabase pgvector · 40/40 Checks
summary: Eleven modular n8n workflows automate voice lead qualification, Firecrawl research, Supabase pgvector CRM updates, outreach drafts, MCP tools, and Docker cloud deployment.
status: active
featured: true
technologies:
  - n8n 2.44.6
  - Supabase / PostgreSQL
  - pgvector / RAG
  - ElevenLabs Voice Agent
  - Firecrawl MCP
  - Gmail / Google Calendar
  - Claude Desktop MCP
  - OpenRouter
  - Docker
  - Caddy
links:
  repository: https://github.com/yousefattaff/AccountAICRM
media:
  image: /projects/account-ai-crm-real.png
what_it_does: Automates end-to-end B2B CRM workflows across 11 n8n workflows with BANT voice qualification, Firecrawl MCP research, Supabase PostgreSQL and pgvector deduplication, Gmail and Calendar actions, Claude MCP tools, and a verified Docker, Render, and Railway deployment stack.
architecture:
  - "Intake and orchestration: Google Drive ICP files or webhook inputs enter the CRM Manager routing across specialist workflows."
  - "Voice qualification and RevOps: ElevenLabs conversations are BANT-scored and written transactionally to Supabase PostgreSQL."
  - "Prospecting and outreach: Firecrawl MCP gathers company intel and the SDR flow logs deduplicated Gmail outreach drafts."
  - "Product RAG, booking, and MCP: Supabase pgvector grounds answers while Calendar, Gmail, and Claude MCP tools manage deals."
  - "Containerized cloud deploy: Docker Compose with n8n 2.44.6, Caddy TLS, Render, and Railway manifests ship the full stack."
key_features:
  - "All 11 n8n workflows validated against local n8n 2.44.6 with 212 nodes and 261 connections checked."
  - "12 of 12 outbound tests, 13 of 13 PGlite PostgreSQL 18.6 plus pgvector database tests, and 4 of 4 deployment checks pass."
  - "Centralized error workflow and scheduled stale-deal follow-up keep workflow state observable and credential-safe."
---

AccountAI CRM is a multi-agent n8n CRM automation system built across eleven importable workflows backed by Supabase PostgreSQL and pgvector, validated with 40 passing automated checks and packaged for Docker, Caddy, Render, and Railway deployment.

# What does AccountAI CRM automate? (en)

AccountAI CRM automates B2B lead intake, ElevenLabs BANT voice qualification, Firecrawl MCP company research, transactional CRM persistence in Supabase PostgreSQL with pgvector deduplication, Gmail outreach drafting, Google Calendar demo booking, Claude Desktop MCP tools, stale-deal follow-ups, and centralized error handling across eleven modular n8n workflows.

# How is AccountAI CRM tested and deployed? (en)

The repository passes 40 automated verification checks covering 11 of 11 n8n 2.44.6 workflow validations, 12 of 12 outbound tests, 13 of 13 PGlite PostgreSQL 18.6 plus pgvector database tests, and 4 of 4 deployment configuration checks. It includes a production Dockerfile, Caddy reverse-proxy config, Render blueprint, and Railway manifest.

# مشروع AccountAI CRM بيعمل أتمتة لإيه؟ (ar)

مشروع AccountAI CRM بيعمل أتمتة كاملة لمسار مبيعات B2B عبر 11 workflow بـ n8n: استقبال العملاء وتأهيل مكالمات ElevenLabs بتقييم BANT، وبحث الشركات بـ Firecrawl MCP، وتخزين البيانات والـ embeddings في Supabase PostgreSQL و pgvector، وتجهيز مسودات Gmail وحجز المواعيد وأدوات Claude MCP ومتابعة الصفقات ومعالجة الأخطاء مركزياً.

# المشروع بيتختبر ويتنشر إزاي؟ (ar)

المشروع ناجح في 40 اختبار تلقائي يشمل فحص 11 من أصل 11 workflow على n8n 2.44.6، و 12 اختبار للإرسال، و 13 اختبار لقواعد البيانات على PGlite PG 18.6 مع pgvector، و 4 فحوصات للنشر عبر Docker و Caddy و Render و Railway.
