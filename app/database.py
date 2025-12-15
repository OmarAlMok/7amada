"""
database.py: SQLite Knowledge Base Module for 7amada AI
Handles persistent storage and retrieval of learned question-answer pairs.
"""

import sqlite3
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Tuple


# Database file path
DB_FILE = Path(__file__).parent / "knowledge_base.db"


def init_db() -> None:
    """
    Initialize the SQLite database and create the knowledge table if it doesn't exist.
    Called once on application startup.
    
    Table Schema:
    - id: Unique identifier (auto-increment primary key)
    - query_text: The user's question or topic (UNIQUE to prevent duplicates)
    - answer_text: The AI's stored answer
    - timestamp: When the knowledge was added (auto-set to current time)
    """
    try:
        conn = sqlite3.connect(str(DB_FILE))
        cursor = conn.cursor()
        
        # Create knowledge table with proper schema
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS knowledge (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query_text TEXT NOT NULL UNIQUE,
                answer_text TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        print(f"Database initialized successfully at {DB_FILE}")
    except sqlite3.Error as e:
        print(f"Database initialization error: {e}")
    finally:
        conn.close()


async def get_answer(query: str) -> Optional[str]:
    """
    Asynchronously search the knowledge base for a close match to the user's query.
    Uses keyword-based matching to find relevant stored answers.
    
    Args:
        query (str): The user's question or topic to search for
        
    Returns:
        Optional[str]: The stored answer if found, None otherwise
    """
    # Run the blocking database operation in a separate thread pool
    loop = asyncio.get_event_loop()
    
    def _search_db():
        try:
            conn = sqlite3.connect(str(DB_FILE))
            cursor = conn.cursor()
            
            # Normalize the query for matching
            query_normalized = query.lower().strip()
            
            # First, try exact match (ignoring case)
            cursor.execute(
                "SELECT answer_text FROM knowledge WHERE LOWER(query_text) = ? LIMIT 1",
                (query_normalized,)
            )
            result = cursor.fetchone()
            if result:
                return result[0]
            
            # If no exact match, search for keyword matches
            # Split query into keywords and search for records containing multiple keywords
            keywords = query_normalized.split()
            if not keywords:
                return None
            
            # Build a flexible search using LIKE with OR clauses
            placeholders = " OR ".join([f"LOWER(query_text) LIKE ?" for _ in keywords])
            search_terms = [f"%{kw}%" for kw in keywords]
            
            cursor.execute(
                f"SELECT answer_text FROM knowledge WHERE {placeholders} LIMIT 1",
                search_terms
            )
            result = cursor.fetchone()
            return result[0] if result else None
            
        except sqlite3.Error as e:
            print(f"Database search error: {e}")
            return None
        finally:
            conn.close()
    
    return await loop.run_in_executor(None, _search_db)


async def add_knowledge(query: str, answer: str) -> Tuple[bool, str]:
    """
    Asynchronously add a new question-answer pair to the knowledge base.
    If the query already exists, it will be skipped (UNIQUE constraint).
    
    Args:
        query (str): The user's question or topic
        answer (str): The AI's answer to store
        
    Returns:
        Tuple[bool, str]: (success: bool, message: str)
            - (True, confirmation message) if successfully added
            - (False, error message) if insertion failed
    """
    loop = asyncio.get_event_loop()
    
    def _insert_db():
        try:
            conn = sqlite3.connect(str(DB_FILE))
            cursor = conn.cursor()
            
            # Insert the new knowledge pair
            cursor.execute(
                """
                INSERT INTO knowledge (query_text, answer_text)
                VALUES (?, ?)
                """,
                (query, answer)
            )
            conn.commit()
            return True, f"Knowledge saved successfully: '{query}'"
            
        except sqlite3.IntegrityError:
            # UNIQUE constraint violation: query already exists
            return False, f"This information is already in my knowledge base."
        except sqlite3.Error as e:
            print(f"Database insertion error: {e}")
            return False, f"Error saving knowledge: {str(e)}"
        finally:
            conn.close()
    
    return await loop.run_in_executor(None, _insert_db)


async def get_all_knowledge() -> List[Tuple[str, str]]:
    """
    Retrieve all stored question-answer pairs from the knowledge base.
    Useful for debugging or exporting learned information.
    
    Returns:
        List[Tuple[str, str]]: List of (query, answer) tuples
    """
    loop = asyncio.get_event_loop()
    
    def _fetch_all():
        try:
            conn = sqlite3.connect(str(DB_FILE))
            cursor = conn.cursor()
            
            cursor.execute("SELECT query_text, answer_text FROM knowledge ORDER BY timestamp DESC")
            results = cursor.fetchall()
            return results
            
        except sqlite3.Error as e:
            print(f"Database fetch error: {e}")
            return []
        finally:
            conn.close()
    
    return await loop.run_in_executor(None, _fetch_all)


async def delete_knowledge(query: str) -> Tuple[bool, str]:
    """
    Remove a question-answer pair from the knowledge base.
    
    Args:
        query (str): The query to delete
        
    Returns:
        Tuple[bool, str]: (success: bool, message: str)
    """
    loop = asyncio.get_event_loop()
    
    def _delete_db():
        try:
            conn = sqlite3.connect(str(DB_FILE))
            cursor = conn.cursor()
            
            cursor.execute("DELETE FROM knowledge WHERE LOWER(query_text) = ?", (query.lower(),))
            conn.commit()
            
            if cursor.rowcount > 0:
                return True, f"Knowledge deleted successfully."
            else:
                return False, f"No matching knowledge found to delete."
            
        except sqlite3.Error as e:
            print(f"Database deletion error: {e}")
            return False, f"Error deleting knowledge: {str(e)}"
        finally:
            conn.close()
    
    return await loop.run_in_executor(None, _delete_db)
