<!-- source: DeepWiki mcp.deepwiki.com · repo juspay/hyperswitch · extra page Postman Collections & Newman Runner · fetched 2026-11-17 -->

# Postman Collections & Newman Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/data/gateway_status_map.csv](.github/data/gateway_status_map.csv)
- [.github/workflows/CI-pr.yml](.github/workflows/CI-pr.yml)
- [.github/workflows/CI-push.yml](.github/workflows/CI-push.yml)
- [.github/workflows/cypress-tests-runner.yml](.github/workflows/cypress-tests-runner.yml)
- [.github/workflows/hotfix-pr-check.yml](.github/workflows/hotfix-pr-check.yml)
- [.github/workflows/migration-check.yaml](.github/workflows/migration-check.yaml)
- [.github/workflows/postman-collection-runner.yml](.github/workflows/postman-collection-runner.yml)
- [.github/workflows/pr-convention-checks.yml](.github/workflows/pr-convention-checks.yml)
- [.github/workflows/pr-title-spell-check.yml](.github/workflows/pr-title-spell-check.yml)
- [.github/workflows/validate-openapi-spec.yml](.github/workflows/validate-openapi-spec.yml)
- [justfile](justfile)
- [postman/collection-dir/hyperswitch/Payments/Payment-List/request.json](postman/collection-dir/hyperswitch/Payments/Payment-List/request.json)
- [postman/collection-dir/paypal/event.prerequest.js](postman/collection-dir/paypal/event.prerequest.js)
- [postman/collection-dir/stripe/Payments/Payment-List/request.json](postman/collection-dir/stripe/Payments/Payment-List/request.json)
- [postman/collection-json/aci.postman_collection.json](postman/collection-json/aci.postman_collection.json)
- [postman/collection-json/adyen_uk.postman_collection.json](postman/collection-json/adyen_uk.postman_collection.json)
- [postman/collection-json/authorizedotnet.postman_collection.json](postman/collection-json/authorizedotnet.postman_collection.json)
- [postman/collection-json/bankofamerica.postman_collection.json](postman/collection-json/bankofamerica.postman_collection.json)
- [postman/collection-json/bluesnap.postman_collection.json](postman/collection-json/bluesnap.postman_collection.json)
- [postman/collection-json/checkout.postman_collection.json](postman/collection-json/checkout.postman_collection.json)
- [postman/collection-json/cybersource.postman_collection.json](postman/collection-json/cybersource.postman_collection.json)
- [postman/collection-json/forte.postman_collection.json](postman/collection-json/forte.postman_collection.json)
- [postman/collection-json/hyperswitch.postman_collection.json](postman/collection-json/hyperswitch.postman_collection.json)
- [postman/collection-json/multisafepay.postman_collection.json](postman/collection-json/multisafepay.postman_collection.json)
- [postman/collection-json/nmi.postman_collection.json](postman/collection-json/nmi.postman_collection.json)
- [postman/collection-json/paypal.postman_collection.json](postman/collection-json/paypal.postman_collection.json)
- [postman/collection-json/stripe.postman_collection.json](postman/collection-json/stripe.postman_collection.json)
- [postman/collection-json/trustpay.postman_collection.json](postman/collection-json/trustpay.postman_collection.json)
- [postman/collection-json/volt.postman_collection.json](postman/collection-json/volt.postman_collection.json)
- [postman/collection-json/wise.postman_collection.json](postman/collection-json/wise.postman_collection.json)
- [postman/collection-json/zen.postman_collection.json](postman/collection-json/zen.postman_collection.json)
- [scripts/execute_cypress.sh](scripts/execute_cypress.sh)

</details>



HyperSwitch utilizes Postman collections as a core part of its integration testing and Continuous Integration (CI) strategy. These collections allow for automated validation of end-to-end payment flows, including merchant onboarding, payment creation, and connector-specific processing.

## Collection Structure and Management

The codebase maintains Postman collections in two primary formats within the `postman/` directory.

### `postman/collection-json/`
This directory contains the monolithic `.json` files for each connector and the core HyperSwitch API. These files are the standard export format from Postman and are used directly by the Newman runner in CI environments. Examples include:
- `stripe.postman_collection.json` [postman/collection-json/stripe.postman_collection.json:1-35]()
- `paypal.postman_collection.json` [postman/collection-json/paypal.postman_collection.json:1-40]()
- `adyen_uk.postman_collection.json` [postman/collection-json/adyen_uk.postman_collection.json:1-45]()
- `checkout.postman_collection.json` [postman/collection-json/checkout.postman_collection.json:1-35]()
- `nmi.postman_collection.json` [postman/collection-json/nmi.postman_collection.json:1-35]()
- `cybersource.postman_collection.json` [postman/collection-json/cybersource.postman_collection.json:1-35]()
- `trustpay.postman_collection.json` [postman/collection-json/trustpay.postman_collection.json:1-35]()
- `bluesnap.postman_collection.json` [postman/collection-json/bluesnap.postman_collection.json:1-35]()
- `hyperswitch.postman_collection.json` [postman/collection-json/hyperswitch.postman_collection.json:1-34]()

