from app.database import engine

try:
    with engine.connect() as connection:
        result = connection.exec_driver_sql("SELECT 1")
        print("PostgreSQL connection successful!")
        print("Database:", connection.engine.url.database)
        print("Test query:", result.scalar())
except Exception as e:
    print("Connection failed:", e)
