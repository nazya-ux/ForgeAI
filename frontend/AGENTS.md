<!-- LOVABLE:BEGIN -->
> [!IMPORTANT]
> This project is connected to [Lovable](https://lovable.dev). Avoid rewriting
> published git history — force pushing, or rebasing/amending/squashing commits
> that are already pushed — as it rewrites history on Lovable's side and the
> user will likely lose their project history.
>
> Commits you push to the connected branch sync back to Lovable and show up in
> the editor, so keep the branch in a working state.

## What Lovable manages

Rules outside this block are the project's own. Change the pieces below in
Lovable, not by hand. With the [Lovable MCP](https://mcp.lovable.dev)
connected, `send_message` asks Lovable to do it; otherwise ask the user to
use the editor.

- **Database.** Do not add or edit `supabase/migrations/` or `drizzle/`.
  Ask Lovable to change the schema.
- **Generated files.** Do not edit a file whose header says it is automatically
  generated.
- **AI gateway.** Keep model calls on Lovable's gateway, and keep
  `LOVABLE_API_KEY` out of browser code.
- **Connectors.** Lovable provides native connectors. `list_connectors` shows
  which are enabled; `get_connector_setup_url` only returns the dashboard link. When a
  connector is enabled, calls go through the connector gateway and need
  `LOVABLE_API_KEY`. When Lovable does not provide one, users can bring their
  own key and store it in Secrets.
- **Secrets.** Lovable manages them. Do not put secret values in the repo.
<!-- LOVABLE:END -->

## ForgeAI architecture

- The browser talks directly to the user's own ForgeAI backend (REST and WebSocket); no server functions or Lovable Cloud proxy for backend data. Why: the backend runs on the user's machine and is unreachable from the hosted server.
- Backend paths and the base address live only in `src/lib/forge/backend.ts`; connection state is shared through `src/context/forge-context.tsx`, which owns the one CPU socket and the one event socket. Why: one place to change addresses, no duplicate sockets.
- Backend status is read client-side with TanStack Query polling, not route loaders. Why: loaders also run during SSR, where the user's local backend does not exist.
- CPU state and RESUME/PAUSE/STEP/TICK go over `/ws/cpu` when it is open, with REST as the fallback. Why: sockets work even when the backend sends no CORS headers, REST does not.
