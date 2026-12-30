# Phone Server: CX Insights

An Android phone (Termux) used as a real server, with a full DevOps pipeline.

## What it does
- **Phone health dashboard** (`/dashboard`): live RAM and disk charts.
- **CX Insights** (`/cx`): contact-center analytics demo (service level,
  abandon rate, calls per hour, agent performance) on generated data,
  inspired by Genesys Cloud CX Insights.
- Password-protected (HTTP Basic Auth); `/health` is public.

## Architecture
git push -> GitHub Actions (pytest -> Docker build amd64/arm64 -> kind
Kubernetes smoke test) -> phone pulls new commit via cron (pull-based CD)
-> Flask app restarts.

## Stack
Python/Flask, Termux, Tailscale (private access), Cloudflare Tunnel
(public demo link), Docker, Kubernetes (kind in CI), GitHub Actions,
cron watchdog, Termux:Boot for restart recovery.

## API
`/api/summary`, `/api/queues`, `/api/agents`, `/api/hourly`

## Notes
Data is generated (seeded per day), not real call data.
Docker/Kubernetes run in CI; production runtime is Python on the phone.
