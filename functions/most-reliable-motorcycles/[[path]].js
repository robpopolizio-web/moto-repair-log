// The year on the main ranking only. The pages for one year (/most-reliable-motorcycles/2015/)
// are about that year, so they're served exactly as built. See edge/year.js.
import { currentYear } from "../../edge/year.js";
export const onRequest = (context) =>
  /^\/most-reliable-motorcycles\/?$/.test(new URL(context.request.url).pathname) ? currentYear(context) : context.next();
