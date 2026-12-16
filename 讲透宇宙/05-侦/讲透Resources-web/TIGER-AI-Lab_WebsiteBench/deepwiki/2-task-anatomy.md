<!-- source: DeepWiki mcp.deepwiki.com · repo TIGER-AI-Lab/WebsiteBench · page 2 Task Anatomy · fetched 2026-11-16 -->

# Task Anatomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/1password-web/instruction.md](tasks/1password-web/instruction.md)
- [tasks/33/instruction.md](tasks/33/instruction.md)
- [tasks/33/task.toml](tasks/33/task.toml)
- [tasks/ace-hardware/instruction.md](tasks/ace-hardware/instruction.md)
- [tasks/ace-hardware/task.toml](tasks/ace-hardware/task.toml)
- [tasks/airtable/instruction.md](tasks/airtable/instruction.md)
- [tasks/airtable/task.toml](tasks/airtable/task.toml)
- [tasks/amazon-home-services/instruction.md](tasks/amazon-home-services/instruction.md)
- [tasks/amazon-home-services/task.toml](tasks/amazon-home-services/task.toml)
- [tasks/amazon/instruction.md](tasks/amazon/instruction.md)
- [tasks/angi/task.toml](tasks/angi/task.toml)
- [tasks/apple/instruction.md](tasks/apple/instruction.md)
- [tasks/apple/task.toml](tasks/apple/task.toml)
- [tasks/article/instruction.md](tasks/article/instruction.md)
- [tasks/article/task.toml](tasks/article/task.toml)
- [tasks/asana/task.toml](tasks/asana/task.toml)
- [tasks/aspca-pet-insurance/instruction.md](tasks/aspca-pet-insurance/instruction.md)
- [tasks/aspca-pet-insurance/task.toml](tasks/aspca-pet-insurance/task.toml)
- [tasks/autoslash/instruction.md](tasks/autoslash/instruction.md)
- [tasks/autotrader/instruction.md](tasks/autotrader/instruction.md)
- [tasks/backcountry/instruction.md](tasks/backcountry/instruction.md)
- [tasks/backcountry/task.toml](tasks/backcountry/task.toml)
- [tasks/bean-box/instruction.md](tasks/bean-box/instruction.md)
- [tasks/bean-box/task.toml](tasks/bean-box/task.toml)
- [tasks/beeradvocate/instruction.md](tasks/beeradvocate/instruction.md)
- [tasks/blinkist/instruction.md](tasks/blinkist/instruction.md)
- [tasks/blueapron/instruction.md](tasks/blueapron/instruction.md)
- [tasks/blueapron/task.toml](tasks/blueapron/task.toml)
- [tasks/bluemercury/instruction.md](tasks/bluemercury/instruction.md)
- [tasks/bluemercury/task.toml](tasks/bluemercury/task.toml)
- [tasks/boardgamegeek/instruction.md](tasks/boardgamegeek/instruction.md)
- [tasks/bookshop/instruction.md](tasks/bookshop/instruction.md)
- [tasks/bookshop/task.toml](tasks/bookshop/task.toml)
- [tasks/breakoutgames-2/instruction.md](tasks/breakoutgames-2/instruction.md)
- [tasks/brooklinen/instruction.md](tasks/brooklinen/instruction.md)
- [tasks/brooklinen/task.toml](tasks/brooklinen/task.toml)
- [tasks/capterra/instruction.md](tasks/capterra/instruction.md)
- [tasks/change/instruction.md](tasks/change/instruction.md)
- [tasks/change/task.toml](tasks/change/task.toml)
- [tasks/columbia/instruction.md](tasks/columbia/instruction.md)
- [tasks/crumbl-cookies/instruction.md](tasks/crumbl-cookies/instruction.md)
- [tasks/crunchyroll/instruction.md](tasks/crunchyroll/instruction.md)
- [tasks/curology/instruction.md](tasks/curology/instruction.md)
- [tasks/dooney-bourke/instruction.md](tasks/dooney-bourke/instruction.md)
- [tasks/eatthismuch/instruction.md](tasks/eatthismuch/instruction.md)
- [tasks/eatthismuch/task.toml](tasks/eatthismuch/task.toml)
- [tasks/etsy/instruction.md](tasks/etsy/instruction.md)
- [tasks/eventbrite/instruction.md](tasks/eventbrite/instruction.md)
- [tasks/everyplate/instruction.md](tasks/everyplate/instruction.md)
- [tasks/everyplate/task.toml](tasks/everyplate/task.toml)
- [tasks/freshdirect/instruction.md](tasks/freshdirect/instruction.md)
- [tasks/freshdirect/task.toml](tasks/freshdirect/task.toml)
- [tasks/hipcamp/instruction.md](tasks/hipcamp/instruction.md)
- [tasks/imdb/instruction.md](tasks/imdb/instruction.md)
- [tasks/insureon/instruction.md](tasks/insureon/instruction.md)
- [tasks/insureon/task.toml](tasks/insureon/task.toml)
- [tasks/insurify/instruction.md](tasks/insurify/instruction.md)
- [tasks/insurify/task.toml](tasks/insurify/task.toml)
- [tasks/ioby/instruction.md](tasks/ioby/instruction.md)
- [tasks/ioby/task.toml](tasks/ioby/task.toml)
- [tasks/kanetix-ca/instruction.md](tasks/kanetix-ca/instruction.md)
- [tasks/kanetix-ca/task.toml](tasks/kanetix-ca/task.toml)
- [tasks/leetcode/instruction.md](tasks/leetcode/instruction.md)
- [tasks/legalnature/instruction.md](tasks/legalnature/instruction.md)
- [tasks/legalnature/task.toml](tasks/legalnature/task.toml)
- [tasks/linkedin/instruction.md](tasks/linkedin/instruction.md)
- [tasks/llbean/instruction.md](tasks/llbean/instruction.md)
- [tasks/llbean/task.toml](tasks/llbean/task.toml)
- [tasks/lowes/instruction.md](tasks/lowes/instruction.md)
- [tasks/lowes/task.toml](tasks/lowes/task.toml)
- [tasks/medium/instruction.md](tasks/medium/instruction.md)
- [tasks/medium/task.toml](tasks/medium/task.toml)
- [tasks/meetup/instruction.md](tasks/meetup/instruction.md)
- [tasks/meetup/task.toml](tasks/meetup/task.toml)
- [tasks/notion/instruction.md](tasks/notion/instruction.md)
- [tasks/notion/task.toml](tasks/notion/task.toml)
- [tasks/ollie/instruction.md](tasks/ollie/instruction.md)
- [tasks/ontario-parks/instruction.md](tasks/ontario-parks/instruction.md)
- [tasks/ontario-parks/task.toml](tasks/ontario-parks/task.toml)
- [tasks/opentable/instruction.md](tasks/opentable/instruction.md)
- [tasks/opentable/task.toml](tasks/opentable/task.toml)
- [tasks/petco/instruction.md](tasks/petco/instruction.md)
- [tasks/petco/task.toml](tasks/petco/task.toml)
- [tasks/petfinder/instruction.md](tasks/petfinder/instruction.md)
- [tasks/petfinder/task.toml](tasks/petfinder/task.toml)
- [tasks/petsmart/instruction.md](tasks/petsmart/instruction.md)
- [tasks/petsmart/task.toml](tasks/petsmart/task.toml)
- [tasks/ratemyprofessors/instruction.md](tasks/ratemyprofessors/instruction.md)
- [tasks/resy/instruction.md](tasks/resy/instruction.md)
- [tasks/resy/task.toml](tasks/resy/task.toml)
- [tasks/simplify-jobs/instruction.md](tasks/simplify-jobs/instruction.md)
- [tasks/simplify-jobs/task.toml](tasks/simplify-jobs/task.toml)
- [tasks/target/instruction.md](tasks/target/instruction.md)
- [tasks/target/task.toml](tasks/target/task.toml)
- [tasks/taskrabbit/instruction.md](tasks/taskrabbit/instruction.md)
- [tasks/taskrabbit/task.toml](tasks/taskrabbit/task.toml)
- [tasks/tripadvisor/instruction.md](tasks/tripadvisor/instruction.md)
- [tasks/tripit/instruction.md](tasks/tripit/instruction.md)
- [tasks/ubereats/instruction.md](tasks/ubereats/instruction.md)
- [tasks/ubereats/task.toml](tasks/ubereats/task.toml)
- [tasks/warbyparker/task.toml](tasks/warbyparker/task.toml)
- [tasks/wayfair/instruction.md](tasks/wayfair/instruction.md)
- [tasks/wayfair/task.toml](tasks/wayfair/task.toml)
- [tasks/zennioptical/instruction.md](tasks/zennioptical/instruction.md)
- [tasks/zennioptical/task.toml](tasks/zennioptical/task.toml)

