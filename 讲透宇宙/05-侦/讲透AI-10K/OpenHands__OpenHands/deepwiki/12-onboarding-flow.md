<!-- source: DeepWiki mcp.deepwiki.com · repo OpenHands/OpenHands · page 12 Onboarding Flow · fetched 2026-11-19 -->

# Onboarding Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md](.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md)

</details>



The purpose of this page is to document the first-run onboarding experience and home screen entry points for Agent Canvas, linking to child pages for the onboarding modal, home/workspace selection, and the setup guide tour [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md:1-11]().

For detailed information, refer to the child pages:
- [Onboarding Modal and Steps](#12.1)
- [Home Screen and Workspace Selection](#12.2)
- [Setup Guide Tour](#12.3)

---

## 12.1. Onboarding Modal and Steps

The onboarding flow is managed by `OnboardingHost` [src/components/features/onboarding/onboarding-host.tsx:39-72](), which evaluates backend health and existing settings to determine whether to render the `OnboardingModal` [src/components/features/onboarding/onboarding-modal.tsx:135-298](). The modal acts as a multi-step wizard tracking phases like `backend`, `agent`, `setup`, and `hello` [src/components/features/onboarding/onboarding-modal.tsx:40-52](), with no `openhands-onboarded` flag present in localStorage [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md:17-17]().

Each step is housed within a sliding rail container where inactive steps are absolutely positioned and active steps drive the layout height [src/components/features/onboarding/onboarding-modal.tsx:83-104]().

```mermaid
graph TD
    subgraph "Natural Language / UI Space"
        User["First-Run User"]
        Wizard["OnboardingModal Wizard"]
    end

    subgraph "Code Entity Space"
        OH["OnboardingHost.tsx"]
        OM["OnboardingModal.tsx"]
        CBS["CheckBackendStep.tsx"]
        CAS["ChooseAgentStep.tsx"]
        SLS["SetupLlmStep.tsx"]
        SAS["SetupAcpSecretsStep.tsx"]
        SHS["SayHelloStep.tsx"]
    end

    User --> OH
    OH -- "evaluates health" --> OM
    OM --> CBS
    OM --> CAS
    OM --> SLS
    OM --> SAS
    OM --> SHS
```
**Onboarding Wizard Architecture**

Key steps include:
- `CheckBackendStep`: Validates connectivity via `useBackendsHealth` [src/components/features/onboarding/steps/check-backend-step.tsx:154-156]() and handles cloud token replacement in locked modes [src/components/features/onboarding/steps/check-backend-step.tsx:136-142](), supporting public mode API key entry [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md:20-20]().
- `ChooseAgentStep`: Selects target agent kinds (`openhands` or ACP agents) [src/components/features/onboarding/steps/choose-agent-step.tsx:24-28]().
- `SetupLlmStep`: Configures language model profiles and default parameters like `ONBOARDING_DEFAULT_LLM_MODEL` [src/components/features/onboarding/steps/setup-llm-step.tsx:52-52]().
- `SetupAcpSecretsStep`: Prompts for required credentials if an ACP provider is chosen [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md:24-24]().
- `SayHelloStep`: Initializes the first conversation thread via `useCreateConversation` [src/components/features/onboarding/steps/say-hello-step.tsx:56-68]() and provides recommended automation links [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md:25-25]().

For details, see [Onboarding Modal and Steps](#12.1).

Sources: [src/components/features/onboarding/onboarding-host.tsx:39-72](), [src/components/features/onboarding/onboarding-modal.tsx:40-52](), [src/components/features/onboarding/onboarding-modal.tsx:83-104](), [src/components/features/onboarding/onboarding-modal.tsx:135-298](), [src/components/features/onboarding/steps/check-backend-step.tsx:136-142](), [src/components/features/onboarding/steps/check-backend-step.tsx:154-156](), [src/components/features/onboarding/steps/choose-agent-step.tsx:24-28](), [src/components/features/onboarding/steps/setup-llm-step.tsx:52-52](), [src/components/features/onboarding/steps/say-hello-step.tsx:56-68](), [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md:1-36]().

---

## 12.2. Home Screen and Workspace Selection

Once onboarding completes or is bypassed, users land on the main entry interface. This view integrates workspace configuration forms, git repository selection menus, and initial chat launchers [src/routes/home.tsx]().

```mermaid
graph LR
    subgraph "Natural Language / UI Space"
        Dashboard["Home Screen Dashboard"]
        RepoPicker["Repository Selector"]
    end

    subgraph "Code Entity Space"
        HCL["HomeChatLauncher"]
        WSF["WorkspaceSelectionForm"]
        RSF["RepoSelectionForm"]
        URW["use-resolved-workspaces"]
        URD["use-repository-data"]
    end

    Dashboard --> HCL
    HCL --> WSF
    HCL --> RSF
    WSF -- "resolves paths" --> URW
    RSF -- "queries repo" --> URD
```
**Home Workspace and Repository Binding**

- `WorkspaceSelectionForm`: Manages local folder browser inputs and cloud workspace targets using `use-resolved-workspaces`.
- `RepoSelectionForm`: Handles git repository, branch, and provider selections via `use-repository-data`.
- Checklist persistence is controlled via local storage flags such as `SIDEBAR_ONBOARDING_CHECKLIST_DISMISSED_STORAGE_KEY` [__tests__/components/onboarding/onboarding-modal.test.tsx:17-17](), aligning with the `F01.onboarding-skip-checklist` preference [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md:28-28]().

For details, see [Home Screen and Workspace Selection](#12.2).

Sources: [src/routes/home.tsx](), [__tests__/components/onboarding/onboarding-modal.test.tsx:17-17](), [.agents/skills/verify-openhands/references/feature-map/F01-first-run-and-sign-in.md:28-28]().

---

## 12.3. Setup Guide Tour

To assist new system administrators or enterprise users, Agent Canvas includes a super-admin setup guide and tour system. The tour engine highlights critical platform configuration controls, backend connection health endpoints, and cloud setup states.

- **Tour Engine & Types**: Coordinates step sequences, tooltips, and overlay themes.
- **Super-Admin Integration**: Governed by `use-super-admin-setup-guide` hooks to present relevant guides based on runtime capabilities.

For details, see [Setup Guide Tour](#12.3).

Sources: [src/components/features/onboarding/onboarding-host.tsx:39-72]()

---

