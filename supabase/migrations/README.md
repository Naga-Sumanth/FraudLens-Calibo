# Supabase migrations

This directory contains initial database schema migrations for the Fraud-Pattern-Explainer backend.

## 0001_init_schema.sql
Creates the following tables:
- `public.users`
- `public.transactions`
- `public.fraud_documents`
- `public.analyst_decisions`
- `public.audit_logs`
- `public.model_predictions`

RLS is enabled with minimal select policies for initial testing. Application-level policies must be tightened before production.