### `postman/collection-dir/`
To facilitate better version control and code reviews, collections are also maintained in a decomposed directory structure. This allows scripts to be managed as individual files rather than escaped strings inside a large JSON object. For example, the PayPal pre-request logic is stored in `postman/collection-dir/paypal/event.prerequest.js` [postman/collection-dir/paypal/event.prerequest.js:1-10](). Other examples include specific scenario requests like Scenario 9 for NMI [postman/collection-dir/nmi/Flow Testcases/Happy Cases/Scenario9-Update amount with automatic capture/Payments - Confirm/request.json:1-5]().

### Scripting and Variable Injection
Collections use Postman "Pre-request" and "Tests" scripts to manage dynamic data flow between requests.
- **Pre-request Scripts**: Used to inject routing metadata or `profile_id` dynamically into the request body before execution. In Adyen UK, it injects `payment_profile_id` and sets the routing type to `single` with the connector `adyen` [postman/collection-json/adyen_uk.postman_collection.json:7-43](). In PayPal, it injects the `merchant_connector_id` into the routing data [postman/collection-json/paypal.postman_collection.json:16-31]().
- **Test Scripts**: Used to capture response data (like `payment_id`, `merchant_id`, `organization_id`, or `api_key`) and save them as collection variables for subsequent requests in the flow [postman/collection-json/stripe.postman_collection.json:101-151]().

| Feature | Implementation |
|:---|:---|
| **Authentication** | Handled via `{{admin_api_key}}` or `{{api_key}}` variables in headers [postman/collection-json/stripe.postman_collection.json:176-195](). |
| **Routing** | Injected via pre-request scripts to force a specific connector [postman/collection-json/paypal.postman_collection.json:16-31](). |
| **Validation** | `pm.test` blocks verify 2xx status codes and JSON content-type [postman/collection-json/stripe.postman_collection.json:82-93](). |

Sources:
- `postman/collection-json/stripe.postman_collection.json`
- `postman/collection-json/paypal.postman_collection.json`
- `postman/collection-json/adyen_uk.postman_collection.json`
- `postman/collection-json/checkout.postman_collection.json`
- `postman/collection-json/nmi.postman_collection.json`
- `postman/collection-json/cybersource.postman_collection.json`
- `postman/collection-json/trustpay.postman_collection.json`
- `postman/collection-json/bluesnap.postman_collection.json`
- `postman/collection-json/hyperswitch.postman_collection.json`
- `postman/collection-dir/paypal/event.prerequest.js`
- `postman/collection-dir/nmi/Flow Testcases/Happy Cases/Scenario9-Update amount with automatic capture/Payments - Confirm/request.json`

---

## The `test_utils` Newman Runner

HyperSwitch provides a custom Rust-based runner in `crates/test_utils` that wraps the `newman` CLI. This runner specifically supports a fork of Newman that allows running collections from a directory structure rather than just monolithic JSON files [crates/test_utils/README.md:10-12]().

### Local Execution Flow
To run tests locally, developers use the `test_utils` binary defined in `crates/test_utils/src/main.rs` [crates/test_utils/src/main.rs:8-9](). It handles the generation of the `newman` command via `newman_runner::generate_runner()`, environment variable injection, and cleanup of any temporary file modifications using `git restore` [crates/test_utils/src/main.rs:25-40]().

Title: Newman Runner Local Execution Flow
```mermaid
graph TD
    subgraph "test_utils::main"
        Start["main()"] --> Gen["newman_runner::generate_runner()"]
        Gen --> Exec["runner.newman_command.spawn()"]
        Exec --> Wait["child.wait()"]
        Wait --> Restore["git restore modified_file_paths"]
        Restore --> Exit["exit(exit_code)"]
    end
```
Sources:
- `crates/test_utils/src/main.rs`
- `crates/test_utils/src/newman_runner.rs`

### Connector Authentication Secrets
For local and CI execution, connector credentials must be provided in a TOML file.
- The runner expects the path to this file in the `CONNECTOR_AUTH_FILE_PATH` environment variable [crates/test_utils/README.md:19-21]().
- A template is provided at `router/tests/connectors/sample_auth.toml` [crates/test_utils/README.md:16]().
- Certain collections may require additional environment variables like `GATEWAY_MERCHANT_ID`, `GPAY_CERTIFICATE`, and `GPAY_CERTIFICATE_KEYS` [crates/test_utils/README.md:23-25]().

Sources:
- `crates/test_utils/src/main.rs`
- `crates/test_utils/src/newman_runner.rs`
- `crates/test_utils/README.md`

---

## CI/CD Integration

