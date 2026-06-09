# API Reference

This document outlines the core REST API endpoints available in the Fraud-Pattern-Explainer backend.

## Authentication Endpoints

### `GET /login`
Renders the HTML login page.

### `POST /login`
Authenticates a user and sets a signed session cookie.
- **Form Data:** `username`, `password`

### `POST /logout`
Clears the session cookie and logs the user out.

## Transaction Endpoints

### `POST /api/transactions`
Simulates the creation of a new transaction and calculates a risk score.
- **Payload:** JSON representing the transaction details (`amount`, `merchant`, etc.)
- **Response:** Generated transaction ID, calculated risk score, and identified anomaly pattern.

### `POST /api/explain/{txn_id}`
Generates a plain-language explanation for a flagged transaction using the internal RAG engine.
- **Path Parameter:** `txn_id` (Transaction ID)
- **Response:** The LLM-generated explanation and the retrieved RAG context documents.

### `DELETE /api/transactions/{txn_id}`
Removes a transaction from the system (requires Analyst or Senior privileges).

## Approvals & Decisions

### `POST /api/family/{txn_id}/approve`
Approves a pending family transaction.

### `POST /api/transactions/{txn_id}/decision`
Records the final decision (e.g., legitimate, suspicious) on a transaction by an analyst.
