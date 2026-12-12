#!/usr/bin/env bash
# Tests supabase/migrations/20261212145024_free_offer_reviews_and_leads.sql on a throw-away LOCAL Postgres (never touches Supabase).
# Needs the Postgres 17 server binaries. Run: bash tests/offer_rls_test.sh
set -euo pipefail
BIN=${PGBIN:-/usr/lib/postgresql/17/bin}
D=$(mktemp -d); trap '"$BIN/pg_ctl" -D "$D/data" -m immediate stop >/dev/null 2>&1 || true; rm -rf "$D"' EXIT
"$BIN/initdb" -D "$D/data" -U postgres --auth=trust >/dev/null
"$BIN/pg_ctl" -D "$D/data" -o "-k $D -c listen_addresses=''" -w -l "$D/log" start >/dev/null
P="psql -h $D -U postgres -v ON_ERROR_STOP=1 -qAt"
HERE=$(cd "$(dirname "$0")/.." && pwd)
$P <<'SQL'
create role anon nologin; create role authenticated nologin;
create schema auth; create function auth.jwt() returns jsonb language sql stable as $$ select coalesce(nullif(current_setting('request.jwt.claims', true), ''), '{}')::jsonb $$;
create table public.admins (email text primary key);
create table public.products (slug text primary key, active boolean default true);
create function public.is_admin() returns boolean language sql stable security definer set search_path to 'public' as $$ select exists (select 1 from public.admins a where lower(a.email) = lower(coalesce(auth.jwt() ->> 'email', ''))) $$;
insert into public.admins values ('owner@example.com'); insert into public.products values ('invoice-pro'), ('pulse-crm');
grant usage on schema public, auth to anon, authenticated;
grant all on all tables in schema public to anon, authenticated;   -- Supabase's default: the migration must tighten this
grant execute on function public.is_admin() to anon, authenticated; grant execute on function auth.jwt() to anon, authenticated;
SQL
$P -f "$HERE/supabase/migrations/20261212145024_free_offer_reviews_and_leads.sql"
$P -f "$HERE/supabase/migrations/20261212145024_free_offer_reviews_and_leads.sql"   # second run must not fail
fail=0
t() { # t "name" role email expect(ok|deny) sql
  local out rc=0
  out=$($P -c "set role $2; select set_config('request.jwt.claims', '{\"email\":\"$3\"}', false); $5" 2>&1) || rc=$?
  if [ "$4" = ok ] && [ $rc -ne 0 ]; then echo "FAIL $1: expected ok, got: $out"; fail=1
  elif [ "$4" = deny ] && [ $rc -eq 0 ]; then echo "FAIL $1: expected an error, got: $out"; fail=1
  else echo "pass $1"; fi
}
c() { $P -c "$1"; }   # as superuser, for counting
t "anon sends a review"                  anon "" ok   "insert into reviews(product_slug,author,rating,body,lang) values ('invoice-pro','Ali',5,'works well','ar')"
t "anon cannot set status=approved"      anon "" deny "insert into reviews(product_slug,author,rating,body,status) values ('invoice-pro','x',5,'works well','approved')"
t "anon cannot set reviewed_at"          anon "" deny "insert into reviews(product_slug,author,rating,body,reviewed_at) values ('invoice-pro','x',5,'works well',now())"
t "rating 6 refused"                     anon "" deny "insert into reviews(product_slug,author,rating,body) values ('invoice-pro','x',6,'works well')"
t "empty author refused"                 anon "" deny "insert into reviews(product_slug,author,rating,body) values ('invoice-pro','   ',5,'works well')"
t "too short body refused"               anon "" deny "insert into reviews(product_slug,author,rating,body) values ('invoice-pro','x',5,'ok')"
t "unknown template refused"             anon "" deny "insert into reviews(product_slug,author,rating,body) values ('nope','x',5,'works well')"
[ "$(c "select count(*) from reviews")" = 1 ] && echo "pass only the one good review was stored" || { echo "FAIL stored count"; fail=1; }
[ "$(c "select status from reviews")" = pending ] && echo "pass it is pending" || { echo "FAIL not pending"; fail=1; }
[ "$($P -c "set role anon; select count(*) from reviews")" = 0 ] && echo "pass anon sees no pending review" || { echo "FAIL anon sees pending"; fail=1; }
t "anon cannot approve"                  anon "" deny "update reviews set status='approved'"
t "non-admin user cannot approve"        authenticated "x@example.com" ok "update reviews set status='approved'"   # allowed statement, but RLS makes it match 0 rows
[ "$(c "select status from reviews")" = pending ] && echo "pass non-admin changed nothing" || { echo "FAIL non-admin approved"; fail=1; }
t "owner approves"                       authenticated "owner@example.com" ok "update reviews set status='approved', reviewed_at=now()"
[ "$($P -c "set role anon; select count(*) from reviews")" = 1 ] && echo "pass anon now sees the approved review" || { echo "FAIL anon cannot see approved"; fail=1; }
t "anon cannot read leads"               anon "" deny "select * from free_offer_leads"
t "anon cannot write leads"              anon "" deny "insert into free_offer_leads(email,product_slug) values ('a@b.co','invoice-pro')"
t "logged-in non-admin cannot write leads" authenticated "x@example.com" deny "insert into free_offer_leads(email,product_slug) values ('a@b.co','invoice-pro')"
c "insert into free_offer_leads(email,product_slug,lang) values ('a@b.co','invoice-pro','ar')"
t "same email+template is not stored twice" postgres "" deny "insert into free_offer_leads(email,product_slug) values ('a@b.co','invoice-pro')"
t "mixed-case email refused"             postgres "" deny "insert into free_offer_leads(email,product_slug) values ('A@B.co','pulse-crm')"
[ "$($P -c "set role authenticated; select set_config('request.jwt.claims','{\"email\":\"x@example.com\"}',false); select count(*) from free_offer_leads" | tail -1)" = 0 ] && echo "pass non-admin sees 0 leads" || { echo "FAIL non-admin sees leads"; fail=1; }
[ "$($P -c "set role authenticated; select set_config('request.jwt.claims','{\"email\":\"owner@example.com\"}',false); select count(*) from free_offer_leads" | tail -1)" = 1 ] && echo "pass owner sees the lead" || { echo "FAIL owner cannot see lead"; fail=1; }
exit $fail
