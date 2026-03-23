import mysql.connector

def make_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="actowiz",
        database="booksToscrape"    # <-- change this
    )
    return conn

def create_table(url_table_name,books_table_name):
    q_url = f"""
        CREATE TABLE IF NOT EXISTS {url_table_name} (
        id            INT PRIMARY KEY AUTO_INCREMENT,
        url VARCHAR(500),
        status VARCHAR(100)
       
        )
        """
    q_books=f"""
        CREATE TABLE IF NOT EXISTS {books_table_name}(
        id            INT PRIMARY KEY AUTO_INCREMENT,
        page_no VARCHAR(100),
        name VARCHAR(500),
        prod_url VARCHAR(500),
        imageUrl VARCHAR(500),
        price VARCHAR(100),
        availability VARCHAR(100)
        )
"""
    conn = make_connection()
    cursor = conn.cursor()
    cursor.execute(q_url)
    cursor.execute(q_books)
    conn.commit()
    conn.close()

def update_status(table_name,status,url):
    conn = make_connection()
    cursor = conn.cursor()
    q=f"UPDATE {table_name} SET status=%s WHERE url=%s"
    cursor.execute(q,(status,url))
    conn.commit()

def fetch_url(table_name):
    conn = make_connection()
    cursor = conn.cursor()
    q = f"SELECT url,id FROM {table_name} where status='pending'"
    cursor.execute(q)
    rows = cursor.fetchall()
    conn.close()
    for row in rows:
        yield row[0],row[1]

def insert_into_db(table_name: str, data: list,batch_size:int=100):
    rows = [item.model_dump() for item in data]

    cols = ", ".join(rows[0].keys())
    placeholders = ", ".join(['%s'] * len(rows[0]))
    q = f"INSERT INTO {table_name} ({cols}) VALUES ({placeholders})"
    conn = make_connection()
    cursor = conn.cursor()
    total = len(rows)
    for i in range(0, total, batch_size):
        batch = rows[i:i + batch_size]
        values = [tuple(row.values()) for row in batch]
        cursor.executemany(q, values)
        conn.commit()
        print(f"  DB Batch {i // batch_size + 1}: inserted {len(batch)} rows ({i + len(batch)}/{total})")

    cursor.close()
    conn.close()
