import site from "../../data/site.json";
export function GET() {
  return new Response("window.BIKES=" + JSON.stringify((site as any).search) + ";", { headers: { "Content-Type": "text/javascript" } });
}
