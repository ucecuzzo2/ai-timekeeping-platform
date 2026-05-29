# Import operating system module
# Used to access environment variables
import os


# PostgreSQL database driver
# Allows Python to connect to PostgreSQL
import psycopg2


# Loads variables from .env file
from dotenv import load_dotenv


# AI embedding library
# Used to generate semantic embeddings
from sentence_transformers import SentenceTransformer


# Load environment variables from .env
load_dotenv()


# Read DATABASE_URL from environment variables
DATABASE_URL = os.getenv("DATABASE_URL")


# Load pretrained embedding model
# This model outputs 384-dimensional vectors
model = SentenceTransformer('all-MiniLM-L6-v2')


# Example workforce policy documents
# These simulate HR policies stored in enterprise systems
documents = [

    "Employees must take a lunch break after 5 hours worked.",

    "Overtime is paid after 8 hours in a single workday.",

    "Employees are required to clock in before starting work.",

    "Missing time punches must be corrected within 24 hours.",

    "Remote employees must submit weekly time reports."

]


try:

    # Create PostgreSQL connection
    conn = psycopg2.connect(DATABASE_URL)


    # Create cursor object
    cur = conn.cursor()


    # Loop through each document
    for doc in documents:

        # Generate embedding vector from text
        embedding = model.encode(doc)


        # Convert NumPy array to Python list
        # PostgreSQL vector insertion works better with lists
        embedding_list = embedding.tolist()


        # SQL insert statement
        insert_query = """
        INSERT INTO policy_embeddings (content, embedding)
        VALUES (%s, %s);
        """


        # Execute insert query
        cur.execute(insert_query, (doc, embedding_list))


        # Print inserted document
        print(f"Inserted document: {doc}")


    # Commit all inserts to database
    conn.commit()


    # Print success message
    print("\nAll embeddings inserted successfully!")


    # Close cursor
    cur.close()


    # Close database connection
    conn.close()


except Exception as e:

    # Print error message if failure occurs
    print("Insertion failed:")


    # Print actual exception
    print(e)