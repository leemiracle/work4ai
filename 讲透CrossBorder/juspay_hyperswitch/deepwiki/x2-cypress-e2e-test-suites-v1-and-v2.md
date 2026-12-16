<!-- source: DeepWiki mcp.deepwiki.com · repo juspay/hyperswitch · extra page Cypress E2E Test Suites (v1 and v2) · fetched 2026-11-17 -->

# Cypress E2E Test Suites (v1 and v2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hyperswitch_connectors/src/connectors/aci/aci_result_codes.rs](crates/hyperswitch_connectors/src/connectors/aci/aci_result_codes.rs)
- [cypress-tests/.gitignore](cypress-tests/.gitignore)
- [cypress-tests/README.md](cypress-tests/README.md)
- [cypress-tests/cypress.config.js](cypress-tests/cypress.config.js)
- [cypress-tests/cypress/e2e/configs/Payment/Aci.js](cypress-tests/cypress/e2e/configs/Payment/Aci.js)
- [cypress-tests/cypress/e2e/configs/Payment/Adyen.js](cypress-tests/cypress/e2e/configs/Payment/Adyen.js)
- [cypress-tests/cypress/e2e/configs/Payment/Authipay.js](cypress-tests/cypress/e2e/configs/Payment/Authipay.js)
- [cypress-tests/cypress/e2e/configs/Payment/Bambora.js](cypress-tests/cypress/e2e/configs/Payment/Bambora.js)
- [cypress-tests/cypress/e2e/configs/Payment/Bamboraapac.js](cypress-tests/cypress/e2e/configs/Payment/Bamboraapac.js)
- [cypress-tests/cypress/e2e/configs/Payment/BankOfAmerica.js](cypress-tests/cypress/e2e/configs/Payment/BankOfAmerica.js)
- [cypress-tests/cypress/e2e/configs/Payment/Barclaycard.js](cypress-tests/cypress/e2e/configs/Payment/Barclaycard.js)
- [cypress-tests/cypress/e2e/configs/Payment/Billwerk.js](cypress-tests/cypress/e2e/configs/Payment/Billwerk.js)
- [cypress-tests/cypress/e2e/configs/Payment/Bluesnap.js](cypress-tests/cypress/e2e/configs/Payment/Bluesnap.js)
- [cypress-tests/cypress/e2e/configs/Payment/Braintree.js](cypress-tests/cypress/e2e/configs/Payment/Braintree.js)
- [cypress-tests/cypress/e2e/configs/Payment/Calida.js](cypress-tests/cypress/e2e/configs/Payment/Calida.js)
- [cypress-tests/cypress/e2e/configs/Payment/Celero.js](cypress-tests/cypress/e2e/configs/Payment/Celero.js)
- [cypress-tests/cypress/e2e/configs/Payment/Commons.js](cypress-tests/cypress/e2e/configs/Payment/Commons.js)
- [cypress-tests/cypress/e2e/configs/Payment/Cybersource.js](cypress-tests/cypress/e2e/configs/Payment/Cybersource.js)
- [cypress-tests/cypress/e2e/configs/Payment/Deutschebank.js](cypress-tests/cypress/e2e/configs/Payment/Deutschebank.js)
- [cypress-tests/cypress/e2e/configs/Payment/Fiserv.js](cypress-tests/cypress/e2e/configs/Payment/Fiserv.js)
- [cypress-tests/cypress/e2e/configs/Payment/Fiservemea.js](cypress-tests/cypress/e2e/configs/Payment/Fiservemea.js)
- [cypress-tests/cypress/e2e/configs/Payment/Forte.js](cypress-tests/cypress/e2e/configs/Payment/Forte.js)
- [cypress-tests/cypress/e2e/configs/Payment/Givepayments.js](cypress-tests/cypress/e2e/configs/Payment/Givepayments.js)
- [cypress-tests/cypress/e2e/configs/Payment/Globalpay.js](cypress-tests/cypress/e2e/configs/Payment/Globalpay.js)
- [cypress-tests/cypress/e2e/configs/Payment/Hipay.js](cypress-tests/cypress/e2e/configs/Payment/Hipay.js)
- [cypress-tests/cypress/e2e/configs/Payment/Modifiers.js](cypress-tests/cypress/e2e/configs/Payment/Modifiers.js)
- [cypress-tests/cypress/e2e/configs/Payment/Nexixpay.js](cypress-tests/cypress/e2e/configs/Payment/Nexixpay.js)
- [cypress-tests/cypress/e2e/configs/Payment/Nmi.js](cypress-tests/cypress/e2e/configs/Payment/Nmi.js)
- [cypress-tests/cypress/e2e/configs/Payment/Novalnet.js](cypress-tests/cypress/e2e/configs/Payment/Novalnet.js)
- [cypress-tests/cypress/e2e/configs/Payment/Paybox.js](cypress-tests/cypress/e2e/configs/Payment/Paybox.js)
- [cypress-tests/cypress/e2e/configs/Payment/Payjustnow.js](cypress-tests/cypress/e2e/configs/Payment/Payjustnow.js)
- [cypress-tests/cypress/e2e/configs/Payment/Payjustnowinstore.js](cypress-tests/cypress/e2e/configs/Payment/Payjustnowinstore.js)
- [cypress-tests/cypress/e2e/configs/Payment/Paypal.js](cypress-tests/cypress/e2e/configs/Payment/Paypal.js)
- [cypress-tests/cypress/e2e/configs/Payment/Shift4.js](cypress-tests/cypress/e2e/configs/Payment/Shift4.js)
- [cypress-tests/cypress/e2e/configs/Payment/Silverflow.js](cypress-tests/cypress/e2e/configs/Payment/Silverflow.js)
- [cypress-tests/cypress/e2e/configs/Payment/Square.js](cypress-tests/cypress/e2e/configs/Payment/Square.js)
- [cypress-tests/cypress/e2e/configs/Payment/Stax.js](cypress-tests/cypress/e2e/configs/Payment/Stax.js)
- [cypress-tests/cypress/e2e/configs/Payment/Stripe.js](cypress-tests/cypress/e2e/configs/Payment/Stripe.js)
- [cypress-tests/cypress/e2e/configs/Payment/Trustpay.js](cypress-tests/cypress/e2e/configs/Payment/Trustpay.js)
- [cypress-tests/cypress/e2e/configs/Payment/Tsys.js](cypress-tests/cypress/e2e/configs/Payment/Tsys.js)
- [cypress-tests/cypress/e2e/configs/Payment/Utils.js](cypress-tests/cypress/e2e/configs/Payment/Utils.js)
- [cypress-tests/cypress/e2e/configs/Payment/WellsFargo.js](cypress-tests/cypress/e2e/configs/Payment/WellsFargo.js)
- [cypress-tests/cypress/e2e/configs/Payout/Adyen.js](cypress-tests/cypress/e2e/configs/Payout/Adyen.js)
- [cypress-tests/cypress/e2e/configs/Payout/AdyenPlatform.js](cypress-tests/cypress/e2e/configs/Payout/AdyenPlatform.js)
- [cypress-tests/cypress/e2e/configs/Payout/Commons.js](cypress-tests/cypress/e2e/configs/Payout/Commons.js)
- [cypress-tests/cypress/e2e/configs/Payout/GotymeSanlam.js](cypress-tests/cypress/e2e/configs/Payout/GotymeSanlam.js)
- [cypress-tests/cypress/e2e/configs/Payout/Modifiers.js](cypress-tests/cypress/e2e/configs/Payout/Modifiers.js)
- [cypress-tests/cypress/e2e/configs/Payout/Paypal.js](cypress-tests/cypress/e2e/configs/Payout/Paypal.js)
- [cypress-tests/cypress/e2e/configs/Payout/Truelayer.js](cypress-tests/cypress/e2e/configs/Payout/Truelayer.js)
- [cypress-tests/cypress/e2e/configs/Payout/Trustly.js](cypress-tests/cypress/e2e/configs/Payout/Trustly.js)
- [cypress-tests/cypress/e2e/configs/Payout/Utils.js](cypress-tests/cypress/e2e/configs/Payout/Utils.js)
- [cypress-tests/cypress/e2e/configs/Payout/Wise.js](cypress-tests/cypress/e2e/configs/Payout/Wise.js)
- [cypress-tests/cypress/e2e/spec/Payment/16-PaymentAccountReference.cy.js](cypress-tests/cypress/e2e/spec/Payment/16-PaymentAccountReference.cy.js)
- [cypress-tests/cypress/e2e/spec/Payment/18-BankRedirect.cy.js](cypress-tests/cypress/e2e/spec/Payment/18-BankRedirect.cy.js)
- [cypress-tests/cypress/e2e/spec/Payment/19-Wallet.cy.js](cypress-tests/cypress/e2e/spec/Payment/19-Wallet.cy.js)
- [cypress-tests/cypress/e2e/spec/Payment/43-AuthenticationServiceEligibility.cy.js](cypress-tests/cypress/e2e/spec/Payment/43-AuthenticationServiceEligibility.cy.js)
- [cypress-tests/cypress/e2e/spec/Payment/43-PayLater.cy.js](cypress-tests/cypress/e2e/spec/Payment/43-PayLater.cy.js)
- [cypress-tests/cypress/e2e/spec/Payout/00003-CardTest.cy.js](cypress-tests/cypress/e2e/spec/Payout/00003-CardTest.cy.js)
- [cypress-tests/cypress/e2e/spec/Payout/00004-BankTransfer.cy.js](cypress-tests/cypress/e2e/spec/Payout/00004-BankTransfer.cy.js)
- [cypress-tests/cypress/e2e/spec/Payout/00005-SavePayout.cy.js](cypress-tests/cypress/e2e/spec/Payout/00005-SavePayout.cy.js)
- [cypress-tests/cypress/e2e/spec/Payout/00006-PayoutUsingPayoutMethodId.cy.js](cypress-tests/cypress/e2e/spec/Payout/00006-PayoutUsingPayoutMethodId.cy.js)
- [cypress-tests/cypress/e2e/spec/Payout/00008-EntityType.cy.js](cypress-tests/cypress/e2e/spec/Payout/00008-EntityType.cy.js)
- [cypress-tests/cypress/e2e/spec/Payout/00008-PayoutLinkCreate.cy.js](cypress-tests/cypress/e2e/spec/Payout/00008-PayoutLinkCreate.cy.js)
- [cypress-tests/cypress/e2e/spec/Payout/00008-PayoutRecurring.cy.js](cypress-tests/cypress/e2e/spec/Payout/00008-PayoutRecurring.cy.js)
- [cypress-tests/cypress/e2e/spec/Payout/00009-ClientAuthPayoutConfirm.cy.js](cypress-tests/cypress/e2e/spec/Payout/00009-ClientAuthPayoutConfirm.cy.js)
- [cypress-tests/cypress/e2e/spec/Payout/00009-PayoutFrm.cy.js](cypress-tests/cypress/e2e/spec/Payout/00009-PayoutFrm.cy.js)
- [cypress-tests/cypress/fixtures/create-payout-link-body.json](cypress-tests/cypress/fixtures/create-payout-link-body.json)
- [cypress-tests/cypress/support/commands.js](cypress-tests/cypress/support/commands.js)
- [cypress-tests/cypress/support/e2e.js](cypress-tests/cypress/support/e2e.js)
- [cypress-tests/cypress/support/mitmProxy.js](cypress-tests/cypress/support/mitmProxy.js)
- [cypress-tests/cypress/support/redirectionHandler.js](cypress-tests/cypress/support/redirectionHandler.js)
- [cypress-tests/cypress/utils/RequestBodyUtils.js](cypress-tests/cypress/utils/RequestBodyUtils.js)
- [cypress-tests/cypress/utils/featureFlags.js](cypress-tests/cypress/utils/featureFlags.js)
- [cypress-tests/mitm-proxy/redirect_proxy.py](cypress-tests/mitm-proxy/redirect_proxy.py)
- [cypress-tests/mitm-proxy/start_record.sh](cypress-tests/mitm-proxy/start_record.sh)
- [cypress-tests/mitm-proxy/start_replay.sh](cypress-tests/mitm-proxy/start_replay.sh)
- [cypress-tests/package-lock.json](cypress-tests/package-lock.json)
- [cypress-tests/package.json](cypress-tests/package.json)

