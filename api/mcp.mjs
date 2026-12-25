// Vercel function behind https://dio.mapax.io/mcp (vercel.json rewrites /mcp to it).
import { fetchMcp } from "../connector/server.mjs";

export default { fetch: fetchMcp };
