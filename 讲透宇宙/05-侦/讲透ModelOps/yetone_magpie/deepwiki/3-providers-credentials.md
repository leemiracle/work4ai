<!-- source: DeepWiki mcp.deepwiki.com · repo yetone/magpie · page 3 Providers & Credentials · fetched 2026-11-28 -->

# Providers & Credentials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/gui/tests/copilot-ghe.test.cjs](internal/gui/tests/copilot-ghe.test.cjs)
- [internal/provider/account.go](internal/provider/account.go)
- [internal/provider/codex_switch.go](internal/provider/codex_switch.go)
- [internal/provider/copilot_accounts.go](internal/provider/copilot_accounts.go)
- [internal/provider/copilot_entitlement_test.go](internal/provider/copilot_entitlement_test.go)
- [internal/provider/copilot_ghe.go](internal/provider/copilot_ghe.go)
- [internal/provider/copilot_signin.go](internal/provider/copilot_signin.go)
- [internal/provider/copilot_signin_test.go](internal/provider/copilot_signin_test.go)
- [internal/provider/copilot_usage_test.go](internal/provider/copilot_usage_test.go)
- [internal/provider/login_usage.go](internal/provider/login_usage.go)
- [internal/provider/logins.go](internal/provider/logins.go)
- [internal/provider/logins_on.go](internal/provider/logins_on.go)
- [internal/provider/quotas.go](internal/provider/quotas.go)
- [internal/provider/quotas_dedupe_test.go](internal/provider/quotas_dedupe_test.go)
- [internal/provider/side_logins.go](internal/provider/side_logins.go)
- [internal/provider/signin.go](internal/provider/signin.go)
- [internal/provider/subscription_usage.go](internal/provider/subscription_usage.go)
- [internal/provider/subscription_usage_test.go](internal/provider/subscription_usage_test.go)

</details>



The purpose of this section is to provide an overview of how `magpie` manages upstream AI model vendors, API keys, native agent credentials, presets, model exposure, and quotas [docs/subsystems/providers-accounts.md:1-10](). The system bridges coding agents to various providers through a unified configuration plane stored locally in `providers.json` [docs/subsystems/providers-accounts.md:24-25]() and session stores like `logins.json` [internal/provider/logins.go:3-10]().

