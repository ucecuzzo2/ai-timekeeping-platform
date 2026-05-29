# Import operating system utilities
# Used for environment variable access
import os


# PostgreSQL database driver
# Allows Python to communicate with PostgreSQL
import psycopg2


# Loads .env variables
from dotenv import load_dotenv


# AI embedding model library
# Used for converting text into embeddings
from sentence_transformers import SentenceTransformer


# Load environment variables from .env
load_dotenv()


# Read database connection string
DATABASE_URL = os.getenv("DATABASE_URL")


# Load embedding model
# MUST match the same model used during insertion
# Otherwise vector dimensions or semantic space may differ
model = SentenceTransformer('all-MiniLM-L6-v2')


# User search query
# Simulates a real user asking a question
query = "What are the rules for lunch breaks?"


# Convert query into embedding vector
# This transforms the query into semantic coordinates
query_embedding = model.encode(query)


# Convert NumPy array into regular Python list
# PostgreSQL vector operations work better with Python lists
query_embedding_list = query_embedding.tolist()


try:

    # Create PostgreSQL connection
    conn = psycopg2.connect(DATABASE_URL)


    # Create cursor object
    cur = conn.cursor()


    # Semantic similarity search query
    #
    # <-> = pgvector distance operator
    #
    # Smaller distance means:
    # more semantically similar
    #
    # ORDER BY distance ASC:
    # closest meaning first
    #
    # LIMIT 3:
    # return top 3 closest matches
    search_query = """
    SELECT
        id,
        content,
        created_at,
        embedding <-> %s::vector AS similarity_distance
    FROM policy_embeddings
    ORDER BY similarity_distance
    LIMIT 3;
    """


    # Execute semantic similarity search
    cur.execute(search_query, (query_embedding_list,))


    # Fetch returned rows
    results = cur.fetchall()


    # Print title
    print("\nSemantic Search Results:\n")


    # Loop through each returned row
    for row in results:

        # Extract columns
        record_id = row[0]
        content = row[1]
        created_at = row[2]
        similarity_distance = row[3]


        # Print formatted results
        print(f"Record ID: {record_id}")
        print(f"Content: {content}")
        print(f"Created At: {created_at}")
        print(f"Similarity Distance: {similarity_distance}")
        print("-" * 60)


    # Close cursor
    cur.close()


    # Close DB connection
    conn.close()


except Exception as e:

    # Print failure message
    print("Semantic search failed:")


    # Print actual exception
    print(e)