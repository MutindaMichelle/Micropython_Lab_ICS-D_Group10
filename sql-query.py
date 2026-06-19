import sqlite3
conn = sqlite3.connect("iot_lab_data.db")
cursor = conn.cursor()
cursor.execute("SELECT * FROM sensor_readings LIMIT 12;")
for row in cursor.fetchall():
    print(row)
conn.close()