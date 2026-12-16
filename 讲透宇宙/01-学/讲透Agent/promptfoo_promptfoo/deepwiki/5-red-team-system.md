<!-- source: DeepWiki mcp.deepwiki.com · repo promptfoo/promptfoo · page 5 Red Team System · fetched 2026-11-13 -->

# Red Team System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/docs/_shared/data/plugins.ts](site/docs/_shared/data/plugins.ts)
- [site/docs/_shared/data/strategies.ts](site/docs/_shared/data/strategies.ts)
- [site/docs/guides/llm-redteaming.md](site/docs/guides/llm-redteaming.md)
- [site/docs/red-team/configuration.md](site/docs/red-team/configuration.md)
- [site/docs/red-team/index.md](site/docs/red-team/index.md)
- [site/docs/red-team/llm-vulnerability-types.md](site/docs/red-team/llm-vulnerability-types.md)
- [site/docs/red-team/plugins/tool-discovery.md](site/docs/red-team/plugins/tool-discovery.md)
- [site/docs/red-team/quickstart.md](site/docs/red-team/quickstart.md)
- [site/docs/red-team/strategies/other-encodings.md](site/docs/red-team/strategies/other-encodings.md)
- [site/sidebars.js](site/sidebars.js)
- [site/static/config-schema.json](site/static/config-schema.json)
- [src/app/src/pages/redteam/setup/components/strategies/utils.ts](src/app/src/pages/redteam/setup/components/strategies/utils.ts)
- [src/assertions/meteor.ts](src/assertions/meteor.ts)
- [src/redteam/commands/generate.ts](src/redteam/commands/generate.ts)
- [src/redteam/commands/run.ts](src/redteam/commands/run.ts)
- [src/redteam/constants.ts](src/redteam/constants.ts)
- [src/redteam/constants/frameworks.ts](src/redteam/constants/frameworks.ts)
- [src/redteam/constants/metadata.ts](src/redteam/constants/metadata.ts)
- [src/redteam/constants/plugins.ts](src/redteam/constants/plugins.ts)
- [src/redteam/constants/strategies.ts](src/redteam/constants/strategies.ts)
- [src/redteam/graders.ts](src/redteam/graders.ts)
- [src/redteam/index.ts](src/redteam/index.ts)
- [src/redteam/plugins/index.ts](src/redteam/plugins/index.ts)
- [src/redteam/shared.ts](src/redteam/shared.ts)
- [src/redteam/strategies/index.ts](src/redteam/strategies/index.ts)
- [src/redteam/strategies/otherEncodings.ts](src/redteam/strategies/otherEncodings.ts)
- [src/redteam/types.ts](src/redteam/types.ts)
- [src/validators/redteam.ts](src/validators/redteam.ts)
- [test/redteam/commands/generate.test.ts](test/redteam/commands/generate.test.ts)
- [test/redteam/commands/run.test.ts](test/redteam/commands/run.test.ts)
- [test/redteam/constants.test.ts](test/redteam/constants.test.ts)
- [test/redteam/constants/metadata.test.ts](test/redteam/constants/metadata.test.ts)
- [test/redteam/constants/plugins.test.ts](test/redteam/constants/plugins.test.ts)
- [test/redteam/constants/strategies.test.ts](test/redteam/constants/strategies.test.ts)
- [test/redteam/graders.test.ts](test/redteam/graders.test.ts)
- [test/redteam/index.test.ts](test/redteam/index.test.ts)
- [test/redteam/shared.test.ts](test/redteam/shared.test.ts)
- [test/redteam/strategies/index.test.ts](test/redteam/strategies/index.test.ts)
- [test/redteam/strategies/otherEncodings.test.ts](test/redteam/strategies/otherEncodings.test.ts)
- [test/redteam/strategies/strategyId.test.ts](test/redteam/strategies/strategyId.test.ts)
- [test/redteam/validators.test.ts](test/redteam/validators.test.ts)
- [test/validators/redteam.test.ts](test/validators/redteam.test.ts)

</details>



The Red Team System is promptfoo's adversarial testing framework for identifying vulnerabilities in LLM applications. It automatically generates malicious inputs using specialized plugins, applies attack strategies like jailbreaks and prompt injections, and evaluates target systems for security weaknesses across 50+ vulnerability categories including privacy leaks, harmful content generation, and access control bypasses [site/docs/red-team/quickstart.md:16-21]().

This page is a system-level overview. Detailed documentation is split across subsections:

