import sqlite3


def initialize_database(db_path="faultlab.db"):
    conn=sqlite3.connect(db_path)
    print("Database connected successfully")
    cur=conn.cursor()
    cur.execute('''
            CREATE TABLE IF NOT EXISTS api_checks (
                id INTEGER PRIMARY KEY,
                url TEXT,
                status_code INTEGER,
                response_time_ms REAL,
                error_type TEXT
            )
        ''')
    

    conn.commit()
    print ("Database initialized successfully")
    conn.close()

def save_result(url, status_code, response_time, error_type=None, db_path="faultlab.db"):


    conn=sqlite3.connect(db_path)
    cur=conn.cursor()
    cur.execute("INSERT INTO api_checks (url, status_code, response_time_ms, error_type) VALUES(?,?,?,?)",  
                (url,status_code, response_time, error_type))
    
    conn.commit()
    
    print ("Result saved successfully")

    conn.close()
