# ============================================================
# FASTAPI IMPORTS
# ============================================================

# FastAPI framework
# Used to create REST APIs and backend services
from fastapi import FastAPI

# OpenAI AI import 
from openai import OpenAI


# ============================================================
# DATABASE IMPORTS
# ============================================================

# Operating system module
# Allows access to environment variables
import os


# PostgreSQL driver
# Used to connect Python to PostgreSQL
import psycopg2


# ============================================================
# ENVIRONMENT VARIABLE IMPORTS
# ============================================================

# Loads variables from .env file
# Example:
# DATABASE_URL=postgresql://...
from dotenv import load_dotenv


# ============================================================
# AI / NLP IMPORTS
# ============================================================

# Sentence Transformer model
# Used to generate embeddings from text
from sentence_transformers import SentenceTransformer


# ============================================================
# REQUEST VALIDATION IMPORTS
# ============================================================

# BaseModel validates incoming JSON requests
# Ensures required fields exist
from pydantic import BaseModel


# ============================================================
# CREATE FASTAPI APPLICATION
# ============================================================

# Creates the FastAPI server instance
# This object becomes the web application
app = FastAPI()


# ============================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================

# Reads values from .env file
load_dotenv()



# Read DATABASE_URL from environment variables
# Example:
# postgresql://postgres:password@host:5432/postgres
DATABASE_URL = os.getenv("DATABASE_URL")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
print ("Open AI KEY Loadded:", OPENAI_API_KEY[:10])

# Creation of Open AI Client
client = OpenAI (
    api_key = OPENAI_API_KEY
)

# ============================================================
# LOAD EMBEDDING MODEL
# ============================================================

# Load NLP model into memory
#
# IMPORTANT:
# This happens ONE TIME when server starts
#
# We do NOT want to reload the model
# every time a user calls an API
#
# Model outputs:
# 384-dimensional embeddings
model = SentenceTransformer("all-MiniLM-L6-v2")


# ============================================================
# REQUEST MODEL
# ============================================================

# Defines expected JSON request format
#
# Example request:
#
# {
#     "content": "Employees must take a lunch break."
# }
#
# FastAPI automatically validates this structure
class PolicyRequest(BaseModel):

    # Policy text submitted by user
    content: str

# ============================================================
# Semantic Search Request MODEL
# ============================================================
#Expected JSON format: 
#
# {
#   "query": "When do employees take lunch?"
# }
class SearchRequest(BaseModel):

    #Users natural language question:
    query:str

# ============================================================
# UPDATE POLICY REQUEST MODEL
# ============================================================
class UpdatePolicyRequest(BaseModel):
    #New policy content provided by user
    content:str

# ============================================================
# ASK REQUEST Request MODEL
# ============================================================
class AskRequest(BaseModel):

    question: str


# ============================================================
# ROOT ENDPOINT
# ============================================================

# GET /
#
# API homepage
#
# Used to verify server is running
@app.get("/")
def home():

    return {
        "message": "Welcome to the AI Timekeeping Platform API"
    }


# ============================================================
# HEALTH CHECK ENDPOINT
# ============================================================

# GET /health
#
# Common production endpoint
#
# Monitoring tools use this endpoint
# to determine whether the application
# is healthy and responding
@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "service": "AI Timekeeping Platform"
    }


# ============================================================
# CREATE POLICY ENDPOINT
# ============================================================

# POST /policies
#
# Purpose:
#
# 1. Receive policy text
# 2. Generate AI embedding
# 3. Store policy in PostgreSQL
# 4. Store vector in pgvector
# 5. Return newly created record ID
@app.post("/policies")
def create_policy(policy: PolicyRequest):

    try:

        # ====================================================
        # GENERATE EMBEDDING
        # ====================================================

        # Convert policy text into
        # 384-dimensional semantic vector
        embedding = model.encode(policy.content)


        # Convert NumPy array to Python list
        #
        # PostgreSQL vector insertion works
        # better with Python lists
        embedding_list = embedding.tolist()


        # ====================================================
        # CONNECT TO POSTGRESQL
        # ====================================================

        # Open database connection
        conn = psycopg2.connect(DATABASE_URL)


        # Create cursor object
        #
        # Cursor executes SQL statements
        cur = conn.cursor()


        # ====================================================
        # INSERT POLICY INTO DATABASE
        # ====================================================

        cur.execute(
            """
            INSERT INTO policy_embeddings
            (
                content,
                embedding
            )
            VALUES
            (
                %s,
                %s
            )
            RETURNING id;
            """,
            (
                policy.content,
                embedding_list
            )
        )


        # ====================================================
        # GET GENERATED UUID
        # ====================================================

        # PostgreSQL returns generated ID
        # from RETURNING id
        policy_id = cur.fetchone()[0]


        # ====================================================
        # SAVE TRANSACTION
        # ====================================================

        # Permanently save insert
        conn.commit()


        # ====================================================
        # CLEANUP
        # ====================================================

        # Close cursor
        cur.close()


        # Close database connection
        conn.close()


        # ====================================================
        # RETURN SUCCESS RESPONSE
        # ====================================================

        return {
            "message": "Policy created successfully",
            "policy_id": str(policy_id)
        }


    # ========================================================
    # ERROR HANDLING
    # ========================================================

    except Exception as e:

        return {
            "error": str(e)
        }
    