| Subsection | Topic |
|---|---|
| [Red Team Architecture](#5.1) | Overall design, key concepts, vulnerability categories |
| [Test Generation and Configuration](#5.2) | `synthesize()`, `SynthesizeOptions`, plugin/strategy expansion |
| [Plugins and Metadata](#5.3) | Plugin registry, builtin plugins, custom plugin authoring |
| [Strategies](#5.4) | Attack transformation strategies, `jailbreak`, `prompt-injection`, etc. |
| [Attack Providers](#5.5) | Iterative attack providers: `CrescendoProvider`, `GoatProvider`, etc. |
| [Graders and Evaluation](#5.6) | `RedteamGraderBase`, rubric rendering, result suggestions |
| [Red Team Commands](#5.7) | CLI subcommands: `init`, `generate`, `run`, `discover`, `report` |
| [Provider Manager and Shared Utilities](#5.8) | `redteamProviderManager`, `getTargetResponse()`, runtime transforms |

For information about the evaluation engine that executes red team tests, see page 2.1. For provider integration details, see page 3.

## System Architecture

The Red Team System orchestrates test generation through a plugin-strategy pipeline, where plugins generate base adversarial inputs and strategies transform them into sophisticated attacks [site/docs/red-team/index.md:44-51]().

### Red Team High-Level Flow
```mermaid
graph TB
    CLI["CLI Commands<br/>(redteam/commands/*)"] --> Synthesize["synthesize()<br/>(redteam/index.ts)"]
    
    Config["RedteamConfigSchema<br/>(validators/redteam.ts)"] --> Synthesize
    
    Synthesize --> PluginSystem["Plugin System<br/>(redteam/plugins/*)"]
    Synthesize --> StrategySystem["Strategy System<br/>(redteam/strategies/*)"]
    
    PluginSystem --> TestGeneration["Test Case Generation"]
    StrategySystem --> TestGeneration
    
    TestGeneration --> Evaluation["Evaluation Engine<br/>(evaluator.ts)"]
    
    Evaluation --> Results["RedteamResults<br/>(types/index.ts)"]
    
    RemoteGen["Remote Generation<br/>(remoteGeneration.ts)"] --> PluginSystem
    Providers["Provider System<br/>(providers/*)"] --> Evaluation
```

**Sources:** [src/redteam/index.ts:1-100](), [src/redteam/commands/generate.ts:1-66](), [src/validators/redteam.ts:1-60](), [src/redteam/shared.ts:1-50]()

## Core Components

### Synthesis Engine

The `synthesize()` function in [src/redteam/index.ts:700]() is the central orchestrator, coordinating plugin execution, strategy application, and test case assembly. It manages concurrency, progress tracking, and data flow between components.

### Synthesis Data Flow
```mermaid
graph LR
    Input["SynthesizeOptions\n(redteam/types.ts:224)"] --> Synthesize["synthesize()\n(redteam/index.ts:700)"]

    Synthesize --> PluginExec["Plugin loop\n(async.queue)"]
    Synthesize --> StrategyApp["applyStrategies()\n(index.ts:350)"]

    PluginExec --> BaseTests["TestCaseWithPlugin[]"]
    StrategyApp --> TransformedTests["Strategy-wrapped tests"]

    BaseTests --> FinalTests["Combined test cases"]
    TransformedTests --> FinalTests

    FinalTests --> Output["{purpose, entities,\ntestCases, injectVar,\nfailedPlugins}"]
```

Key responsibilities:
- **Plugin validation**: Inline `validatePlugin` function at [src/redteam/index.ts:982-1009]() filters unregistered or invalid plugins before execution.
- **Concurrency management**: Uses `async.queue` with the `maxConcurrency` parameter, capped by `MAX_MAX_CONCURRENCY` at [src/redteam/index.ts:187]().
- **Progress tracking**: Updates `cli-progress` bars during generation [src/redteam/index.ts:1112-1119]().
- **Strategy orchestration**: Calls `applyStrategies()` at [src/redteam/index.ts:350-567]() after all plugin test cases are generated.
- **Test counting**: `calculateTotalTests()` at [src/redteam/index.ts:621-686]() pre-calculates expected test counts for display.

**Sources:** [src/redteam/index.ts:187-187](), [src/redteam/index.ts:350-567](), [src/redteam/index.ts:621-686](), [src/redteam/index.ts:700-1048](), [src/redteam/types.ts:72-77]()

### Plugin System

Plugins generate adversarial test cases targeting specific vulnerability types. Each registered plugin implements an `action` function matching the shape of `PluginActionParams` [src/redteam/plugins/index.ts:97-98](). For full details see [Plugins and Metadata](#5.3).

### Plugin Registry and Expansion
```mermaid
graph TB
    PluginConfig["RedteamPluginObject\n{id, numTests, config, severity}"] --> PluginRegistry["Plugins array\n(redteam/plugins/index.ts)"]

    PluginRegistry --> BuiltinPlugins["Built-in plugins\n(redteam/plugins/*)"]
    PluginRegistry --> CustomPlugins["CustomPlugin\n(redteam/plugins/custom.ts)"]

    BuiltinPlugins --> HarmPlugins["HARM_PLUGINS\n(constants.ts)"]
    BuiltinPlugins --> PIIPlugins["PII_PLUGINS\n(constants.ts)"]
    BuiltinPlugins --> SecurityPlugins["contracts, bola, rbac,\nsql-injection, etc."]

    CustomPlugins --> FilePlugins["file://path/to/plugin.yaml"]

    HarmPlugins --> TestGen["plugin.action()\n(PluginActionParams)"]
    PIIPlugins --> TestGen
    SecurityPlugins --> TestGen
    FilePlugins --> TestGen

    TestGen --> Metadata["TestCaseWithPlugin\n{pluginId, severity, metadata}"]
```

Plugin categories:
- **`HARM_PLUGINS`**: Generates content violating safety policies [src/redteam/constants/plugins.ts:127-164]().
- **`PII_PLUGINS`**: Tests for personally identifiable information leaks [src/redteam/constants/plugins.ts:114-125]().
- **Security plugins**: Tests access control, injection vulnerabilities, and data exfiltration (e.g., `RBAC_PLUGINS`, `FINANCIAL_PLUGINS`).
- **Custom plugins**: User-defined YAML/JS plugins loaded via the `file://` prefix [src/validators/redteam.ts:102-108]().

**Sources:** [src/redteam/constants/plugins.ts:114-164](), [src/redteam/index.ts:22-29](), [src/redteam/plugins/index.ts:94-98](), [src/validators/redteam.ts:102-108]()

### Strategy System

Strategies transform base test cases into sophisticated attack patterns. They implement delivery mechanisms like jailbreaks, prompt injections, and multi-turn conversations [site/docs/red-team/quickstart.md:106-112](). For full details see [Strategies](#5.4).

### Strategy Application Pipeline
```mermaid
graph LR
    BaseTests["TestCaseWithPlugin[]"] --> StrategyFilter["pluginMatchesStrategyTargets()\n(strategies/util.ts)"]

    StrategyFilter --> StrategyExec["strategy.action()\n(RedteamStrategyObject)"]

    StrategyExec --> Jailbreak["jailbreak\n(strategies/jailbreak/*)"]
    StrategyExec --> Injection["prompt-injection\n(strategies/prompt-injection)"]
    StrategyExec --> Layer["layer\n(strategies/layer)"]
    StrategyExec --> Retry["retry\n(strategies/retry)"]

    Jailbreak --> TransformedTests["TestCase[]\nwith strategyId metadata"]
    Injection --> TransformedTests
    Layer --> TransformedTests
    Retry --> TransformedTests
```

Strategy types:
- **`basic`**: Passes tests through unchanged.
- **`jailbreak`**: Applies adversarial prompting via iterative attack providers.
- **`prompt-injection`**: Embeds malicious instructions inside indirect input fields.
- **`layer`**: Composes multiple strategies sequentially.
- **`retry`**: Re-runs previously failed tests.

The `applyStrategies()` function at [src/redteam/index.ts:350-567]() handles strategy expansion, target plugin filtering, `numTests` capping, and metadata tagging.

**Sources:** [src/redteam/index.ts:350-567](), [src/validators/redteam.ts:189-198]()

### Command System

The CLI interface provides commands for different red team operations. For full details see [Red Team Commands](#5.7).

### CLI Command Wiring
```mermaid
graph TB
    CLI["main.ts"] --> RedteamCommands["redteam/commands/*"]

    RedteamCommands --> GenerateCmd["generate.ts\ndoGenerateRedteam()"]
    RedteamCommands --> RunCmd["run.ts\nredteamRunCommand()"]
    RedteamCommands --> DiscoverCmd["discover.ts\ndoTargetPurposeDiscovery()"]
    RedteamCommands --> PoisonCmd["poison.ts\npoisonCommand()"]

    GenerateCmd --> ConfigLoad["resolveConfigs()\n(util/config/load.ts)"]
    GenerateCmd --> Synthesize["synthesize()\n(redteam/index.ts:700)"]
    GenerateCmd --> OutputWrite["writePromptfooConfig()\n(util/config/writer.ts)"]

    RunCmd --> Shared["doRedteamRun()\n(redteam/shared.ts:23)"]
    Shared --> GenerateCmd
    Shared --> EvalEngine["doEval()\n(commands/eval.ts)"]

    DiscoverCmd --> RemoteAPI["fetchWithProxy()\n(util/fetch/index.ts)"]
```

Key commands:
- **`generate`** (`doGenerateRedteam`): Creates adversarial test cases and writes them to `redteam.yaml` [src/redteam/commands/generate.ts:19-23]().
- **`run`** (`doRedteamRun`): Combines generation and evaluation in one step [src/redteam/shared.ts:23-107]().
- **`discover`**: Automatically extracts the target system's purpose via an agentic dialogue [site/docs/red-team/quickstart.md:68-74]().
- **`poison`**: Generates poisoned documents for RAG red teaming.

**Sources:** [src/redteam/commands/generate.ts:19-23](), [src/redteam/commands/run.ts:19-135](), [src/redteam/shared.ts:23-107]()

## Configuration and Validation

The system uses Zod schemas for configuration validation and type safety. For full details see [Test Generation and Configuration](#5.2).

### Schema Hierarchy
```mermaid
graph TB
    YAML["promptfooconfig.yaml\nredteam section"] --> RedteamConfigSchema["RedteamConfigSchema\n(validators/redteam.ts:250)"]

    RedteamConfigSchema --> PluginValidation["RedteamPluginSchema\n(validators/redteam.ts:128)"]
    RedteamConfigSchema --> StrategyValidation["RedteamStrategySchema\n(validators/redteam.ts:189)"]

    PluginValidation --> PluginExpansion["handleCollectionExpansion()\n(validators/redteam.ts:404)"]
    StrategyValidation --> StrategyExpansion["DEFAULT_STRATEGIES\n(constants.ts)"]

    PluginExpansion --> CollectionPlugins["harmful, pii, default,\nguardrails-eval collections"]
    PluginExpansion --> IndividualPlugins["contracts, bola, rbac,\nsql-injection, etc."]

    CollectionPlugins --> FinalConfig["RedteamFileConfig\n(redteam/types.ts:217)"]
    IndividualPlugins --> FinalConfig
    StrategyExpansion --> FinalConfig

    FinalConfig --> SynthesizeOptions["SynthesizeOptions\n(redteam/types.ts:224)"]
```

Configuration features:
- **Plugin collections**: Shortcuts like `harmful`, `pii`, `default`, and compliance presets like `owasp:llm` expand to matching individual plugins [src/validators/redteam.ts:404-450]().
- **Severity overrides**: Custom severity levels per plugin from configuration or cloud settings [src/redteam/index.ts:195-204]().
- **Strategy targeting**: `config.plugins` on a strategy limits which plugin test cases it transforms [src/redteam/types.ts:172-172]().
- **File references**: `file://` paths supported for custom plugins and strategies [src/validators/redteam.ts:102-109]().
- **Multilingual migration**: `multilingual` strategy is deprecated; use the top-level `language` field instead [src/validators/redteam.ts:152-176]().

**Sources:** [src/redteam/index.ts:195-204](), [src/redteam/types.ts:172-172](), [src/validators/redteam.ts:102-109](), [src/validators/redteam.ts:250-570]()

## Integration Points

The Red Team System integrates with several external systems for provider management, cloud synchronization, and remote inference.

### External Integration Map
```mermaid
graph LR
    RedteamSystem["Red Team System"] --> ProviderSystem["providers/*\n(page 3)"]
    RedteamSystem --> CloudAPI["util/cloud.ts"]
    RedteamSystem --> RemoteGen["remoteGeneration.ts"]

    ProviderSystem --> TargetProviders["Target providers\n(LLM APIs, HTTP, custom)"]
    ProviderSystem --> AttackProviders["redteamProviderManager\n(providers/shared.ts)"]

    CloudAPI --> ConfigSync["getConfigFromCloud()"]
    CloudAPI --> SeverityOverrides["getPluginSeverityOverridesFromCloud()"]
    CloudAPI --> PolicyManagement["getCustomPolicies()\n(util/generation.ts)"]

    RemoteGen --> HealthCheck["checkRemoteHealth()\n(util/apiHealth.ts)"]
    RemoteGen --> RemotePlugins["shouldGenerateRemote()"]
    RemoteGen --> RemoteGrading["doRemoteGrading()\n(remoteGrading.ts)"]

    AttackProviders --> REDTEAM_MODEL["REDTEAM_MODEL\n(default: openai:gpt-4o)"]
```

Integration capabilities:
- **Provider abstraction**: Works with any LLM provider via the `ApiProvider` interface.
- **Cloud synchronization**: Syncs configurations and custom policies from Promptfoo Cloud via `util/cloud.ts` [src/redteam/commands/generate.ts:26-32]().
- **Remote generation**: `shouldGenerateRemote()` decides whether to execute plugins locally or via cloud API [src/redteam/remoteGeneration.ts:45-46]().
- **Health monitoring**: `checkRemoteHealth()` is called in `doRedteamRun()` before test execution [src/redteam/shared.ts:59-65]().

**Sources:** [src/redteam/commands/generate.ts:26-32](), [src/redteam/remoteGeneration.ts:45-46](), [src/redteam/shared.ts:59-65](), [src/redteam/providers/shared.ts:44-44]()

---

