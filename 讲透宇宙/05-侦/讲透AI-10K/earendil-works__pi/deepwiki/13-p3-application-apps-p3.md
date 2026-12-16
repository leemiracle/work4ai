<!-- source: DeepWiki mcp.deepwiki.com · repo earendil-works/pi · page 13 p3 Application (apps/p3) · fetched 2026-11-19 -->

# p3 Application (apps/p3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/p3/docs/README.md](apps/p3/docs/README.md)
- [apps/p3/docs/chord-practices.md](apps/p3/docs/chord-practices.md)
- [apps/p3/docs/decisions.md](apps/p3/docs/decisions.md)
- [apps/p3/docs/overview.md](apps/p3/docs/overview.md)
- [apps/p3/docs/slices/01-base-and-sessions.md](apps/p3/docs/slices/01-base-and-sessions.md)
- [apps/p3/docs/slices/02-apply.md](apps/p3/docs/slices/02-apply.md)
- [apps/p3/docs/slices/03-transcript.md](apps/p3/docs/slices/03-transcript.md)
- [apps/p3/docs/slices/04-admission.md](apps/p3/docs/slices/04-admission.md)
- [apps/p3/docs/slices/05-people-and-apps.md](apps/p3/docs/slices/05-people-and-apps.md)
- [apps/p3/docs/slices/06-locks.md](apps/p3/docs/slices/06-locks.md)
- [apps/p3/docs/slices/07-models.md](apps/p3/docs/slices/07-models.md)
- [apps/p3/docs/slices/08-environments.md](apps/p3/docs/slices/08-environments.md)
- [apps/p3/docs/slices/09-prompt.md](apps/p3/docs/slices/09-prompt.md)
- [apps/p3/docs/slices/10-agents.md](apps/p3/docs/slices/10-agents.md)
- [apps/p3/docs/slices/11-questions.md](apps/p3/docs/slices/11-questions.md)
- [apps/p3/docs/slices/14-views.md](apps/p3/docs/slices/14-views.md)
- [apps/p3/docs/slices/18-session-lifecycle.md](apps/p3/docs/slices/18-session-lifecycle.md)
- [apps/p3/docs/slices/19-workspace.md](apps/p3/docs/slices/19-workspace.md)
- [apps/p3/docs/slices/20-status-search.md](apps/p3/docs/slices/20-status-search.md)
- [apps/p3/docs/slices/21-remote.md](apps/p3/docs/slices/21-remote.md)
- [apps/p3/docs/slices/22-channels.md](apps/p3/docs/slices/22-channels.md)
- [apps/p3/docs/slices/25-radius-sign-in.md](apps/p3/docs/slices/25-radius-sign-in.md)
- [apps/p3/docs/slices/28-telemetry.md](apps/p3/docs/slices/28-telemetry.md)
- [apps/p3/docs/slices/README.md](apps/p3/docs/slices/README.md)
- [apps/p3/docs/workflow.md](apps/p3/docs/workflow.md)

</details>



## Purpose and scope

