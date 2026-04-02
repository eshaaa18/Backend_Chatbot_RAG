# Backend Chatbot with RAG (Retrieval-Augmented Generation)

This project is a FastAPI-based backend chatbot that uses Retrieval-Augmented Generation (RAG) to answer questions from uploaded documents such as PDFs and text files. It supports intelligent querying, question generation, and context-aware responses.

---

## Features

* Upload and process PDFs and text documents
* Chunking and embedding of documents
* Semantic search using vector embeddings
* Chat-based question answering
* Automatic question generation from documents
* Authentication and session management
* FastAPI backend with Swagger UI

---

## Project Structure

```
BackendChatbot/
│── uploads/              # Uploaded documents
│── auth.py               # Authentication logic
│── backend1.py           # Core backend logic
│── chat.py               # Chat handling
│── chunking.py           # Text chunking
│── config.py             # Configurations
│── documents.py          # Document storage
│── embedding.py          # Embedding generation
│── health.py             # Health check API
│── main.py               # FastAPI entry point
│── notes.py              # Notes handling
│── pyqs.py               # Previous questions
│── ques.py               # Question generation
│── rag_service.py        # RAG pipeline
│── security.py           # Security utilities
│── session_store.py      # Session management
```

---

## Installation

1. Clone the repository:

```
git clone https://github.com/eshaaa18/Backend_Chatbot_RAG.git
cd Backend_Chatbot_RAG
```

2. Create a virtual environment:

```
python -m venv venv
venv\Scripts\activate
```

3. Install dependencies:

```
pip install -r requirements.txt
```

4. Create a `.env` file and add your API keys:

```
OPENAI_API_KEY=your_api_key_here
```

---

## Running the Application

Start the FastAPI server:

```
uvicorn main:app --reload
```

Access API documentation:

```
http://127.0.0.1:8000/docs
```

---

## How It Works

1. Documents are uploaded and stored.
2. Text is cleaned and split into chunks.
3. Embeddings are generated for each chunk.
4. User queries are matched with relevant chunks.
5. The model generates responses using retrieved context.

---

## Future Improvements

* Integration with a frontend interface
* Support for more document formats
* Improved ranking and retrieval techniques
* Deployment using cloud services

---

## License

This project is for educational and development purposes.