</details>



The HyperSwitch project utilizes Cypress for end-to-end (E2E) testing of payment flows, connector integrations, and administrative configurations. The codebase maintains two primary testing directories: `cypress-tests/` (v1) and `cypress-tests-v2/` (v2), corresponding to the respective API versions of the router. These suites validate the entire request-response lifecycle, including redirection handling, webhook processing, and state transitions across various payment methods.

---

## 1. Project Layout and Structure

The testing infrastructure is organized to decouple test logic from connector-specific data. This allows the same test specifications to run against multiple connectors by injecting different configurations.

### Directory Organization (`cypress-tests/`)
- **`cypress/e2e/spec/`**: Contains the actual test specifications categorized by domain (e.g., `Payment/`, `Payout/`, `Routing/`, `Platform/`, `ModularPmService/`).
- **`cypress/e2e/configs/`**: Contains connector-specific request and response expectations.
- **`cypress/support/`**: Includes custom commands and global handlers like redirection logic [cypress-tests/cypress/support/commands.js:28-59]().
- **`cypress/utils/`**: General utilities for request body construction, environment validation, and global state management [cypress-tests/cypress/support/commands.js:41-43]().
- **`cypress/fixtures/`**: Stores static JSON request bodies for various API calls.

### Natural Language to Code Mapping: Test Entities
The following diagram maps high-level testing concepts to their specific code entities within the Cypress suite.

