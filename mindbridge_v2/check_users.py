from pymongo import MongoClient
import os

MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/mindbridge')
client = MongoClient(MONGO_URI)
db = client.mindbridge
users = db.users

print("Listing users:")
for user in users.find():
    print(f"Username: {user['username']}, Email: {user['email']}")
