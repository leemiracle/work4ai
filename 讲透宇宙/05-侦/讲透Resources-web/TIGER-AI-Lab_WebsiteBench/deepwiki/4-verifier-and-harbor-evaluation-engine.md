<!-- source: DeepWiki mcp.deepwiki.com · repo TIGER-AI-Lab/WebsiteBench · page 4 Verifier and Harbor Evaluation Engine · fetched 2026-11-16 -->

# Verifier and Harbor Evaluation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/1password-web/tests/evaluation-contract.json](tasks/1password-web/tests/evaluation-contract.json)
- [tasks/1password-web/tests/websitebench/harbor/__init__.py](tasks/1password-web/tests/websitebench/harbor/__init__.py)
- [tasks/33/tests/evaluation-contract.json](tasks/33/tests/evaluation-contract.json)
- [tasks/33/tests/websitebench/harbor/__init__.py](tasks/33/tests/websitebench/harbor/__init__.py)
- [tasks/ace-hardware/tests/evaluation-contract.json](tasks/ace-hardware/tests/evaluation-contract.json)
- [tasks/ace-hardware/tests/websitebench/harbor/__init__.py](tasks/ace-hardware/tests/websitebench/harbor/__init__.py)
- [tasks/airtable/tests/evaluation-contract.json](tasks/airtable/tests/evaluation-contract.json)
- [tasks/airtable/tests/websitebench/harbor/__init__.py](tasks/airtable/tests/websitebench/harbor/__init__.py)
- [tasks/amazon/tests/evaluation-contract.json](tasks/amazon/tests/evaluation-contract.json)
- [tasks/amazon/tests/websitebench/harbor/__init__.py](tasks/amazon/tests/websitebench/harbor/__init__.py)
- [tasks/amc-theatres/tests/evaluation-contract.json](tasks/amc-theatres/tests/evaluation-contract.json)
- [tasks/angi/tests/evaluation-contract.json](tasks/angi/tests/evaluation-contract.json)
- [tasks/angi/tests/websitebench/harbor/__init__.py](tasks/angi/tests/websitebench/harbor/__init__.py)
- [tasks/apple/tests/evaluation-contract.json](tasks/apple/tests/evaluation-contract.json)
- [tasks/apple/tests/websitebench/harbor/__init__.py](tasks/apple/tests/websitebench/harbor/__init__.py)
- [tasks/article/tests/evaluation-contract.json](tasks/article/tests/evaluation-contract.json)
- [tasks/article/tests/websitebench/harbor/__init__.py](tasks/article/tests/websitebench/harbor/__init__.py)
- [tasks/asana/tests/evaluation-contract.json](tasks/asana/tests/evaluation-contract.json)
- [tasks/aspca-pet-insurance/tests/evaluation-contract.json](tasks/aspca-pet-insurance/tests/evaluation-contract.json)
- [tasks/autoslash/tests/evaluation-contract.json](tasks/autoslash/tests/evaluation-contract.json)
- [tasks/autotrader/tests/evaluation-contract.json](tasks/autotrader/tests/evaluation-contract.json)
- [tasks/backcountry/tests/evaluation-contract.json](tasks/backcountry/tests/evaluation-contract.json)
- [tasks/backcountry/tests/websitebench/harbor/__init__.py](tasks/backcountry/tests/websitebench/harbor/__init__.py)
- [tasks/bean-box/tests/websitebench/harbor/__init__.py](tasks/bean-box/tests/websitebench/harbor/__init__.py)
- [tasks/beeradvocate/tests/evaluation-contract.json](tasks/beeradvocate/tests/evaluation-contract.json)
- [tasks/beeradvocate/tests/websitebench/harbor/__init__.py](tasks/beeradvocate/tests/websitebench/harbor/__init__.py)
- [tasks/blinkist/tests/evaluation-contract.json](tasks/blinkist/tests/evaluation-contract.json)
- [tasks/blinkist/tests/websitebench/harbor/__init__.py](tasks/blinkist/tests/websitebench/harbor/__init__.py)
- [tasks/blueapron/tests/evaluation-contract.json](tasks/blueapron/tests/evaluation-contract.json)
- [tasks/blueapron/tests/websitebench/harbor/__init__.py](tasks/blueapron/tests/websitebench/harbor/__init__.py)
- [tasks/bluemercury/tests/evaluation-contract.json](tasks/bluemercury/tests/evaluation-contract.json)
- [tasks/bluemercury/tests/websitebench/harbor/__init__.py](tasks/bluemercury/tests/websitebench/harbor/__init__.py)
- [tasks/boardgamegeek/tests/evaluation-contract.json](tasks/boardgamegeek/tests/evaluation-contract.json)
- [tasks/boardgamegeek/tests/websitebench/harbor/__init__.py](tasks/boardgamegeek/tests/websitebench/harbor/__init__.py)
- [tasks/bookshop/tests/evaluation-contract.json](tasks/bookshop/tests/evaluation-contract.json)
- [tasks/bookshop/tests/websitebench/harbor/__init__.py](tasks/bookshop/tests/websitebench/harbor/__init__.py)
- [tasks/breakoutgames-2/tests/evaluation-contract.json](tasks/breakoutgames-2/tests/evaluation-contract.json)
- [tasks/breakoutgames-2/tests/websitebench/harbor/__init__.py](tasks/breakoutgames-2/tests/websitebench/harbor/__init__.py)
- [tasks/brooklinen/tests/evaluation-contract.json](tasks/brooklinen/tests/evaluation-contract.json)
- [tasks/brooklinen/tests/websitebench/harbor/__init__.py](tasks/brooklinen/tests/websitebench/harbor/__init__.py)
- [tasks/capterra/tests/evaluation-contract.json](tasks/capterra/tests/evaluation-contract.json)
- [tasks/capterra/tests/websitebench/harbor/__init__.py](tasks/capterra/tests/websitebench/harbor/__init__.py)
- [tasks/change/tests/evaluation-contract.json](tasks/change/tests/evaluation-contract.json)
- [tasks/change/tests/websitebench/harbor/__init__.py](tasks/change/tests/websitebench/harbor/__init__.py)
- [tasks/columbia/tests/evaluation-contract.json](tasks/columbia/tests/evaluation-contract.json)
- [tasks/columbia/tests/websitebench/harbor/__init__.py](tasks/columbia/tests/websitebench/harbor/__init__.py)
- [tasks/crumbl-cookies/tests/evaluation-contract.json](tasks/crumbl-cookies/tests/evaluation-contract.json)
- [tasks/crumbl-cookies/tests/websitebench/harbor/__init__.py](tasks/crumbl-cookies/tests/websitebench/harbor/__init__.py)
- [tasks/crunchyroll/tests/evaluation-contract.json](tasks/crunchyroll/tests/evaluation-contract.json)
- [tasks/curology/tests/evaluation-contract.json](tasks/curology/tests/evaluation-contract.json)
- [tasks/curology/tests/websitebench/harbor/__init__.py](tasks/curology/tests/websitebench/harbor/__init__.py)
- [tasks/dooney-bourke/tests/evaluation-contract.json](tasks/dooney-bourke/tests/evaluation-contract.json)
- [tasks/dooney-bourke/tests/websitebench/harbor/__init__.py](tasks/dooney-bourke/tests/websitebench/harbor/__init__.py)
- [tasks/eatthismuch/tests/evaluation-contract.json](tasks/eatthismuch/tests/evaluation-contract.json)
- [tasks/eatthismuch/tests/websitebench/harbor/__init__.py](tasks/eatthismuch/tests/websitebench/harbor/__init__.py)
- [tasks/etsy/tests/evaluation-contract.json](tasks/etsy/tests/evaluation-contract.json)
- [tasks/etsy/tests/websitebench/harbor/__init__.py](tasks/etsy/tests/websitebench/harbor/__init__.py)
- [tasks/eventbrite/tests/evaluation-contract.json](tasks/eventbrite/tests/evaluation-contract.json)
- [tasks/eventbrite/tests/websitebench/harbor/__init__.py](tasks/eventbrite/tests/websitebench/harbor/__init__.py)
- [tasks/everydollar/tests/evaluation-contract.json](tasks/everydollar/tests/evaluation-contract.json)
- [tasks/everydollar/tests/websitebench/harbor/__init__.py](tasks/everydollar/tests/websitebench/harbor/__init__.py)
- [tasks/everyplate/tests/evaluation-contract.json](tasks/everyplate/tests/evaluation-contract.json)
- [tasks/everyplate/tests/websitebench/harbor/__init__.py](tasks/everyplate/tests/websitebench/harbor/__init__.py)
- [tasks/fandango/tests/evaluation-contract.json](tasks/fandango/tests/evaluation-contract.json)
- [tasks/fandango/tests/websitebench/harbor/__init__.py](tasks/fandango/tests/websitebench/harbor/__init__.py)
- [tasks/freshdirect/tests/evaluation-contract.json](tasks/freshdirect/tests/evaluation-contract.json)
- [tasks/freshdirect/tests/websitebench/harbor/__init__.py](tasks/freshdirect/tests/websitebench/harbor/__init__.py)
- [tasks/hipcamp/tests/evaluation-contract.json](tasks/hipcamp/tests/evaluation-contract.json)
- [tasks/hmart/tests/evaluation-contract.json](tasks/hmart/tests/evaluation-contract.json)
- [tasks/hmart/tests/websitebench/harbor/__init__.py](tasks/hmart/tests/websitebench/harbor/__init__.py)
- [tasks/imdb/tests/evaluation-contract.json](tasks/imdb/tests/evaluation-contract.json)
- [tasks/imdb/tests/websitebench/harbor/__init__.py](tasks/imdb/tests/websitebench/harbor/__init__.py)
- [tasks/insureon/tests/evaluation-contract.json](tasks/insureon/tests/evaluation-contract.json)
- [tasks/insureon/tests/websitebench/harbor/__init__.py](tasks/insureon/tests/websitebench/harbor/__init__.py)
- [tasks/insurify/tests/evaluation-contract.json](tasks/insurify/tests/evaluation-contract.json)
- [tasks/insurify/tests/websitebench/harbor/__init__.py](tasks/insurify/tests/websitebench/harbor/__init__.py)
- [tasks/ioby/tests/evaluation-contract.json](tasks/ioby/tests/evaluation-contract.json)
- [tasks/ioby/tests/websitebench/harbor/__init__.py](tasks/ioby/tests/websitebench/harbor/__init__.py)
- [tasks/kanetix-ca/tests/evaluation-contract.json](tasks/kanetix-ca/tests/evaluation-contract.json)
- [tasks/kanetix-ca/tests/websitebench/harbor/__init__.py](tasks/kanetix-ca/tests/websitebench/harbor/__init__.py)
- [tasks/leetcode/tests/evaluation-contract.json](tasks/leetcode/tests/evaluation-contract.json)
- [tasks/leetcode/tests/websitebench/harbor/__init__.py](tasks/leetcode/tests/websitebench/harbor/__init__.py)
- [tasks/legalnature/tests/evaluation-contract.json](tasks/legalnature/tests/evaluation-contract.json)
- [tasks/legalnature/tests/websitebench/harbor/__init__.py](tasks/legalnature/tests/websitebench/harbor/__init__.py)
- [tasks/linkedin/tests/evaluation-contract.json](tasks/linkedin/tests/evaluation-contract.json)
- [tasks/linkedin/tests/websitebench/harbor/__init__.py](tasks/linkedin/tests/websitebench/harbor/__init__.py)
- [tasks/llbean/tests/evaluation-contract.json](tasks/llbean/tests/evaluation-contract.json)
- [tasks/llbean/tests/websitebench/harbor/__init__.py](tasks/llbean/tests/websitebench/harbor/__init__.py)
- [tasks/lowes/tests/evaluation-contract.json](tasks/lowes/tests/evaluation-contract.json)
- [tasks/lowes/tests/websitebench/harbor/__init__.py](tasks/lowes/tests/websitebench/harbor/__init__.py)
- [tasks/medium/tests/evaluation-contract.json](tasks/medium/tests/evaluation-contract.json)
- [tasks/medium/tests/websitebench/harbor/__init__.py](tasks/medium/tests/websitebench/harbor/__init__.py)
- [tasks/meetup/tests/evaluation-contract.json](tasks/meetup/tests/evaluation-contract.json)
- [tasks/meetup/tests/websitebench/harbor/__init__.py](tasks/meetup/tests/websitebench/harbor/__init__.py)
- [tasks/notion/tests/evaluation-contract.json](tasks/notion/tests/evaluation-contract.json)
- [tasks/notion/tests/websitebench/harbor/__init__.py](tasks/notion/tests/websitebench/harbor/__init__.py)
- [tasks/ollie/tests/evaluation-contract.json](tasks/ollie/tests/evaluation-contract.json)
- [tasks/ollie/tests/websitebench/harbor/__init__.py](tasks/ollie/tests/websitebench/harbor/__init__.py)
- [tasks/ontario-parks/tests/evaluation-contract.json](tasks/ontario-parks/tests/evaluation-contract.json)
- [tasks/ontario-parks/tests/websitebench/harbor/__init__.py](tasks/ontario-parks/tests/websitebench/harbor/__init__.py)
- [tasks/opentable/tests/evaluation-contract.json](tasks/opentable/tests/evaluation-contract.json)
- [tasks/opentable/tests/websitebench/harbor/__init__.py](tasks/opentable/tests/websitebench/harbor/__init__.py)
- [tasks/petco/tests/evaluation-contract.json](tasks/petco/tests/evaluation-contract.json)
- [tasks/petco/tests/websitebench/harbor/__init__.py](tasks/petco/tests/websitebench/harbor/__init__.py)
- [tasks/petfinder/tests/evaluation-contract.json](tasks/petfinder/tests/evaluation-contract.json)
- [tasks/petfinder/tests/websitebench/harbor/__init__.py](tasks/petfinder/tests/websitebench/harbor/__init__.py)
- [tasks/petsmart/tests/evaluation-contract.json](tasks/petsmart/tests/evaluation-contract.json)
- [tasks/petsmart/tests/websitebench/harbor/__init__.py](tasks/petsmart/tests/websitebench/harbor/__init__.py)
- [tasks/ratemyprofessors/tests/evaluation-contract.json](tasks/ratemyprofessors/tests/evaluation-contract.json)
- [tasks/resy/tests/evaluation-contract.json](tasks/resy/tests/evaluation-contract.json)
- [tasks/simplify-jobs/tests/evaluation-contract.json](tasks/simplify-jobs/tests/evaluation-contract.json)
- [tasks/simplify-jobs/tests/websitebench/harbor/__init__.py](tasks/simplify-jobs/tests/websitebench/harbor/__init__.py)
- [tasks/target/tests/evaluation-contract.json](tasks/target/tests/evaluation-contract.json)
- [tasks/target/tests/websitebench/harbor/__init__.py](tasks/target/tests/websitebench/harbor/__init__.py)
- [tasks/taskrabbit/tests/evaluation-contract.json](tasks/taskrabbit/tests/evaluation-contract.json)
- [tasks/taskrabbit/tests/websitebench/harbor/__init__.py](tasks/taskrabbit/tests/websitebench/harbor/__init__.py)
- [tasks/tripadvisor/tests/evaluation-contract.json](tasks/tripadvisor/tests/evaluation-contract.json)
- [tasks/tripadvisor/tests/websitebench/harbor/__init__.py](tasks/tripadvisor/tests/websitebench/harbor/__init__.py)
- [tasks/tripit/tests/evaluation-contract.json](tasks/tripit/tests/evaluation-contract.json)
- [tasks/tripit/tests/websitebench/harbor/__init__.py](tasks/tripit/tests/websitebench/harbor/__init__.py)
- [tasks/ubereats/tests/evaluation-contract.json](tasks/ubereats/tests/evaluation-contract.json)
- [tasks/ubereats/tests/websitebench/harbor/__init__.py](tasks/ubereats/tests/websitebench/harbor/__init__.py)
- [tasks/warbyparker/tests/evaluation-contract.json](tasks/warbyparker/tests/evaluation-contract.json)
- [tasks/wayfair/tests/evaluation-contract.json](tasks/wayfair/tests/evaluation-contract.json)
- [tasks/wayfair/tests/websitebench/harbor/__init__.py](tasks/wayfair/tests/websitebench/harbor/__init__.py)
- [tasks/zennioptical/tests/evaluation-contract.json](tasks/zennioptical/tests/evaluation-contract.json)

