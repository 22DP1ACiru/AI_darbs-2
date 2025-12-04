import sqlite3

conn = sqlite3.connect('shop.db')
cursor = conn.cursor()

cursor.execute('''CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY,
    name TEXT,
    description TEXT,
    price REAL
)''')

products = [
    ('MacBook Pro', 'Jaudīgs klēpjdators', 2499.99),
    ('iPhone 15 Pro', 'Apple viedtālrunis', 1299.99),
    ('iPad Pro', 'Planšetdators', 1199.99),
    ('AirPods Pro', 'Bezvadu austiņas', 249.99),
    ('Apple Watch', 'Viedpulkstenis', 449.99)
]

cursor.executemany('INSERT OR IGNORE INTO products (name, description, price) VALUES (?, ?, ?)', products)
conn.commit()
conn.close()

print("✅ Datubāze izveidota ar 5 produktiem!")
