import sqlite3
import redis

# SQLite setup (file-based, no server needed)
conn = sqlite3.connect('example.db')
c = conn.cursor()
c.execute('CREATE TABLE IF NOT EXISTS test (id INTEGER PRIMARY KEY, name TEXT)')
conn.commit()

# Redis setup (connect to redis container)
r = redis.Redis(host='redis', port=6379, db=0)
r.set('hello', 'world')
print('Redis value:', r.get('hello').decode())

print('SQLite and Redis setup complete.')