# ============================================================
# SEMANTIC SEARCH ENDPOINT
# ============================================================

@app.post("/semantic-search")
def semantic_search(search: SearchRequest):

    try:

        # Generate embedding for user question
        query_embedding = model.encode(search.query)

        # Convert NumPy array to Python list
        query_embedding_list = query_embedding.tolist()

        # Connect to PostgreSQL
        conn = psycopg2.connect(DATABASE_URL)

        # Create cursor
        cur = conn.cursor()

        # Search for most similar records
        cur.execute(
            """
            SELECT
                id,
                content,
                created_at,
                embedding <=> %s::vector AS distance
            FROM policy_embeddings
            ORDER BY distance
            LIMIT 3;
            """,
            (query_embedding_list,)
        )

        # Fetch all matching rows
        rows = cur.fetchall()

        # Close resources
        cur.close()
        conn.close()

        # Format results
        results = []

        for row in rows:

            results.append(
                {
                    "id": str(row[0]),
                    "content": row[1],
                    "created_at": str(row[2]),
                    "distance": float(row[3])
                }
            )

        return results

    except Exception as e:

        return {
            "error": str(e)
        }
    
    

# ============================================================
# GET ALL POLICIES
# ============================================================

@app.get("/policies")
def get_policies():

    try:

        # Connect to PostgreSQL database
        conn = psycopg2.connect(DATABASE_URL)

        # Create database cursor
        cur = conn.cursor()

        # Retrieve all policies
        cur.execute("""
            SELECT
                id,
                content,
                created_at
            FROM policy_embeddings
            ORDER BY created_at DESC;
        """)

        # Fetch all rows returned by SQL query
        rows = cur.fetchall()

        # Close database resources
        cur.close()
        conn.close()

        # Convert rows into JSON-friendly format
        policies = []

        for row in rows:

            policies.append(
                {
                    "id": str(row[0]),
                    "content": row[1],
                    "created_at": str(row[2])
                }
            )

        # Return all policies
        return policies

    except Exception as e:

        return {
            "error": str(e)
        }


# ============================================================
# GET POLICY BY ID
# ============================================================

@app.get("/policies/{policy_id}")
def get_policy_by_id(policy_id: str):

    try:
        #Connect to PostgreSQL
        conn = psycopg2.connect(DATABASE_URL)

        #Create cursor
        cur = conn.cursor()

        #Retrieve a single policy
        cur.execute(
            """
            Select 
                id,
                content,
                created_at
            From policy_embeddings
            Where id = %s;
            """,
            (policy_id,)
        )

        #Fetch one frow
        row = cur.fetchone()

        #Close Database resources 
        cur.close()
        conn.close()

        #If no policy exists
        if row is None:
            return {
                "message": "Policy not found"
            }
        
        #Return policy

        return {
            "id": str(row[0]),
            "content": row[1],
            "created_at": str(row[2])
        }
    
    except Exception as e:

        return {
            "errror": str(e)
        }
    

# ============================================================
# DELETE POLICY
# ============================================================


@app.delete("/policies/{policy_id}")
def delete_policy(policy_id: str):

    try:

        # Connect to PostgreSQL
        conn = psycopg2.connect(DATABASE_URL)

        # Create cursor
        cur = conn.cursor()

        # Check if policy exists
        cur.execute(
            """
            SELECT id
            FROM policy_embeddings
            WHERE id = %s;
            """,
            (policy_id,)
        )

        row = cur.fetchone()

        # If policy doesn't exist
        if row is None:

            cur.close()
            conn.close()

            return {
                "message": "Policy not found"
            }

        # Delete policy
        cur.execute(
            """
            DELETE FROM policy_embeddings
            WHERE id = %s;
            """,
            (policy_id,)
        )

        # Save changes
        conn.commit()

        # Close resources
        cur.close()
        conn.close()

        return {
            "message": "Policy deleted successfully"
        }

    except Exception as e:

        return {
            "error": str(e)
        }

# ============================================================
# UPDATE POLICY
# ============================================================

