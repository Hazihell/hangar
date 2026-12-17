---
name: phone-preview
description: Open a local dev server on Roger's phone through a private Tailscale link. Use when Roger wants to see or test a local app, page or server on his phone or another of his devices.
---

`preview` publishes a port of this machine as `https://blu.taila332e5.ts.net:<port>/`, reachable only from Roger's own Tailscale devices, through Montroop's Tailscale node.

1. Start the dev server detached, with its own log, and wait until it answers locally. Vite needs `__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS=.ts.net` in its environment; other dev servers that check the host name get `.ts.net` added to their allowed hosts.
2. `preview <port>`: prints the link and the HTTP status the phone gets. Done when it says `HTTP 2xx` or `3xx`; a 403 or 400 means the host check from step 1 is missing.
3. Send Roger the link.
4. `preview off <port>` once he's done with it, and stop the server. A preview whose server stopped is closed by the next `preview` call.

`preview list` shows the open previews and which mon opened each.
