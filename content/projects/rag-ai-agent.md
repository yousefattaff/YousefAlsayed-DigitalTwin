---
title: RAG-AI-Agent
slug: rag-ai-agent
type: project
order: 3
category: DOCUMENT QUESTION ANSWERING
role: AI / RAG Engineer
highlight: Hybrid RAG + CRAG · Hit@k/MRR evals · 23/23 tests
summary: Upload PDFs into isolated expert ChromaDB collections, query with hybrid BM25 plus vector reranking and true CRAG abstention, and get file and 1-based page citations.
status: active
featured: true
technologies:
  - Python
  - Streamlit
  - LangChain
  - ChromaDB
  - Groq
  - MiniLM
links:
  repository: https://github.com/yousefattaff/RAG-AI-Agent
media:
  image: /projects/rag-ai-agent-dr-insulino.jpg
what_it_does: Isolates each expert inside a slugified ChromaDB collection, retrieves with cached BM25 plus dense vectors and MiniLM reranking, and abstains cleanly when PDFs lack the answer.
architecture:
  - "PDF pages are indexed with 1-based page numbers, neighbor page ranges, and stale-source cleanup."
  - "Cached BM25 keywords plus ChromaDB vectors retrieve candidates for MiniLM cross-encoder reranking."
  - "CRAG relevance checks abstain before Groq Llama 3.3 70B generates numeric-safe answers with page citations."
key_features:
  - "Llama 3.3 70B writes grounded answers while Llama 3.1 8B plans retrieval queries."
  - "Includes offline Hit@k and MRR retrieval evaluation scripts and passes 23 of 23 Pytest unit tests."
  - "PubMed and live web search are intentionally excluded to keep answers strictly scoped to uploaded PDFs."
---

RAG-AI-Agent is a PDF document question-answering system built with Streamlit, LangChain, ChromaDB, MiniLM reranking, and Groq. It enforces isolated slugified ChromaDB collections per expert, hybrid BM25 plus vector retrieval, true CRAG abstention, Hit@k/MRR evaluation scripts, and 23 passing Pytest tests.

# What does my PDF assistant do? (en)

I built RAG-AI-Agent so users can upload PDFs into isolated, slugified ChromaDB collections per expert with automatic stale-source deletion. Users ask questions in Streamlit and receive answers citing the exact source file, 1-based page number, and neighbor page ranges using LangChain, ChromaDB, and MiniLM.

# How does search and generation work? (en)

Text pages are chunked with 1-based page metadata, searched using cached BM25 keywords plus dense vectors, and reranked with a MiniLM cross-encoder alongside numeric-safe contextual compression. My public resume describes keeping the top four of 24 candidate chunks, with Llama 3.1 8B planning retrieval and Llama 3.3 70B generating answers via Groq, backed by Hit@k and MRR evaluation scripts and 23 Pytest tests.

# What happens when the documents do not contain the answer? (en)

RAG-AI-Agent performs a true CRAG relevance check and returns empty context to abstain cleanly, skipping the Groq generation call when uploaded PDFs do not contain the answer. PubMed and web search are not part of this version so answers stay strictly grounded in user documents.

# مساعد الـ PDF بتاعي بيعمل إيه؟ (ar)

بنيت RAG-AI-Agent عشان المستخدم يرفع ملفات PDF في مجموعات ChromaDB معزولة لكل expert مع حذف تلقائي للمصادر القديمة، ويسأل عبر Streamlit ويحصل على إجابات بتوثق اسم الملف ورقم الصفحة باستخدام LangChain و ChromaDB و MiniLM.

# البحث وتوليد الإجابة بيشتغلوا إزاي؟ (ar)

الصفحات بتتقسم لأجزاء مع ترقيم صفحات يبدأ من 1، والبحث الهجين بيجمع BM25 و ChromaDB مع إعادة ترتيب بـ MiniLM وضغط يحافظ على الأرقام، وبنختار أفضل أربع أجزاء من 24 جزء مرشح. Llama 3.1 8B بيخطط البحث و Llama 3.3 70B بيكتب الإجابة عبر Groq مع سكربتات تقييم Hit@k و MRR و 23 اختبار Pytest.

# إيه اللي بيحصل لو المعلومة مش في المستندات؟ (ar)

تقييم CRAG بيتحقق من الصلة، ولو المعلومة مش موجودة في الملفات النظام بيمتنع عن الإجابة وبيتخطى استدعاء الموديل تماماً. النسخة دي مفيهاش PubMed أو بحث ويب عشان الإجابات تفضل محصورة في مستندات المستخدم.
