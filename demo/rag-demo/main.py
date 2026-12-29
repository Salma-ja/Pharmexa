
import pyodbc
from itertools import combinations

# =====================================
# 1. Database Connection
# =====================================

connection_string = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=PharmexadDB;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)


# =====================================
# 2. Collect User Medications
# =====================================

drugs = []

print("Enter your medications.")
print("Type 'done' when you finish.\n")

while True:

    drug = input("Enter drug name: ").strip()

    if drug.lower() == "done":
        break

    if not drug:
        print("Drug name cannot be empty.")
        continue

    if any(existing.lower() == drug.lower() for existing in drugs):
        print("This drug was already entered.")
        continue

    drugs.append(drug)


# =====================================
# 3. Validate Input
# =====================================

if len(drugs) < 2:

    print("\nPlease enter at least two medications.")

else:

    print("\nEntered Medications:")

    for drug in drugs:
        print("-", drug)


    # =====================================
    # 4. Generate All Possible Drug Pairs
    # =====================================

    drug_pairs = list(combinations(drugs, 2))

    print(f"\nTotal pairs to check: {len(drug_pairs)}")


    try:

        # =====================================
        # 5. Connect to SQL Server
        # =====================================

        connection = pyodbc.connect(connection_string)
        cursor = connection.cursor()


        # =====================================
        # 6. Retrieve Interactions
        # =====================================

        all_interactions = []

        query = """
            SELECT DISTINCT
                DDInterID_A,
                Drug_A,
                DDInterID_B,
                Drug_B,
                Level
            FROM DrugInteractions
            WHERE
                (Drug_A = ? AND Drug_B = ?)
                OR
                (Drug_A = ? AND Drug_B = ?)
        """

        for drug_1, drug_2 in drug_pairs:

            cursor.execute(
                query,
                (drug_1, drug_2, drug_2, drug_1)
            )

            results = cursor.fetchall()

            all_interactions.extend(results)


        # =====================================
        # 7. Display Results
        # =====================================

        print("\n========== Interaction Results ==========")

        if all_interactions:

            print(f"\nFound {len(all_interactions)} interaction records.")

            for row in all_interactions:

                print("\n-------------------------")
                print("Drug A:", row.Drug_A)
                print("Drug B:", row.Drug_B)
                print("Severity:", row.Level)
                print("-------------------------")

        else:

            print("\nNo interaction found in the available dataset.")


        # =====================================
        # 8. Close Connection
        # =====================================

        connection.close()


    except Exception as e:

        print("\nAn error occurred:")
        print(e)