@app.put("/policies/{policy_id}")
def update_policy(
    policy_id: str,
    request: UpdatePolicyRequest
):

    try:

        # Connect to PostgreSQL
        conn = psycopg2.connect(DATABASE_URL)

        # Create cursor
        cur = conn.cursor()

        # Check if policy exists
        cur.execute(
            """
            SELECT id
            FROM policy_embeddings
            WHERE id = %s;
            """,
            (policy_id,)
        )

        row = cur.fetchone()

        # Policy not found
        if row is None:

            cur.close()
            conn.close()

            return {
                "message": "Policy not found"
            }

        # Generate NEW embedding from updated content
        embedding = model.encode(
            request.content
        ).tolist()

        # Update content and embedding
        cur.execute(
            """
            UPDATE policy_embeddings
            SET
                content = %s,
                embedding = %s
            WHERE id = %s;
            """,
            (
                request.content,
                embedding,
                policy_id
            )
        )

        # Save changes
        conn.commit()

        # Close resources
        cur.close()
        conn.close()

        return {
            "message": "Policy updated successfully",
            "policy_id": policy_id
        }

    except Exception as e:

        return {
            "error": str(e)
        }
    
# ============================================================
# ASK QUESTION USING RAG (RETRIEVAL AUGMENTED GENERATION)
# ============================================================

@app.post("/ask")
def ask_question(request: AskRequest):
    print ("ASK ENDPOINT HIT")

    try:

        # ----------------------------------------------------
        # STEP 1:
        # Generate embedding for the user's question
        #
        # Example:
        # "Can I work overtime without approval?"
        #
        # gets converted into a 384-dimensional vector
        # using the all-MiniLM-L6-v2 embedding model
        # ----------------------------------------------------

        query_embedding = model.encode(
            request.question
        )

        # Convert NumPy array into regular Python list
        # because psycopg2 cannot send NumPy arrays directly
        # to PostgreSQL
        query_embedding_list = query_embedding.tolist()

        print("STEP 1 COMPLETE")

        # ----------------------------------------------------
        # STEP 2:
        # Connect to PostgreSQL database
        # ----------------------------------------------------

        conn = psycopg2.connect(DATABASE_URL)

        # Create database cursor
        cur = conn.cursor()

        print("STEP 2 COMPLETE")

        # ----------------------------------------------------
        # STEP 3:
        # Perform semantic similarity search
        #
        # embedding <=> vector
        #
        # Uses pgvector cosine distance operator
        #
        # Lower distance = better match
        #
        # HNSW index helps make this search fast
        # ----------------------------------------------------

        cur.execute(
            """
            SELECT
                id,
                content,
                created_at,
                embedding <=> %s::vector AS distance
            FROM policy_embeddings
            ORDER BY distance
            LIMIT 3;
            """,
            (query_embedding_list,)
        )

        # Fetch top 3 most similar policies
        rows = cur.fetchall()

        print("STEP 3 COMPLETE")

        # ----------------------------------------------------
        # STEP 4:
        # Build context that will be sent to OpenAI
        #
        # Example:
        #
        # Employees must notify managers before
        # working overtime.
        #
        # Overtime is paid after 8 hours worked.
        #
        # Employees must take lunch after 6 hours.
        # ----------------------------------------------------

        context = ""

        for row in rows:

            context += row[1] + "\n\n"

        print("STEP 4 COMPLETE")

        # ----------------------------------------------------
        # STEP 5:
        # Send context + question to OpenAI
        #
        # This is the "Generation" portion of RAG
        #
        # Retrieval:
        #     PostgreSQL + pgvector
        #
        # Generation:
        #     OpenAI
        # ----------------------------------------------------

        response = client.responses.create(

            # OpenAI model
            model="gpt-4.1-mini",

            # Prompt sent to model
            input=f"""
You are a company policy assistant.

Only answer using the company policies provided below.

If the answer is not found in the policies,
say:

"I could not find that information in the company policies."

Company Policies:

{context}

Employee Question:

{request.question}
"""
        )

        print("STEP 5 COMPLETE")

        # ----------------------------------------------------
        # STEP 6:
        # Extract generated answer from OpenAI
        # ----------------------------------------------------

        answer = response.output_text

        print("Context:")
        print (context)

        print("Answer:")
        print(answer)


        # ----------------------------------------------------
        # STEP 7:
        # Close database resources
        # ----------------------------------------------------

        cur.close()

        conn.close()

        # ----------------------------------------------------
        # STEP 8:
        # Return final response
        # ----------------------------------------------------

        return {

            # Original user question
            "question": request.question,

            # AI generated answer
            "answer": answer,

            # Policies used as context
            # Helpful for debugging
            "context_used": context

        }

    except Exception as e:

        # Return any error encountered
        return {
            "error": str(e)
        }
        

        



