// Run: deno test --allow-env --allow-net=none tests/free_offer_test.ts
// Tests the free-offer edge function with a fake Supabase (no network): date gate, input checks, lead saved once, signed link.
Deno.env.set("SUPABASE_URL", "https://x.supabase.co");
Deno.env.set("SUPABASE_SERVICE_ROLE_KEY", "sb_secret_test");
Deno.env.set("SUPABASE_ANON_KEY", "sb_publishable_test");
const { handle } = await import("../supabase/functions/free-offer/handler.ts");

const END = Date.parse("2027-01-10T22:00:00Z");
const calls: { url: string; method: string; body?: string; headers?: HeadersInit }[] = [];
let leadCount = 0, product: { slug: string; file_path: string | null } | null = { slug: "invoice-pro", file_path: "invoice-pro/v4-Invoice_Pro.zip" };
globalThis.fetch = (async (url: string, init: RequestInit = {}) => {
  calls.push({ url: String(url), method: init.method || "GET", body: init.body as string, headers: init.headers });
  const u = String(url);
  if (u.includes("/rest/v1/free_offer_leads?created_at")) return new Response(JSON.stringify(Array(leadCount).fill({ id: "x" })), { status: 200 });
  if (u.includes("/rest/v1/products?")) return new Response(JSON.stringify(product ? [product] : []), { status: 200 });
  if (u.includes("/rest/v1/free_offer_leads?on_conflict")) return new Response(null, { status: 201 });
  if (u.includes("/storage/v1/object/sign/paid-files/")) return new Response(JSON.stringify({ signedURL: "/object/sign/paid-files/invoice-pro/v4-Invoice_Pro.zip?token=T" }), { status: 200 });
  return new Response("?", { status: 500 });
}) as typeof fetch;

const post = (body: unknown, now = END - 86400_000, origin = "https://www.skillpostapp.com") =>
  handle(new Request("https://f/free-offer", { method: "POST", headers: { "content-type": "application/json", origin }, body: JSON.stringify(body) }), now);
const reset = () => { calls.length = 0; leadCount = 0; product = { slug: "invoice-pro", file_path: "invoice-pro/v4-Invoice_Pro.zip" }; };
const eq = (a: unknown, b: unknown, m: string) => { if (a !== b) throw new Error(`${m}: got ${a}, want ${b}`); };

Deno.test("works before the end: saves the lead (lower-cased) and returns a short link", async () => {
  reset();
  const r = await post({ email: " Ali@Example.COM ", slug: "invoice-pro", lang: "ar" });
  eq(r.status, 200, "status");
  const j = await r.json();
  eq(j.url, "https://x.supabase.co/storage/v1/object/sign/paid-files/invoice-pro/v4-Invoice_Pro.zip?token=T&download=Invoice_Pro.zip", "url");
  const ins = calls.find((c) => c.url.includes("on_conflict"))!;
  eq(JSON.parse(ins.body!).email, "ali@example.com", "email");
  eq(r.headers.get("access-control-allow-origin"), "https://www.skillpostapp.com", "cors");
  eq(r.headers.get("cache-control"), "no-store", "no-store");
  const hdr = (c: { headers?: HeadersInit }) => (c.headers || {}) as Record<string, string>;
  eq(hdr(calls.find((c) => c.url.includes("/rest/v1/products?"))!).apikey, "sb_publishable_test", "products read with the public key");
  eq(hdr(ins).apikey, "sb_secret_test", "lead saved with the service key");
});
Deno.test("closed exactly at the end time, and no database call is made", async () => {
  reset();
  const r = await post({ email: "a@b.co", slug: "invoice-pro" }, END);
  eq(r.status, 410, "status"); eq(calls.length, 0, "calls");
  eq((await post({ email: "a@b.co", slug: "invoice-pro" }, END - 1)).status, 200, "1 ms before the end still open");
});
Deno.test("bad email / bad slug / robot field / bad JSON are rejected before the database", async () => {
  reset();
  for (const b of [{ email: "nope", slug: "invoice-pro" }, { email: "a@b.co", slug: "../x" }, { email: "a@b.co", slug: "invoice-pro", website: "http://spam" }, {}]) eq((await post(b)).status, 400, JSON.stringify(b));
  eq((await handle(new Request("https://f", { method: "POST", body: "{" }), END - 1)).status, 400, "json");
  eq(calls.length, 0, "calls");
});
Deno.test("template without an uploaded file → 404, no lead saved", async () => {
  reset(); product = { slug: "x", file_path: null };
  eq((await post({ email: "a@b.co", slug: "x" })).status, 404, "null path");
  reset(); product = null;
  eq((await post({ email: "a@b.co", slug: "missing" })).status, 404, "unknown");
  eq(calls.some((c) => c.url.includes("on_conflict")), false, "no insert");
});
Deno.test("kirjanpito-n8n is outside the offer and never served, even with a file", async () => {
  reset(); product = { slug: "kirjanpito-n8n", file_path: "kirjanpito-n8n/v1-x.zip" };
  eq((await post({ email: "a@b.co", slug: "kirjanpito-n8n" })).status, 404, "kirjanpito-n8n"); eq(calls.length, 0, "calls");
});
Deno.test("daily-autopost, masarifi, american-journal and dental are served when their file is uploaded, and not before", async () => {
  for (const s of ["daily-autopost", "masarifi", "american-journal", "dental-clinic-manager"]) {
    reset(); product = { slug: s, file_path: null };
    eq((await post({ email: "a@b.co", slug: s })).status, 404, s + " without file"); eq(calls.some((c) => c.url.includes("on_conflict")), false, s + " no lead without file");
    reset(); product = { slug: s, file_path: s + "/v1-file.zip" };
    const r = await post({ email: "a@b.co", slug: s }); eq(r.status, 200, s + " with file");
    eq(calls.some((c) => c.url.includes("on_conflict")), true, s + " lead saved");
  }
});
Deno.test("hourly ceiling → 429", async () => {
  reset(); leadCount = 301;
  eq((await post({ email: "a@b.co", slug: "invoice-pro" })).status, 429, "status");
});
Deno.test("GET is refused and OPTIONS answers the browser's check", async () => {
  eq((await handle(new Request("https://f", { method: "GET" }))).status, 405, "get");
  const o = await handle(new Request("https://f", { method: "OPTIONS", headers: { origin: "https://evil.example" } }));
  eq(o.status, 204, "options"); eq(o.headers.get("access-control-allow-origin"), "https://www.skillpostapp.com", "never reflects a foreign origin");
});
