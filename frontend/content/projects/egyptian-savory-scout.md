---
title: EgyptianSavoryScout
slug: egyptian-savory-scout
type: project
order: 2
category: RESTAURANT FINDER
role: AI / Full-Stack Engineer
highlight: 42,963 OSM venues · 203 cities · 21.67 ms bilingual
summary: Describe a craving and an Egyptian city in English, Arabic, or Franco-Arab. An O(1) city-indexed TF-IDF ranker searches 42,963 real venues across 203 cities, paired with grounded QLoRA fine-tuning.
status: active
featured: true
technologies:
  - Python
  - FastAPI
  - React
  - TF-IDF
  - Transformers
  - Unsloth
  - Qwen2
  - Ollama
  - OpenStreetMap
links:
  repository: https://github.com/yousefattaff/EgyptianSavoryScout
media:
  image: /projects/egyptian-savory-scout-ui.png
what_it_does: Searches 42,963 real Egyptian venues across 203 normalized cities using OpenStreetMap and Overture Maps data, bilingual query expansion, and honest rating-free ranking.
architecture:
  - "Normalize 644 raw OpenStreetMap and Overture city strings into 203 clean cities across 42,963 venues."
  - "Pre-index cities for O(1) candidate slicing, then score with 20k-vocab bigram TF-IDF and bounded cuisine intent."
  - "Generate grounded ChatML SFT data for Qwen2 1.5B via Unsloth QLoRA and serve local explanations via Ollama or deterministic ranker fallback."
key_features:
  - "100% City P@5 and 100% Cuisine Hit@5 in 21.67 ms on the 30-query nationwide bilingual benchmark."
  - "24 of 24 Pytest tests pass; gzipped 3.05 MB venue dataset runs without a vector database or fabricated ratings."
  - "Handles English, Arabic, and Franco-Arab queries with 2,400 train and 300 validation grounded SFT examples."
---

EgyptianSavoryScout is a localized Egyptian restaurant finder powered by 42,963 real venues (35,234 unique names) across 203 normalized cities from OpenStreetMap and Overture Maps. It combines an O(1) city-indexed TF-IDF and cuisine-intent ranker with bilingual Arabic, English, and Franco-Arab query expansion, plus a Qwen2 1.5B model fine-tuned with Unsloth QLoRA and served locally via Ollama with a deterministic ranker fallback when local weights are absent.

# How does the restaurant recommendation flow work? (en)

The user describes a craving and a city in English, Arabic, or Franco-Arab. EgyptianSavoryScout performs O(1) candidate slicing across 203 normalized cities built from 42,963 OpenStreetMap and Overture Maps venues, then ranks candidates using bigram TF-IDF and bounded cuisine-intent scoring without fabricating ratings. It achieves 100% City P@5 and 100% Cuisine Hit@5 in 21.67 ms across 30 nationwide bilingual queries.

# What did I use for the local model and interface? (en)

The explainer pipeline uses Qwen2 1.5B fine-tuned with Unsloth QLoRA on 2,400 train and 300 validation rating-free ChatML examples, exported to GGUF for Ollama alongside an honest ranker fallback. FastAPI serves the API with threadpool execution and React powers the interface, without requiring a vector database, verified by 24 Pytest tests.

# ترشيح المطاعم بيشتغل إزاي؟ (ar)

المستخدم بيوصف الأكل والمدينة بالعربي أو الإنجليزي أو الفرانكو. EgyptianSavoryScout بيقسم 42,963 مكان حقيقي من OpenStreetMap و Overture Maps على 203 مدينة ببحث فوري، وبعدها بيرتّب الترشيحات بـ TF-IDF ونوايا الأكل من غير تقييمات وهمية، وبيحقق دقة 100% في المدينة ونوع الأكل في 21.67 مللي ثانية.

# استخدمت إيه للموديل المحلي والواجهة؟ (ar)

الشرح المحلي مبني على Qwen2 بحجم 1.5B متدرّب بـ Unsloth QLoRA على 2,400 مثال تدريب و 300 للتحقق ومصدّر لـ GGUF على Ollama مع وضع fallback حتمي للـ ranker. الخلفية FastAPI والواجهة React من غير vector database ومغطى بـ 24 اختبار Pytest.