As a PARENT page, this document outlines the high-level architecture. For complete technical details, consult the child pages linked below:
- [Provider Model & Storage](#3.1) — Provider struct, `providers.json`, normalization, protocols, presets, icons, import URLs and app import.
- [Accounts, Sign-In & Logins](#3.2) — OAuth PKCE sign-in, native credential reading, multi-account `logins.json`, switching, exclusions.
- [API Key Management](#3.3) — Multi-key lists, rotation, enable/disable, per-protocol keys, key allowances and sub2api windows.
- [Model Catalog](#3.4) — `models.dev` catalog sync, live fetch, model resolution, pricing, exposed/available filtering.
- [Quotas, Balances & Subscription Usage](#3.5) — Subscription quota windows, plan quotas, balance polling, quota CLI, tray quota display.
- [Vendor Integrations](#3.6) — Per-vendor provider adapters: grok, cursor, zcode, workbuddy, qoder, kiro, devin, factory, commandcode, google/antigravity, copilot; daily check-ins and migrations to plugins.
- [Model Preferences & Probing](#3.7) — `modelprefs.go` and `model_cli`, context/output overrides, efforts, provider probing/decide (protocol detection) and `test.go` connectivity checks.

---

## 3.1 Provider Model & Storage

The core configuration unit is the `provider.Provider` struct (`[internal/provider/provider.go:43-147]()`), which defines vendor identity, authentication keys, base URLs for protocols (`chat`, `responses`, `anthropic`, `gemini`), headers, and exposed models [docs/subsystems/providers-accounts.md:20](). Storage operations serialize these configurations into `providers.json` within magpie's configuration folder with strict file permissions (`0600`) [docs/subsystems/providers-accounts.md:24-25](). Presets define out-of-the-box vendor templates.

For details, see [Provider Model & Storage](#3.1).

Title: "Provider Storage and Normalization Data Flow"
```mermaid
graph TD
    User["UserCLIOrGUI"] -->|CallsSave| SaveFunc["provider.Save(p Provider)"]
    SaveFunc -->|Normalizes| Norm["provider.normalize(p)"]
    Norm -->|WritesJSON| FileStore["provider.store() -> providers.json"]
    FileStore -->|RestrictsPerms| Perms["os.Chmod(0600)"]
```
Sources: `internal/provider/provider.go:33-122`, `internal/provider/presets.go:19-62`, `docs/subsystems/providers-accounts.md:20-25`

---

## 3.2 Accounts, Sign-In & Logins

Magpie discovers and integrates native credentials from existing AI coding agents and subscriptions [docs/subsystems/providers-accounts.md:3-8](). Signed-in sessions are managed as `Account` structures attached to providers (`[internal/provider/account.go:43-116]()`), keeping user tokens synchronized with native files while supporting multi-account switching and exclusion rules through `logins.json` (`[internal/provider/logins.go:40-63]()`).

For details, see [Accounts, Sign-In & Logins](#3.2).

Title: "Agent Account Discovery to Provider Bridge"
```mermaid
graph TD
    Native["NativeAgentCredentialStores"] -->|ReadAuthFiles| AccountLoader["provider.Accounts()"]
    AccountLoader -->|DerivesAccount| ProviderMerge["provider.All()"]
    ProviderMerge -->|InjectsAccountMetadata| TargetProvider["provider.Provider{Account: a}"]
    TargetProvider -->|ResolvesCalls| Gateway["gateway.Server"]
```
Sources: `internal/provider/account.go:43-116`, `internal/provider/logins.go:40-63`, `docs/subsystems/providers-accounts.md:3-8`

---

## 3.3 API Key Management

Providers support multi-key lists, key rotation, and granular protocol-specific routing via key lists (`[docs/subsystems/providers-accounts.md:20-21]()`). Users can manage keys via the CLI or the GUI, maintaining per-key allowances, alternate authentication headers (`[docs/subsystems/providers-accounts.md:21]()`), and sub2api usage windows.

For details, see [API Key Management](#3.3).

Title: "API Key Update and Protocol Routing Flow"
```mermaid
graph TD
    CLI["magpie provider key id key"] -->|InvokesHandler| CmdHandler["providerCmd()"]
    CmdHandler -->|LooksUp| FindFunc["provider.Find(id)"]
    FindFunc -->|UpdatesField| UpdateKey["p.Key = newKey"]
    UpdateKey -->|PersistsChange| SaveFunc["provider.Save(p)"]
    SaveFunc -->|AppliesToUpstream| Wire["gateway Protocol Handler"]
```
Sources: `docs/subsystems/providers-accounts.md:20-25`, `internal/provider/authheader.go:1-50`

---

## 3.4 Model Catalog

Magpie maintains a unified model catalog synchronized with `models.dev` as well as live fetching from upstream vendor endpoints [docs/subsystems/providers-accounts.md:20](). The catalog maps raw vendor identifiers to canonical entries that agents consume, handling model resolution, pricing structures, and exposed/available filtering during proxy requests.

For details, see [Model Catalog](#3.4).

Title: "Model Catalog Resolution Architecture"
```mermaid
graph TD
    Request["AgentRequest(provider/model)"] -->|CallsResolve| ResolveFunc["provider.Resolve(ref)"]
    ResolveFunc -->|MatchesID| Catalog["provider.Catalog()"]
    Catalog -->|QueriesUpstream| LiveFetch["FetchAvailableModels()"]
    ResolveFunc -->|ReturnsUpstreamTarget| Gateway["gateway.RouteRequest()"]
```
Sources: `internal/provider/account.go:118-177`, `docs/subsystems/providers-accounts.md:20-25`

---

## 3.5 Quotas, Balances & Subscription Usage

Providers and accounts track real-time usage metrics through rolling quota windows (`[internal/provider/subscription_usage.go:28-100]()`), plan quotas, and remaining token limits (`[internal/provider/subscription_usage.go:104-144]()`). Balance polling and quota CLI commands allow monitoring subscription limits across vendors, surfacing usage data directly in the tray icon and desktop GUI.

For details, see [Quotas, Balances & Subscription Usage](#3.5).

Title: "Quota Polling and Ledger Integration"
```mermaid
graph TD
    Poll["provider.LoginUsage()"] -->|RequestsBalance| BalanceURL["SubscriptionQuota.Windows"]
    BalanceURL -->|ParsesMetrics| Ledger["internal/usage Ledger"]
    Ledger -->|UpdatesUIStatus| Tray["Tray Quota Display"]
```
Sources: `internal/provider/subscription_usage.go:28-144`, `internal/provider/login_usage.go:66-73`

---

## 3.6 Vendor Integrations

Specialized adapters handle quirks across diverse vendor implementations, including Grok, Cursor, Zcode, Workbuddy, Qoder, Kiro, Devin, Factory, CommandCode, Google/Antigravity, and GitHub Copilot (`[internal/provider/logins_on.go:28-64]()`). These adapters manage vendor-specific wire shims, request formatting, and authentication idiosyncrasies.

For details, see [Vendor Integrations](#3.6).

Title: "Vendor Adapter Routing Flow"
```mermaid
graph TD
    ClientReq["GatewayRequest"] -->|ProtocolMatch| AdapterSelector["provider.AlsoOn()"]
    AdapterSelector -->|AppliesVendorShim| VendorAPI["Vendor Specific API Endpoint"]
```
Sources: `internal/provider/logins_on.go:28-196`, `docs/subsystems/providers-accounts.md:1-25`

---

## 3.7 Model Preferences & Probing

Model preferences and command-line interfaces manage context length overrides, output limits, and reasoning efforts. Connectivity checks (`[internal/provider/test.go]()`) and automated provider probing (`decide`) dynamically detect wire protocols and verify endpoint health before routing requests.

For details, see [Model Preferences & Probing](#3.7).

Title: "Probing and Preference Application Flow"
```mermaid
graph TD
    Probe["provider.Probe()"] -->|SendsTestRequest| Connectivity["provider.TestConnection()"]
    Connectivity -->|DetectsProtocol| ProtocolDetect["gateway Protocol Detection"]
    ProtocolDetect -->|AppliesOverrides| Prefs["modelprefs.go Settings"]
```
Sources: `docs/subsystems/providers-accounts.md:20-25`

---