The Newman runner executes these collections in the CI pipeline to ensure that changes do not break existing connector integrations. The `postman-collection-runner.yml` GitHub Actions workflow is responsible for this. [.github/workflows/postman-collection-runner.yml:1-176]()

The workflow performs the following steps:
1.  **Service Setup**: Starts `redis` and `postgres` Docker containers as services for the HyperSwitch application. [.github/workflows/postman-collection-runner.yml:27-49]()
2.  **Repository Checkout**: Checks out the HyperSwitch repository. [.github/workflows/postman-collection-runner.yml:51-52]()
3.  **Secret Decryption**: Downloads an encrypted TOML file containing connector credentials from S3 and decrypts it using GPG. This file is then set as `CONNECTOR_AUTH_FILE_PATH`. [.github/workflows/postman-collection-runner.yml:54-77]()
4.  **API Key Fetch**: Extracts the `admin_api_key` from `config/development.toml` and sets it as an environment variable. [.github/workflows/postman-collection-runner.yml:79-85]()
5.  **Rust Toolchain Setup**: Installs the stable Rust toolchain. [.github/workflows/postman-collection-runner.yml:87-91]()
6.  **Dependencies & Tools**: Installs `protoc`, `diesel_cli`, and `just`. [.github/workflows/postman-collection-runner.yml:98-115]()
7.  **Database Migrations**: Runs Diesel migrations to set up the database schema. [.github/workflows/postman-collection-runner.yml:117-122]()
8.  **Newman Installation**: Installs Newman dependencies. [.github/workflows/postman-collection-runner.yml:124-125]()
9.  **HyperSwitch Build**: Builds the `router` binary. [.github/workflows/postman-collection-runner.yml:127-128]()
10. **Local Server Setup**: Starts the HyperSwitch `router` in the background and waits for it to become available on port 8080. [.github/workflows/postman-collection-runner.yml:130-149]()
11. **Test Execution**: Runs the Postman tests using Newman, passing necessary environment variables like `BASE_URL`, `GATEWAY_MERCHANT_ID`, `GPAY_CERTIFICATE`, and `GPAY_CERTIFICATE_KEYS`. [.github/workflows/postman-collection-runner.yml:151-160]()

Title: Newman Runner Orchestration Flow
```mermaid
graph TD
    subgraph "CI_Environment_Preparation"
        AuthFile["CONNECTOR_AUTH_FILE_PATH"] -- "Loaded by" --> Runner["test_utils::newman_runner"]
        AdminKey["--admin-api-key"] -- "CLI Arg" --> Runner
        BaseUrl["--base-url"] -- "CLI Arg" --> Runner
    end

    subgraph "Execution_Step"
        Runner -- "spawns" --> NM["newman-dir fork"]
        NM -- "targets" --> CollDir["postman/collection-dir/"]
        NM -- "calls" --> Router["router::main"]
    end

    subgraph "Post_Execution"
        NM -- "Exit Status" --> Main["test_utils::main"]
        Main -- "Cleanup" --> Git["git restore"]
    end
```
Sources:
- `crates/test_utils/src/main.rs`
- `crates/test_utils/src/newman_runner.rs`
- `crates/test_utils/README.md`
- `.github/workflows/postman-collection-runner.yml`

### Execution Commands
The `test_utils` binary supports several flags for fine-grained control:
- `--connector-name`: Specifies which connector collection to run (e.g., `stripe`, `shift4`) [crates/test_utils/README.md:32]().
- `--folder`: Allows running specific folders within a collection (e.g., `"QuickStart"`, `"Health check"`) [crates/test_utils/README.md:39-41]().
- `--delay`: Adds a delay between requests to avoid rate limiting [crates/test_utils/README.md:36-38]().
- `--verbose`: Prints detailed logs including requests and responses [crates/test_utils/README.md:46-49]().

The CI workflow demonstrates how these tests are executed by setting up a local HyperSwitch server, PostgreSQL, and Redis services, and running Newman tests against the local server using decrypted credentials.

Sources:
- `crates/test_utils/README.md`
- `crates/test_utils/src/main.rs`
- `postman/collection-json/stripe.postman_collection.json`
- `.github/workflows/postman-collection-runner.yml`

---

## Code Entity Association

Title: Test Workflow to Code Entities
```mermaid
graph LR
    subgraph "crates/test_utils"
        Main["src/main.rs::main"] -- "calls" --> Gen["newman_runner::generate_runner"]
        Gen -- "configures" --> Cmd["std::process::Command"]
    end

    subgraph "External_Processes"
        Cmd -- "spawns" --> Newman["newman-dir fork"]
        Newman -- "hits" --> Router["router::main"]
    end
```
Sources:
- `crates/test_utils/src/main.rs`
- `crates/test_utils/src/newman_runner.rs`
- `postman/collection-json/stripe.postman_collection.json`

---

