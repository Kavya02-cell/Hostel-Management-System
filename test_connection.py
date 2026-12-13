
from database import get_connection

connection = get_connection()

if connection:
    cursor = connection.cursor()

    cursor.execute("SELECT DATABASE(), VERSION()")

    result = cursor.fetchone()

    print("Database name:", result[0])
    print("MySQL version:", result[1])

    cursor.close()
    connection.close()

    print("Connection test completed successfully!")

else:
    print("Please check your database settings.")