// Keeps "most reliable ... in <year>" on the current year ("Most Reliable Naked Motorcycles In 2027"),
// so it changes on 1 January (UTC) without a deploy. Used by the functions in functions/types,
// functions/most-reliable-motorcycles and functions/most-reliable-motorcycle-brands. It lives outside
// functions/ so it isn't served as a page.
//
// It only changes a year straight after "most reliable ... in", so dates, recall years and figures stay
// as they are. Never write a past year that way on these pages, and never use this on the pages for
// one year, such as /most-reliable-motorcycles/2015/.
// If a function is ever skipped, the page still shows the year it was built.
export const YEAR = /(most reliable [^<>"\d]{2,60}? in )20\d\d(?!\d)/gi;
export const setYear = (html, year) => html.replace(YEAR, (_, before) => before + year);

export async function currentYear({ request, next }) {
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
