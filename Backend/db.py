import sqlite3

conn = sqlite3.connect("mirror.db")
cursor = conn.cursor()

query = "CREATE TABLE IF NOT EXISTS sys_command( id integer primary key, name VARCHAR(100), path VARCHAR(1000))"
cursor.execute(query)

# query = "INSERT INTO sys_command VALUES(null,'word','C:\\ProgramData\\Microsoft\\Windows\\Start Menu\\Programs\\Word')"
# cursor.execute(query)
# conn.commit()

# query = "CREATE TABLE IF NOT EXISTS web_command(id integer primary key, name VARCHAR(100),url VARCHAR(1000))"
# cursor.execute(query)

# query = "INSERT INTO web_command VALUES(null,'youtube','https://www.youtube.com/en_in/')"
# cursor.execute(query)
# conn.commit()

# Testing module
app_name = "word"
cursor.execute('SELECT path FROM sys_command WHERE name IN (?)',(app_name,))
results = cursor.fetchall()
print(results[0][0])