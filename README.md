# AI Career Assistant 🚀

An AI-powered career management platform that helps job seekers manage applications, analyze resumes, understand skill gaps, and improve their job search with Generative AI.

## Overview

AI Career Assistant is a full-stack application built around **React micro-frontends, Java Spring Boot services, and a Python-based AI service**. It combines core career-management functionality with document intelligence and Retrieval-Augmented Generation (RAG).

The Java application provides the core platform capabilities, including authentication, resume management, and job application tracking. The Python FastAPI service in `python-ai-service/` provides a dedicated AI workflow for document ingestion, embeddings, semantic retrieval, and evidence-grounded responses.

The Java and Python services currently run as separate components; end-to-end integration between them is a planned next step.

## Key Features

- **User Authentication:** Registration and login using JWT-based authentication and BCrypt password hashing in the Java application.
- **Resume Management:** Upload and manage resumes, with document text extraction using Apache Tika in the Java backend.
- **AI Resume Analysis:** Generate resume insights using Spring AI and locally hosted Ollama models.
- **Job Management:** Track job applications and their progress through application statuses.
- **Job Matching Workflows:** Support workflows that help users assess their suitability for opportunities.
- **Asynchronous Processing:** Kafka-based asynchronous processing for resume-analysis workflows.
- **RAG-based Resume Intelligence:** Ingest PDF, DOCX, and TXT content, split it into chunks, generate embeddings, retrieve relevant passages, and generate answers grounded in retrieved context.
- **Resume-to-Job Skill-Gap Analysis:** A Python API workflow that compares resume information with job-related context using retrieval-augmented generation.
- **Micro-Frontend Architecture:** Independently organized frontend modules for authentication, jobs, and resumes.

## Technology Stack

### Frontend
- React.js
- JavaScript / TypeScript
- Tailwind CSS
- Vite
- Module Federation

### Java Backend
- Java 21
- Spring Boot
- Spring Security
- Spring Data JPA / Hibernate
- Spring AI
- Apache Kafka
- Apache Tika
- REST APIs

### Python AI Service
- Python 3.11
- FastAPI
- Pydantic
- PyMuPDF
- python-docx
- Ollama API
- Embeddings with `nomic-embed-text`
- LLM generation with `qwen2.5:3b`

### Database & Retrieval
- PostgreSQL
- pgvector for vector storage and similarity search
- SQL / relational data persistence

### Security, DevOps & Tools
- JWT Authentication
- BCrypt Password Hashing
- Docker / Docker Compose (Python AI service setup)
- Git & GitHub
- Swagger / OpenAPI
- Pytest (Python service test suite)

## Architecture

The project is organized into three main parts:

1. **React micro-frontends** provide the user interfaces for authentication, job management, and resume management.
2. **Java Spring Boot services** handle the core application APIs and existing resume-processing workflows.
3. **Python FastAPI AI service** provides document ingestion and RAG-based resume intelligence as a separately runnable service.

```text
ai-job-copilot/
│
├── backend/
│   ├── ai-job-copilot-backend/
│   ├── auth-service/
│   └── resume-service/
│
├── frontend/
│   ├── auth-mfe/
│   ├── frontend/
│   ├── jobs-mfe/
│   └── resume-mfe/
│
├── python-ai-service/
│   ├── app/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── schemas.py
│   │   └── services.py
│   ├── tests/
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── requirements.txt
│
├── docs/
│   └── AI_ARCHITECTURE.md
│
└── README.md
```

### Backend and AI Components

| Component | Responsibility |
|---|---|
| Auth Service | User registration, login, and authentication |
| Resume Service | Resume uploads, text extraction, and existing Java-side AI analysis |
| Main Backend | Core application APIs and job management |
| Python AI Service | Document ingestion, chunking, embeddings, vector retrieval, RAG answers, and skill-gap workflow |

### Frontend Modules

| Module | Responsibility |
|---|---|
| Auth MFE | Authentication interface |
| Jobs MFE | Job application management |
| Resume MFE | Resume management and analysis |
| Frontend Host | Main application shell |

## AI and RAG Workflow

The Python AI service implements the following workflow:

1. A document or extracted resume text is submitted to the Python API.
2. PDF, DOCX, or TXT content is extracted and divided into configurable overlapping chunks.
3. The service requests embeddings from Ollama using `nomic-embed-text`.
4. Chunk embeddings and associated metadata are stored in PostgreSQL with pgvector.
5. A user submits a question or skill-gap request.
6. The service embeds the query and retrieves semantically relevant chunks, applying the available user metadata filter.
7. Retrieved context is passed to the Ollama chat model (`qwen2.5:3b`) to generate a response grounded in the available evidence.

The Python API exposes health, ingestion, file-ingestion, query, and RAG-backed skill-gap endpoints. Refer to the Python service README for endpoint details and configuration.

## Getting Started

### Prerequisites

Install the tools required for the components you want to run:

- Java 21 and Maven
- Node.js and npm
- PostgreSQL
- Apache Kafka (for the Java asynchronous workflows)
- Python 3.11 and pip (for the AI service)
- Docker and Docker Compose (for the Python service's container setup)
- Ollama

### 1. Clone the Repository

```bash
git clone https://github.com/Alekhya-Abbaraju/ai-job-copilot.git
cd ai-job-copilot
```

### 2. Configure the Java Application

Configure the database, JWT, Kafka, and other service-specific settings in the relevant backend configuration. For example:

```env
DB_PASSWORD=your_database_password
JWT_SECRET=your_jwt_secret
```

Use the actual configuration required by each service. Never commit real credentials or secret values.

### 3. Run the Java Backend

Start PostgreSQL and Kafka, configure the connection settings, then navigate to each Spring Boot service directory and run:

```bash
mvn spring-boot:run
```

Use each service's application configuration for its port and environment variables.

### 4. Run the Frontend Modules

In each frontend module, install dependencies and start its configured development server:

```bash
npm install
npm run dev
```

Refer to each module's `package.json` for available scripts and port configuration.

### 5. Run the Python AI Service

Follow the detailed setup instructions in [python-ai-service/README.md](python-ai-service/README.md). In summary, configure the Python service environment, start PostgreSQL with the pgvector extension, install the Python dependencies, and start the FastAPI application.

Pull the models used by the service:

```bash
ollama pull nomic-embed-text
ollama pull qwen2.5:3b
```

Start Ollama before sending ingestion or query requests to the Python API.

## Current Scope and Next Steps

The Python service currently provides a **RAG-based skill-gap workflow**, not a fully autonomous agent. The Java backend is not yet connected to the Python service, and live end-to-end execution with Ollama and PostgreSQL has not yet been verified. The Python API also needs production-grade authentication and trusted user-identity propagation before it is exposed beyond local development.

Planned improvements include:
- Integrating the Python AI service with the Java backend.
- Adding authenticated service-to-service communication and user identity propagation.
- Extending job recommendations and resume-to-job matching.
- Introducing controlled LLM tool-calling/agent workflows where appropriate.
- Adding systematic RAG evaluation, tracing, and performance monitoring.
- Expanding automated tests and deployment automation.

## Documentation

- [Python AI Service Setup](python-ai-service/README.md)
- [AI Architecture and Implementation Notes](docs/AI_ARCHITECTURE.md)

## Author

**Alekhya Abbaraju**

- GitHub: [Alekhya-Abbaraju](https://github.com/Alekhya-Abbaraju)
- Project Repository: [AI Career Assistant](https://github.com/Alekhya-Abbaraju/ai-job-copilot)

---

*Built to simplify job searching through full-stack engineering and Generative AI.*
