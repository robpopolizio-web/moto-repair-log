// Keeps the year on the bike type pages current ("Most Reliable Naked Motorcycles In 2027"),
// so it changes on 1 January (UTC) without a deploy. It only touches a year that follows
// "most reliable ... in", so dates, recall years and figures stay as they are.
// If this function is ever skipped, the page still shows the year it was built.
export const YEAR = /(most reliable [^<>"\d]{2,60}? in )20\d\d(?!\d)/gi;
export const setYear = (html, year) => html.replace(YEAR, `$1${year}`);

export async function onRequest({ request, next }) {
  // Ask for the full page: a "not modified" reply could keep last year's copy in the browser.
  const headers = new Headers(request.headers);
  headers.delete("if-none-match");
  headers.delete("if-modified-since");
  const res = await next(new Request(request, { headers }));
  if (request.method !== "GET" || res.status !== 200 || !(res.headers.get("content-type") || "").includes("text/html")) return res;
  const out = new Headers(res.headers);
  out.delete("etag");
  out.delete("last-modified");
  out.delete("content-length");
  return new Response(setYear(await res.text(), new Date().getUTCFullYear()), { status: res.status, headers: out });
}
