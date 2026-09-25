
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
import pymupdf 
#document loading
from pipeline.pinecone_setup import create_index_if_not_exists
from pipeline.embedding_model import embedding_obj

index_obj=create_index_if_not_exists()
# → creates the index (first run) or connects to the existing one (later runs)
# → either way, returns a live Index object pointing at "chat-with-pdf"

def clear_Index(index_obj:object):
    stats=index_obj.describe_index_stats()
    if stats["total_vector_count"]>0:
        print(f"Clearing index  with {stats['total_vector_count']} vectors...")
        index_obj.delete(delete_all=True)
    else:
        print(f"Index is already empty, no need to clear.")

def extract_text(doc:pymupdf.Document):
    dic={}
    for page_number in range(doc.page_count):
       page=doc.load_page(page_number)
       text=page.get_text()
       dic[page_number+1]=text
    return dic

def split_Text(dic:dict): 
    splitter_object=RecursiveCharacterTextSplitter(chunk_size=1000,chunk_overlap=200)
    page_chunks={}
    for page_num,page_content in dic.items():
        page_chunks[page_num]=splitter_object.split_text(page_content) #split_text returns a list of chunks for each page dic={1:[chunk1,chunk2,...],2:[chunk1,chunk2,...],...}
    return page_chunks

def embedding_chunks(chunks:dict):
    result={}
    
    for page_num,page_chunks in chunks.items():#page_chunks is a list (of strings) of chunks for each page
        vectors=embedding_obj.embed_documents(page_chunks) #returns a list of vectors for each chunk in page_chunks
        result[page_num]=list(zip(page_chunks,vectors)) #result={1:[(chunk1 (this is the raw text),vector1),(chunk2,vector2),...],2:[(chunk1,vector1),(chunk2,vector2),...],...}
    return result

def store_in_pinecone(embedded_chunks:dict,index_obj:object):

    vectors_to_upsert = []
    i = 1
    for page_num, pairs in embedded_chunks.items():
        for text, vector in pairs:
            vectors_to_upsert.append({
                "id": f"chunk-{i}",
                "values": vector,
                "metadata": {"text": text, "page": page_num}
            })
            i += 1
    index_obj.upsert(vectors=vectors_to_upsert)
    print("upserted")

    
  



def process_pdf(file_bytes): #doc=pymupdf.open("EML.pdf")
    try:
        clear_Index(index_obj)
        # → wipes all VECTORS inside that index
        # → the index itself (name, dimension=384, metric=cosine, region) is untouched
        # → index_obj is still a valid, usable reference to that same index afterward
        doc = pymupdf.open(stream=file_bytes, filetype="pdf")
        text=extract_text(doc)
        chunks=split_Text(text)
        #embedding chunks and storing in pinecone
        embedded_chunks=embedding_chunks(chunks)
        store_in_pinecone(embedded_chunks,index_obj)
        doc.close()

        #Raw Text and Chunks printing
        """ for page_num,page_text in text.items():
            print(f"{page_num} :{page_text}")"""
        
        """ for page_num,page_chunks in chunks.items():
            print(f"Page number {page_num} has {len(page_chunks)} chunks and type of chunks is {type(page_chunks)}, lenght={len(page_chunks)}")
            for i,chunk in enumerate(page_chunks,start=1):
                print(f"chunk{i} : {chunk}")"""
       
    except Exception as e:
        print(f"Error: {e}")
        raise e