**Diagram: Test Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PaymentTestStep"]
        B["ConnectorCredentials"]
        C["BrowserRedirection"]
        D["APIAssertions"]
        E["UCSRolloutConfig"]
    end

    subgraph "CodeEntitySpace"
        A --> F["cypress/e2e/spec/Payment/*.cy.js"]
        B --> G["cypress/e2e/configs/Payment/*.js"]
        C --> H["cypress/support/redirectionHandler.js"]
        D --> I["cypress/support/commands.js"]
        E --> J["createIndividualRolloutConfig"]
        
        F -- "uses" --> G
        F -- "invokes" --> I
        I -- "calls" --> H
        I -- "defines" --> J
    end
```
Sources: [cypress-tests/cypress/support/commands.js:28-212](), [cypress-tests/cypress/support/redirectionHandler.js:43-60](), [cypress-tests/cypress/e2e/configs/Payment/Utils.js:1-96]().

---

## 2. Connector-Specific Configuration & Data Registry

Test data is centralized in `cypress-tests/cypress/e2e/configs/Payment/`. Each connector (e.g., `Adyen.js`, `Stripe.js`, `Cybersource.js`) has a dedicated configuration file that exports a `connectorDetails` object.

### Configuration Registry
The `Utils.js` file acts as a registry, importing all connector configurations and mapping them to a unified object used by the test runner via the `CONNECTOR_LISTS` and import bindings [cypress-tests/cypress/e2e/configs/Payment/Utils.js:1-96]().

### Configuration Structure
A typical connector config defines:
- **Card Details**: Specific card numbers for `successfulNo3DSCardDetails`, `successfulThreeDSTestCardDetails`, and failure scenarios [cypress-tests/cypress/e2e/configs/Payment/Stripe.js:8-38](), [cypress-tests/cypress/e2e/configs/Payment/Adyen.js:8-30]().
- **`PaymentIntent`**: Request overrides and expected response body/status [cypress-tests/cypress/e2e/configs/Payment/Adyen.js:87-100](), [cypress-tests/cypress/e2e/configs/Payment/Cybersource.js:127-142]().
- **Flow Expectations**: Specific expectations for `No3DSAutoCapture`, `Capture`, `Refund`, and `Void` operations [cypress-tests/cypress/e2e/configs/Payment/Adyen.js:205-269]().

### Shared Modifiers and Commons
- **`Commons.js`**: Provides default data structures like `standardBillingAddress`, `customerAcceptance`, and standard error bodies for blocked payments (e.g., `blockedPaymentErrorBodyForIssuingCountry`) [cypress-tests/cypress/e2e/configs/Payment/Commons.js:1-70]().
- **`Modifiers.js`**: Contains logic to dynamically adjust currency based on payment method type via `CURRENCY_MAP` or create custom exchange objects using `getCustomExchange` [cypress-tests/cypress/e2e/configs/Payment/Modifiers.js:88-107](), [cypress-tests/cypress/e2e/configs/Payment/Modifiers.js:178-243]().

Sources: [cypress-tests/cypress/e2e/configs/Payment/Utils.js:1-96](), [cypress-tests/cypress/e2e/configs/Payment/Commons.js:1-70](), [cypress-tests/cypress/e2e/configs/Payment/Modifiers.js:88-243]().

---

## 3. Custom Commands, State Management & Redirection Engine

HyperSwitch extends Cypress with custom commands to handle the complexities of the payment router, such as Unified Connector Service (UCS) rollout configurations and global state management [cypress-tests/cypress/support/commands.js:1-212]().

### Key Custom Commands and Functions
- **`createIndividualRolloutConfig`**: Sets up shadow or rollout percentages (typically `1.0`) for a merchant-connector pair with a key like `ucs_rollout_config_{merchantId}_{connector}_{methodFlow}` [cypress-tests/cypress/support/commands.js:176-212]().
- **`handleSimulatorRedirectFlow`**: Specifically handles SEPA bank-debit simulator sequences (e.g., Inespay), performing multi-step actions like clicking "simulador", entering credentials (`user1` / `1234`), and selecting contracts/accounts [cypress-tests/cypress/support/redirectionHandler.js:43-185]().

### Redirection Data Flow and UCS Rollout
The `redirectionHandler.js` uses `jsQR` to parse QR codes for async payment methods [cypress-tests/cypress/support/redirectionHandler.js:3-5](). For simulator flows, the handler manages multi-step browser interactions.

**Diagram: Redirection and Rollout Execution**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ConfigureUCSExecution"]
        B["HandleSimulatorRedirect"]
    end

    subgraph "CodeEntitySpace"
        A --> C["createIndividualRolloutConfig"]
        B --> D["handleSimulatorRedirectFlow"]
        
        C -- "sends POST to" --> E["/configs/ endpoint"]
        D -- "drives UI via" --> F["cy.visit(nextActionUrl)"]
        F -- "submits form" --> G["input[type='text']"]
    end
```
Sources: [cypress-tests/cypress/support/commands.js:176-212](), [cypress-tests/cypress/support/redirectionHandler.js:3-70]().

