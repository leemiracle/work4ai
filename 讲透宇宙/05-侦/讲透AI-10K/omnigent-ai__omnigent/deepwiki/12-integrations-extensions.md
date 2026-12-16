<!-- source: DeepWiki mcp.deepwiki.com · repo omnigent-ai/omnigent · page 12 Integrations & Extensions · fetched 2026-11-19 -->

# Integrations & Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [feature-map/azure-devops.md](feature-map/azure-devops.md)
- [feature-map/gitlab.md](feature-map/gitlab.md)
- [feature-map/pull-request-conversations.md](feature-map/pull-request-conversations.md)
- [integrations/slack/pyproject.toml](integrations/slack/pyproject.toml)
- [omnigent/runner/github_resource.py](omnigent/runner/github_resource.py)
- [omnigent/version.py](omnigent/version.py)
- [pyproject.toml](pyproject.toml)
- [scripts/build_subpackages.py](scripts/build_subpackages.py)
- [sdks/python-client/README.md](sdks/python-client/README.md)
- [sdks/python-client/pyproject.toml](sdks/python-client/pyproject.toml)
- [sdks/ui/README.md](sdks/ui/README.md)
- [sdks/ui/pyproject.toml](sdks/ui/pyproject.toml)
- [tests/browser_ui/chat/test_composer_acceptance.py](tests/browser_ui/chat/test_composer_acceptance.py)
- [tests/e2e/test_lockfile_vulnerable_pins.py](tests/e2e/test_lockfile_vulnerable_pins.py)
- [tests/e2e/test_subpackage_license_artifacts_e2e.py](tests/e2e/test_subpackage_license_artifacts_e2e.py)
- [tests/e2e_ui/azure_devops/test_azure_devops_tab.py](tests/e2e_ui/azure_devops/test_azure_devops_tab.py)
- [tests/e2e_ui/github/_gh_shim.py](tests/e2e_ui/github/_gh_shim.py)
- [tests/e2e_ui/github/test_check_outcomes_cancelled_skipped.py](tests/e2e_ui/github/test_check_outcomes_cancelled_skipped.py)
- [tests/e2e_ui/github/test_composer_pr_status.py](tests/e2e_ui/github/test_composer_pr_status.py)
- [tests/e2e_ui/github/test_github_tab.py](tests/e2e_ui/github/test_github_tab.py)
- [tests/e2e_ui/github/test_graphql_pr_display.py](tests/e2e_ui/github/test_graphql_pr_display.py)
- [tests/e2e_ui/github/test_pr_read_comment_no_association.py](tests/e2e_ui/github/test_pr_read_comment_no_association.py)
- [tests/e2e_ui/github/test_pr_tracking_after_gh_auth_switch.py](tests/e2e_ui/github/test_pr_tracking_after_gh_auth_switch.py)
- [tests/e2e_ui/github/test_pr_without_checks_permission.py](tests/e2e_ui/github/test_pr_without_checks_permission.py)
- [tests/e2e_ui/github/test_session_pr_selection.py](tests/e2e_ui/github/test_session_pr_selection.py)
- [tests/e2e_ui/gitlab/test_gitlab_panel.py](tests/e2e_ui/gitlab/test_gitlab_panel.py)
- [tests/runner/test_github_resource.py](tests/runner/test_github_resource.py)
- [tests/runner/test_github_reviewers.py](tests/runner/test_github_reviewers.py)
- [tests/test_subpackage_legal_files.py](tests/test_subpackage_legal_files.py)
- [uv.lock](uv.lock)
- [uv.toml](uv.toml)
- [web/src/components/PullRequestStatusIcon.tsx](web/src/components/PullRequestStatusIcon.tsx)
- [web/src/components/RenderErrorBoundary.test.tsx](web/src/components/RenderErrorBoundary.test.tsx)
- [web/src/components/RenderErrorBoundary.tsx](web/src/components/RenderErrorBoundary.tsx)
- [web/src/components/composer/ComposerPrLink.test.tsx](web/src/components/composer/ComposerPrLink.test.tsx)
- [web/src/components/composer/ComposerPrLink.tsx](web/src/components/composer/ComposerPrLink.tsx)
- [web/src/hooks/useComposerGitStatus.test.ts](web/src/hooks/useComposerGitStatus.test.ts)
- [web/src/hooks/useComposerGitStatus.ts](web/src/hooks/useComposerGitStatus.ts)
- [web/src/hooks/usePullRequests.offline.test.tsx](web/src/hooks/usePullRequests.offline.test.tsx)
- [web/src/hooks/usePullRequests.test.ts](web/src/hooks/usePullRequests.test.ts)
- [web/src/hooks/usePullRequests.ts](web/src/hooks/usePullRequests.ts)
- [web/src/hooks/usePullRequests.turnEnd.test.tsx](web/src/hooks/usePullRequests.turnEnd.test.tsx)
- [web/src/shell/PullRequestPanel.test.tsx](web/src/shell/PullRequestPanel.test.tsx)
- [web/src/shell/PullRequestPanel.tsx](web/src/shell/PullRequestPanel.tsx)

