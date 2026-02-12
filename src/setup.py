from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.store.postgres import PostgresStore
import psycopg

DATABASE_URL = "postgresql://rag_flow:infini_rag_flow@localhost:5432/langgraph"

def get_db_connection():
    return psycopg.connect(DATABASE_URL)



def init_db():
    conn = psycopg.connect(DATABASE_URL)
    conn.autocommit = True # autocommit is often required for the setup method

    # Create the saver instance
    session_memory = PostgresSaver(conn)
    long_term_memory = PostgresStore(conn)
    # Run the setup method to create tables and run migrations
    try:
        session_memory.setup()
        long_term_memory.setup()
        print("LangGraph PostgreSQL tables and migrations are complete.")
    except Exception as e:
        print(f"Database setup or migration failed: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    init_db()




