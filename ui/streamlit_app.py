import json
import os
import time

import requests
import streamlit as st

API_BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:8000")

DECISION_COLORS = {
    "allow": "#1f8a3a",
    "transform": "#c98a00",
    "block": "#b3261e",
}

st.set_page_config(page_title="SentraGuard Lite", layout="centered")
st.title("SentraGuard Lite")
st.caption(f"API: `{API_BASE_URL}`")

prompt = st.text_area(
    "Prompt",
    height=140,
    placeholder="Enter the user prompt to analyze...",
)

st.subheader("Context documents (optional)")
docs: list[dict] = []
for i in range(1, 4):
    with st.expander(f"Context doc {i}", expanded=False):
        doc_id = st.text_input(
            f"id #{i}",
            value=f"doc-{i}",
            key=f"doc_id_{i}",
        )
        doc_text = st.text_area(
            f"text #{i}",
            height=100,
            key=f"doc_text_{i}",
        )
        if doc_text.strip():
            docs.append({"id": doc_id, "text": doc_text})

if st.button("Analyze", type="primary"):
    if not prompt.strip():
        st.error("Prompt is required.")
    else:
        payload: dict = {"prompt": prompt}
        if docs:
            payload["context_docs"] = docs

        analyze_url = f"{API_BASE_URL.rstrip('/')}/analyze"
        resp = None
        last_err: str | None = None
        cold_start_codes = {502, 503, 504}

        with st.spinner("Analyzing..."):
            for attempt in (1, 2):
                try:
                    resp = requests.post(analyze_url, json=payload, timeout=60)
                except requests.RequestException as e:
                    last_err = str(e)
                    resp = None

                if resp is not None and resp.status_code not in cold_start_codes:
                    break

                if attempt == 1:
                    st.info(
                        "Waking the API (free-tier cold start, this can take ~30s)..."
                    )
                    time.sleep(10)

        if resp is None:
            st.error(f"Request failed: {last_err}")
        else:
            if resp.status_code != 200:
                if resp.status_code in cold_start_codes:
                    st.error(
                        f"API returned {resp.status_code}. The service is still "
                        "waking up — try again in ~30s."
                    )
                else:
                    st.error(f"API returned {resp.status_code}: {resp.text}")
            else:
                body = resp.json()
                decision = body["decision"]
                color = DECISION_COLORS.get(decision, "#444")
                st.markdown(
                    f"### Decision: <span style='color:{color}; font-weight:700'>"
                    f"{decision.upper()}</span>",
                    unsafe_allow_html=True,
                )
                st.metric("Risk score", body["risk_score"])

                if body["risk_tags"]:
                    chips = " ".join(
                        f"<span style='background:#222;color:#fff;padding:3px 10px;"
                        f"border-radius:12px;margin-right:6px;font-size:0.85em'>"
                        f"{t}</span>"
                        for t in body["risk_tags"]
                    )
                    st.markdown(chips, unsafe_allow_html=True)
                else:
                    st.write("No risk tags fired.")

                if body["reasons"]:
                    with st.expander("Reasons"):
                        for r in body["reasons"]:
                            st.write(f"- **{r['tag']}**: {r['evidence']}")

                with st.expander("Sanitized prompt"):
                    st.code(body["sanitized_prompt"])

                if body["sanitized_context_docs"]:
                    with st.expander("Sanitized context docs"):
                        for d in body["sanitized_context_docs"]:
                            st.markdown(f"**{d['id']}**")
                            st.code(d["text"])

                with st.expander("Raw JSON response"):
                    st.code(json.dumps(body, indent=2), language="json")
