# Digital Twin AI — frontend

React and Vite client for the Digital Twin AI professional portfolio assistant. It supports text conversations, conversation restoration and source-section display. Voice mode is shown as a coming-soon interface.

## Local development

Start the backend and index the knowledge base first using the [setup guide](../docs/setup.md). From this directory:

```bash
npm ci
cp .env.example .env.local
npm run dev
```

For PowerShell, use `Copy-Item .env.example .env.local`.

The default API base URL is http://127.0.0.1:8000. If Vite uses a different port or origin, add that exact origin to the backend's `FRONTEND_ORIGINS` and restart the backend.

| Variable | Purpose |
| --- | --- |
| `VITE_API_BASE_URL` | Backend origin, without a trailing slash |
| `VITE_LINKEDIN_URL` | Optional professional profile link |

Vite variables are embedded in browser bundles. Never store API keys, Redis credentials or signing secrets in them.

## Checks and build

```bash
npm run lint
npm run build
npm run preview
```

`npm run build` produces static output in `dist/`. Set the frontend environment variables for your deployment before building. Production requires an HTTPS API endpoint and matching CORS origins. Preview is a local build check, not the production server.

The client stores a signed conversation token in local storage and uses it to restore history. New Chat clears the local token and starts a new conversation; it does not immediately delete the old server-side session. The backend retains a bounded recent history and sessions expire through its retention mechanism. The client displays a retry message if request quotas are exceeded.

See the [root README](../README.md) and [architecture](../docs/architecture.md).
