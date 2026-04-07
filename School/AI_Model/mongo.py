from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")
db = client["school_ai"]

lessons_collection = db["lessons"]

