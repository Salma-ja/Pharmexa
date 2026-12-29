
import os
import requests
import json

from db_helper import fetch_interaction_pairs

# 1. Collect Drug Names
drug_1 = input("Enter first drug (Trade or Scientific name): ").strip()
drug_2 = input("Enter second drug (Trade or Scientific name): ").strip()

try:
    # 2. Retrieve and Normalize Drug Ingredients (SQL Server if available, else local SQLite)
    results = fetch_interaction_pairs(drug_1, drug_2)

    if not results:
        print("\nDrug not recognized.")

    else:
        # 5. Display Retrieved Ingredients
        ingredients_1 = sorted({
            row[3] for row in results if row[3]
        })

        ingredients_2 = sorted({
            row[7] for row in results if row[7]
        })

        if not ingredients_1 or not ingredients_2:
            print("\nUnable to resolve medication ingredients.")

        else:
            print("\n========== Resolved Ingredients ==========")
            print(f"{drug_1}: {' | '.join(ingredients_1)}")
            print(f"{drug_2}: {' | '.join(ingredients_2)}")

            # 6. Collect Found Interactions
            interactions = []

            for row in results:
                if row[10] is not None:
                    interaction = {
                        "drug_a": row[8],
                        "drug_b": row[9],
                        "severity": row[10]
                    }

                    if interaction not in interactions:
                        interactions.append(interaction)

            # 7. Check Retrieved Data
            if not interactions:
                print("\nNo interaction found in the available dataset.")

            else:
                print("\n========== Retrieved Interactions ==========")

                for interaction in interactions:
                    print(interaction)

                # 8. Build RAG Context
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

                # 9. Send Context to Local LLM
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

                    # 10. Display AI Response
                    print("\n========== AI Explanation ==========")
                    print(result["message"]["content"])
                except requests.RequestException:
                    print("\n========== AI Explanation ==========")
                    print(
                        "AI explanation unavailable: Ollama (qwen2.5:3b) is not running locally. "
                        "Retrieved interaction results above are complete."
                    )

except Exception as e:
    print("\nAn error occurred:")
    print(e)
