-- The edge function "free-offer" (service role) reads the last hour of leads for its ceiling and inserts one lead per email+template.
-- In this project the service role has no automatic grants on new tables, so give it exactly that and nothing else.
grant select, insert on public.free_offer_leads to service_role;
