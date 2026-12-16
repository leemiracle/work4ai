<!-- source: DeepWiki mcp.deepwiki.com · repo jina-ai/reader · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [architecture.md](architecture.md)
- [package.json](package.json)

</details>



The Jina Reader project provides a robust, scalable system designed to convert the World Wide Web into a format that Large Language Models (LLMs) can easily digest. It bridges the gap between raw web content (HTML, JS, CSS, PDFs) and clean, structured, LLM-friendly Markdown.

## Core Services

The project is structured around two primary public-facing services:

1.  **Reader (`r.jina.ai`)**: Converts a single URL into Markdown. It handles browser rendering, JavaScript execution, and content extraction to ensure the most relevant text is preserved while noise (ads, navbars) is removed [README.md:8-9](), [README.md:40-43]().
2.  **Search (`s.jina.ai`)**: Orchestrates a web search for a given query, fetches the top results, and processes each through the Reader pipeline. This allows LLMs to access real-time world knowledge [README.md:10-10](), [README.md:47-52]().

## System Architecture

The codebase is built on a layered architecture using a dependency injection (DI) pattern powered by `tsyringe` and `civkit` [package.json:39-39](), [package.json:61-61](). It is designed to run as multiple specialized stand-alone servers, often deployed as Docker images on serverless platforms like GCP Cloud Run [architecture.md:78-83]().

### High-Level Service Mapping
This diagram shows how the external service names map to internal entrypoint files and their respective Koa server classes.

Internal Service Mapping
```mermaid
graph TD
    subgraph "External Access"
        R["r.jina.ai"]
        S["s.jina.ai"]
        SERP["SERP API"]
    end

    subgraph "Code Entity Space (Entrypoints)"
        CrawlServer["CrawlStandAloneServer"]
        SearchServer["SearchStandAloneServer"]
        SerpServer["SERPStandAloneServer"]
        
        C_File["build/stand-alone/crawl.js"]
        S_File["build/stand-alone/search.js"]
        P_File["build/stand-alone/serp.js"]
    end

    R --> CrawlServer
    S --> SearchServer
    SERP --> SerpServer

    CrawlServer --- C_File
    SearchServer --- S_File
    SerpServer --- P_File
```
Sources: [package.json:12-13](), [package.json:26-31](), [CLAUDE.md:27-30]()

### Request Lifecycle Overview
When a request enters the system, it is routed through a series of orchestrators that select the best engine (e.g., Puppeteer for SPAs or Curl for static pages) and formatting pipeline.

Request Processing Flow
```mermaid
graph LR
    subgraph "Input Layer"
        Req["HTTP Request"]
    end

    subgraph "Orchestration Layer"
        CH["CrawlerHost"]
        SH["SearcherHost"]
    end

    subgraph "Execution Engines"
        PC["PuppeteerControl"]
        CC["CurlControl"]
        LLM["LLMManager"]
    end

    subgraph "Output Formatting"
        SF["SnapshotFormatter"]
        MS["MarkifyService"]
    end

    Req --> CH
    Req --> SH
    SH --> CH
    CH --> PC
    CH --> CC
    CH --> SF
    SF --> MS
    SF --> LLM
```
Sources: [README.md:52-52](), [architecture.md:32-46](), [architecture.md:47-60](), [CLAUDE.md:84-88]()

## Key Features

*   **Adaptive Crawling**: Intelligently selects between engines to extract content from both static and dynamic web pages [README.md:33-33](), [architecture.md:44-46]().
*   **Multi-Engine Support**: Switches between `BROWSER` (Puppeteer), `CURL` (libcurl-impersonate), and `CF-BROWSER-RENDERING` based on the target site's complexity [architecture.md:32-43](), [package.json:38-38](), [package.json:53-53]().
*   **Document Extraction**: Native support for PDFs via `pdfjs-dist` and Office documents (Word, Excel, PowerPoint) via LibreOffice integration [README.md:34-35](), [architecture.md:9-11](), [package.json:52-52]().
*   **Vision Integration**: Uses Vision Language Models (VLMs) to generate captions for images, ensuring downstream LLMs receive visual context as text [README.md:36-37](), [architecture.md:29-30]().
*   **Search Grounding**: Integrated web search that fetches and processes the top 5 results automatically, reusing the Reader tech stack [README.md:52-52]().

## Child Pages

For deep dives into specific areas of the codebase, refer to the following pages:

*   **[Getting Started](#1.1)**: Instructions for local setup using `npm install` and `docker compose`, understanding the build pipeline (including the `integrity-check.cjs` step), and package scripts [package.json:4-20](), [CLAUDE.md:16-25]().
*   **[API Reference](#1.2)**: Detailed documentation of all HTTP endpoints, custom `X-` headers (like `x-respond-with`, `x-engine`, and `x-target-selector`), and response formats [README.md:67-91]().

Sources: [README.md:1-91](), [package.json:1-81](), [architecture.md:1-84](), [CLAUDE.md:1-105]()

---

