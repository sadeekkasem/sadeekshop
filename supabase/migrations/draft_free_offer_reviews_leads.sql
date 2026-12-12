-- DRAFT — NOT APPLIED. Free-download offer (until 10 Jan 2027): moderated reviews + email leads.
-- Apply only after sadeek approves (Supabase MCP apply_migration, or paste in the SQL Editor). Safe to run twice.
-- Uses the existing public.is_admin() (admins table) like every other table in this project.

-- 1) Reviews: anyone can send one (it starts as 'pending'); the public sees only 'approved'; the admin sees and changes all.
create table if not exists public.reviews (
  id          uuid primary key default gen_random_uuid(),
  product_slug text not null references public.products(slug) on delete cascade,
  author      text not null check (char_length(btrim(author)) between 1 and 60),
  rating      smallint not null check (rating between 1 and 5),
  body        text not null check (char_length(btrim(body)) between 5 and 1000),
  lang        text check (lang in ('ar','en','fi')),
  status      text not null default 'pending' check (status in ('pending','approved','rejected')),
  created_at  timestamptz not null default now(),
  reviewed_at timestamptz
);
create index if not exists reviews_product_status_idx on public.reviews (product_slug, status, created_at desc);
alter table public.reviews enable row level security;

drop policy if exists reviews_insert_pending on public.reviews;
create policy reviews_insert_pending on public.reviews for insert to anon, authenticated
  with check (status = 'pending' and reviewed_at is null);
drop policy if exists reviews_read_approved on public.reviews;
create policy reviews_read_approved on public.reviews for select to anon, authenticated
  using (status = 'approved');
drop policy if exists reviews_admin on public.reviews;
create policy reviews_admin on public.reviews for all to authenticated
  using (is_admin()) with check (is_admin());

-- visitors may only fill these four columns (status/created_at/reviewed_at stay under our control)
revoke all on public.reviews from anon, authenticated;
grant insert (product_slug, author, rating, body, lang) on public.reviews to anon, authenticated;
grant select on public.reviews to anon, authenticated;
grant update, delete on public.reviews to authenticated;   -- still limited to the admin by the policy above

-- 2) Leads: the email typed to unlock a free download. Written only by the free-offer edge function (service role).
create table if not exists public.free_offer_leads (
  id           uuid primary key default gen_random_uuid(),
  email        text not null check (email = lower(email) and char_length(email) between 6 and 160),
  product_slug text not null references public.products(slug) on delete cascade,
  lang         text check (lang in ('ar','en','fi')),
  created_at   timestamptz not null default now(),
  unique (email, product_slug)
);
alter table public.free_offer_leads enable row level security;
drop policy if exists free_offer_leads_admin on public.free_offer_leads;
create policy free_offer_leads_admin on public.free_offer_leads for all to authenticated
  using (is_admin()) with check (is_admin());
revoke all on public.free_offer_leads from anon, authenticated;
grant select, delete on public.free_offer_leads to authenticated;   -- admin only, by the policy
-- (no policy and no grant for anon: a visitor can never read or write this table directly)
