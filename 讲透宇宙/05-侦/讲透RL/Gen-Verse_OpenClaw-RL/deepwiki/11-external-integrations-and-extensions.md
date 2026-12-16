<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/OpenClaw-RL · page 11 External Integrations and Extensions · fetched 2026-11-13 -->

# External Integrations and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml](Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml)

</details>



This page documents the OpenClaw-RL repository's integrations with external systems, services, and specialized plugins. These extensions provide critical functionality for contributor authentication within the NVIDIA ecosystem and specialized telemetry for Reinforcement Learning (RL) training pipelines.

The repository utilizes two primary external integration mechanisms:
1.  **NVIDIA SSO Membership Verification**: A GitHub Action used to authenticate contributors against internal NVIDIA identity systems to manage CI/CD resource allocation.
2.  **RL Training Headers Plugin**: A system extension that injects session-specific metadata into LLM API requests to support downstream data segmentation.

---

## NVIDIA SSO Membership Verification

The `check-nvidia-sso-membership` composite action is used to verify if a GitHub username belongs to an authorized NVIDIA employee or collaborator. This verification is essential for the CI/CD pipeline to determine whether to allocate persistent, high-performance GPU runners or restricted ephemeral runners for automated testing.

### Integration Architecture

The action communicates with the `NVIDIA-GitHub-Management/github-audits` repository to retrieve a synchronized list of SSO-authenticated users.

**Action: check-nvidia-sso-membership Code Entity Mapping**

```mermaid
flowchart TD
    subgraph "External: github-audits"
        FILE["users_sso.json"]
    end

    subgraph "Code: check-nvidia-sso-membership"
        DL["download-sso step\n(gh release download)"]
        CHECK["check-membership step\n(jq lookup)"]
    end

    subgraph "Output Variables"
        ISM["is_member"]
        ISORG["is_org_member"]
    end

    FILE --> DL
    DL --> CHECK
    CHECK --> ISM
    CHECK --> ISORG
```

Sources: [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:1-40]()

### Key Functionality
*   **Dynamic Data Retrieval**: Downloads the latest `users_sso.json` asset from a specified release version of the audits repository [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:45-62]().
*   **JSON Validation**: Uses `jq` to ensure the downloaded identity file is a valid JSON object before processing [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:73-78]().
*   **Role Extraction**: Identifies specific organization roles, such as `NVIDIA:Member` or `NVIDIA-NeMo:Member`, to provide granular access control [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:109-113]().

For detailed implementation details and input/output specifications, see [NVIDIA SSO Membership Verification](#11.1).

---

## RL Training Headers Plugin

The RL Training Headers plugin (located in `extensions/rl-training-headers`) is a specialized extension for the OpenClaw gateway. It facilitates the collection of high-quality training data by injecting custom HTTP headers into requests sent to LLM providers (e.g., SGLang, OpenAI, or VLLM).

### Data Flow and Header Injection

When an agent interacts with an environment during an RL rollout, this plugin ensures that every API call is tagged with metadata that allows the training pipeline to reconstruct the trajectory accurately.

**Plugin: RL Training Headers Data Flow**

```mermaid
flowchart LR
    subgraph "OpenClaw Agent"
        TRAJ["Trajectory Step"]
    end

    subgraph "Extension: rl-training-headers"
        SID["X-Session-Id"]
        TTYP["X-Turn-Type"]
    end

    subgraph "Downstream RL Pipeline"
        BUF["Rollout Buffer"]
        TRAIN["RL Trainer"]
    end

    TRAJ --> SID
    TRAJ --> TTYP
    SID --> BUF
    TTYP --> BUF
    BUF --> TRAIN
```

Sources: [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:25-40]()

### Supported Metadata
*   **X-Session-Id**: A unique identifier for a specific rollout episode, allowing the trainer to group multiple turns into a single coherent trajectory.
*   **X-Turn-Type**: Classifies the nature of the request (e.g., `thought`, `action`, or `observation`), which is critical for algorithms like GRPO or OPD that treat different token types with varying advantage weights.

For details on configuring and enabling this plugin within the OpenClaw environment, see [RL Training Headers Plugin](#11.2).

---

## Required Integration Secrets

To maintain secure connections with external NVIDIA services, the following secrets must be configured in the repository settings:

| Secret Name | Integration | Purpose |
| :--- | :--- | :--- |
| `github_token` | SSO Verification | Token with access to download release assets from `github-audits`. |
| `GH_TOKEN` | SSO Verification | Environment variable used for internal GitHub CLI operations. |

Sources: [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:21-23](), [Megatron-LM/.github/actions/check-nvidia-sso-membership/action.yml:48-49]()

---

