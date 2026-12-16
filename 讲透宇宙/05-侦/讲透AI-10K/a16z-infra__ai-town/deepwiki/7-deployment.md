<!-- source: DeepWiki mcp.deepwiki.com · repo a16z-infra/ai-town · page 7 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [.vercelignore](.vercelignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [fly/README.md](fly/README.md)
- [fly/backend/fly.toml](fly/backend/fly.toml)
- [fly/dashboard/fly.toml](fly/dashboard/fly.toml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [vite.config.ts](vite.config.ts)

</details>



This page describes the various deployment options for AI Town, covering both cloud-based and self-hosted solutions. You'll learn how to deploy the application using Convex cloud, Docker, Fly.io, or Vercel, with step-by-step instructions for each method.

## Deployment Overview

AI Town supports multiple deployment options to suit different needs, from local development to full production environments.

```mermaid
flowchart TD
    A["AI Town Deployment Options"]
    A --> B["Standard Convex Setup"]
    A --> C["Docker with Self-hosted Convex"]
    A --> D["Fly.io Deployment"]
    A --> E["Vercel Frontend Deployment"]
    
    B --> B1["Convex Cloud (Backend)"]
    B --> B2["Local/Vercel (Frontend)"]
    
    C --> C1["Self-hosted Convex (Backend)"]
    C --> C2["Containerized Frontend"]
    C --> C3["Convex Dashboard"]
    
    D --> D1["Fly.io with Convex Cloud"]
    D --> D2["Fly.io with Self-hosted Convex"]
    
    E --> E1["Vercel (Frontend)"]
    E --> B1
```

Sources: [README.md:58-76](), [README.md:456-462]()

## Prerequisites

Before deploying AI Town, ensure you have:

1. Node.js version 18 (recommended for stability)
2. Git installed
3. An LLM provider configured (see [LLM Integration](#4))

For Windows users, additional setup is required using WSL2. See the [Windows Installation section in the README](README.md:376-416).

## Standard Convex Cloud Deployment

This is the easiest way to deploy AI Town and requires a Convex account (free tier available).

### Steps:

1. Clone the repository and install dependencies:
```bash
git clone https://github.com/a16z-infra/ai-town.git
cd ai-town
npm install
```

2. Deploy the Convex backend:
```bash
npx convex deploy
```

3. Initialize the world:
```bash
npx convex run init --prod
```

4. Run the frontend locally:
```bash
npm run dev:frontend
```

5. For production deployment of the frontend to Vercel:
```bash
vercel --prod
```

Sources: [README.md:58-106](), [README.md:456-462]()

## Docker Deployment

Docker Compose provides a self-contained environment with the frontend, backend, and dashboard all running in containers.

### Steps:

1. Start the Docker containers:
```bash
docker compose up --build -d
```

2. Generate an admin key for the Convex backend:
```bash
docker compose exec backend ./generate_admin_key.sh
```

3. Add the admin key to your `.env.local` file:
```
CONVEX_SELF_HOSTED_ADMIN_KEY="<admin-key>" 
CONVEX_SELF_HOSTED_URL="http://127.0.0.1:3210"
```

4. Set up the Convex backend:
```bash
npm run predev
```

5. Deploy code to the backend:
```bash
npm run dev:backend
```

6. Access the application and dashboard:
   - Frontend: http://localhost:5173
   - Backend: http://localhost:3210
   - Dashboard: http://localhost:6791

```mermaid
flowchart TD
    A["Docker Compose Architecture"]
    A --> B["Frontend Container (Port 5173)"]
    A --> C["Backend Container (Ports 3210/3211)"]
    A --> D["Dashboard Container (Port 6791)"]
    
    B <-->|"VITE_CONVEX_URL"| C
    D <-->|"NEXT_PUBLIC_DEPLOYMENT_URL"| C
    
    C --- E[("Docker Volume: data")]
    
    F["Local Machine"] -->|"npm run dev:backend"| C
    F -.->|"Browser Access"| B
    F -.->|"Browser Access"| D
    
    subgraph "Docker Network"
    B
    C
    D
    E
    end
```

Sources: [README.md:108-152](), [docker-compose.yml:1-53]()

### Configuring Ollama with Docker

If using Ollama for local inference with Docker:

1. Set the Ollama host:
```bash
npx convex env set OLLAMA_HOST http://host.docker.internal:11434
```

2. Test the connection:
```bash
docker compose exec backend /bin/bash curl http://host.docker.internal:11434
```

Sources: [README.md:153-167](), [README.md:539-547]()

## Fly.io Deployment

Fly.io provides an easy way to deploy containerized applications to the cloud.

### Prerequisites

- Fly.io account: Sign up at [fly.io](https://fly.io)
- Fly CLI installed: `brew install flyctl` (or appropriate method for your OS)
- A configured LLM provider

### Option 1: Deploying with Convex Cloud Backend

1. Deploy a Convex backend:
```bash
npm i
npx convex deploy
```

2. Deploy the AI Town frontend to Fly.io:
```bash
fly launch
fly secrets set VITE_CONVEX_URL=<convex-url>
```

3. Update `vite.config.ts` to include your Fly.io app domain:
```typescript
server: {
  allowedHosts: ['your-fly-app-name.fly.dev', 'localhost', '127.0.0.1'],
},
```

4. Redeploy the frontend:
```bash
fly deploy
```

Sources: [fly/README.md:1-54](), [vite.config.ts:1-12]()

### Option 2: Self-hosting Convex on Fly.io

This option deploys both the Convex backend and frontend to Fly.io.

1. Deploy a self-hosted Convex instance:
```bash
cd fly/backend
fly launch
```

2. Set environment variables for the backend:
```bash
fly secrets set CONVEX_CLOUD_ORIGIN="<fly-backend-url>" CONVEX_SITE_ORIGIN="<fly-backend-url>/http"
```

3. Generate an admin key:
```bash
fly ssh console --command "./generate_admin_key.sh"
```

4. Create a `.env.local` file with:
```
CONVEX_SELF_HOSTED_URL="<fly-backend-url>"
CONVEX_SELF_HOSTED_ADMIN_KEY="<your-admin-key>"
```

5. Deploy your Convex functions:
```bash
npx convex dev --run init --once
```

6. Deploy the frontend app:
```bash
fly launch -e VITE_CONVEX_URL=<fly-backend-url>
```

7. (Optional) Deploy the Convex dashboard:
```bash
cd fly/dashboard
fly launch -e NEXT_PUBLIC_DEPLOYMENT_URL=<fly-backend-url>
fly scale count 1
```

```mermaid
flowchart TD
    A["Fly.io Deployment Architecture"]
    
    subgraph "Option 1: With Convex Cloud"
        B1["Convex Cloud (Backend)"]
        B2["Fly.io (Frontend App)"]
        B2 -->|"VITE_CONVEX_URL"| B1
    end
    
    subgraph "Option 2: Self-hosted Convex"
        C1["Fly.io (Convex Backend)"]
        C2["Fly.io (Frontend App)"]
        C3["Fly.io (Dashboard) (Optional)"]
        
        C2 -->|"VITE_CONVEX_URL"| C1
        C3 -->|"NEXT_PUBLIC_DEPLOYMENT_URL"| C1
        C1 --- D[("Fly Volume: convex_data")]
    end
    
    E["Local Machine"] -->|"Deploy Code"| C1
    E -->|"LLM Connection"| F["LLM Provider"]
    C1 -.->|"Optional LLM Connection"| F
```

Sources: [fly/README.md:55-146](), [fly/backend/fly.toml:1-39](), [fly/dashboard/fly.toml:1-29]()

## Vercel Deployment

For deploying the frontend to Vercel while using the Convex cloud backend:

1. Deploy the Convex backend functions:
```bash
npx convex deploy
npx convex run init --prod
```

2. Register on Vercel and install the Vercel CLI:
```bash
npm install -g vercel
```

3. Deploy to Vercel:
```bash
vercel --prod
```

4. Configure the `VITE_CONVEX_URL` environment variable in your Vercel project settings.

Sources: [README.md:456-462](), [.vercelignore:1-3]()

## Environment Variables

Different deployment methods require different environment variables:

| Deployment Method | Required Variables | Description |
|-------------------|-------------------|-------------|
| Standard Convex | None for development | For production, deploy with `npx convex deploy` |
| Docker Compose | `CONVEX_SELF_HOSTED_ADMIN_KEY`<br>`CONVEX_SELF_HOSTED_URL` | Admin key from backend container<br>URL for self-hosted Convex |
| Fly.io (with Convex cloud) | `VITE_CONVEX_URL` | URL of your Convex cloud backend |
| Fly.io (self-hosted) | `CONVEX_CLOUD_ORIGIN`<br>`CONVEX_SITE_ORIGIN`<br>`VITE_CONVEX_URL` | URL of the backend<br>URL for HTTP endpoints<br>Frontend config for backend URL |
| Vercel | `VITE_CONVEX_URL` | URL of your Convex backend |

Sources: [README.md:418-434](), [docker-compose.yml:11-30](), [fly/README.md:97-103]()

## LLM Integration for Deployment

All deployments require configuring an LLM provider:

### Ollama (Default - Local Inference)

1. Download and install [Ollama](https://ollama.com/)
2. Run `ollama pull llama3` to download the model
3. For Docker, set `OLLAMA_HOST` to `http://host.docker.internal:11434`
4. For cloud deployments with local Ollama, use tunneling (see [Troubleshooting in README](README.md:464-513))

### OpenAI

1. Update `convex/util/llm.ts` to use OpenAI dimensions:
   ```typescript
   export const EMBEDDING_DIMENSION = OPENAI_EMBEDDING_DIMENSION;
   ```
2. Set the `OPENAI_API_KEY` environment variable
3. Optional: customize models with `OPENAI_CHAT_MODEL` and `OPENAI_EMBEDDING_MODEL`

### Together.ai

1. Update `convex/util/llm.ts` to use Together dimensions:
   ```typescript
   export const EMBEDDING_DIMENSION = TOGETHER_EMBEDDING_DIMENSION;
   ```
2. Set the `TOGETHER_API_KEY` environment variable
3. Optional: customize models with `TOGETHER_CHAT_MODEL` and `TOGETHER_EMBEDDING_MODEL`

Sources: [README.md:170-254]()

## Deployment Troubleshooting

If you encounter issues with your deployment:

### Wiping the Database and Starting Over

```bash
npx convex run testing:wipeAllTables
npx convex run init
```

### Stopping or Resuming the Backend

```bash
# To stop the backend
npx convex run testing:stop

# To resume
npx convex run testing:resume

# To kick the engine if it's not running
npx convex run testing:kick
```

### Docker to Ollama Connection Issues

If Docker can't connect to Ollama:

1. Ensure Docker is at least version 18.03
2. Verify Ollama is running with `curl http://localhost:11434`
3. Test from inside the container: `docker compose exec backend curl http://host.docker.internal:11434`

Sources: [README.md:323-369](), [README.md:515-646]()

---