---

## 4. Spec Selection, Filtering & Execution Strategy

The test runner utilizes a selection mechanism to determine which test specifications execute based on connector capabilities.

### Payment Method Filtering
- **`PAYMENT_METHODS`**: Array of recognized payment method types (`card`, `bank_debit`, `wallet`, etc.).
- **`CONNECTOR_PAYMENT_METHODS`**: Maps specific connectors to supported payment methods. Connectors not listed are assumed to support all payment methods (primarily cards).
- **`PAYMENT_SPEC_METHODS`**: Links individual Cypress spec files to the payment methods they exercise. If a target connector does not support any required payment methods for a spec, the spec is skipped.

Sources: [cypress-tests/cypress/support/commands.js:28-38]()

---

## 5. MITM Proxy Record/Replay

The Cypress test suite integrates with a Man-in-the-Middle (MITM) proxy for recording and replaying network requests. This is crucial for testing complex payment flows that involve external redirects and asynchronous responses, especially in CI environments where live external services might be unavailable or slow.

### Modes of Operation
The MITM proxy operates in three primary modes, controlled by environment variables:
- **Record Mode (`isRecordMode()`):** When `CYPRESS_MITM_RECORD` is set to `true`, all outgoing HTTP requests made by the Cypress tests are intercepted and saved to a designated file. This file then serves as a "cassette" for replay mode. [cypress-tests/cypress/support/commands.js:50]()
- **Replay Mode (`isReplayMode()`):** When `CYPRESS_MITM_REPLAY` is set to `true`, outgoing HTTP requests are not sent to actual external services. Instead, the proxy serves responses from the previously recorded cassette file. This ensures consistent and fast test execution. [cypress-tests/cypress/support/commands.js:50]()
- **Mock Server Mode (`isMockServer()`):** When `CYPRESS_MOCK_SERVER` is set to `true`, the tests run against a local mock server. In this mode, certain redirection commands are skipped to prevent unintended interactions with the mock server's UI. [cypress-tests/cypress/support/commands.js:49], [cypress-tests/cypress/support/commands.js:66-72]()

