"""Streamlit UI — Entrada principal do app."""

from __future__ import annotations

import sys
from pathlib import Path

from dotenv import load_dotenv

# Adiciona o root do projeto no path para imports
_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_ROOT))

load_dotenv()

import streamlit as st  # noqa: E402

from src.observability.trace import trace, log_event  # noqa: E402
from src.pipeline.cache import ExactCache, SemanticCache  # noqa: E402
from src.pipeline.rag import build_rag_pipeline  # noqa: E402
from src.pipeline.routing import classify_complexity  # noqa: E402


# ---------------------------------------------------------------- Streamlit UI
st.set_page_config(page_title="Assistente LGPD", page_icon="⚖️", layout="centered")

st.title("⚖️ Assistente de Compliance LGPD")
st.caption("Tire dúvidas sobre a Lei Geral de Proteção de Dados com citação de artigos.")

# Inicialização lazy de pipeline + caches
@st.cache_resource
def get_pipeline():
    return build_rag_pipeline(corpus_dir=str(_ROOT / "data" / "corpus"))


@st.cache_resource
def get_exact_cache():
    return ExactCache()


@st.cache_resource
def get_semantic_cache():
    return SemanticCache(threshold=0.93)


with st.spinner("Inicializando componentes..."):
    pipeline = get_pipeline()
    exact_cache = get_exact_cache()
    semantic_cache = get_semantic_cache()

# ---------------------------------------------------------------- Sidebar
with st.sidebar:
    st.header("📊 Métricas")
    st.metric("Chunks indexados", pipeline.collection.count())
    st.metric("Exact cache hits", exact_cache.stats()["size"])
    st.metric("Semantic cache entries", semantic_cache.stats()["size"])

# ---------------------------------------------------------------- Main Flux
query = st.text_input(
    "Sua pergunta sobre LGPD:",
    placeholder="Ex: O que é um dado pessoal sensível?",
)

if query:
    with trace("query_handle", query=query) as ctx:
        trace_id = ctx["trace_id"]

        # 1. Exact Cache
        cached = exact_cache.get(query)
        if cached:
            st.success("⚡ Cache hit (exact match)")
            st.write(cached)
            log_event("cache_hit", trace_id=trace_id, layer="exact")
            st.stop()

        # 2. Semantic Cache
        try:
            cached = semantic_cache.get(query)
        except NotImplementedError:
            cached = None
            st.warning("Semantic cache não implementado (TODO 5).")

        if cached:
            st.success("🧠 Cache hit (semantic similarity)")
            st.write(cached)
            log_event("cache_hit", trace_id=trace_id, layer="semantic")
            st.stop()

        # 3. Model Routing e RAG Pipeline
        try:
            decision = classify_complexity(query)
            st.info(f"**Routing:** {decision.complexity} -> `{decision.model}`\n*Motivo: {decision.reason}*")
            log_event("route_decision", trace_id=trace_id, **decision.__dict__)
        except NotImplementedError:
            st.warning("Routing não implementado (TODO 6). Usando modelo padrão.")

        try:
            result = pipeline.answer(query)
        except NotImplementedError as e:
            st.error(f"Pipeline não implementado: {e}")
            st.info("Implemente os TODOs em `src/pipeline/rag.py` para destravar.")
            st.stop()

        # 4. Renderiza e atualiza caches
        st.markdown("### 📝 Resposta")
        st.write(result["answer"])
        
        if result.get("sources"):
            with st.expander("📚 Fontes citadas"):
                for source, page in result["sources"]:
                    st.write(f"- `{source}` — página {page}")

        exact_cache.put(query, result["answer"])
        try:
            semantic_cache.put(query, result["answer"])
        except Exception:
            pass
            
        log_event("answer_generated", trace_id=trace_id, sources=len(result.get("sources", [])))