</details>



The verification and evaluation engine of WebsiteBench orchestrates the execution, testing, and scoring of reconstructed website candidates against rigid runtime, network, and evaluation contracts. Housed within the task-level `tests/` directory, this engine relies on the `websitebench.harbor` Python package, deterministic container images, isolated network policies, and paired oracle captures to judge candidate correctness across functional, invariant, and visual dimensions.

For a detailed breakdown of the child modules, refer to the child pages:
- [Evaluation, Runtime and Network Contracts](#4.1)
- [Verifier Entrypoints and Containers](#4.2)
- [Harbor Verifier Package](#4.3)
- [Oracle Runtime](#4.4)
- [Result Schemas and Viewer](#4.5)

---

## Evaluation, Runtime and Network Contracts

Verification trials are governed by strict configuration files stored in the task `tests/` directory [tasks/legalnature/tests/evaluation-contract.json:1-69](). These contracts define resource budgets (CPU, memory, storage, build timeouts), deterministic browser profiles (frozen time, locale, color scheme, Playwright versions), deployment ABIs (`websitebench.harbor.compile-executable`), and output paths [tasks/legalnature/tests/evaluation-contract.json:19-49]().

```mermaid
graph TD
    sub5["Natural Language Space: Contract Configuration"] --> sub6["Code Entity Space: Contract Files"]
    sub6 --> A["EvaluationContract" / "tests/evaluation-contract.json"]
    sub6 --> B["RuntimeContract" / "tests/runtime-contract.json"]
    sub6 --> C["NetworkPolicy" / "tests/network-policy.json"]
    sub6 --> D["JudgeDependencies" / "tests/judge-dependencies.json"]
    
    A --> E["ResourceBudgets & BrowserProfile"]
    B --> F["ProcessModel & DeploymentABI"]
    C --> G["LoopbackOnly & Allowlist"]
    D --> H["PinnedPipEnvironments"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
```
*Figure 4.1: Bridging contract specifications to their corresponding JSON schema definitions.*

For details on resource caps, network isolation, logical sharding, and browser environment profiles, see [Evaluation, Runtime and Network Contracts](#4.1).

**Sources:**
- `tasks/legalnature/tests/evaluation-contract.json:1-70`
- `tasks/apple/tests/evaluation-contract.json:1-70`

---

## Verifier Entrypoints and Containers

A verification trial is launched via containerized runner scripts and orchestrators located in `tests/`. These scripts spin up isolated Docker containers using `tests/Dockerfile` and `tests/docker-compose.yaml`, executing entrypoint handlers like `tests/test.sh` and `tests/run.py`.

```mermaid
graph TD
    sub1["Natural Language Space: Trial Launch"] --> sub2["Code Entity Space: Entrypoints"]
    sub2 --> A["TestShellScript / tests/test.sh"]
    sub2 --> B["RunScript / tests/run.py"]
    sub2 --> C["VerifierImage / tests/Dockerfile"]
    sub2 --> D["ComposeOrchestrator / tests/docker-compose.yaml"]
    
    A --> C
    B --> C
    C --> D

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
```
*Figure 4.2: Execution pipeline mapping verification entrypoints to container configurations.*

For details on container setup, build stages, entrypoint orchestration, and execution flow, see [Verifier Entrypoints and Containers](#4.2).

**Sources:**
- `tasks/legalnature/tests/evaluation-contract.json:41-49`

---

## Harbor Verifier Package

The core verification logic resides in the `tests/websitebench/harbor` Python package [tasks/notion/tests/websitebench/harbor/__init__.py:1](). This package handles case protocols, DSL composition, formal invariant checks, browser capture via CDP adapters, and visual SSIM scoring.

```mermaid
graph TD
    sub3["Natural Language Space: Verification Modules"] --> sub4["Code Entity Space: Harbor Package"]
    sub4 --> A["CaseProtocol / case_protocol.py"]
    sub4 --> B["FormalInvariants / formal.py"]
    sub4 --> C["BrowserCapture / capture.py"]
    sub4 --> D["JudgeEngine / judge.py"]
    
    A --> D
    B --> D
    C --> D

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
```
*Figure 4.3: Architecture of the Harbor Verifier package modules.*

For details on case manifests, formal checks, browser capture protocols, and visual scoring, see [Harbor Verifier Package](#4.3).

**Sources:**
- `tasks/notion/tests/websitebench/harbor/__init__.py:1-2`
- `tasks/taskrabbit/tests/websitebench/harbor/__init__.py:1-2`

---

## Oracle Runtime

To perform paired captures and establish ground truth, the verifier deploys an oracle container specified by `tests/oracle-runtime`. Utilizing a reference Dockerfile and `run.sh`, the reference implementation runs side-by-side with the candidate under identical network and time constraints.

For details on the oracle runtime configuration, reference capture protocols, and paired trial mechanics, see [Oracle Runtime](#4.4).

**Sources:**
- `tasks/legalnature/tests/evaluation-contract.json:46`
- `tasks/legalnature/tests/evaluation-contract.json:54-59`

---

## Result Schemas and Viewer

Evaluation results and telemetry are serialized into structured JSON outputs such as `eval.json` and `case-results.json`. These comply with the schemas located in `tests/websitebench/_schemas` and can be inspected using the built-in viewer package (`tests/websitebench/viewer`).

For details on result schemas, manifest structures, suite definitions, and the viewer interface, see [Result Schemas and Viewer](#4.5).

**Sources:**
- `tasks/legalnature/tests/evaluation-contract.json:40-48`

---

