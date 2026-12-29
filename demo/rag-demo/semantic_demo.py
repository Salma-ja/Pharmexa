from sentence_transformers import SentenceTransformer, util

# Load Embedding Model
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# Drug names in our database
database_drugs = [
    "Acetylsalicylic acid",
    "Warfarin",
    "Metformin",
    "Ibuprofen",
    "Paracetamol"
]

# User search
search_name = "Acetylsalicylic acid"

# Convert names into vectors
drug_embeddings = model.encode(database_drugs, convert_to_tensor=True)
search_embedding = model.encode(search_name, convert_to_tensor=True)

# Calculate similarity
similarities = util.cos_sim(search_embedding, drug_embeddings)[0]

# Display results
for i, score in enumerate(similarities):
    print(f"{database_drugs[i]}: {score.item():.4f}")