### Redirection Handling in MITM Modes
Custom commands like `mockRecord3ds`, `mockReplay3ds`, `mockRecordBankRedirect`, and `mockReplayBankRedirect` are used to manage the recording and replaying of 3DS and bank redirect flows. These commands ensure that the complex multi-step interactions involving browser redirects are correctly captured and reproduced. [cypress-tests/cypress/support/commands.js:51-55]()

The `skipRedirectionInMockServer` function prevents redirection commands from executing when `MOCK_SERVER=true`, logging a skip message to the console. [cypress-tests/cypress/support/commands.js:66-72]()

### Resetting MITM State
The `resetMitmRedirectSeq` command is used to reset the sequence of redirects handled by the MITM proxy, ensuring a clean state for each test. [cypress-tests/cypress/support/commands.js:56]()

Sources: [cypress-tests/cypress/support/commands.js:49-57](), [cypress-tests/cypress/support/commands.js:66-72]()

---

## 6. CI/CD Execution & GitHub Actions Integration

The Cypress suites are executed automatically via GitHub Actions pipelines.

### Workflow Execution Strategy
1. **Matrix Parallelization**: Tests are parallelized across multiple batches of connectors.
2. **Mandatory vs Optional Batches**: Critical connectors (e.g., Stripe) run in mandatory batches, while experimental or optional connectors run in separate batches.
3. **Build Step**: Compiles the `router` binary using `cargo build --package router` and uploads it as an artifact (`hyperswitch-server`).
4. **Linting & Quality**: CI runs checks to ensure code formatting and lint rules are respected.

