// Minimal example: call the job-boards-mcp-server MCP server over plain HTTP and print the jobs.
// No MCP SDK needed, just fetch and the MCP JSON-RPC handshake: initialize, then tools/call.
// Usage: APIFY_TOKEN=... node run.js   (Node 18 or later)
const token = process.env.APIFY_TOKEN;
if (!token) {
    console.error('Set the APIFY_TOKEN environment variable first.');
    process.exit(1);
}

const MCP_URL = 'https://bibian--job-boards-mcp-server.apify.actor/mcp';
let sessionId = null;

// One JSON-RPC 2.0 call. Pass `id` for a request (a reply is expected), omit it for a notification.
async function rpc(method, params, id) {
    const headers = {
        Authorization: `Bearer ${token}`,
        'Content-Type': 'application/json',
        Accept: 'application/json, text/event-stream',
    };
    if (sessionId) headers['mcp-session-id'] = sessionId;

    const body = id === undefined
        ? { jsonrpc: '2.0', method, params }
        : { jsonrpc: '2.0', id, method, params };

    const res = await fetch(MCP_URL, { method: 'POST', headers, body: JSON.stringify(body) });
    sessionId = res.headers.get('mcp-session-id') ?? sessionId;
    if (id === undefined) return null; // notification, no response body to parse

    const text = await res.text();
    // The server may answer as plain JSON or as a one-event SSE stream ("data: {...}").
    const line = text.split('\n').filter((l) => l.startsWith('data:')).map((l) => l.slice(5)).pop() ?? text;
    const payload = JSON.parse(line);
    if (payload.error) throw new Error(JSON.stringify(payload.error));
    return payload.result;
}

// MCP handshake: initialize, then tell the server the client is ready.
await rpc('initialize', { protocolVersion: '2025-06-18', capabilities: {}, clientInfo: { name: 'job-boards-example', version: '1.0' } }, 1);
await rpc('notifications/initialized', {});

// Call the paid tool: search_jobs.
const result = await rpc('tools/call', {
    name: 'search_jobs',
    arguments: {
        country: 'DE',
        keywords: 'Pflege',
        maxResults: 2,
        sources: ['arbeitsagentur'],
    },
}, 2);

const answer = JSON.parse(result.content[0].text);
console.log(`${answer.returned} job(s) found`);
for (const job of answer.jobs) {
    console.log(`${job.title} | ${job.company} | ${job.location} | ${job.url}`);
}
