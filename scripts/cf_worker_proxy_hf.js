// Cloudflare Worker (Free tier: 100,000 req/day) -> trỏ phieubaitap.net về Hugging Face Space
// Thay HF_ORIGIN bằng link Space thật của bạn (ví dụ: https://tenban-phieubaitap.hf.space)
const HF_ORIGIN = "https://REPLACE_WITH_YOUR_SPACE.hf.space";

export default {
  async fetch(request) {
    const url = new URL(request.url);
    const target = new URL(url.pathname + url.search, HF_ORIGIN);
    const headers = new Headers(request.headers);
    headers.set("Host", target.host);
    headers.set("X-Forwarded-Host", url.host);
    headers.set("X-Forwarded-Proto", "https");

    const resp = await fetch(target.toString(), {
      method: request.method,
      headers,
      body: ["GET", "HEAD"].includes(request.method) ? undefined : request.body,
      redirect: "manual",
    });

    const outHeaders = new Headers(resp.headers);
    const loc = outHeaders.get("Location");
    if (loc && loc.startsWith(HF_ORIGIN)) {
      outHeaders.set("Location", loc.replace(HF_ORIGIN, `https://${url.host}`));
    }
    return new Response(resp.body, { status: resp.status, statusText: resp.statusText, headers: outHeaders });
  },
};