</details>





## Purpose and scope

This parent page introduces Omnigent’s first-party integration surfaces and how they connect external platforms to Omnigent. It stays at the architectural level; detailed implementation and operator guidance belong in the linked child pages.

**Sources:** [integrations/slack/README.md:1-12](), [integrations/slack/DESIGN.md:7-18]()

---

## Overview

The provided integration example is the separate `omnigent-slack` package. It connects Slack to one operator-configured Omnigent server: Slack users do not supply the server URL, and each user authenticates as their own Omnigent identity. The integration uses an HTTP/SSE client and a service layer to connect Slack activity with Omnigent sessions. [integrations/slack/README.md:1-7](), [integrations/slack/DESIGN.md:26-37]()

The wider integration topic also includes session import, telemetry, and observability. Those facilities are covered by the child page **[Session Import, Telemetry & Observability](#12.2)**; this page does not detail their implementation.

**Sources:** [integrations/slack/DESIGN.md:26-37]()

---

## First-Party Integration Surface

| Surface | Role at a glance |
| --- | --- |
| Slack bot | Bridges Slack conversations to Omnigent sessions using Socket Mode, `SlackOmnigentService`, and `OmnigentClient`. [integrations/slack/README.md:1-7](), [integrations/slack/DESIGN.md:26-37]() |
| Session import, telemetry & observability | A separate extension topic for bringing local CLI sessions and diagnostic signals into Omnigent workflows; see the child page for details. |

The provided code excerpts document the Slack integration. They do not establish implementation details or production status for other products or extensions, so those are not described here.

**Sources:** [integrations/slack/README.md:1-12](), [integrations/slack/DESIGN.md:20-37]()

---

## Integration Architecture

The Slack integration separates platform event handling, setup and authentication, session-service orchestration, HTTP/SSE communication, and Slack message rendering. Its design treats the server as the authoritative source for session state and uses server events to drive the interaction. [integrations/slack/DESIGN.md:14-18](), [integrations/slack/DESIGN.md:26-37]()

### Slack concepts mapped to Omnigent code entities

**Diagram: Slack event to Omnigent session**

```mermaid
flowchart LR
    SlackEvent["Slack message or app_mention"]
    SocketMode["AsyncSocketModeHandler"]
    Service["SlackOmnigentService"]
    Store["SQLiteStore"]
    ClientPool["OmnigentClientPool"]
    Client["OmnigentClient"]
    API["Omnigent server REST and SSE API"]
    Session["Omnigent session"]

    SlackEvent --> SocketMode
    SocketMode --> Service
    Service --> Store
    Service --> ClientPool
    ClientPool --> Client
    Client --> API
    API --> Session
```

Sources: [integrations/slack/src/omnigent_slack/app.py:7-24](), [integrations/slack/src/omnigent_slack/app.py:128-149](), [integrations/slack/src/omnigent_slack/service.py:23-48](), [integrations/slack/src/omnigent_slack/omnigent.py:45-76](), [integrations/slack/DESIGN.md:26-37]()

### Natural-language interactions and code entities

A Slack message enters through the Socket Mode application, is handled by `SlackOmnigentService`, and is associated with Omnigent through the client layer. Setup is a distinct path: `SetupFlow` registers `/omnigent` and setup actions, while the service handles session turns. [integrations/slack/src/omnigent_slack/app.py:128-149](), [integrations/slack/src/omnigent_slack/setup.py:93-134](), [integrations/slack/src/omnigent_slack/service.py:23-48]()

**Diagram: User intent to integration components**

```mermaid
flowchart TD
    Intent["User asks Omnigent for help in Slack"]
    Command["/omnigent"]
    Setup["SetupFlow"]
    Config["UserConfig"]
    Message["Slack thread message"]
    Service["SlackOmnigentService"]
    Thread["ThreadKey"]
    Store["SQLiteStore"]
    Pool["OmnigentClientPool"]
    Turn["OmnigentClient run_turn"]
    Events["SSE events"]

    Intent --> Message
    Command --> Setup
    Setup --> Config
    Message --> Thread
    Thread --> Store
    Store --> Service
    Service --> Pool
    Pool --> Turn
    Turn --> Events
```

Sources: [integrations/slack/src/omnigent_slack/setup.py:39-53](), [integrations/slack/src/omnigent_slack/setup.py:93-134](), [integrations/slack/src/omnigent_slack/service.py:14-48](), [integrations/slack/src/omnigent_slack/omnigent.py:45-76](), [integrations/slack/DESIGN.md:26-37]()

---

## Slack Bot Integration

The `omnigent-slack` bot uses Slack Socket Mode and maps one Slack thread to one Omnigent session. Its setup flow connects users to the operator-configured server; its service layer handles turns, and the client layer consumes Omnigent HTTP/SSE events. [integrations/slack/README.md:1-7](), [integrations/slack/DESIGN.md:7-12](), [integrations/slack/DESIGN.md:26-37]()

The code also separates Slack message streaming and interactive elicitation from turn orchestration. For setup, OAuth, DM and channel behavior, and deployment details, see **[Slack Bot Integration](#12.1)**. [integrations/slack/DESIGN.md:26-37]()

**Sources:** [integrations/slack/README.md:1-12](), [integrations/slack/DESIGN.md:7-12](), [integrations/slack/DESIGN.md:26-37]()

---

## Session Import, Telemetry & Observability

Session import, telemetry, and observability are a separate extension area from the Slack event-to-session adapter. For details on importing local CLI sessions and the observability topics listed for this section, see **[Session Import, Telemetry & Observability](#12.2)**.

**Sources:** [integrations/slack/DESIGN.md:20-37]()

---

## Summary

The Slack integration illustrates the connection pattern at this page’s scope: platform events are handled by an adapter, associated with Omnigent sessions, and connected to the server through an HTTP/SSE client. Setup and per-user authentication are separate from turn handling. [integrations/slack/README.md:1-7](), [integrations/slack/DESIGN.md:26-37]()

The child pages provide the detailed treatment of the Slack bot and the session import, telemetry, and observability surface.

**Sources:** [integrations/slack/README.md:1-12](), [integrations/slack/DESIGN.md:26-37]()

---

## Child Pages

- **[Slack Bot Integration](#12.1)** — The `omnigent-slack` Socket Mode bot: thread-to-session mapping, operator setup, device-grant OAuth, DM/channel patterns, and deployment.
- **[Session Import, Telemetry & Observability](#12.2)** — Local CLI session import, telemetry, logging, crash handling, performance metrics, and CLI diagnostics.

---