p3 is the successor to p2: an application in `apps/p3/`, built on Chord v2 around the model of one Pi per person. It has its own data directory and its own cut-down kit, rather than reusing p2’s application structure; it starts without migrating p2 data. This page introduces p3’s design goals and development approach. For implementation details, see [p3 Architecture: Base Code, Kit, and Plugins](#13.1) and [p3 Slices, Decisions, and Workflow](#13.2). [apps/p3/docs/overview.md:1-5]()

Sources: [apps/p3/docs/overview.md:1-5]()

## Design goals

p3 keeps its base code small and treats nearly all behavior—including the UI—as plugin-provided. A central goal is to edit and apply plugins while the app is running, without losing state or requiring a server restart. The project also sets performance, memory, and testing goals for its slices. [apps/p3/docs/overview.md:7-16]()

The intended base provides the shared vocabulary and startup pieces; plugins own the application’s behavior. For example, the overview identifies `sessions`, `models`, `environments`, `transcript`, `people`, `views`, and `workspace` as plugin domains. These are the design direction, not a claim that every listed plugin is already built. [apps/p3/docs/overview.md:34-68]()

Sources: [apps/p3/docs/overview.md:7-16](), [apps/p3/docs/overview.md:34-68]()

## From design goals to code entities

The diagrams below connect p3’s product-level ideas to the names used in its documentation. Slice 1 establishes the app’s own kit and a first session-centered server/worker topology; the overview describes the broader plugin design. [apps/p3/docs/overview.md:34-65](), [apps/p3/docs/slices/01-base-and-sessions.md:3-5](), [apps/p3/docs/slices/01-base-and-sessions.md:18-26]()

**Diagram: p3’s base and first session slice**

```mermaid
flowchart LR
  Person["One Pi per person"] --> App["apps/p3/"]
  App --> Base["src/app.ts"]
  App --> Principal["src/principals.ts"]
  App --> Kit["src/kit/"]
  Kit --> Server["server.ts"]
  Kit --> Worker["worker.ts"]
  Server --> Sessions["plugins/sessions/"]
  Sessions --> Store["SessionsStore"]
  Sessions --> Route["src/session-route.ts"]
  Route --> Worker
```

Sources: [apps/p3/docs/overview.md:3-5](), [apps/p3/docs/slices/01-base-and-sessions.md:56-88]()

**Diagram: plugin-everything direction and reload goal**

```mermaid
flowchart LR
  Goal["Behavior and UI are plugins"] --> Plugin["plugins/*"]
  Plugin --> Facet["Plugin facet"]
  Facet --> UI["Page or terminal contribution"]
  Plugin --> Apply["AppChanges"]
  Apply --> Reload["Apply plugin changes"]
  Reload --> Test["Reload tests"]
  Test --> Mark["plugins.state.base stays false"]
```

Sources: [apps/p3/docs/overview.md:9-11](), [apps/p3/docs/decisions.md:12-18](), [apps/p3/docs/decisions.md:32-36](), [apps/p3/docs/slices/02-apply.md:3-12]()

## Architecture at a glance

p3’s base-code boundary is intended to contain its principal and API, the app’s startup entries, and the app-specific kit. The kit takes the Chord app-kit parts p3 needs and cuts them down; Chord’s general components remain in Chord. [apps/p3/docs/overview.md:34-39](), [apps/p3/docs/slices/01-base-and-sessions.md:18-23]()

Slice 1 is the first built slice in the supplied overview. Its goal is a headless server with a worker per session: the owner can manage sessions, and each worker follows its session’s row. Later slices extend the application’s functionality. [apps/p3/docs/overview.md:3-5](), [apps/p3/docs/slices/01-base-and-sessions.md:3-5]()

| Concern | High-level role |
| --- | --- |
| Base code and kit | Define p3’s shared app vocabulary, startup, and runtime support. [apps/p3/docs/overview.md:34-39]() |
| Plugins | Supply application behavior; the overview maps domains such as sessions, models, people, views, and workspace to plugins. [apps/p3/docs/overview.md:41-65]() |
| Reload | Make plugin changes applicable during use, with tests that check edits do not lose state. [apps/p3/docs/decisions.md:12-18](), [apps/p3/docs/slices/02-apply.md:3-12]() |
| Slices | Break implementation into reviewable increments, with briefs that describe goals, dependencies, and work. [apps/p3/docs/slices/README.md:1-5]() |

Sources: [apps/p3/docs/overview.md:34-65](), [apps/p3/docs/decisions.md:12-18](), [apps/p3/docs/slices/02-apply.md:3-12](), [apps/p3/docs/slices/README.md:1-5]()

## Slice-driven development

p3’s development work is organized into numbered slice briefs. The briefs are filled out before building, beginning with the relevant p2 features and specifying what the slice builds, tests, and depends on. The slice order may change as the project learns; changes to order are recorded as decisions. [apps/p3/docs/slices/README.md:3-5](), [apps/p3/docs/slices/README.md:37-41](), [apps/p3/docs/workflow.md:6-17]()

The workflow includes implementation, review and fixes, a walkthrough, owner review, and documentation updates. It also defines plugin, topology, and end-to-end test tiers, and asks slices to measure relevant performance and memory costs. [apps/p3/docs/workflow.md:18-41](), [apps/p3/docs/workflow.md:57-83]()

For the working set of docs and the slice list, see [p3 Slices, Decisions, and Workflow](#13.2).

Sources: [apps/p3/docs/slices/README.md:3-5](), [apps/p3/docs/slices/README.md:37-41](), [apps/p3/docs/workflow.md:6-41](), [apps/p3/docs/workflow.md:57-83]()

## Child pages

- [p3 Architecture: Base Code, Kit, and Plugins](#13.1) — `src/` layout, principals, API modules, p3’s kit, and the plugin structure.
- [p3 Slices, Decisions, and Workflow](#13.2) — The docs working set, development workflow, decisions, and numbered slice briefs.

Sources: [apps/p3/docs/overview.md:34-68](), [apps/p3/docs/workflow.md:6-17](), [apps/p3/docs/slices/README.md:1-5]()

---

