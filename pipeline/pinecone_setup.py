import os
from dotenv import load_dotenv
from pinecone import Pinecone,ServerlessSpec

load_dotenv()

pc = Pinecone(api_key=os.environ["PINECONE_API_KEY"])

INDEX_NAME = "chat-with-pdf"

def create_index_if_not_exists():
    existing_indexes = [idx["name"] for idx in pc.list_indexes()]
    
    if INDEX_NAME not in existing_indexes:
        pc.create_index(
            name=INDEX_NAME,
            dimension=384,  # matches BAAI/bge-small-en-v1.5
            metric="cosine",
            spec=ServerlessSpec(cloud="aws", region="us-east-1")
        )
        print(f"Created index: {INDEX_NAME} ")
    else:
        print(f"Index '{INDEX_NAME}' already exists, skipping creation")

    return pc.Index(INDEX_NAME)

