<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/Agents · extra page Migration Skills (Bot Framework → Agents SDK) · fetched 2026-11-22 -->

# Migration Skills (Bot Framework → Agents SDK)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/SKILL.md](agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/SKILL.md)
- [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md](agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md)
- [agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md](agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md)
- [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md](agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md)
- [agent-plugins/agents-sdk-common/.claude-plugin/plugin.json](agent-plugins/agents-sdk-common/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

This page provides technical documentation for migrating bots and agents from the legacy Microsoft Bot Framework SDK (`Microsoft.Bot.*` in .NET, `botbuilder` in JavaScript/TypeScript) to the modern Microsoft 365 Agents SDK (`Microsoft.Agents.*` and `@microsoft/agents-*`). It details the automated migration skills, package mapping references, namespace conversions, compatibility layers (`ActivityHandler` and `TeamsActivityHandler`), and upgrades to `AgentApplication` routing across both .NET and Node.js/TypeScript environments.

---

## 1. .NET Migration Pathway (`bf-to-agents-sdk-dotnet-migration`)

The .NET migration process transitions projects dependent on `Microsoft.Bot.Builder` to the Agents SDK. By default, migrations utilize a compatibility layer (`ActivityHandler` and `TeamsActivityHandler` in compat namespaces) to preserve existing class structures with minimal code changes.

### Package Replacements (.NET)

| Remove (Bot Framework) | Add (Agents SDK) |
|------------------------|------------------|
| `Microsoft.Bot.Builder.Integration.AspNet.Core` | `Microsoft.Agents.Hosting.AspNetCore` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:33-41]() |
| `Microsoft.Bot.Builder` | `Microsoft.Agents.Builder` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:33-41]() |
| `Microsoft.Bot.Builder.Teams` | `Microsoft.Agents.Extensions.Teams` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:33-41]() |
| `Microsoft.Bot.Builder.Dialogs` | `Microsoft.Agents.Builder.Dialogs` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:33-41]() |
| `Microsoft.Bot.Connector` | `Microsoft.Agents.Connector` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:33-41]() |
| `Microsoft.Bot.Connector.Authentication` / MSAL auth | `Microsoft.Agents.Authentication.Msal` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:33-41]() |

### Deprecated Packages Without Equivalents

Several Bot Framework packages have no equivalent in the Agents SDK and must be removed from `.csproj` files. Code utilizing these packages will generate build errors and is considered out-of-scope for the migration:
- `Microsoft.Bot.Builder.AI.Luis`, `Microsoft.Bot.Builder.AI.Orchestrator`, `Microsoft.Bot.Builder.AI.QnA` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:46-63]()
- `Microsoft.Bot.Builder.Dialogs.Adaptive`, `AdaptiveExpressions` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:46-63]()
- `Microsoft.Bot.Connector.Streaming`, `Microsoft.Bot.Streaming` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:46-63]()

### Namespace Mappings (.NET)

| Old Namespace | New Namespace / Status |
|---------------|-------------------------|
| `Microsoft.Bot.Builder` | `Microsoft.Agents.Builder` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:70-82]() |
| `Microsoft.Bot.Builder` (`ActivityHandler`) | `Microsoft.Agents.Builder.Compat` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:70-82]() |
| `Microsoft.Bot.Builder.Teams` (`TeamsActivityHandler`) | `Microsoft.Agents.Extensions.Teams.Compat` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:70-82]() |
| `Microsoft.Bot.Schema` | `Microsoft.Agents.Core.Models` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:70-82]() |
| `Microsoft.Bot.Builder.TraceExtensions` | Removed (`TraceActivityAsync` is built into `ITurnContext`) [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:70-82]() |

Sources: `agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:1-162` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:1-162]()

---

## 2. .NET Modernization: `ActivityHandler` to `AgentApplication`

Once a project successfully compiles using the `ActivityHandler` compat layer, it can be upgraded to the modern `AgentApplication` routing architecture using the `agents-sdk-dotnet-activityhandler-migration` skill [agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md:1-122]().

### Handler Mapping Reference

| ActivityHandler Override | AgentApplication Registration |
|--------------------------|-------------------------------|
| `OnMessageActivityAsync` | `OnActivity(ActivityTypes.Message, handler, rank: RouteRank.Last)` [agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md:36-52]() |
| `OnMembersAddedAsync` | `OnConversationUpdate(ConversationUpdateEvents.MembersAdded, handler)` [agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md:36-52]() |
| `OnInvokeActivityAsync` (adaptiveCard/action) | `AdaptiveCards.OnActionExecute(verb, handler)` [agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md:36-52]() |
| `OnTurnAsync` | `OnBeforeTurn(handler)` / `OnAfterTurn(handler)` [agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md:36-52]() |

### Adaptive Card Actions Migration

When migrating `adaptiveCard/action` invoke methods from `OnInvokeActivityAsync` switches to `AgentApplication`, handlers register per-verb callbacks:

```csharp
// Modern AgentApplication registration for Adaptive Card actions
public MyBot(AgentApplicationOptions options) : base(options)
{
    AdaptiveCards.OnActionExecute("approve", OnApproveAsync);
}

private Task<AdaptiveCardInvokeResponse> OnApproveAsync(
    ITurnContext turnContext, ITurnState turnState, object data, CancellationToken ct)
{
    var actionData = ProtocolJsonSerializer.ToObject<MyDataModel>(data);
    return Task.FromResult(new AdaptiveCardInvokeResponse
    {
        StatusCode = 200,
        Type = "application/vnd.microsoft.card.adaptive",
        Value = BuildCard(actionData)
    });
}
```
[agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md:56-103]()

Sources: `agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md:1-122` [agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md:1-122]()

---

## 3. TypeScript/JavaScript Migration Pathway (`bf-to-agents-sdk-typescript-migration`)

The Node.js migration skill assesses and categorizes symbols into four distinct migration tiers: **Direct**, **Rewrite**, **Decision**, and **Unsupported** [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/SKILL.md:1-62]().

### Package Mapping Reference (TypeScript)

| Status | Bot Framework Package | Agents SDK Target Package |
|--------|-----------------------|---------------------------|
| Direct | `botbuilder`, `botbuilder-core` | `@microsoft/agents-hosting` [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md:7-19]() |
| Direct | `botframework-schema` | `@microsoft/agents-activity` [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md:7-19]() |
| Direct | `botbuilder-dialogs` | `@microsoft/agents-hosting-dialogs` [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md:7-19]() |
| Direct | Cosmos DB (`botbuilder-azure`) | `@microsoft/agents-hosting-storage-cosmos` [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md:7-19]() |
| Direct | Manual HTTP hosting | `@microsoft/agents-hosting-express` + `express` [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md:7-19]() |

### Handler Transformation Example

```ts
// Before (Bot Framework ActivityHandler)
export class EchoBot extends ActivityHandler {
  constructor () {
    super()
    this.onMessage(async (context, next) => {
      await context.sendActivity(`You said: ${context.activity.text}`)
      await next()
    })
  }
}

// After (Agents SDK AgentApplication)
export class EchoBot extends AgentApplication<TurnState> {
  constructor () {
    super()
    this.onActivity('message', async (context, state) => {
      await context.sendActivity(`You said: ${context.activity.text}`)
    }, [], RouteRank.Last)
  }
}
```
[agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md:24-45]()

Sources: `agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/SKILL.md:1-62` [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/SKILL.md:1-62](), `agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md:1-199` [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md:1-198]()

---

## 4. Architecture and Migration System Mapping

The following diagrams bridge natural language migration concepts to actual codebase entities across both language stacks.

### .NET Migration Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["BotFramework Project"]
        B["AspNet Hosting Extension"]
        C["Activity Router"]
    end

    subgraph "Code Entity Space (.NET)"
        D["Microsoft.Bot.Builder.Integration.AspNet.Core"] -->|"Replaced By"| E["Microsoft.Agents.Hosting.AspNetCore"]
        F["ActivityHandler"] -->|"Compat Layer"| G["Microsoft.Agents.Builder.Compat"]
        F -->|"Modernized To"| H["AgentApplication"]
        I["Program.cs"] -->|"Registers via"| J["builder.AddAgent<MyBot>()"]
        K["MemoryStorage"] -->|"Provided by"| L["Microsoft.Agents.Storage"]
    end

    A -.-> D
    B -.-> E
    C -.-> F

    classDef default stroke:#000,fill:none;
```
*Figure 1: Mapping natural migration goals to .NET package namespaces and hosting classes.*

Sources: `agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:29-162` [agent-plugins/agents-for-net/skills/bf-to-agents-sdk-dotnet-migration/SKILL.md:29-162](), `agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md:34-122` [agent-plugins/agents-for-net/skills/agents-sdk-dotnet-activityhandler-migration/SKILL.md:34-122]()

### TypeScript Migration Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        M["Legacy Node Bot"]
        N["Express HTTP Server"]
        O["Dialog & State Management"]
    end

    subgraph "Code Entity Space (TypeScript)"
        P["botbuilder"] -->|"Direct Map"| Q["@microsoft/agents-hosting"]
        R["botframework-schema"] -->|"Direct Map"| S["@microsoft/agents-activity"]
        T["botbuilder-dialogs"] -->|"Direct Map"| U["@microsoft/agents-hosting-dialogs"]
        V["ActivityHandler"] -->|"Rewrite To"| W["AgentApplication<TurnState>"]
        X["startServer()"] -->|"Hosted via"| Y["@microsoft/agents-hosting-express"]
    end

    M -.-> P
    N -.-> X
    O -.-> T

    classDef default stroke:#000,fill:none;
```
*Figure 2: Mapping natural Node.js migration concepts to `@microsoft/agents-*` package exports.*

Sources: `agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md:7-111` [agent-plugins/agents-for-js/skills/bf-to-agents-sdk-typescript-migration/references/migration-map.md:7-111]()

---

