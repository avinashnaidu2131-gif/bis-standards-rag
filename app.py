"""
app.py — Streamlit web UI for BIS Standards Recommendation Engine.

Run:
    streamlit run app.py
"""

import time
import sys
from pathlib import Path
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent / "src"))

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="BIS Standards Recommendation Engine",
    page_icon="🏗️",
    layout="centered"
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
.main-header {
    background: linear-gradient(135deg, #0A1628 0%, #028090 100%);
    padding: 2rem;
    border-radius: 12px;
    margin-bottom: 2rem;
    text-align: center;
}
.main-header h1 { color: #02C39A; margin: 0; font-size: 2rem; }
.main-header p  { color: #E8EFF7; margin: 0.5rem 0 0; font-size: 1rem; }

.metric-row { display: flex; gap: 1rem; margin-bottom: 1.5rem; }
.metric-box {
    flex: 1; background: #F4F7FB; border-radius: 10px;
    padding: 1rem; text-align: center; border-left: 4px solid #028090;
}
.metric-val { font-size: 1.5rem; font-weight: 700; color: #028090; }
.metric-lbl { font-size: 0.8rem; color: #64748B; margin-top: 2px; }

.std-card {
    background: white; border: 1px solid #E8EFF7;
    border-radius: 10px; padding: 1.2rem;
    margin-bottom: 1rem; border-left: 5px solid #028090;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}
.std-rank { color: #028090; font-weight: 700; font-size: 0.9rem; }
.std-id   { font-size: 1.1rem; font-weight: 700; color: #0A1628; margin: 4px 0; }
.std-title { color: #1565C0; font-size: 0.95rem; margin-bottom: 8px; }
.std-rationale { color: #374151; font-size: 0.9rem; line-height: 1.6; }
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>🏗️ BIS Standards Recommendation Engine</h1>
    <p>AI-powered compliance assistant for Indian MSEs — Powered by RAG + Groq</p>
</div>
""", unsafe_allow_html=True)

# ── Metrics row ───────────────────────────────────────────────────────────────
st.markdown("""
<div class="metric-row">
    <div class="metric-box">
        <div class="metric-val">90%</div>
        <div class="metric-lbl">Hit Rate @3</div>
    </div>
    <div class="metric-box">
        <div class="metric-val">0.80</div>
        <div class="metric-lbl">MRR @5</div>
    </div>
    <div class="metric-box">
        <div class="metric-val">0.93s</div>
        <div class="metric-lbl">Avg Latency</div>
    </div>
    <div class="metric-box">
        <div class="metric-val">1,018</div>
        <div class="metric-lbl">BIS Chunks Indexed</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Example queries ───────────────────────────────────────────────────────────
EXAMPLES = [
    "We manufacture 33 Grade Ordinary Portland Cement. Which BIS standard applies?",
    "Coarse and fine aggregates from natural sources for structural concrete",
    "Portland pozzolana cement using fly ash for general construction",
    "Precast concrete pipes with and without reinforcement for water mains",
    "White Portland cement for architectural and decorative purposes",
    "Masonry cement for general purpose mortar, not structural concrete",
]

st.subheader("🔍 Describe your product or material")

col1, col2 = st.columns([3, 1])
with col2:
    if st.button("💡 Try an example", use_container_width=True):
        import random
        st.session_state["example_query"] = random.choice(EXAMPLES)

default_val = st.session_state.get("example_query", "")
query = st.text_area(
    "Product description",
    value=default_val,
    height=100,
    placeholder="e.g. We manufacture OPC 53 grade cement for high-rise construction...",
    label_visibility="collapsed"
)

n_results = st.slider("Number of standards to recommend", min_value=3, max_value=5, value=5)

search_btn = st.button("🔎 Find BIS Standards", type="primary", use_container_width=True)

# ── Search ────────────────────────────────────────────────────────────────────
if search_btn and query.strip():
    with st.spinner("Searching BIS standards..."):
        try:
            from generate import recommend
            start = time.time()
            result = recommend(query.strip())
            elapsed = round(time.time() - start, 2)

            standards = result["retrieved_standards"][:n_results]
            latency   = result["latency_seconds"]

            st.success(f"Found {len(standards)} relevant standards in {latency}s")
            st.markdown("---")
            st.subheader("📋 Recommended BIS Standards")

            for i, std in enumerate(standards, 1):
                std_id    = std.get("standard_id", "")
                title     = std.get("title", "")
                rationale = std.get("rationale", "")

                st.markdown(f"""
                <div class="std-card">
                    <div class="std-rank">#{i} Recommendation</div>
                    <div class="std-id">{std_id}</div>
                    <div class="std-title">{title}</div>
                    <div class="std-rationale">{rationale}</div>
                </div>
                """, unsafe_allow_html=True)

            # Download button
            import json
            output = {
                "query": query,
                "retrieved_standards": [s.get("standard_id") for s in standards],
                "details": standards,
                "latency_seconds": latency
            }
            st.download_button(
                label="⬇️ Download Results (JSON)",
                data=json.dumps(output, indent=2),
                file_name="bis_results.json",
                mime="application/json"
            )

        except Exception as e:
            st.error(f"Error: {e}")
            st.info("Make sure you've run `python src/ingest.py` and `python src/embed.py` first.")

elif search_btn:
    st.warning("Please enter a product description.")

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<p style='text-align:center; color:#64748B; font-size:0.85rem;'>"
    "Built on BIS SP 21 · ChromaDB · sentence-transformers · Groq llama-3.3-70b"
    "</p>",
    unsafe_allow_html=True
)
