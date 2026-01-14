# Knowledge Assistant API

A RAG-based API built with Django, Groq, and FAISS to answer questions from documents.

## Tech Stack
- **Backend:** Django & Django REST Framework
- **LLM:** Groq (Llama 3.3 70B) via LangChain
- **Vector DB:** FAISS
- **Embeddings:** HuggingFace (all-MiniLM-L6-v2)

## Setup

### 1. Environment Configuration
Create a `.env` file by copying the template:
```bash
cp .env.example .env
```
Update the `GROQ_API_KEY` in your `.env` file. You can generate one from the [Groq Console](https://console.groq.com/keys).

### 2. Run with Docker
```bash
docker-compose up --build
```

## Authentication
This API uses **JWT (JSON Web Token)** for secure authentication.

### Default Credentials
- **Username:** `admin`
- **Password:** `admin123`

1. **Get Tokens:**
   ```bash
   curl -X POST http://localhost:8000/api/token/ \
        -d "username=admin&password=admin123"
   ```
   *This returns an `access` token (short-lived) and a `refresh` token.*

2. **Use Token:**
   Add the following header to your requests: `Authorization: Bearer <your_access_token>`

   > [!IMPORTANT]
   > For JWT, you **MUST** include the word **`Bearer`** followed by a **space**.
   > 
   > **Correct:** `Authorization: Bearer <token>`
   > **Incorrect:** `Authorization: <token>`

## API Endpoints

### 1. Root Landing Page
- **URL:** `GET /`
- **Description:** Basic API information and available endpoints (Public).

### 2. Health Check
- **URL:** `GET /health/`
- **Description:** Returns system health status (Public).

### 3. Upload Document(s)
- **URL:** `POST /api/upload/`
- **Method:** `POST`
- **Auth Required:** Yes
- **Payload:** `files` (Multiple files, Multipart/form-data)
- **Description:** Processes one or more documents into the knowledge base.

### 4. Ask Question
- **URL:** `POST /api/ask-question/`
- **Method:** `POST`
- **Auth Required:** Yes
- **Payload:**
  ```json
  {
    "question": "What is the use of mitochondria?"
  }
  ```
- **Description:** RAG-based answer generation using the uploaded context.

### 5. Interactions Log
- **URL:** `GET /api/interactions/`
- **Method:** `GET`
- **Auth Required:** Yes
- **Description:** Lists all logged question-answer interactions.

## Documentation
- **Swagger UI:** `http://localhost:8000/docs/` (Use the "Authorize" button with your token)
- **Schema:** `http://localhost:8000/api/schema/`
