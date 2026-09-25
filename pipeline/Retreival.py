from pinecone import Pinecone
import os
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from pipeline.embedding_model import embedding_obj

load_dotenv()
pinecone_obj=Pinecone(os.environ["PINECONE_API_KEY"])

#reading/accessing the index=chat-with-pdf
indx_obj=pinecone_obj.index(name="chat-with-pdf", host="https://chat-with-pdf-xoo86o6.svc.aped-4627-b74a.pinecone.io")




def embed_query(query:str):

    query_vector=embedding_obj.embed_query(query) #Returns a vector for the query string
    return query_vector

def Similarity_search(query_vector,top_k,):

    results=indx_obj.query(
        namespace="__default__",
        vector=query_vector,
        include_metadata=True,
        include_values=False,
        top_k=top_k
    )
    return results


def build_chunks(results):

    chunks=[
        {'text':match["metadata"]["text"], 'page':match["metadata"]["page"], 'score':match["score"]} 
        for match in results["matches"]
        ]

    return chunks

def Retrieve_context(Question:str):

    #testing the functions

    query_vector=embed_query(Question)
    results=Similarity_search(query_vector,top_k=5)
    #print(results["matches"][0]) #results is a dictinary with a key called matches which is a list of dictionaries. Each dictionary contains the metadata and score for each match. 
    chunks=build_chunks(results)
    context="\n\n".join(chunk["text"] for chunk in chunks)
    return context,chunks
    #print("\n\nContext:\n",context)


