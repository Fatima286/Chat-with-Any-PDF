import streamlit as st
import requests

BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Chat with Any PDF", page_icon="📄")

if "session_id" not in st.session_state:
    st.session_state.session_id = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

st.title("📄 Chat with Any PDF")

uploaded_file = st.file_uploader("Upload a PDF", type="pdf")

if uploaded_file is not None:
    if st.button("Process PDF"):
        with st.spinner("Processing your PDF..."):
            files = {"doc_uploaded": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
            response = requests.post(f"{BACKEND_URL}/upload_Pdf", files=files)

        if response.status_code == 200:
            data = response.json()
            st.session_state.session_id = data["session_id"]
            st.write(st.session_state.session_id)
            st.session_state.chat_history = []  # clear old chat when a new doc is uploaded
            st.success("PDF processed! You can start asking questions.")
        else:

            st.error(f"Upload failed: {response.json().get('detail', 'Unknown error')}")

#______ASKING PART___________

st.divider()

 #this for loop for displaying prev chat interaction of this session on every re-run
if st.session_state.session_id is not None:
    for entry in st.session_state.chat_history:
        with st.chat_message("user"):
            st.write(entry["question"])
        with st.chat_message("assistant"):
            st.write(entry["answer"])
            with st.expander("View sources"):
                for chunk in entry["source_chunks"]:
                    st.markdown(f"**Page {chunk['page']}** (relevance: {chunk['score']:.2f})")
                    st.caption(chunk["text"][:300] + ("..." if len(chunk["text"]) > 300 else ""))
                    st.divider()

    question = st.chat_input("Ask a question about your PDF")

    if question:
        with st.chat_message("user"):
            st.write(question)

        with st.spinner("Thinking..."):
            payload = {"session_id": st.session_state.session_id, "question": question}
            response = requests.post(f"{BACKEND_URL}/ask", json=payload)

        if response.status_code == 200:
            data = response.json()
            answer = data["answer"]
            source_chunks = data["source_chunks"]

            with st.chat_message("assistant"):
                st.write(answer)
                with st.expander("View sources"):
                    for chunk in source_chunks:
                        st.markdown(f"**Page {chunk['page']}** (relevance: {chunk['score']:.2f})")
                        st.caption(chunk["text"][:300] + ("..." if len(chunk["text"]) > 300 else ""))
                        st.divider()

            st.session_state.chat_history.append({
                "question": question,
                "answer": answer,
                "source_chunks": source_chunks
            })
        else:
            st.error(f"Error: {response.json().get('detail', 'Unknown error')}")
else:
    st.info("Upload a PDF above to start chatting.")