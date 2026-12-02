import os

from neo4j import GraphDatabase
from dotenv import load_dotenv


load_dotenv()


def get_driver():
    return GraphDatabase.driver(
        os.environ["NEO4J_URI"],
        auth=(
            os.environ["NEO4J_USER"],
            os.environ["NEO4J_PASSWORD"],
        ),
    )


def verify_connection():
    with get_driver() as driver:
        driver.verify_connectivity()

    return True


if __name__ == "__main__":
    verify_connection()
    print("Connected to Neo4j successfully.")