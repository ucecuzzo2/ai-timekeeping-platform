import os  # Imports Python's built-in operating system module for environment variable access

import psycopg2  # PostgreSQL database driver used for connecting Python to PostgreSQL

from dotenv import load_dotenv  # Imports function that loads variables from a .env file


load_dotenv()  # Reads the .env file and loads variables into the environment


DATABASE_URL = os.getenv("DATABASE_URL")  
# Retrieves the DATABASE_URL value from environment variables
# Example:
# DATABASE_URL=postgresql://postgres:password@host:5432/postgres


try:
    # Starts a try block to catch errors safely

    conn = psycopg2.connect(DATABASE_URL)
    # Creates a connection to the PostgreSQL database using the DATABASE_URL

    cur = conn.cursor()
    # Creates a cursor object
    # Cursor is used to execute SQL queries

    cur.execute("SELECT version();")
    # Executes SQL query against PostgreSQL
    # This query asks PostgreSQL to return its database version

    version = cur.fetchone()
    # Retrieves one row from the query result
    # Example:
    # ('PostgreSQL 17.6 ...',)

    print("Connected successfully!")
    # Prints success message if database connection works

    print(version)
    # Prints the PostgreSQL version returned from the query

    cur.close()
    # Closes the cursor to free database resources

    conn.close()
    # Closes the database connection cleanly


except Exception as e:
    # If ANY error happens inside the try block,
    # execution jumps here

    print("Connection failed:")
    # Prints failure message

    print(e)
    # Prints the actual error message for debugging