</details>



This page provides a high-level overview of the canonical Harbor task directory structure used across WebsiteBench (`tasks/<task_name>/`). Each task directory acts as a self-contained unit defining a full-stack website reconstruction challenge, bundling its metadata, configuration schemas, agent instructions, sandboxed execution rules, reference solutions, and verification frameworks.

For detailed specifications, see the child pages:
- [task.toml Configuration](#2.1)
- [instruction.md and Task Requirements](#2.2)
- [Reference Solutions](#2.3)

```mermaid
graph TD
    TaskRoot["TaskDirectory"] --> Config["ConfigurationMetadata"]
    TaskRoot --> Instr["AgentInstruction"]
    TaskRoot --> Sol["ReferenceSolution"]
    Config --> TaskToml["tasks/backcountry/task.toml"]
    Instr --> InstMd["tasks/backcountry/instruction.md"]
    Sol --> SolveSh["tasks/backcountry/solution/solve.sh"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `tasks/backcountry/task.toml:1-45` [], `tasks/backcountry/instruction.md:1-27` []

---

## 2.1. `task.toml` Configuration

The `task.toml` file serves as the declarative manifest for a benchmark task under Harbor schema version `1.4` [tasks/backcountry/task.toml:1-2](). It specifies global task metadata, resource constraints, CPU, memory, and storage budgets, network isolation policies, allowed hosts for agent execution, and environment variables passed to reference solutions [tasks/backcountry/task.toml:12-44]().

The configuration divides parameters into distinct blocks:
- `[task]`: Core identifier, version, description, and keywords [tasks/backcountry/task.toml:5-11]().
- `[metadata]`: Difficulty, category, task type, and language [tasks/backcountry/task.toml:12-17]().
- `[verifier]`: Timeout thresholds and environment execution modes (`separate`) [tasks/backcountry/task.toml:18-21]().
- `[verifier.environment]` & `[environment]`: Network mode policies (`no-network` or `allowlist`), resource limits (CPUs, memory in MiB, storage in MiB), and build timeouts [tasks/backcountry/task.toml:22-44]().
- `[solution.env]`: Injection paths such as `WEBSITEBENCH_CANDIDATE_ROOT` and `WEBSITEBENCH_SOLUTION_SITE_ROOT` [tasks/backcountry/task.toml:33-36]().

For detailed configuration parameters, schema fields, and environment rules, see [task.toml Configuration](#2.1).

Sources: `tasks/backcountry/task.toml:1-45` []

---

## 2.2. `instruction.md` and Task Requirements

The `instruction.md` file defines the prompt contract presented to the agent. It details the scope of full-stack website reconstruction required inside `/app/repo`, constraints on browser exploration, prohibited bulk-scraping mechanisms, single-process runtime obligations, and health check endpoints [tasks/backcountry/instruction.md:1-26]().

```mermaid
graph TD
    InstructionSpace["NaturalLanguageInstruction"] --> BrowserContract["BrowserExplorationContract"]
    InstructionSpace --> RuntimeContract["SingleProcessSandboxRules"]
    InstructionSpace --> HealthContract["HealthCheckAndDataDir"]
    BrowserContract --> BCFile["tasks/backcountry/instruction.md"]
    RuntimeContract --> RTFile["tasks/backcountry/instruction.md"]
    HealthContract --> HLFile["tasks/backcountry/instruction.md"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `tasks/backcountry/instruction.md:1-27` []

Key contractual elements specified in the instructions include:
- **Browser-Only Discovery**: Requirements to explore reference applications exclusively via the provided Browser Use CLI without direct scraping or raw sockets [tasks/backcountry/instruction.md:6-8]().
- **Executable Lifecycle**: Mandating a root `compile.sh` script that produces a foreground `executable` binding to `$HOST:$PORT`, writing state strictly to `$DATA_DIR`, handling `SIGTERM`, and responding with HTTP 200 to `GET /healthz` [tasks/backcountry/instruction.md:10-14]().
- **Security & Integrity**: Restrictions against hardcoding absolute paths, prohibitions on embedding live payment tokens or private keys, and rules enforcing isolated session cookies and SQLite integrity checks [tasks/backcountry/instruction.md:12-16]().

For deeper guidance on task prompts, scored interfaces, and seed repositories, see [instruction.md and Task Requirements](#2.2).

Sources: `tasks/backcountry/instruction.md:1-27` []

---

## 2.3. Reference Solutions

Reference solutions provide the gold-standard implementation required to achieve reward `1.0` on a given benchmark task. Contained typically within the `solution/` directory, these assets include `solution/solve.sh`, solution site files, and supplementary configurations. 

During evaluation or oracle verification runs, the oracle runner invokes the bundled solution to materialize the site, verify compile-time requirements, and ensure that all functional checks, business laws, and visual SSIM thresholds pass successfully.

For details on solution packaging, installation flows, and oracle execution, see [Reference Solutions](#2.3).

Sources: `tasks/backcountry/task.toml:33-36` []

---

