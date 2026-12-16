<!-- source: DeepWiki mcp.deepwiki.com · repo superjack2050/1688-cli · page 3 Commands Reference · fetched 2026-11-17 -->

# Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/JSON_CONTRACTS.md](docs/JSON_CONTRACTS.md)
- [docs/generated/command-index.md](docs/generated/command-index.md)
- [src/cli.ts](src/cli.ts)

</details>



The `1688-cli` provides a comprehensive suite of commands designed to mirror the buyer's journey on the 1688 platform. Commands are exposed via a unified CLI entrypoint in `src/cli.ts` and are categorized into functional domains: Sourcing, Transactional, Communication, and System Management.

### Command Architecture Overview

All commands follow a lazy-loading pattern to minimize startup time. The CLI uses the `commander` library to route requests to specific command modules located in `src/commands/`.

#### Command Mapping to Code
The following diagram illustrates how natural language CLI commands map to their respective implementation files and primary logic entities.

**CLI Command to Code Entity Map**
```mermaid
graph TD
    subgraph "CLI Entrypoint (src/cli.ts)"
        CLI["1688 CLI"]
    end

    subgraph "Sourcing Domain"
        SEARCH["search / research"] --> S_IMP["src/commands/search.ts"]
        OFFER["offer / compare"] --> O_IMP["src/commands/offer.ts"]
        IMG["image-search"] --> I_IMP["src/commands/image-search.ts"]
    end

    subgraph "Transaction Domain"
        CART["cart list/add/remove"] --> C_IMP["src/commands/cart-*.ts"]
        ORDER["order list/get/logistics"] --> OR_IMP["src/commands/order-*.ts"]
        CHECK["checkout prepare/confirm"] --> CH_IMP["src/commands/checkout-*.ts"]
    end

    subgraph "Communication Domain"
        MSG["seller messages/chat/inquire"] --> M_IMP["src/commands/seller-*.ts"]
    end

    subgraph "System Domain"
        DAEMON["daemon start/stop/status"] --> D_IMP["src/session/daemon.ts"]
        DOCTOR["doctor"] --> DOC_IMP["src/commands/doctor.ts"]
    end
```
**Sources:** [src/cli.ts:24-171](), [docs/COMMANDS.md:1-171]()

---

### Sourcing and Research Commands

These commands focus on product discovery and supplier evaluation. They support advanced filtering, batch processing, and "DeepPro" enrichment which fetches full product details for every search result.

*   **Key Commands:** `search`, `research`, `offer`, `image-search`, `similar`, `compare`, `supplier inspect`.
*   **Capabilities:** Multi-keyword research with scoring [docs/COMMANDS.md:13](), image-based sourcing [docs/COMMANDS.md:15](), and detailed supplier trust signal inspection [docs/COMMANDS.md:19]().
*   **Advanced Mode:** The `--deeppro` flag triggers a sequential detail-collection pipeline that bypasses standard daemon health pauses for high-throughput sourcing [docs/COMMANDS.md:40-43]().

For implementation details on the scoring engine and enrichment pipeline, see **[Sourcing and Research Commands](#3.1)**.

**Sources:** [src/cli.ts:45-155](), [docs/COMMANDS.md:6-87]()

---

### Cart and Checkout Commands

This domain handles the transition from sourcing to purchasing. It utilizes MTOP hijacking and UI replay strategies to manage the shopping cart and execute the checkout flow.

*   **Key Commands:** `cart list`, `cart add`, `cart remove`, `checkout prepare`, `checkout confirm`.
*   **Safety:** `checkout confirm` is protected by a mandatory safety protocol and requires explicit approval flags for AI agent execution [docs/COMMANDS.md:118-119]().
*   **Data Integrity:** `cart add` returns specific identifiers like `cartId` and `skuId` to allow reliable programmatic removal or checkout [docs/COMMANDS.md:107-108]().

For details on `goodsParams` rewriting and the checkout safety protocol, see **[Cart and Checkout Commands](#3.2)**.

**Sources:** [src/cli.ts:245-288](), [docs/COMMANDS.md:99-120]()

---

### Order and Logistics Commands

Provides visibility into the fulfillment lifecycle, from payment to final delivery. These commands often involve scanning multiple pages of order history to find specific records.

*   **Key Commands:** `order list`, `order get`, `order logistics`, `shipped`, `stuck`, `fake-shipped`.
*   **Status Filtering:** Supports native 1688 statuses such as `waitsellersend` (Paid) and `waitbuyerreceive` (Shipped) [docs/COMMANDS.md:137-145]().
*   **Anomaly Detection:** The `fake-shipped` command identifies orders where logistics tracking is frozen at "Waiting for pickup" [docs/COMMANDS.md:131]().

For details on MTOP interception and logistics stability detection, see **[Order and Logistics Commands](#3.3)**.

**Sources:** [src/cli.ts:290-348](), [docs/COMMANDS.md:121-145]()

---

### Communication Commands

Handles real-time and asynchronous communication with sellers via the 1688 "Wangwang" IM system.

*   **Key Commands:** `inbox`, `seller messages`, `seller chat`, `seller inquire`.
*   **Watch Mode:** `seller messages --watch` provides a live stream of incoming JSON messages [docs/COMMANDS.md:96-97]().
*   **Contextual Chat:** `seller chat <orderId>` automatically attaches the relevant order card to the conversation [docs/COMMANDS.md:155-156]().

For details on LWP/WebSocket interception and card message decoding, see **[Communication Commands](#3.4)**.

**Sources:** [src/cli.ts:173-243](), [docs/COMMANDS.md:88-98](), [docs/COMMANDS.md:146-157]()

---

### System Management Commands

Commands for managing the CLI environment, daemon lifecycle, and user authentication.

*   **Key Commands:** `login`, `logout`, `whoami`, `doctor`, `daemon`, `profile`, `debug`.
*   **Daemon Lifecycle:** The `daemon` suite controls the background process that manages the shared browser context [docs/COMMANDS.md:167]().
*   **Diagnostics:** `doctor` performs health checks on Chromium, the local filesystem, and daemon connectivity [docs/COMMANDS.md:166]().

For details on profile-scoped state and IPC socket management, see **[System Management Commands](#3.5)**.

**Sources:** [src/cli.ts:31-42](), [src/cli.ts:350-410](), [docs/COMMANDS.md:158-176]()

---

### Global Output Controls

Every command in the CLI supports a set of global flags for shaping output, essential for both human readability and machine integration.

| Flag | Description | Code Reference |
| :--- | :--- | :--- |
| `--json` | Forces structured JSON output. | [src/io/output.ts:6]() |
| `--pretty` | Indents JSON for readability. | [docs/JSON_CONTRACTS.md:10]() |
| `--get <path>` | Extracts a specific field using dot-notation. | [docs/JSON_CONTRACTS.md:11]() |
| `--pick <csv>` | Returns a JSON object with only the selected fields. | [docs/JSON_CONTRACTS.md:13]() |

**Sources:** [docs/COMMANDS.md:177-186](), [docs/JSON_CONTRACTS.md:7-15]()

---

