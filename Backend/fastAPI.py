from fastapi import FastAPI, HTTPException, UploadFile,File
import uuid
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pipeline.Indexing import process_pdf
from pipeline.Retreival import Retrieve_context
from pipeline.LLM_calling import get_answer


MAX_FILE_SIZE = 200 * 1024 * 1024  # 10 MB, adjust as you like

class AskRequest(BaseModel):
    session_id: str
    question: str
    
app=FastAPI()

app.add_middleware(
        CORSMiddleware,     
        allow_origins=["http://localhost:8501"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"]
)
 

current_session_id:str|None=None

@app.post("/upload_Pdf")

def upload_pdf(doc_uploaded:UploadFile=File(...)):
    global current_session_id

    if doc_uploaded.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")

    file_bytes = doc_uploaded.file.read()
    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail=f"File too large. Max size is {MAX_FILE_SIZE // (1024*1024)}MB")


    
    try:
        process_pdf(file_bytes)  # nwwo passing bytes directly to process_pdf instead of the UploadFile object
    except Exception as e:
        raise HTTPException(status_code=400, detail="Invalid or corrupt PDF file")
    current_session_id=str(uuid.uuid4())
    return {"message":"PDF uploaded and processed successfully",
            "session_id":current_session_id}
        
@app.post("/ask")
def ask_question(request:AskRequest): #Question is from user from frontend
    if current_session_id is None:
        raise HTTPException(status_code=400, detail="No document has been uploaded yet")
    elif request.session_id!=current_session_id:
            raise HTTPException(status_code=400, detail="This session's document is no longer active, please re-upload")
    try:
        #call retrieval 
        context,chunks=Retrieve_context(request.question)
        #call LLM
        answer=get_answer(request.question,context)
        return {"answer": answer, "source_chunks": chunks} #source_chunks is for metadata
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing the question: {str(e)}")

@app.get("/health")
def health_check():

    return {"status":"Server is running fine"}