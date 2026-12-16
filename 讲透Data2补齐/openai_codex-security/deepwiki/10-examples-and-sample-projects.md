<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex-security · page 10 Examples and Sample Projects · fetched 2026-11-22 -->

# Examples and Sample Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-workflows.md](docs/agent-workflows.md)
- [docs/bedrock.md](docs/bedrock.md)
- [docs/plugin-connectors.md](docs/plugin-connectors.md)
- [examples/README.md](examples/README.md)
- [examples/github-actions/README.md](examples/github-actions/README.md)
- [examples/invoice-desk/README.md](examples/invoice-desk/README.md)
- [examples/invoice-desk/walkthrough.md](examples/invoice-desk/walkthrough.md)

</details>



## Purpose and Scope

The `examples/` directory and `docs/` guides provide practical reference implementations, deliberately vulnerable sample applications, continuous integration templates, and end-to-end workflow documentation for Codex Security. These assets demonstrate how to configure the CLI, integrate with cloud providers like Amazon Bedrock, execute local or automated scans, and manage finding lifecycles. 

For deep technical details on specific sample apps and walkthroughs, see [Sample Applications and Walkthroughs](#10.1). For comprehensive pipeline templates, connector setups, and configuration docs, see [Integration Guides](#10.2).

```mermaid
graph TD
    Root[""examples/ and docs/""] --> SampleApps[""Sample Applications""]
    Root --> CITemplates[""CI Integration Templates""]
    Root --> ConnectorDocs[""Connector & Agent Workflows""]
    
    SampleApps --> InvoiceDesk[""invoice-desk/app/server.mjs""]
    SampleApps --> NetSample[""network-reachability-sample/""]
    SampleApps --> CustomVal[""custom-validation/""]
    
    CITemplates --> GHAction[""examples/github-actions/codex-security.yml""]
    CITemplates --> AzurePipeline[""examples/azure-pipelines/""]
    
    ConnectorDocs --> AgentGuides[""docs/agent-workflows.md""]
    ConnectorDocs --> Connectors[""docs/plugin-connectors.md""]

    classDef default fill:none,stroke:none;
```
*Sources: [examples/README.md:1-13](), [docs/agent-workflows.md:1-13]()*

---

## 10.1 Sample Applications and Walkthroughs

Codex Security includes deliberately vulnerable synthetic applications and validation harnesses designed to test detection, triage, patching, and verification capabilities. The primary reference project is `invoice-desk`, which packages ten distinct seeded security scenarios inside a self-contained Node.js application (`examples/invoice-desk/app/server.mjs`) alongside automated behavior tests (`examples/invoice-desk/qa/app.test.mjs`) and CI regression workflows (`.github/workflows/invoice-desk-scan.yml`). Additional samples include `network-reachability-sample`, `custom-validation`, `normalized-import`, and `tenable-one` examples.

For a comprehensive breakdown of the synthetic applications, the step-by-step scan-to-patch walkthrough, and regression target configurations, see [Sample Applications and Walkthroughs](#10.1).

*Sources: [examples/README.md:3-12](), [examples/invoice-desk/README.md:1-50](), [examples/invoice-desk/walkthrough.md:1-40]*

---

## 10.2 Integration Guides

The documentation guides located in `docs/` cover agent capabilities, plugin connectors, project configuration schemas, third-party scanner imports, and secure execution environments. These guides explain how to leverage Amazon Bedrock (`docs/bedrock.md`), establish OIDC trust in CI pipelines, connect third-party platforms like Linear, GitHub, and Jira (`docs/plugin-connectors.md`), and execute prompt-driven security workflows (`docs/agent-workflows.md`).

For detailed instructions on configuring CI pipelines, setting up GitHub Actions or Azure Pipelines, and integrating external scanner reports, see [Integration Guides](#10.2).

```mermaid
graph TD
    NaturalLang[""Natural Language Request""] --> SkillExec[""plugins/codex-security/skills/security-scan/SKILL.md""]
    SkillExec --> CliExec[""sdk/typescript/src/cli.ts""]
    CliExec --> BedrockModel[""docs/bedrock.md (Amazon Bedrock)""]
    CliExec --> CloudPub[""docs/plugin-connectors.md (Cloud / Linear)""]

    classDef default fill:none,stroke:none;
```
*Sources: [docs/agent-workflows.md:30-45](), [docs/plugin-connectors.md:1-18](), [docs/bedrock.md:1-10]*

---

