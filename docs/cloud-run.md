# Google Cloud Run deployment (manual approval)

The frontend remains a static React build on Cloudflare Pages. Deploy the FastAPI backend as one Cloud Run service using a reviewed GitHub Container Registry (GHCR) image. There is no automatic deployment or Google Cloud credential in this repository.

## Cost and account prerequisites

Create a separate billing-enabled Google Cloud project for this portfolio. Review the [Cloud Run pricing](https://cloud.google.com/run/pricing) and the [Google Cloud Free Tier](https://docs.cloud.google.com/free/docs/free-cloud-features). Request-based billing at the US Central tier currently provides 180,000 vCPU-seconds, 360,000 GiB-seconds and two million requests each month, shared by billing account. At 1 CPU and 2 GiB, this is at most 50 billable instance-hours per month (including startup time). Logs, Secret Manager, network traffic and other services may cost money; this is not a guaranteed zero-cost deployment. Configure a project-wide alerts-only budget before enabling public access. Alerts do not cap spending. Google now also documents [service-specific spend cap budgets](https://docs.cloud.google.com/billing/docs/how-to/budgets-spend-caps) for Cloud Run; if available in your account, consider an agreed monthly cap scoped to this project and Cloud Run. The cap is based on gross estimated costs before discounts/credits, may pause the service, and does not cap other services or external providers. Never enable minimum always-on instances merely to avoid cold starts unless the resulting cost is accepted.

## Publish a reviewed backend image

1. Merge the reviewed deployment changes after CI passes.
2. From GitHub Actions, choose **Publish backend image**, select `main`, and run the workflow manually. The job builds a Linux/AMD64 image tagged with the full commit SHA, preloads the two Apache-licensed public retrieval models and smoke-tests startup at 1 CPU and 2 GiB with networking disabled. Only a successful run pushes the image; it uses the repository's temporary GitHub token and no app credentials.
3. Review the image and its GitHub Package settings. A new package may be private initially. If approved for public distribution, change visibility to public so Cloud Run can pull it directly. Public code, dependencies and the public professional profile are included; `.env`, local Chroma stores, logs, ZIPs and private files are excluded by the backend build context. See [model notices](model-notices.md).
4. Copy the digest from the run summary, for example `ghcr.io/bilawalkhan775/digital-twin-ai-backend@sha256:…`. Deploy that immutable digest rather than a moving tag. No Artifact Registry repository is necessary for a direct public GHCR image unless you choose to use one; see [supported registries](https://docs.cloud.google.com/run/docs/deploying).

## Initial Cloud Run service

In the Google Cloud Console, create a service from the reviewed image digest. Suggested initial configuration:

| Setting | Value |
| --- | --- |
| Service name | digital-twin-ai |
| Region | us-central1 |
| CPU / memory | 1 vCPU / 2 GiB |
| Billing | Request-based |
| Minimum instances | 0 |
| Maximum instances | 1 |
| Concurrency | 1 |
| Container port | 8080 (Cloud Run injects PORT) |
| Request timeout | 180 seconds |
| Startup probe | HTTP GET /api/health, port 8080, period 10 s, timeout 5 s, failure threshold 24 |
| Authentication | Require authentication initially |

Set `HF_HUB_OFFLINE=1` for this **preloaded** image so model files come from the image's cache. The index is rebuilt from the bundled profile on each start; the ephemeral filesystem counts toward memory. A local restricted smoke test is not a guarantee of Cloud Run peak resource use or cold-start latency. The preloaded image avoids initial external model downloads at service start but still needs outbound access to Redis and LLM services during chat.

Use a dedicated service account with least-privilege access to the app's secrets. Configure nonsecret `FRONTEND_ORIGINS` to the exact existing frontend HTTPS origin, and any LLM model selection as appropriate. In Google Secret Manager, create separate secrets for the app's `CONVERSATION_SECRET`, `UPSTASH_REDIS_REST_URL`, `UPSTASH_REDIS_REST_TOKEN`, and at least one of `GROQ_API_KEY`, `OPENROUTER_API_KEY` or `GEMINI_API_KEY`. Use a separate signing secret and deployment Redis database where feasible. Grant the service account access only to these secrets, reference pinned versions as environment variables, and never copy values into this repository or its CI logs. See [Cloud Run secret configuration](https://docs.cloud.google.com/run/docs/configuring/services/secrets).

Test the authenticated service's `/api/health` readiness and representative chat/history calls using authorized access. Verify startup logs, actual memory and latency, and provider budgets. If the service exceeds the memory limit or starts too slowly, investigate before allowing public traffic.

## Public frontend switch (separate approval)

Only after the private service has passed checks and costs/abuse safeguards have been reviewed:

- Authorize unauthenticated invocations if a public recruiter-facing API is intended.
- Set the frontend's build-time `VITE_API_BASE_URL` to the new HTTPS service origin and rebuild Cloudflare Pages. Keep `FRONTEND_ORIGINS` restricted to the frontend's exact origin.
- Verify new chat, follow-up, provider/source display, history restoration, CORS and rate limits end to end.
- Keep one instance and a conservative request/concurrency limit while measuring real traffic. Current application quotas are process-local; with Cloud Run proxy headers disabled, clients may share a quota. CORS is not an abuse protection. Public invocations can still consume cloud and external provider quota or money. Evaluate gateway/shared rate limiting before wider promotion.
- If unexpected traffic or charges occur, disable public access or delete the service after reviewing any other attached resources. Alerts-only budgets are notifications, not hard caps; Cloud Run spend caps have a separate limited scope and use gross estimates.

The old Oracle backend remains retired. A public URL will not be claimed until deployed and verified.
