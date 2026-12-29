
import pyodbc
import csv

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
# 2. Load Evaluation Dataset
# =====================================

with open("evaluation_dataset.csv", "r", encoding="utf-8-sig") as file:

    reader = csv.reader(file, delimiter=',')

    headers = next(reader)

    test_cases = []

    for row in reader:

        if len(row) == 3:

            test_cases.append({
                "drug_a": row[0].strip(),
                "drug_b": row[1].strip(),
                "expected_severity": row[2].strip()
            })


print("Loaded Test Cases:", len(test_cases))

if not test_cases:
    raise ValueError("Evaluation dataset is empty or incorrectly formatted.")


# =====================================
# 3. Connect to SQL Server
# =====================================

connection = pyodbc.connect(connection_string)
cursor = connection.cursor()


# =====================================
# 4. Evaluation Counters
# =====================================

total_cases = len(test_cases)

retrieval_success = 0
severity_correct = 0
exact_matches = 0


# =====================================
# 5. Retrieval Query
# =====================================

query = """
    SELECT DISTINCT
        Drug_A,
        Drug_B,
        Level
    FROM DrugInteractions
    WHERE
        (Drug_A = ? AND Drug_B = ?)
        OR
        (Drug_A = ? AND Drug_B = ?)
"""


# =====================================
# 6. Run Evaluation
# =====================================

print("\n========== Evaluation Results ==========\n")

for index, case in enumerate(test_cases, start=1):

    drug_a = case["drug_a"]
    drug_b = case["drug_b"]
    expected_severity = case["expected_severity"]

    cursor.execute(
        query,
        (drug_a, drug_b, drug_b, drug_a)
    )

    results = cursor.fetchall()

    if results:

        retrieval_success += 1

        actual_severities = {
            row.Level.strip().lower()
            for row in results
            if row.Level is not None
        }

        severity_found = expected_severity.lower() in actual_severities

        if severity_found:
            severity_correct += 1
            exact_matches += 1

            status = "PASS"

        else:
            status = "SEVERITY MISMATCH"

    else:

        status = "NOT FOUND"

    print(
        f"{index}. {drug_a} + {drug_b} | "
        f"Expected: {expected_severity} | {status}"
    )


# =====================================
# 7. Calculate Evaluation Metrics
# =====================================

retrieval_rate = (
    retrieval_success / total_cases
) * 100

severity_accuracy = (
    severity_correct / retrieval_success * 100
    if retrieval_success > 0 else 0
)

exact_match_accuracy = (
    exact_matches / total_cases
) * 100


# =====================================
# 8. Display Final Results
# =====================================

print("\n========== Final Evaluation ==========\n")

print(f"Total Test Cases: {total_cases}")

print(
    f"Successful Retrievals: "
    f"{retrieval_success}/{total_cases}"
)

print(f"Retrieval Rate: {retrieval_rate:.2f}%")

print(
    f"Correct Severity: "
    f"{severity_correct}/{retrieval_success}"
)

print(f"Severity Accuracy: {severity_accuracy:.2f}%")

print(
    f"Exact Matches: "
    f"{exact_matches}/{total_cases}"
)

print(f"Exact Match Accuracy: {exact_match_accuracy:.2f}%")


# =====================================
# 9. Close Connection
# =====================================

cursor.close()
connection.close()

print("\nEvaluation Completed!")
