import os

ELASTICSEARCH_URL = os.getenv(
    "ELASTICSEARCH_URL",
    "http://localhost:9200"
)

MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://admin:ecommerce_dev_password@localhost:27017/"
    "?authSource=admin"
)

REDIS_URL = os.getenv(
    "REDIS_URL",
    "redis://localhost:6379/0"
)