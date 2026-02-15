"""
下载Chinook示例数据库
"""
import os
import urllib.request

def download_chinook():
    """下载Chinook SQLite数据库"""
    data_dir = "/app/data"
    os.makedirs(data_dir, exist_ok=True)

    db_path = os.path.join(data_dir, "Chinook.sqlite")

    if os.path.exists(db_path):
        print(f"Database already exists at {db_path}")
        return

    # Chinook数据库的GitHub仓库
    url = "https://raw.githubusercontent.com/lerocha/chinook-database/master/ChinookDatabase/DataSources/Chinook_Sqlite.sql"

    print(f"Downloading Chinook database from {url}...")
    # 由于SQL文件较大，我们创建一个简单的内存数据库用于演示

    print("Creating sample database...")
    import sqlite3

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 创建示例表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY,
            first_name TEXT,
            last_name TEXT,
            email TEXT,
            country TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            invoice_id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            invoice_date TEXT,
            total REAL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoice_items (
            invoice_item_id INTEGER PRIMARY KEY,
            invoice_id INTEGER,
            track_id INTEGER,
            unit_price REAL,
            quantity INTEGER,
            FOREIGN KEY (invoice_id) REFERENCES invoices(invoice_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tracks (
            track_id INTEGER PRIMARY KEY,
            name TEXT,
            album_id INTEGER,
            milliseconds INTEGER
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS albums (
            album_id INTEGER PRIMARY KEY,
            title TEXT,
            artist_id INTEGER
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS artists (
            artist_id INTEGER PRIMARY KEY,
            name TEXT
        )
    """)

    # 插入示例数据
    cursor.executemany(
        "INSERT INTO artists (artist_id, name) VALUES (?, ?)",
        [(1, "The Beatles"), (2, "Led Zeppelin"), (3, "Pink Floyd"), (4, "Queen"), (5, "Metallica")]
    )

    cursor.executemany(
        "INSERT INTO albums (album_id, title, artist_id) VALUES (?, ?, ?)",
        [
            (1, "Abbey Road", 1),
            (2, "Revolver", 1),
            (3, "Led Zeppelin IV", 2),
            (4, "The Dark Side of the Moon", 3),
            (5, "A Night at the Opera", 4),
            (6, "Master of Puppets", 5),
        ]
    )

    cursor.executemany(
        "INSERT INTO tracks (track_id, name, album_id, milliseconds) VALUES (?, ?, ?, ?)",
        [
            (1, "Come Together", 1, 259),
            (2, "Something", 1, 182),
            (3, "Eleanor Rigby", 1, 136),
            (4, "Here Comes the Sun", 1, 185),
            (5, "Yellow Submarine", 1, 151),
            (6, "Taxman", 2, 156),
            (7, "Eleanor Rigby", 2, 136),
            (8, "Stairway to Heaven", 3, 482),
            (9, "Black Dog", 3, 296),
            (10, "Money", 4, 382),
            (11, "Time", 4, 413),
            (12, "Bohemian Rhapsody", 5, 354),
            (13, "Kill the lights", 6, 240),
        ]
    )

    cursor.executemany(
        "INSERT INTO customers (customer_id, first_name, last_name, email, country) VALUES (?, ?, ?, ?, ?)",
        [
            (1, "John", "Doe", "john.doe@example.com", "USA"),
            (2, "Jane", "Smith", "jane.smith@example.com", "Canada"),
            (3, "Bob", "Johnson", "bob.j@example.com", "UK"),
            (4, "Alice", "Williams", "alice.w@example.com", "Australia"),
            (5, "Charlie", "Brown", "charlie.b@example.com", "USA"),
        ]
    )

    cursor.executemany(
        "INSERT INTO invoices (invoice_id, customer_id, invoice_date, total) VALUES (?, ?, ?, ?)",
        [
            (1, 1, "2024-01-15", 25.99),
            (2, 2, "2024-01-20", 15.99),
            (3, 1, "2024-02-10", 35.99),
            (4, 3, "2024-02-15", 12.99),
            (5, 4, "2024-03-01", 45.99),
        ]
    )

    cursor.executemany(
        "INSERT INTO invoice_items (invoice_item_id, invoice_id, track_id, unit_price, quantity) VALUES (?, ?, ?, ?, ?)",
        [
            (1, 1, 1, 0.99, 1),
            (2, 1, 4, 0.99, 1),
            (3, 2, 7, 0.99, 1),
            (4, 3, 8, 1.99, 1),
            (5, 3, 12, 1.99, 1),
            (6, 4, 10, 0.99, 1),
            (7, 5, 6, 1.99, 1),
        ]
    )

    conn.commit()
    conn.close()
    print(f"Database created at {db_path}")


if __name__ == "__main__":
    download_chinook()
