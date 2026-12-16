<!-- source: DeepWiki mcp.deepwiki.com · repo apify/crawlee-python · page 8 Deployment and Guides · fetched 2026-11-17 -->

# Deployment and Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deployment/apify_platform.mdx](docs/deployment/apify_platform.mdx)
- [docs/deployment/code_examples/google/cloud_run_example.py](docs/deployment/code_examples/google/cloud_run_example.py)
- [docs/deployment/code_examples/google/google_example.py](docs/deployment/code_examples/google/google_example.py)
- [docs/deployment/google_cloud.mdx](docs/deployment/google_cloud.mdx)
- [docs/examples/playwright_crawler_with_fingerprint_generator.mdx](docs/examples/playwright_crawler_with_fingerprint_generator.mdx)
- [docs/guides/code_examples/running_in_web_server/__init__.py](docs/guides/code_examples/running_in_web_server/__init__.py)
- [docs/guides/code_examples/running_in_web_server/server.py](docs/guides/code_examples/running_in_web_server/server.py)
- [docs/guides/running_in_web_server.mdx](docs/guides/running_in_web_server.mdx)
- [docs/guides/trace_and_monitor_crawlers.mdx](docs/guides/trace_and_monitor_crawlers.mdx)
- [docs/quick-start/index.mdx](docs/quick-start/index.mdx)
- [src/crawlee/otel/crawler_instrumentor.py](src/crawlee/otel/crawler_instrumentor.py)
- [website/sidebars.js](website/sidebars.js)

</details>



This section provides a high-level overview of how to deploy Crawlee Python projects to various environments and offers practical usage guides. It serves as a parent page, linking to more detailed child pages for specific deployment targets and advanced usage patterns.

## Deployment Targets

Crawlee projects can be deployed to a variety of environments, from cloud platforms to custom web servers. The choice of deployment target often depends on the scale, performance requirements, and specific features needed for your crawling tasks.

For detailed instructions on deploying your Crawlee projects, refer to the following child pages:

*   **Apify Platform**: The Apify platform is designed for large-scale, high-performance web scraping and automation. It provides compute instances (Actors), convenient request and result storages, proxies, scheduling, and webhooks [docs/deployment/apify_platform.mdx:16-16]().
    For details, see [Deployment Targets](#8.1).
*   **AWS Lambda**: Deploying to AWS Lambda allows you to run your crawlers as serverless functions, ideal for event-driven or on-demand scraping tasks.
    For details, see [Deployment Targets](#8.1).
*   **Google Cloud Run/Functions**: Google Cloud offers serverless options like Cloud Run and Cloud Functions for deploying your crawlers. Cloud Functions are suitable for lightweight, HTTP-triggered crawlers [docs/deployment/google_cloud.mdx:13-14](), while Cloud Run provides more flexibility for containerized applications.
    For details, see [Deployment Targets](#8.1).
*   **Running in a Web Server**: For use cases requiring immediate data return, such as an API endpoint that scrapes a page on demand, Crawlee can be integrated into a web server like FastAPI [docs/guides/running_in_web_server.mdx:14-16]().
    For details, see [Deployment Targets](#8.1).

### Deployment Overview

The following diagram illustrates the various deployment targets available for Crawlee Python projects.

```mermaid
graph TD
    A[Crawlee Python Project] --> B{Deployment Target};
    B --> C[Apify Platform];
    B --> D[AWS Lambda];
    B --> E[Google Cloud];
    E --> E1[Cloud Run];
    E --> E2[Cloud Functions];
    B --> F[Custom Web Server];

    C -- "Actors, Storage, Proxies" --> G[Large-scale Scraping];
    D -- "Serverless Functions" --> H[Event-driven Tasks];
    E1 -- "Containerized Apps" --> I[Flexible Serverless];
    E2 -- "HTTP-triggered Functions" --> J[Lightweight Scraping];
    F -- "FastAPI, Flask" --> K[On-demand API];

    subgraph Apify Platform
        C
    end

    subgraph Google Cloud
        E1
        E2
    end

    subgraph Custom Web Server
        F
    end
```
Sources: [website/sidebars.js:43-67]()

### Apify Platform Deployment Flow

Deploying a Crawlee project to the Apify platform involves using the Apify CLI to create, run, and push your actor.

```mermaid
graph TD
    A[Local Development] --> B{Apify CLI};
    B -- "apify create my-crawler" --> C[Project Boilerplate];
    C -- "Add Crawlee Code" --> D[Crawlee Actor];
    D -- "async with Actor(...)" --> E[Actor Initialization];
    E -- "apify run" --> F[Local Execution];
    E -- "apify push" --> G[Apify Platform];
    G --> H[Actor in Apify Console];
    H -- "Run Actor" --> I[Cloud Execution];
```
Sources: [docs/deployment/apify_platform.mdx:84-102]()

## Usage Guides and Examples

The Crawlee documentation includes a rich collection of guides and examples to help users understand and implement various crawling scenarios. These resources cover common challenges and advanced techniques in web scraping.

For detailed usage instructions and code examples, explore the following child pages:

*   **Avoiding Blocking**: Strategies and techniques to prevent your crawlers from being blocked by target websites.
*   **Login Crawlers**: How to handle authentication and session management for crawling websites that require user login.
*   **Forms**: Interacting with web forms, including submitting data and handling form-based navigation.
*   **Web Archiving**: Techniques for capturing and preserving web content.
*   **Parallel Crawlers**: Optimizing crawling efficiency by running multiple crawlers concurrently.
*   **Resuming Paused Crawls**: How to configure crawlers to resume from a previous state, preventing data loss and saving resources.
*   **Sitemap Loaders**: Utilizing sitemaps to discover URLs for crawling.
*   **Tracing and Monitoring Crawlers**: Instrumenting crawlers with OpenTelemetry to trace request handling, identify bottlenecks, and monitor performance using tools like Jaeger [docs/guides/trace_and_monitor_crawlers.mdx:4-5](). The `CrawlerInstrumentor` class [src/crawlee/otel/crawler_instrumentor.py:25-25]() is central to this.
    For details, see [Usage Guides and Examples](#8.2).

### Documentation Structure for Guides and Examples

The `website/sidebars.js` file defines how the guides and examples are structured in the documentation.

```mermaid
graph TD
    A[website/sidebars.js] --> B{Guides Category};
    B --> B1[Autogenerated Guides];
    A --> C{Examples Category};
    C --> C1[Autogenerated Examples];

    subgraph Guides
        B1["docs/guides/*"]
    end

    subgraph Examples
        C1["docs/examples/*"]
    end
```
Sources: [website/sidebars.js:26-40](), [website/sidebars.js:70-85]()

---

