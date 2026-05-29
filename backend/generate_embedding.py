# Import the SentenceTransformer class
# This library is used to generate AI embeddings from text
from sentence_transformers import SentenceTransformer


# Load a pretrained embedding model
# 'all-MiniLM-L6-v2' is a lightweight NLP model
# that converts text into 384-dimensional vectors
model = SentenceTransformer('all-MiniLM-L6-v2')


# Example workforce-related text
# This simulates attendance or HR-related data
text = "Employee missed lunch punch and arrived late"


# Convert the text into an embedding vector
# The model analyzes semantic meaning and returns numerical values
embedding = model.encode(text)


# Print success message
print("Embedding generated successfully!")


# Print the actual embedding vector
# This will output hundreds of decimal values
print(embedding)


# Print vector size
# Should equal 384 dimensions
# This matches PostgreSQL vector(384)
print(f"Vector length: {len(embedding)}")