
import os
import streamlit as st
import requests
import json
from itertools import combinations

from db_helper import fetch_interaction_pairs, get_backend

# Page Configuration
st.set_page_config(
    page_title="Pharmexa | Drug Interaction Checker",
    page_icon="💊",
    layout="centered"
)

# Header
st.markdown("""
<div style="text-align:center;">
    <h1 style="color:#16A34A;">💊 Pharmexa</h1>
    <p style="color:gray;">
        AI-Powered Drug Interaction Checker
    </p>
</div>
""", unsafe_allow_html=True)

st.divider()


# Input Section
st.subheader("Check Drug Interactions")

if "drugs" not in st.session_state:
    st.session_state.drugs = ["", ""]

for i in range(len(st.session_state.drugs)):
    st.session_state.drugs[i] = st.text_input(
        f"Medication {i + 1}",
        value=st.session_state.drugs[i],
        placeholder="Trade or scientific name...",
        key=f"drug_input_{i}"
    )

col1, col2 = st.columns(2)

with col1:
    if st.button("＋ Add Medication", use_container_width=True):
        st.session_state.drugs.append("")
        st.rerun()

with col2:
    if st.button("－ Remove Last", use_container_width=True):
        if len(st.session_state.drugs) > 2:
            st.session_state.drugs.pop()
            st.rerun()

check_button = st.button(
    "Check Interactions",
    use_container_width=True,
    type="primary"
)



# Check Button
if check_button:

    # Collect entered medications
    drugs = [
        drug.strip()
        for drug in st.session_state.drugs
        if drug.strip()
    ]

    if len(drugs) < 2:
        st.warning("Please enter at least two medications.")

    elif len(set(drug.lower() for drug in drugs)) != len(drugs):
        st.warning("Please remove duplicate medications.")

    else:
        try:
            with st.spinner("Analyzing medications..."):

                # Store ingredients for every medication
                resolved_drugs = {
                    drug: set() for drug in drugs
                }

                interactions = []
                unresolved_pairs = []

                # Select active database backend (SQL Server if available, else local SQLite)
                backend = get_backend()

                # Generate every possible pair
                drug_pairs = list(combinations(drugs, 2))

                for drug_a, drug_b in drug_pairs:

                    results = fetch_interaction_pairs(
                        drug_a,
                        drug_b,
                        backend=backend
                    )

                    if not results:
                        unresolved_pairs.append(
                            (drug_a, drug_b)
                        )
                        continue

                    # Collect ingredients
                    for row in results:
                        if row[3]:
                            resolved_drugs[drug_a].add(row[3])

                        if row[7]:
                            resolved_drugs[drug_b].add(row[7])

                        # Collect interactions
                        if row[10] is not None:
                            interaction = {
                                "drug_a": row[8],
                                "drug_b": row[9],
                                "severity": row[10],
                                "input_pair": f"{drug_a} + {drug_b}"
                            }

                            if interaction not in interactions:
                                interactions.append(interaction)

                # Display Resolved Ingredients
                st.subheader("Resolved Ingredients")

                for drug in drugs:
                    with st.expander(drug, expanded=True):
                        ingredients = sorted(resolved_drugs[drug])

                        if ingredients:
                            for ingredient in ingredients:
                                st.write(f"• {ingredient}")
                        else:
                            st.warning(
                                "Ingredients could not be resolved "
                                "through the available pair searches."
                            )

                # Display unresolved pairs
                if unresolved_pairs:
                    st.divider()
                    st.warning(
                        "Some medication pairs could not be resolved."
                    )

                    for drug_a, drug_b in unresolved_pairs:
                        st.write(f"• {drug_a} + {drug_b}")

                # Interaction Results
                st.divider()
                st.subheader("Interaction Results")

                if interactions:

                    for interaction in interactions:

                        severity = interaction["severity"]

                        st.markdown(
                            f"**{interaction['drug_a']} + "
                            f"{interaction['drug_b']}**"
                        )

                        st.caption(
                            f"Input pair: {interaction['input_pair']}"
                        )

                        if severity == "Major":
                            st.error(f"Severity: {severity}")

                        elif severity == "Moderate":
                            st.warning(f"Severity: {severity}")

                        elif severity == "Minor":
                            st.info(f"Severity: {severity}")

                        else:
                            st.success(f"Severity: {severity}")

                    # Build RAG Context
                    context = {
                        "interactions": interactions
                    }

                    prompt = f"""
You are an assistant that summarizes drug interaction records.

Use ONLY the information provided in the context.

Do not add medical facts, symptoms, mechanisms,
recommendations, or risks that are not explicitly
included in the context.

Do not invent explanations for severity levels.

If no explanation is provided, clearly state that
no explanation is available in the retrieved data.

Context:
{json.dumps(context, indent=2)}

Summarize the retrieved interaction records briefly.
"""

                    # Local LLM
                    st.divider()
                    st.subheader("AI Explanation")

                    ollama_url = os.environ.get(
                        "OLLAMA_URL",
                        "http://localhost:11434/api/chat"
                    )

                    try:
                        response = requests.post(
                            ollama_url,
                            json={
                                "model": "qwen2.5:3b",
                                "messages": [
                                    {
                                        "role": "user",
                                        "content": prompt
                                    }
                                ],
                                "stream": False
                            },
                            timeout=(3, 120)
                        )

                        response.raise_for_status()
                        result = response.json()

                        st.write(result["message"]["content"])

                        st.caption(
                            "AI Model: Qwen2.5:3b | Source: DDInter"
                        )
                    except requests.RequestException:
                        st.info(
                            "AI explanation is unavailable because Ollama "
                            "(`qwen2.5:3b`) is not running locally. The "
                            "retrieved interaction results above are complete."
                        )

                elif unresolved_pairs:
                    st.warning(
                        "No interactions were retrieved for the "
                        "resolved pairs, but some pairs could not "
                        "be checked. Results are incomplete."
                    )

                else:
                    st.info(
                        "No interaction found in the available dataset."
                    )

                st.divider()

                st.caption(
                    "No interaction found does not mean the "
                    "combination is medically safe. Results depend "
                    "on the available dataset."
                )

        except Exception as e:
            st.error(f"An error occurred: {e}")
