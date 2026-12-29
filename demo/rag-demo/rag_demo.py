
import pyodbc
import requests
import json

# 1. Database Connection
connection_string = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=PharmexadDB;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

# 2. Collect Drug Names
drug_1 = input("Enter first drug (Trade or Scientific name): ").strip()
drug_2 = input("Enter second drug (Trade or Scientific name): ").strip()

# 3. Retrieve and Normalize Drug Ingredients
query = """
WITH DrugInputs AS
(
    SELECT 1 AS DrugNumber, CAST(? AS NVARCHAR(255)) AS InputName
    UNION ALL
    SELECT 2, CAST(? AS NVARCHAR(255))
),
TradeIngredients AS
(
    SELECT DISTINCT
        i.DrugNumber,
        i.InputName,
        j.Trade_name,
        LTRIM(RTRIM(
            LEFT(
                s.value,
                PATINDEX('%[0-9]%', s.value + '0123456789') - 1
            )
        )) AS OriginalName
    FROM DrugInputs i
    INNER JOIN JordanianDrugs j
        ON j.Trade_name = i.InputName
        OR j.Trade_name LIKE i.InputName + ' (%'
    CROSS APPLY STRING_SPLIT(j.Scientific_name, ',') s
),
DirectIngredients AS
(
    SELECT
        i.DrugNumber,
        i.InputName,
        CAST(NULL AS NVARCHAR(255)) AS Trade_name,
        i.InputName AS OriginalName
    FROM DrugInputs i
    WHERE NOT EXISTS
    (
        SELECT 1
        FROM JordanianDrugs j
        WHERE j.Trade_name = i.InputName
           OR j.Trade_name LIKE i.InputName + ' (%'
    )
    AND EXISTS
    (
        SELECT 1
        FROM DrugInteractions d
        WHERE d.Drug_A = i.InputName
           OR d.Drug_B = i.InputName
    )
),
AllIngredients AS
(
    SELECT * FROM TradeIngredients
    UNION ALL
    SELECT * FROM DirectIngredients
),
NormalizedIngredients AS
(
    SELECT DISTINCT
        a.DrugNumber,
        a.InputName,
        a.Trade_name,
        a.OriginalName,
        COALESCE(m.DDInterName, a.OriginalName) AS Ingredient
    FROM AllIngredients a
    LEFT JOIN DrugNameMapping m
        ON a.OriginalName = m.OriginalName
),
IngredientPairs AS
(
    SELECT
        a.InputName AS Drug1Input,
        a.Trade_name AS TradeName1,
        a.OriginalName AS OriginalName1,
        a.Ingredient AS Ingredient1,

        b.InputName AS Drug2Input,
        b.Trade_name AS TradeName2,
        b.OriginalName AS OriginalName2,
        b.Ingredient AS Ingredient2

    FROM NormalizedIngredients a
    CROSS JOIN NormalizedIngredients b
    WHERE a.DrugNumber = 1
      AND b.DrugNumber = 2
)
SELECT DISTINCT
    p.*,
    d.Drug_A,
    d.Drug_B,
    d.Level
FROM IngredientPairs p
LEFT JOIN DrugInteractions d
    ON (
        d.Drug_A = p.Ingredient1
        AND d.Drug_B = p.Ingredient2
    )
    OR (
        d.Drug_B = p.Ingredient1
        AND d.Drug_A = p.Ingredient2
    );
"""

try:
    # 4. Connect to SQL Server
    connection = pyodbc.connect(connection_string)

    try:
        cursor = connection.cursor()
        cursor.execute(query, (drug_1, drug_2))
        results = cursor.fetchall()
    finally:
        connection.close()

    if not results:
        print("\\nDrug not recognized.")

    else:
        # 5. Display Retrieved Ingredients
        ingredients_1 = sorted({
            row[3] for row in results if row[3]
        })

        ingredients_2 = sorted({
            row[7] for row in results if row[7]
        })

        if not ingredients_1 or not ingredients_2:
            print("\\nUnable to resolve medication ingredients.")

        else:
            print("\\n========== Resolved Ingredients ==========")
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
                print("\\nNo interaction found in the available dataset.")

            else:
                print("\\n========== Retrieved Interactions ==========")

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
                response = requests.post(
                    "http://localhost:11434/api/chat",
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
                    timeout=120
                )

                response.raise_for_status()
                result = response.json()

                # 10. Display AI Response
                print("\\n========== AI Explanation ==========")
                print(result["message"]["content"])

except Exception as e:
    print("\\nAn error occurred:")
    print(e)
