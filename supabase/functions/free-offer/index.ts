// Entry point for Supabase. All the logic is in handler.ts (so tests can import it without starting a server).
import { handle } from "./handler.ts";

Deno.serve((req: Request) => handle(req));
