from datetime import datetime
import sqlite3

import config  


# comes from config.get_db_path(), so it no longer depends on which folder
# the program was started from.
def _connect():
    """Open the configured database, creating its folder first if needed."""
    db_path = config.get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True) # creating the parent directory of the database path, if parent directory is not already exist
    return sqlite3.connect(db_path, check_same_thread=False) # if the databse file already exists, SQLite opens it OR if the database file does not exists, SQLite creates it at db_path 
    # check_same_thread=False allows the connection to be used from threads other than the one that created it.

def init_db(): # The purpose of this function is to make sure the database has a table called task_logs where EcoDusk AI can store task records.
    """Creates a local SQLite file and sets up a clean data table

    to permanently log every software task our AI manages.
    """
    # FIX: Implemented context manager 'with' pattern for auto-closing channels safely
    with _connect() as conn:  # The connection returned by _connect() is stored in conn
        # this now opens up the connection
        cursor = conn.cursor() # A cursor is an object used to execute SQL commands through the database connection.
        # The with statement manages the database transaction: if the operations succeed, it commits changes; if an exception occurs, it rolls back the transaction.

        # Define our data columns using standard SQL commands
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS task_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_name TEXT NOT NULL,
                engineering_team TEXT NOT NULL,
                ai_classification TEXT NOT NULL,
                scheduled_hour INTEGER NOT NULL,
                carbon_saved_pct REAL NOT NULL,
                timestamp TEXT NOT NULL
            )
        """)
        # Connections using context managers automatically commit updates
    print("📁 Database System: Audit logs table initialized successfully.")


def log_task(task_name: str, team: str, classification: str, hour: int, savings: float):
    """Inserts a newly processed task snapshot record straight into our permanent local file."""
        # every new task is stored in current time

    # generates the current timestamp using the curent data and time and formats it as text -> result is stored in current_time
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # FIX: Enforced clean context manager pattern with multi-thread configurations enabled
    with _connect() as conn:  # log_task() function calls _connect() to get the connection to the database -> this conection is stpred in conn
        cursor = conn.cursor() # cursor uses that connection and executes the SQL commands 
        cursor.execute( # here we have created an SQL command using cursor. THis command instructs SQLite to insert a new row into the task_logs table
            """
            INSERT INTO task_logs (task_name, engineering_team, ai_classification, scheduled_hour, carbon_saved_pct, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        """,
            (task_name, team, classification, hour, savings, current_time),
        ) # supplying the values task_name, classification...... ti the task_logs table.


def get_all_logs():
    """Fetches every single historic record stored inside our database table."""
    # FIX: Enforced clean context manager pattern with multi-thread configurations enabled
    with _connect() as conn:  # Opens the database connection to the SQLite database.
        cursor = conn.cursor()  # creating a cursor
        cursor.execute(  # cursor is used to give the following SQL commands
            "SELECT task_name, engineering_team, ai_classification, scheduled_hour, carbon_saved_pct, timestamp FROM task_logs ORDER BY id DESC" # the records are arranged by their IDs in descending order.
        )
        rows = cursor.fetchall() # fetchall() retrieves all rows returned by the query and stores them in rows.
        return rows


# Automatically run the initializer once when this file is referenced
init_db()
