import os
from pymongo import MongoClient

# Configurable via variables de entorno:
#   MONGO_URI        — cadena de conexión  (default: mongodb://localhost:27017)
#   MONGO_DB         — nombre de la base   (default: covid19_queretaro)
#   MONGO_COLLECTION — nombre de la colección (default: registros)

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME   = os.getenv("MONGO_DB", "covid19_queretaro")
COLL_NAME = os.getenv("MONGO_COLLECTION", "registros")

client     = MongoClient(MONGO_URI)
db         = client[DB_NAME]
collection = db[COLL_NAME]
