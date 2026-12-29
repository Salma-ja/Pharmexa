
from itertools import combinations

from db_helper import fetch_direct_interactions, get_backend

# =====================================
# 1. Collect User Medications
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
        # 5. Retrieve Interactions (SQL Server if available, else local SQLite)
        # =====================================

        backend = get_backend()
        all_interactions = []

        for drug_1, drug_2 in drug_pairs:

            results = fetch_direct_interactions(
                drug_1,
                drug_2,
                backend=backend
            )

            all_interactions.extend(results)


        # =====================================
        # 6. Display Results
        # =====================================

        print("\n========== Interaction Results ==========")

        if all_interactions:

            print(f"\nFound {len(all_interactions)} interaction records.")

            for row in all_interactions:

                print("\n-------------------------")
                print("Drug A:", row[1])
                print("Drug B:", row[3])
                print("Severity:", row[4])
                print("-------------------------")

        else:

            print("\nNo interaction found in the available dataset.")


    except Exception as e:

        print("\nAn error occurred:")
        print(e)