### Cypress Configuration for CI
The `cypress.config.js` file is configured to support CI execution:
- **`retries`**: Set to `0` when `CYPRESS_MOCK_SERVER` is `true`, otherwise `2` retries are allowed for flaky tests. [cypress-tests/cypress.config.js:13]()
- **`specPattern` / `excludeSpecPattern`**: Allows filtering which specs to run using `CYPRESS_ONLY_SPECS` and `CYPRESS_SKIP_SPECS` environment variables. [cypress-tests/cypress.config.js:41-52]()
- **`defaultCommandTimeout`**: Increased timeout values for commands, page loads, responses, and tasks to accommodate CI environment latencies. [cypress-tests/cypress.config.js:137-141]()
- **Reporting**: Uses `cypress-mochawesome-reporter` to generate detailed HTML reports, with screenshots and videos saved per connector. [cypress-tests/cypress.config.js:127-136]()
- **Video Recording**: Enabled by default, with compression, and videos are stored in `cypress/videos/{connectorId}`. [cypress-tests/cypress.config.js:145-146]()
- **`after:spec` hook**: Cleans up video files for successful specs to save storage. [cypress-tests/cypress.config.js:94-118]()

### NPM Scripts for CI
The `package.json` defines several scripts for running Cypress tests in CI:
- **`cypress:ci`**: Executes all e2e tests in headless mode. [cypress-tests/package.json:10]()
- **`cypress:payments`**: Runs only payment-related specs. [cypress-tests/package.json:14]()
- **`cypress:payouts`**: Runs only payout-related specs. [cypress-tests/package.json:15]()
- **`cypress:platform`**: Runs only platform-related specs. [cypress-tests/package.json:16]()
- **`cypress:routing`**: Runs only routing-related specs. [cypress-tests/package.json:17]()
- **`cypress:ci:report`**: Runs CI tests and then generates the report. [cypress-tests/package.json:25]()

Sources: [cypress-tests/README.md](), [cypress-tests/cypress.config.js:13-148](), [cypress-tests/package.json:10-25]()

---

