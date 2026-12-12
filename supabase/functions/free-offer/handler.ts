// SkillPostApp – free download for the "free until 10 Jan 2027" offer.
// A visitor types an email; this function saves it (free_offer_leads) and returns a download link that works for 2 minutes.
// Deploy in Supabase → Edge Functions → name: free-offer → turn OFF "Verify JWT" (visitors have no login).
// Secrets: none to add. SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are provided by Supabase itself.
//   OFFER_END (optional) ISO time when the offer stops. Default: end of 10 Jan 2027 in Finland = 2027-01-10T22:00:00Z.
// The files are the ones uploaded in the control panel (products.file_path, private bucket paid-files).
// After the end time the function answers 410 and gives nothing, so the offer ends by itself even if a page is cached.

const SB = Deno.env.get("SUPABASE_URL") || "";
const SR = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") || "";
// products is read with the public key (the site build reads it the same way): the service role has no grant on that table in this project, so nothing extra is opened.
const ANON = Deno.env.get("SUPABASE_ANON_KEY") || SR;
const BUCKET = "paid-files";
const DEFAULT_END = "2027-01-10T22:00:00Z";
const ORIGINS = ["https://www.skillpostapp.com", "https://skillpostapp.com", "https://sadeekkasem.github.io"];
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const SLUG_RE = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
// Not part of the offer (not Excel templates, or not on sale yet). Keep in step with EXCLUDE in src/offer_content.py.
const NOT_FREE = new Set(["kirjanpito-n8n", "daily-autopost", "american-journal", "masarifi", "dental-clinic-manager"]);
const HOURLY_LIMIT = 300; // new downloads per hour for the whole site; stops scripts from flooding the table

function cors(req: Request): Record<string, string> {
  const o = req.headers.get("origin") || "";
  const ok = ORIGINS.includes(o) || /^http:\/\/(localhost|127\.0\.0\.1):\d+$/.test(o);
  return {
    "access-control-allow-origin": ok ? o : ORIGINS[0],
    "access-control-allow-headers": "content-type, apikey, authorization, x-client-info",
    "access-control-allow-methods": "POST, OPTIONS",
    "vary": "origin",
  };
}
function json(req: Request, status: number, obj: unknown) {
  return new Response(JSON.stringify(obj), { status, headers: { "content-type": "application/json", "cache-control": "no-store", ...cors(req) } });
}
async function rest(path: string, init: RequestInit = {}, key = SR) {
  const h: Record<string, string> = { apikey: key, "content-type": "application/json", ...((init.headers as Record<string, string>) || {}) };
  if (!key.startsWith("sb_")) h.authorization = "Bearer " + key;
  const r = await fetch(`${SB}/rest/v1/${path}`, { ...init, headers: h });
  const t = await r.text();
  if (!r.ok) throw new Error(`db ${r.status}: ${t.slice(0, 200)}`);
  return t ? JSON.parse(t) : null;
}
async function signedUrl(path: string) {
  const h: Record<string, string> = { apikey: SR, "content-type": "application/json" };
  if (!SR.startsWith("sb_")) h.authorization = "Bearer " + SR;
  const r = await fetch(`${SB}/storage/v1/object/sign/${BUCKET}/${path.split("/").map(encodeURIComponent).join("/")}`, {
    method: "POST", headers: h, body: JSON.stringify({ expiresIn: 120 }),
  });
  if (!r.ok) throw new Error("sign " + r.status);
  const j = await r.json();
  const name = (path.split("/").pop() || "file").replace(/^v\d+-/, "");
  return `${SB}/storage/v1${j.signedURL}${String(j.signedURL).includes("?") ? "&" : "?"}download=${encodeURIComponent(name)}`;
}

export async function handle(req: Request, now: number = Date.now()): Promise<Response> {
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors(req) });
  if (req.method !== "POST") return json(req, 405, { error: "method" });
  const end = Date.parse(Deno.env.get("OFFER_END") || DEFAULT_END);
  if (!(now < end)) return json(req, 410, { error: "closed" }); // also true if OFFER_END is not a date: fail closed
  let b: { email?: unknown; slug?: unknown; lang?: string; website?: unknown } | null;
  try { b = await req.json(); } catch { return json(req, 400, { error: "bad_request" }); }
  const email = String(b?.email || "").trim().toLowerCase();
  const slug = String(b?.slug || "");
  const lang = b && typeof b.lang === "string" && ["ar", "en", "fi"].includes(b.lang) ? b.lang : null;
  if (b?.website) return json(req, 400, { error: "bad_request" }); // hidden field: only robots fill it
  if (!EMAIL_RE.test(email) || email.length > 160 || !SLUG_RE.test(slug)) return json(req, 400, { error: "bad_input" });
  if (NOT_FREE.has(slug)) return json(req, 404, { error: "no_file" });
  try {
    const since = new Date(now - 3600_000).toISOString();
    const recent = await rest(`free_offer_leads?created_at=gte.${encodeURIComponent(since)}&select=id&limit=${HOURLY_LIMIT + 1}`);
    if (recent.length > HOURLY_LIMIT) return json(req, 429, { error: "busy" });
    const p = (await rest(`products?slug=eq.${slug}&active=eq.true&select=slug,file_path`, {}, ANON))?.[0];
    if (!p || !p.file_path) return json(req, 404, { error: "no_file" });
    await rest("free_offer_leads?on_conflict=email,product_slug", {
      method: "POST",
      headers: { prefer: "return=minimal,resolution=ignore-duplicates" },
      body: JSON.stringify({ email, product_slug: slug, lang }),
    });
    return json(req, 200, { url: await signedUrl(p.file_path) });
  } catch (e) {
    console.error("free-offer failed:", String((e as Error)?.message || e).slice(0, 300)); // no email or key in this text
    return json(req, 500, { error: "server" });
  }
}

