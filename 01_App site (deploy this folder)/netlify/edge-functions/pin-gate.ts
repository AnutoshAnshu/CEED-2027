// PIN gate for the CEED 2027 Daily Mock site.
// Runs on Netlify's edge in front of every file: without a valid cookie, visitors only get the PIN page.
// The PIN itself is not stored here, only its SHA-256 hash. To change the PIN, replace PIN_HASH with
// the output of:  python -c "import hashlib;print(hashlib.sha256(b'ceed2027:NEWPIN').hexdigest())"
import type { Config, Context } from "@netlify/edge-functions";

const PIN_HASH = "78dbae7ca8d4adfa933569739b3acd89b16414160f5dc6c9889df79b716b08ca";
const COOKIE = "ceed_pin";
const MAX_AGE = 60 * 60 * 24 * 90; // 90 days

async function sha256(text: string): Promise<string> {
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

// The cookie holds a hash derived from the PIN hash, so it never contains the PIN.
const cookieValue = () => sha256("cookie:" + PIN_HASH);

function page(error = false, status = 401): Response {
  const html = `<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>CEED 2027 Daily Mock</title><style>
*{box-sizing:border-box}body{margin:0;min-height:100vh;display:grid;place-items:center;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:#f5f5f0;color:#1d1d1b}
form{background:#fff;padding:32px 28px;border-radius:16px;box-shadow:0 2px 16px rgba(0,0,0,.08);width:min(340px,90vw);text-align:center}
h1{font-size:22px;margin:0 0 6px}p{margin:0 0 20px;color:#666;font-size:14px}
input{width:100%;font-size:28px;letter-spacing:.5em;text-align:center;padding:12px;border:1.5px solid #ccc;border-radius:10px;outline:none}
input:focus{border-color:#2347d6}button{margin-top:14px;width:100%;padding:12px;font-size:16px;border:0;border-radius:10px;background:#2347d6;color:#fff;cursor:pointer}
.err{color:#c0392b;font-size:14px;margin-top:12px}
@media (prefers-color-scheme:dark){body{background:#151514;color:#eee}form{background:#222}p{color:#aaa}input{background:#151514;color:#eee;border-color:#444}}
</style></head><body><form method="POST" action="/__pin">
<h1>CEED 2027 Daily Mock</h1><p>Enter your PIN to continue</p>
<input name="pin" type="password" inputmode="numeric" autocomplete="current-password" maxlength="12" autofocus required>
<button type="submit">Open</button>${error ? '<div class="err">Wrong PIN, try again.</div>' : ""}
</form></body></html>`;
  return new Response(html, {
    status,
    headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" },
  });
}

export default async (req: Request, context: Context) => {
  const url = new URL(req.url);

  // Never serve the function source or Netlify config as static files.
  if (url.pathname.startsWith("/netlify/") || url.pathname === "/netlify.toml") {
    return new Response("Not found", { status: 404 });
  }

  if (url.pathname === "/__pin" && req.method === "POST") {
    const form = await req.formData().catch(() => null);
    const pin = String(form?.get("pin") ?? "").trim();
    if ((await sha256("ceed2027:" + pin)) !== PIN_HASH) {
      await new Promise((r) => setTimeout(r, 800)); // slow down guessing
      return page(true);
    }
    context.cookies.set({
      name: COOKIE, value: await cookieValue(), path: "/", maxAge: MAX_AGE,
      httpOnly: true, secure: true, sameSite: "Lax",
    });
    return new Response(null, { status: 303, headers: { location: "/", "cache-control": "no-store" } });
  }

  if (context.cookies.get(COOKIE) === (await cookieValue())) return; // unlocked: serve the site

  const wantsHtml = (req.headers.get("accept") ?? "").includes("text/html");
  if (!wantsHtml) return new Response("PIN required", { status: 401, headers: { "cache-control": "no-store" } });
  return page();
};

export const config: Config = { path: "/*", onError: "fail" };
