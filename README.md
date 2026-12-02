# TrackFlow — AI-assisted logistics workspace

TrackFlow is a course company scenario for logistics operations in the United States and Spain. This monorepo contains its public website, staff workspace, inventory and supplier tools, incident management, reporting, grounded Knowledge Assistant, and AI-assisted RFP proposal workflow.

## Final presentation

The main demonstration follows one request through **Request → Analysis → Drafts → Human review → Final proposal**. Course examples and demo reviewer accounts are labelled. Automated checks and department approvals remain separate; the application does not perform live carrier, shipment or financial transactions.

- [Recording guide, five-minute outline and submission checklist](docs/presentation/README.md)
- [RFP approvals, persistence and recovery](docs/rfp-approvals/README.md)
- [Secure AI integration evidence](docs/security-practices/README.md)
- [OWASP audit and remediation evidence](docs/owasp-audit/README.md)

For the existing Codespace, run `bash scripts/start_codespace_secure.sh --recording` from the repository terminal. This starts the protected API, storage and background worker and builds the production website on port 3000. Sign in through the normal TrackFlow login. The permanent video-folder link will be added after recording and user review.

Work remains on **Milestone-9**. No pull request, merge or submission has been performed by the presentation-preparation workflow.

---

## Original course-template guidance

[![4Geeks Academy](https://img.shields.io/badge/4Geeks-Academy-blue)](https://4geeksacademy.com)
[![AI Engineering](https://img.shields.io/badge/track-AI%20Engineering-green)](https://4geeksacademy.com/es/programas-de-carrera/ingenieria-ia)

_Base template for transversal projects in the AI Engineering Career Program — 4Geeks Academy._

> _Instrucciones disponibles en español en [README.es.md](./README.es.md)._

---

## Purpose

This repository is the **starter template** for transversal projects. You will work on real company scenarios (Brasaland, TrackFlow, Nexova), building deliverables that map to course milestones (Web, Programming, Backend, Telemetry, RAG, Agents, Workflows, Real-time).

- **Create a template** from this repo (do not clone the milestone-specific one).
- Read your **CONTEXT** file for your assigned company — it defines domain data, fields, and constraints.
- Use the **skills/** folder so AI agents can assist you consistently.

---

## Repository structure

```text
ai-engineering-project-template/
├── README.md                 # This file
├── AGENTS.md                 # Index for AI agents: which skills exist and when to use them (you will add it in the future)
├── CONTEXT.md                # Your company context (Brasaland | TrackFlow | Nexova) — add after assignment
├── apps/                     # Your applications (web app, API, dashboards)
├── packages/
│   └── shared-types/         # Shared TypeScript/JSON types used across apps
├── pipelines/
│   └── data/                 # ETL, ingestion, or data pipeline configs/scripts
└── skills/                   # Agent skills (SKILL.md + optional examples, scripts, templates)
    ├── research/
    ├── data-analysis/
    ├── web-scraping/
    ├── code-review/
    └── math-reasoning/
```

---

## How to start

1. **Fork** this repository to your GitHub account.
2. **Clone** your fork (or open in GitHub Codespaces).
3. **Add your CONTEXT**: copy the `CONTEXT-<company>.md` for your assigned company into the root as `CONTEXT.md`.
4. **Read** `AGENTS.md` so you know which skills are available when working with AI.
5. **Build** your milestone deliverables inside `apps/`, reusing `packages/shared-types` and `pipelines/data` as needed.

## TrackFlow local commands

This project includes the TrackFlow company website plus a Next.js App Router lead-candidate workflow for milestone 3.

```bash
npm install
npm run dev
npm run typecheck
npm run build
```

- `npm run dev` starts the app at `http://localhost:3000`.
- `npm run typecheck` runs the documented TypeScript validation command with `tsc --noEmit`.
- `npm run build` validates the production Next.js App Router build.

## Reproducible Docker Development

Docker Compose runs the public website and internal backoffice as separate Next.js development servers in one UI container, plus the combined FastAPI API in its own container. The website listens on port `3000`, the backoffice on `3001`, and API traffic between containers uses the Compose service name `api`.

Prerequisites: Docker Engine/Desktop with the Docker Compose plugin. Configure the non-secret local ports and URLs, and ensure the API's existing `backend/.env` is configured according to [backend/README.md](backend/README.md):

```bash
cp .env.example .env
docker compose up --build
```

Open the public website at `http://localhost:3000/uis/website` and the backoffice at `http://localhost:3001/uis/backoffice`; the API health endpoint is `http://localhost:8000/health`. Each UI app runs `npm ci` from its own lockfile and uses hot reload. The shared UI image includes Python 3 for the incident CSV analyzer. The API container requires `backend/.env` with `DATABASE_URL`; that file is passed only to the API container, not copied into the UI image or committed.

The website's public lead POST is forwarded to the backoffice Next process at port 3001 so both screens use the same in-memory candidate store. Standard Compose resolves that process through the `ui` service name; the Codespaces host-network override uses loopback because Docker DNS is disabled there. UI-to-FastAPI calls target the Compose service name `api` in standard Docker.

Stop the services with `docker compose down`. Rebuild after dependency or image changes with `docker compose up --build`. The named `node_modules` and `.next` volumes are preserved by `down`.

For host-based development, run the API on port 8000 and set `API_INTERNAL_URL=http://localhost:8000` in the shell environment. The Docker Compose default is `http://api:8000`, so Docker DNS is used only server-side and never by the browser. Validate orchestration without printing resolved environment values with `docker compose config --quiet`.

Some nested Docker/Codespaces environments block outbound DNS and bridge-network traffic. If the default API container cannot resolve its configured database host, use the tested Codespaces-only host-network override:

```bash
docker compose -f docker-compose.yml -f docker-compose.codespace.yml up --build
```

This override shares the host network namespace and uses `localhost:8000`; it is only for isolated Codespaces environments. Keep the default `docker compose up --build` for standard Docker hosts, where services communicate through the `api` service name.

---

## Milestones (reference)

| Milestone | Focus        | Typical deliverables                        |
| --------- | ------------ | ------------------------------------------- |
| 0         | Prework      | Environment setup, first prompts            |
| 1         | Web          | Corporate website, forms, SEO               |
| 2         | Programming  | Business logic, scoring, calculations       |
| 3         | AI-driven UI | AI-generated interfaces                     |
| 4         | Next.js      | Portals, loyalty app, operations UI         |
| 5         | Backend      | Central API (locations, menus, sales, etc.) |
| 6         | Telemetry    | Data pipeline, dashboards                   |
| 7         | RAG & Memory | Semantic knowledge base, search             |
| 8         | Agents       | Support, onboarding, training agents        |
| 9         | Workflows    | n8n automations                             |
| 10        | Real-time    | Live dashboards, alerts, streaming          |

---

## Links

- [4Geeks Academy — AI Engineering](https://4geeksacademy.com/es/programas-de-carrera/ingenieria-ia)
- [How to start a coding project](https://4geeks.com/lesson/how-to-start-a-project)

---

## Contributors

This template was built as part of the 4Geeks Academy AI Engineering Career Program by [@marcogonzalo](https://www.linkedin.com/in/marcogonzalo) and [@alezanchezr](https://x.com/alesanchezr) and many other contributors. Find out more about our [AI Engineering Course](https://4geeksacademy.com/en/career-programs/ai-engineering), and [other courses](https://4geeksacademy.com/en/program-comparison).

You can find other templates and resources like this at the [4Geeks Academy GitHub page](https://github.com/4geeksacademy).

_This template is maintained by 4Geeks Academy for the AI Engineering track. For exclusive use in the programme._
