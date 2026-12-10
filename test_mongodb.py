
from app.database.mongodb import check_connection, database

if check_connection():
    print("MongoDB Atlas connected successfully!")
    print(f"Database selected: {database.name}")
else:
    print("MongoDB connection failed!")
