# System Design & Architecture

## Overview
The Fraud Pattern Explainer application is built using a modern, scalable architecture separated into a static frontend and a FastAPI-based backend.

## Components

### 1. Frontend
The frontend uses plain HTML, CSS, and vanilla JavaScript. 
- **Location:** `/frontend/`
- **Templates:** Jinja2 templates rendered by FastAPI (`/frontend/templates`)
- **Assets:** Vanilla CSS and JS files (`/frontend/static`)

### 2. Backend
The backend is a robust Python FastAPI server.
- **Framework:** FastAPI
- **Location:** `/backend/app/`
- **Responsibilities:** 
  - Serving the frontend assets and templates
  - Providing the REST API for transactions
  - Handling user authentication using signed cookies
  - Integrating with external AI services (e.g., GROK) for generating explanations (RAG)

### 3. RAG Engine
The backend integrates a simple Retrieval-Augmented Generation (RAG) engine.
- **Location:** `backend/app/services/rag.py`
- **Purpose:** Contextualizes anomalous transactions by fetching comparable fraud cases and regulatory guidelines, and prompts the LLM to explain the transaction to analysts.
