-- Supabase SQL migration: initial schema for Fraud-Pattern-Explainer
-- Notes:
-- 1) This migration is designed to be schema-compatible with the current in-memory
--    transaction/document shapes used by backend/fastapi/app/main.py.
-- 2) API contract is preserved by storing decision/rationale inside transactions.
-- 3) analyst_decisions/audit_logs/model_predictions are introduced for your spec
--    and can be populated in parallel in a later phase.

-- Create a stable UUID generator for audit records
create extension if not exists pgcrypto;

-- =====================
-- users (profiles/roles)
-- =====================
-- We map Supabase Auth users to app roles via a profile row.
create table if not exists public.users (
  id uuid primary key references auth.users(id) on delete cascade,
  username text unique not null,
  full_name text,
  role text not null check (role in ('user','analyst','senior','admin')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- Keep updated_at current
create or replace function public.set_updated_at()
returns trigger language plpgsql as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

drop trigger if exists trg_users_updated_at on public.users;
create trigger trg_users_updated_at
before update on public.users
for each row execute function public.set_updated_at();

-- =================
-- transactions
-- =================
-- Mirrors fields used in backend/fastapi/app/main.py.
-- feature_importances: JSON (dict)
-- rationale: JSON (dict)
create table if not exists public.transactions (
  id text primary key,
  created_by uuid references public.users(id) on delete set null,
  created_by_username text,
  submitted_by_user text,

  -- transaction payload
  amount numeric(18,2) not null,
  merchant text not null,
  merchant_type text,
  cardholder text,
  timestamp text,
  time_of_day int,

  account_age_days int,
  device_age_days int,
  credit_score int,
  num_transactions_1h int,
  distance_from_home_km numeric(18,3),
  is_new_beneficiary boolean,
  country_risk_score numeric(6,3),

  -- model outputs / risk
  risk_score numeric(6,3),
  pattern text,
  feature_importances jsonb,
  comparable_fraud_rate numeric(6,3),
  similar_cases int,

  -- decision workflow
  decision text,
  decided_by uuid references public.users(id) on delete set null,
  decided_by_username text,
  decided_at text,
  rationale jsonb,

  -- family guardian
  requires_family_approval boolean,
  family_approval_status text,
  family_approver text,
  family_approved_by text,
  family_approved_at text,

  -- RBI cooling
  cooling_until text,
  cooling_minutes int,

  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

drop trigger if exists trg_transactions_updated_at on public.transactions;
create trigger trg_transactions_updated_at
before update on public.transactions
for each row execute function public.set_updated_at();

-- =====================
-- fraud_documents
-- =====================
-- Mirrors knowledge_base document dict shape.
create table if not exists public.fraud_documents (
  id text primary key,
  category text not null,
  title text not null,
  tags text[] default '{}',
  outcome text,
  content text not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

drop trigger if exists trg_fraud_documents_updated_at on public.fraud_documents;
create trigger trg_fraud_documents_updated_at
before update on public.fraud_documents
for each row execute function public.set_updated_at();

-- =====================
-- analyst_decisions
-- =====================
-- Optional normalization of the decision workflow.
-- Can be populated from transactions on write.
create table if not exists public.analyst_decisions (
  id uuid primary key default gen_random_uuid(),
  transaction_id text not null references public.transactions(id) on delete cascade,
  analyst_user_id uuid references public.users(id) on delete set null,
  analyst_username text,
  decision text not null,
  decided_at text,
  rationale jsonb,
  created_at timestamptz not null default now()
);

-- =====================
-- audit_logs
-- =====================
-- Append-only audit events for create/update/delete actions.
create table if not exists public.audit_logs (
  id uuid primary key default gen_random_uuid(),
  actor_user_id uuid references public.users(id) on delete set null,
  actor_username text,
  action text not null,
  entity_type text not null,
  entity_id text,
  payload jsonb default '{}'::jsonb,
  created_at timestamptz not null default now()
);

-- =====================
-- model_predictions
-- =====================
-- Optional: stores model output snapshot for a transaction.
-- Can be populated whenever a new transaction is created.
create table if not exists public.model_predictions (
  id uuid primary key default gen_random_uuid(),
  transaction_id text not null references public.transactions(id) on delete cascade,
  model_version text,
  risk_score numeric(6,3),
  pattern text,
  feature_importances jsonb,
  created_at timestamptz not null default now()
);

-- =====================
-- RLS (minimal default)
-- =====================
-- For a safe initial setup, we enable RLS but leave policies to the application migration phase.
-- These policies MUST be finalized before production.

alter table public.users enable row level security;
alter table public.transactions enable row level security;
alter table public.fraud_documents enable row level security;
alter table public.analyst_decisions enable row level security;
alter table public.audit_logs enable row level security;
alter table public.model_predictions enable row level security;

-- Allow authenticated reads for transactions and documents (to match UI expectations)
-- More restrictive policies will be added later.
create policy "transactions_select_authenticated"
on public.transactions for select
to authenticated
using (true);

create policy "fraud_documents_select_authenticated"
on public.fraud_documents for select
to authenticated
using (true);


