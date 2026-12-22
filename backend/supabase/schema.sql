-- PicTruth-CH: scan history schema.
-- Run in the Supabase SQL editor. Review against the existing `history` table first;
-- the statements are idempotent where Postgres allows it.

create table if not exists public.history (
  id                 uuid primary key default gen_random_uuid(),
  user_id            uuid not null references auth.users (id) on delete cascade,
  file_name          text not null,
  scan_type          text not null check (scan_type in ('ai', 'edit')),
  ai_probability     double precision not null check (ai_probability between 0 and 1),
  real_probability   double precision not null check (real_probability between 0 and 1),
  result             text not null,
  created_at         timestamptz not null default now()
);

create index if not exists history_user_created_idx
  on public.history (user_id, created_at desc);

-- Row Level Security: the FastAPI backend uses the service role (bypasses RLS),
-- so these policies protect any direct access made with the anon/user key.
alter table public.history enable row level security;

drop policy if exists history_select_own on public.history;
create policy history_select_own on public.history
  for select using (auth.uid() = user_id);

drop policy if exists history_delete_own on public.history;
create policy history_delete_own on public.history
  for delete using (auth.uid() = user_id);
