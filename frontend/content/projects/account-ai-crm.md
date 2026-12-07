---
title: AccountAICRM
slug: account-ai-crm
type: project
order: 1
category: AUTONOMOUS AI CRM & WORKFLOW AUTOMATION
role: AI Automation Engineer
highlight: 11 n8n workflows · Supabase pgvector · 40/40 checks
summary: Eleven n8n workflows automate B2B lead intake, Supabase pgvector deduplication, voice follow-up, and containerized cloud deployment.
status: active
featured: true
technologies:
  - n8n
  - Supabase
  - pgvector
  - PostgreSQL
  - Node.js
  - ElevenLabs
  - Firecrawl
  - Claude MCP
  - Docker
  - Caddy
links:
  repository: https://github.com/yousefattaff/AccountAICRM
media:
  image: /projects/account-ai-crm.png
what_it_does: Automates B2B CRM pipelines across eleven n8n workflows with PostgreSQL and pgvector deduplication, web enrichment, voice follow-up, and verified Docker deployment.
architecture:
  - "Inbound webhook leads enter eleven modular n8n workflows."
  - "Supabase PostgreSQL with pgvector deduplicates accounts and stores context."
  - "Firecrawl web enrichment, Claude MCP tools, and ElevenLabs voice agents execute follow-ups."
  - "Docker Compose, Caddy TLS, Render, and Railway manifests deploy the stack."
key_features:
  - "11 of 11 n8n workflows validated against local n8n 2.44.6."
  - "12 of 12 outbound tests and 13 of 13 PGlite PostgreSQL 18.6 plus pgvector database tests pass."
  - "4 of 4 deployment configuration checks verify Docker, Render, and Railway readiness."
---

AccountAICRM is an event-driven AI CRM built with eleven modular n8n workflows backed by Supabase PostgreSQL and pgvector. It integrates Firecrawl enrichment, Claude MCP tooling, ElevenLabs voice follow-ups, and a verified Docker, Render, and Railway deployment stack.

# What does AccountAICRM automate? (en)

AccountAICRM automates B2B lead intake, account deduplication, web enrichment, and multi-channel follow-up across eleven modular n8n workflows. It stores structured customer records and embeddings in Supabase PostgreSQL with pgvector.

# How is AccountAICRM tested and deployed? (en)

The repository is verified with 40 automated checks covering 11 of 11 n8n 2.44.6 workflow validations, 12 of 12 outbound workflow tests, 13 of 13 PGlite PostgreSQL 18.6 plus pgvector database tests, and 4 of 4 deployment checks. It ships with Docker Compose, Caddy reverse-proxy config, Render, and Railway deployment manifests.

# AccountAICRM بيعمل أتمتة لإيه؟ (ar)

مشروع AccountAICRM بيعمل أتمتة كاملة لاستقبال عملاء B2B وإزالة التكرار والبحث عن بيانات الشركات والمتابعة عبر 11 workflow مبنية بـ n8n. البيانات والـ embeddings بتتخزن في Supabase PostgreSQL مع pgvector مع أدوات Firecrawl و Claude MCP و ElevenLabs.

# المشروع بيتختبر ويتنشر إزاي؟ (ar)

المشروع متحقق منه بـ 40 اختبار تلقائي تشمل فحص 11 من أصل 11 workflow على n8n 2.44.6 و 12 اختبار للإرسال و 13 اختبار لقواعد البيانات على PGlite مع pgvector و 4 فحوصات للنشر. ومجهز للنشر عبر Docker و Caddy و Render و Railway.
