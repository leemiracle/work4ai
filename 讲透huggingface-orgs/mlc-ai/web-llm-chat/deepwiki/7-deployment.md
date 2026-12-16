<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/web-llm-chat · page 7 Deployment · fetched 2026-11-18 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy_preview.yml](.github/workflows/deploy_preview.yml)
- [.github/workflows/remove_deploy_preview.yml](.github/workflows/remove_deploy_preview.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [app/config/build.ts](app/config/build.ts)
- [app/config/client.ts](app/config/client.ts)
- [app/layout.tsx](app/layout.tsx)
- [next.config.mjs](next.config.mjs)
- [public/prompts.json](public/prompts.json)
- [scripts/delete-deployment-preview.sh](scripts/delete-deployment-preview.sh)
- [scripts/fetch-prompts.mjs](scripts/fetch-prompts.mjs)
- [tsconfig.json](tsconfig.json)

</details>



This document covers the deployment options and configurations for WebLLM Chat. It explains how to deploy the application in various environments, including static hosting, Docker containers, and cloud platforms like Vercel.

## 1. Deployment Options

WebLLM Chat supports multiple deployment methods to accommodate different hosting environments and use cases.

### Deployment Methods Overview

```mermaid
graph TD
    subgraph "WebLLM Chat Deployment Options"
        BuildProcess["Build Process"]
        
        subgraph "Build Modes"
            ExportMode["Static Export"]
            StandaloneMode["Server-side Rendering"]
        end
        
        subgraph "Deployment Targets"
            StaticHosting["Static Hosting<br/>(GitHub Pages, Netlify, etc)"]
            Docker["Docker Container"]
            Vercel["Vercel Platform"]
            CustomServer["Custom Node.js Server"]
        end
        
        BuildProcess --> ExportMode
        BuildProcess --> StandaloneMode
        
        ExportMode --> StaticHosting
        StandaloneMode --> Docker
        StandaloneMode --> Vercel
        StandaloneMode --> CustomServer
    end
```

Sources: [next.config.mjs:1-55](), [Dockerfile:1-54]()

### 1.1 Build Modes

WebLLM Chat supports two primary build modes configured through the `BUILD_MODE` environment variable:

| Mode | Description | Use Case |
|------|-------------|----------|
| `export` (default) | Generates static HTML/CSS/JS files | Static hosting without server-side rendering |
| `standalone` | Creates a standalone Next.js application | Docker deployments or server environments |

The build mode is configured in `next.config.mjs` and determines the output format of the application:

```javascript
const mode = process.env.BUILD_MODE ?? "export";
```

Sources: [next.config.mjs:3-4]()

## 2. Static Deployment

Static deployment is the simplest method and works well for most use cases since WebLLM Chat is designed to run primarily in the browser.

### 2.1 Building for Static Deployment

To build the application for static deployment:

1. Ensure `BUILD_MODE` is set to `export` (default)
2. Run the build command:
   ```bash
   npm run build
   ```
3. The static files will be generated in the `out` directory

### 2.2 Configuration for Static Hosting

Static deployments automatically include client-side configuration via metadata tags in the HTML:

```mermaid
graph TD
    BuildConfig["getBuildConfig()<br/>app/config/build.ts"]
    ClientConfig["getClientConfig()<br/>app/config/client.ts"]
    MetaTag["<meta name='config'>"]
    Layout["app/layout.tsx"]
    
    BuildConfig --> ClientConfig
    ClientConfig --> |"Server-side"| Layout
    Layout --> |"Embeds in"| MetaTag
    MetaTag --> |"Client reads at runtime"| ClientJS["Client JavaScript"]
```

Sources: [app/config/build.ts:1-41](), [app/config/client.ts:1-27](), [app/layout.tsx:53-55]()

## 3. Docker Deployment

WebLLM Chat can be deployed as a Docker container, which is useful for environments that require containerization.

### 3.1 Docker Container Architecture

```mermaid
graph TD
    subgraph "Docker Container"
        Entry["Container Entrypoint"]
        NextServer["Next.js Server"]
        ProxyChains["ProxyChains (Optional)"]
        
        Entry --> |"Check PROXY_URL"| ProxyDecision{"Proxy Enabled?"}
        ProxyDecision -->|"Yes"| ProxyChains --> NextServer
        ProxyDecision -->|"No"| NextServer
    end
    
    User["Browser"] --> |"HTTP Request"| Port3000["Container Port 3000"]
    Port3000 --> Entry
    
    ExternalAPI["External APIs"] <--> NextServer
```

Sources: [Dockerfile:1-54]()

### 3.2 Building and Running the Docker Container

To build and run the Docker container:

```bash
# Build the image
docker build -t webllm-chat .

# Run the container
docker run -p 3000:3000 webllm-chat
```

### 3.3 Proxy Configuration

The Docker container includes built-in proxy support via ProxyChains, which can be configured using the `PROXY_URL` environment variable:

```bash
docker run -p 3000:3000 -e PROXY_URL="http://proxy-host:port" webllm-chat
```

Sources: [Dockerfile:35-54]()

## 4. Vercel Deployment

WebLLM Chat is optimized for deployment on Vercel, with integrated CI/CD workflows for automatic deployments.

### 4.1 Vercel Deployment Flow

```mermaid
graph TD
    GithubRepo["GitHub Repository"]
    PRCreation["Pull Request Created/Updated"]
    GHActions["GitHub Actions Workflow"]
    VercelPreview["Vercel Preview Deployment"]
    PRClosed["Pull Request Closed"]
    RemovePreview["Remove Preview Deployment"]
    
    GithubRepo --> PRCreation
    PRCreation --> GHActions
    GHActions --> VercelPreview
    
    GithubRepo --> PRClosed
    PRClosed --> RemovePreview
```

Sources: [.github/workflows/deploy_preview.yml:1-21](), [.github/workflows/remove_deploy_preview.yml:1-41]()

### 4.2 Vercel Configuration

To deploy on Vercel, you need to set the following environment secrets in your GitHub repository:

| Secret | Description |
|--------|-------------|
| `VERCEL_TOKEN` | Your Vercel authentication token |
| `VERCEL_ORG_ID` | Your Vercel organization ID |
| `VERCEL_PROJECT_ID` | Your Vercel project ID |

Sources: [.github/workflows/deploy_preview.yml:2-4]()

## 5. Content Security Policy

WebLLM Chat implements a strict Content Security Policy (CSP) to enhance security. The CSP is defined in both `app/layout.tsx` and `next.config.mjs`.

```javascript
const cspHeader = `
    default-src 'self';
    script-src 'self' 'unsafe-eval' 'unsafe-inline';
    worker-src 'self';
    connect-src 'self' blob: data: https: http:;
    style-src 'self' 'unsafe-inline';
    img-src 'self' blob: data: https:;
    font-src 'self';
    object-src 'none';
    base-uri 'self';
    form-action 'self';
    frame-ancestors 'none';
    upgrade-insecure-requests;
`;
```

For non-static deployments, the CSP headers are added via Next.js middleware. For static deployments, the CSP is included inline in the HTML.

Sources: [app/layout.tsx:27-40](), [next.config.mjs:9-22]()

## 6. Environment Variables

WebLLM Chat can be configured using the following environment variables:

| Variable | Purpose | Default | Usage |
|----------|---------|---------|-------|
| `BUILD_MODE` | Determines the build output mode | `"export"` | `"export"` for static files, `"standalone"` for server |
| `DISABLE_CHUNK` | Disables code chunking for exports | `false` | Set to `true` to disable code chunking |
| `PROXY_URL` | URL for proxy configuration in Docker | - | Format: `protocol://host:port` |

Sources: [next.config.mjs:3-7](), [Dockerfile:35-54]()

## 7. Service Worker Configuration

WebLLM Chat uses service workers (via Serwist, a Workbox fork) for offline capabilities and caching. Service worker configuration is managed in `next.config.mjs` using the `withSerwistInit` function:

```javascript
export default withSerwistInit({
  swSrc: "app/worker/service-worker.ts",
  swDest: "public/sw.js",
})(nextConfig);
```

The service worker is automatically registered during deployment and handles caching of static assets and API responses.

Sources: [next.config.mjs:98-101]()

## 8. Build Information

The application captures and provides build information at runtime, including:

- Version number
- Commit hash and date
- Build mode

This information is captured in `app/config/build.ts` and made available to the client via a metadata tag in `app/layout.tsx`.

Sources: [app/config/build.ts:1-41](), [app/layout.tsx:53-55]()

## Summary

WebLLM Chat offers flexible deployment options ranging from simple static hosting to containerized deployments, with built-in support for Vercel's platform. The key to choosing the right deployment method depends on your specific requirements:

- For simplest deployment with no server: use static export
- For containerized environments: use Docker
- For CI/CD with preview deployments: use Vercel
- For custom server environments: use standalone mode

Each deployment method preserves the core functionality of running LLMs in the browser while providing different trade-offs in terms of hosting requirements and server-side capabilities.

---

