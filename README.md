# AI Lahore Day Trip Planner

An AI powered Lahore day trip planning application that helps visitors create personalized itineraries based on their budget, available time, interests, and venue preferences.

The application integrates Langflow, Google Gemini, Retrieval Augmented Generation (RAG), Python, FastAPI, and a responsive web interface.

## Features

* Six Lahore tourist attractions with saved venue information.
* AI powered personalized trip planning.
* Retrieval Augmented Generation (RAG) for relevant venue information.
* Route validation for two or three stops.
* Budget and available time checking.
* Indoor and outdoor venue preferences.
* Optional DuckDuckGo web search for current visitor information.
* Source titles, original URLs, and relevant excerpts.
* Opening hours and closure information checking.
* Alternative route suggestions when a proposed route fails validation.
* Estimated travel costs and visit durations.
* Responsive website interface.

## Technology Stack

| Technology | Purpose |
|---|---|
| Langflow | AI workflow and agent |
| Google Gemini | Language model |
| RAG | Venue information retrieval |
| DuckDuckGo | Web search |
| Python | Application logic |
| FastAPI | Backend API |
| HTML | Website structure |
| CSS | Website styling |
| JavaScript | Frontend functionality |

## Project Structure

```text
AI_Lahore_Day_Trip_Planner/
│
├── backend/
│   ├── main.py
│   ├── rag_api.py
│   ├── route_validator.py
│   ├── backend_smoke_test.py
│   ├── openapi.json
│   └── .env.example
│
├── data/
│   ├── travel_matrix.json
│   └── venues.json
│
├── frontend/
│   ├── index.html
│   ├── app.js
│   └── style.css
│
├── langflow_components/
│   └── tools/
│       ├── documents/
│       ├── __init__.py
│       ├── rag_retriever_tool.py
│       ├── route_validation_tool.py
│       └── web_search_tool.py
│
├── rag/
│   ├── documents/
│   └── retriever/
│
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Prerequisites

Make sure the following software is available:

* Python
* Langflow
* Google Gemini API access
* A web browser

### 2. Configure Environment Variables

Open the backend directory.

Create a copy of `.env.example` and name it `.env`.

Add your own Langflow configuration:

```env
LANGFLOW_URL=http://127.0.0.1:7860
LANGFLOW_FLOW_ID=your_flow_id_here
LANGFLOW_API_KEY=your_api_key_here
```

Replace the placeholder values with your actual configuration.

Keep your API keys private. Never upload the actual `.env` file to a public repository.

### 3. Configure Langflow

Launch Langflow and open the AI Lahore Day Trip Planner flow.

Make sure the required custom components and venue documents are available.

The custom components are stored in:

```text
langflow_components/tools/
```

Configure the required Google Gemini model and tool connections in Langflow.

### 4. Run the Backend

Open a terminal in the backend directory.

Run:

```bash
python -m uvicorn main:app --reload
```

The FastAPI backend will be available at:

```text
http://127.0.0.1:8000
```

To access the API documentation, open:

```text
http://127.0.0.1:8000/docs
```

### 5. Open the Website

Open the following file in your browser:

```text
frontend/index.html
```

Make sure Langflow and the FastAPI backend are running before generating an itinerary.

## How the Application Works

1. The visitor enters a budget, available time, venue preference, and additional travel requirements.
2. The frontend sends the request to the FastAPI backend.
3. The backend forwards the request to the configured Langflow workflow.
4. The RAG system retrieves relevant saved venue information.
5. The AI planner uses the available information to propose suitable routes.
6. The route validator checks budget, opening hours, travel time, visit duration, and venue preferences.
7. Optional web search retrieves current public information when enabled.
8. The application returns the itinerary and relevant source information to the website.

## Important Notes

* Venue entry fees, opening hours, travel times, and travel costs are demo estimates.
* Official visitor information should always be verified before travelling.
* Web search results depend on available public information.
* Internet connectivity is required for web search and online AI services.
* The application requires valid environment configuration to connect to Langflow.
* Keep API keys and private credentials out of public repositories.
* The `.env.example` file contains placeholder values only.

## Project Purpose

This project demonstrates the integration of AI assisted travel planning, document retrieval, web search, route validation, backend APIs, and a responsive web interface in one application.