<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/eve · extra page Slack Channel · fetched 2026-11-13 -->

# Slack Channel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/channels/slack.mdx](docs/channels/slack.mdx)
- [packages/eve/src/harness/attachment-staging.integration.test.ts](packages/eve/src/harness/attachment-staging.integration.test.ts)
- [packages/eve/src/harness/attachment-staging.ts](packages/eve/src/harness/attachment-staging.ts)
- [packages/eve/src/internal/attachments/errors.ts](packages/eve/src/internal/attachments/errors.ts)
- [packages/eve/src/public/channels/slack/activity.test.ts](packages/eve/src/public/channels/slack/activity.test.ts)
- [packages/eve/src/public/channels/slack/activity.ts](packages/eve/src/public/channels/slack/activity.ts)
- [packages/eve/src/public/channels/slack/api.test.ts](packages/eve/src/public/channels/slack/api.test.ts)
- [packages/eve/src/public/channels/slack/api.ts](packages/eve/src/public/channels/slack/api.ts)
- [packages/eve/src/public/channels/slack/attachments.test.ts](packages/eve/src/public/channels/slack/attachments.test.ts)
- [packages/eve/src/public/channels/slack/attachments.ts](packages/eve/src/public/channels/slack/attachments.ts)
- [packages/eve/src/public/channels/slack/defaults.test.ts](packages/eve/src/public/channels/slack/defaults.test.ts)
- [packages/eve/src/public/channels/slack/defaults.ts](packages/eve/src/public/channels/slack/defaults.ts)
- [packages/eve/src/public/channels/slack/hitl.test.ts](packages/eve/src/public/channels/slack/hitl.test.ts)
- [packages/eve/src/public/channels/slack/hitl.ts](packages/eve/src/public/channels/slack/hitl.ts)
- [packages/eve/src/public/channels/slack/inbound-content.test.ts](packages/eve/src/public/channels/slack/inbound-content.test.ts)
- [packages/eve/src/public/channels/slack/inbound-content.ts](packages/eve/src/public/channels/slack/inbound-content.ts)
- [packages/eve/src/public/channels/slack/inbound.test.ts](packages/eve/src/public/channels/slack/inbound.test.ts)
- [packages/eve/src/public/channels/slack/inbound.ts](packages/eve/src/public/channels/slack/inbound.ts)
- [packages/eve/src/public/channels/slack/index.ts](packages/eve/src/public/channels/slack/index.ts)
- [packages/eve/src/public/channels/slack/interactions.ts](packages/eve/src/public/channels/slack/interactions.ts)
- [packages/eve/src/public/channels/slack/limits.test.ts](packages/eve/src/public/channels/slack/limits.test.ts)
- [packages/eve/src/public/channels/slack/limits.ts](packages/eve/src/public/channels/slack/limits.ts)
- [packages/eve/src/public/channels/slack/model-context.test.ts](packages/eve/src/public/channels/slack/model-context.test.ts)
- [packages/eve/src/public/channels/slack/model-context.ts](packages/eve/src/public/channels/slack/model-context.ts)
- [packages/eve/src/public/channels/slack/private-approval-delivery.ts](packages/eve/src/public/channels/slack/private-approval-delivery.ts)
- [packages/eve/src/public/channels/slack/slackChannel.test.ts](packages/eve/src/public/channels/slack/slackChannel.test.ts)
- [packages/eve/src/public/channels/slack/slackChannel.ts](packages/eve/src/public/channels/slack/slackChannel.ts)
- [packages/eve/src/public/channels/teams/attachments.test.ts](packages/eve/src/public/channels/teams/attachments.test.ts)
- [packages/eve/src/public/channels/teams/attachments.ts](packages/eve/src/public/channels/teams/attachments.ts)

</details>



## Purpose and Scope

This document provides a technical specification for the Slack channel integration in the Eve framework, implemented under `packages/eve/src/public/channels/slack/` [packages/eve/src/public/channels/slack/slackChannel.ts:1-1581](). It covers the `slackChannel` factory [packages/eve/src/public/channels/slack/slackChannel.ts:29-31](), credential resolution strategies (Vercel Connect vs. portable environment variables) [docs/channels/slack.mdx:7-52](), inbound event processing defaults [packages/eve/src/public/channels/slack/defaults.ts:168-188](), Block Kit Human-in-the-Loop (HITL) card rendering and click decoding [packages/eve/src/public/channels/slack/hitl.ts:119-177](), freeform modal routing [packages/eve/src/public/channels/slack/hitl.ts:36-60](), interactivity webhook handling [packages/eve/src/public/channels/slack/interactions.ts:1-699](), file attachments and multi-step upload policies [packages/eve/src/public/channels/slack/api.ts:143-176](), string-length guards [packages/eve/src/public/channels/slack/limits.ts:13-64](), and activity progress status rendering [packages/eve/src/public/channels/slack/activity.ts:1-120]().

---

## 1. The `slackChannel` Factory & Configuration

The `slackChannel` factory builds a compiled channel descriptor that handles HTTP route definitions under `/eve/v1/slack` [docs/channels/slack.mdx:21](), manages token resolution, and binds session operations.

### Credential Resolution
The channel accepts credentials either via Vercel Connect (`connectSlackCredentials`) or through direct bot tokens and signing secrets [docs/channels/slack.mdx:20-52](). Function-form bot tokens receive a `teamId` context parameter to support multi-workspace app installations [packages/eve/src/public/channels/slack/api.ts:41-49]():

```ts
export type SlackBotToken = string | ((context: SlackBotTokenContext) => string | Promise<string>);
```

* `resolveSlackBotToken` materializes the token at call time, falling back to `process.env.SLACK_BOT_TOKEN` [packages/eve/src/public/channels/slack/api.ts:66-74]().
* `verifySlackRequest` validates inbound webhook signatures using `SLACK_SIGNING_SECRET` or the Vercel Connect webhook verifier [docs/channels/slack.mdx:7-34]().

### Context Hierarchies
Handlers receive structured context objects defining the active session boundaries:
* `SlackContext`: Pre-dispatch context providing `thread` (scoped to `SlackThread`) and `slack` (raw identity and API escape hatch) [packages/eve/src/public/channels/slack/slackChannel.ts:110-113]().
* `SlackChannelContext`: Extends `SlackContext` with persisted `state` (`SlackChannelState`) [packages/eve/src/public/channels/slack/slackChannel.ts:119-122]().
* `SlackEventContext`: Extends `SlackChannelContext` with continuation routing capabilities (`ChannelContinuationOps`) [packages/eve/src/public/channels/slack/slackChannel.ts:128-130]().

Sources:
- `docs/channels/slack.mdx:1-111`
- `packages/eve/src/public/channels/slack/slackChannel.ts:25-130`
- `packages/eve/src/public/channels/slack/api.ts:41-74`

---

## 2. Event Defaults & Inbound Processing

When inbound webhooks hit `/eve/v1/slack`, the channel parses message payloads and dispatches them to configured or default event handlers [packages/eve/src/public/channels/slack/slackChannel.ts:40-57]().

### Default Event Handlers
If not explicitly overridden by the author, `defaultOnAppMention` and `defaultOnDirectMessage` execute pre-dispatch side effects:
1. Extract session authentication using `defaultSlackAuth` [packages/eve/src/public/channels/slack/defaults.ts:146-174]().
2. Post an initial typing indicator via `ctx.thread.startTyping("Thinking...")` before workflow execution [packages/eve/src/public/channels/slack/defaults.ts:168-188]().

```ts
export async function defaultOnAppMention(
  ctx: SlackContext,
  message: SlackMessage,
): Promise<SlackMentionResult> {
  await ctx.thread.startTyping("Thinking...");
  return { auth: defaultSlackAuth(message, ctx) };
}
```

### Authentication Mapping
`defaultSlackAuth` projects the Slack actor (`userId`, `userName`, `fullName`, `teamId`, `isBot`) into the session's `SessionAuthContext` via `buildSlackAuthContext` [packages/eve/src/public/channels/slack/defaults.ts:146-162]().

Sources:
- `packages/eve/src/public/channels/slack/defaults.ts:146-188`
- `packages/eve/src/public/channels/slack/slackChannel.ts:40-57`

---

## 3. Block Kit HITL Cards & Freeform Modals

Human-in-the-Loop (HITL) prompts are rendered into Slack Block Kit cards containing interactive button groups, select menus, or freeform text entry triggers [packages/eve/src/public/channels/slack/hitl.ts:1-182]().

```mermaid
graph TD
    InboundClick["Slack Interactivity Webhook"] -->|parseBlockActionsPayload| ParseAction["parseBlockActionsPayload()"]
    ParseAction -->|isHitlAction| CheckHitl{"isHitlAction()"}
    CheckHitl -->|Yes| DecodeId["decodeHitlActionId()"]
    CheckHitl -->|No| UserInteraction["Dispatch to onInteraction()"]
    DecodeId -->|Has requestId| DeriveResp["deriveHitlResponse()"]
    DeriveResp -->|Button or Select| ValidatedInput["ValidatedInputResponse"]
    ValidatedInput -->|Queue Injection| SessionInbox["Session Input Inbox"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `packages/eve/src/public/channels/slack/interactions.ts:81-135()`, `packages/eve/src/public/channels/slack/hitl.ts:119-177()`*

### Action ID Encoding & Decoding
* Framework widgets prefix every action identifier with `HITL_ACTION_PREFIX` (`eve_input:`) [packages/eve/src/public/channels/slack/hitl.ts:33-33]().
* `decodeHitlActionId` extracts the target `requestId`, optional routing tokens (`SlackHitlRoute`), and button-specific stability suffixes (`TOOL_INPUT_PREFIX`, `BUTTON_ACTION_ID_RE`) [packages/eve/src/public/channels/slack/hitl.ts:154-177]().
* `deriveHitlResponse` maps `selected_option.value` or button `action.value` into a `ValidatedInputResponse` [packages/eve/src/public/channels/slack/hitl.ts:119-132]().

### Freeform Modals
* The `"Type your answer"` action triggers a modal open request via `views.open` [packages/eve/src/public/channels/slack/interactions.ts:1-699]().
* Modals carry `HITL_FREEFORM_MODAL_CALLBACK_ID` (`eve_input_freeform_submit`) and collect text inputs inside `HITL_FREEFORM_MODAL_BLOCK_ID` [packages/eve/src/public/channels/slack/hitl.ts:46-59]().

Sources:
- `packages/eve/src/public/channels/slack/hitl.ts:1-182`
- `packages/eve/src/public/channels/slack/interactions.ts:69-70`

---

## 4. Interactivity Webhook Routing & Handlers

Inbound interactivity payloads (`block_actions`, `view_submission`, slash commands, and shortcuts) are routed through `handleInteractionPost` [packages/eve/src/public/channels/slack/interactions.ts:1-699]().

```mermaid
graph TD
    WebhookPost["HTTP POST /eve/v1/slack"] --> Verify["verifySlackRequest()"]
    Verify --> PayloadType{"Payload Type?"}
    PayloadType -->|block_actions| BlockActions["handleBlockActions()"]
    PayloadType -->|view_submission| ViewSub["handleViewSubmission()"]
    PayloadType -->|slash_command| SlashCmd["dispatchSlashCommand()"]
    
    BlockActions --> IsHitl{"isHitlAction()?"}
    IsHitl -->|Yes| ResolveInput["Resolve Input Request"]
    IsHitl -->|No| AuthHook["Invoke onInteraction Hook"]
    
    ViewSub --> ModalRoute{"callback_id === eve_input_freeform_submit?"}
    ModalRoute -->|Yes| ResolveFreeform["Resolve Freeform Input"]
    ModalRoute -->|No| AuthViewHook["Invoke onViewSubmission Hook"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `packages/eve/src/public/channels/slack/slackChannel.ts:69-81()`, `packages/eve/src/public/channels/slack/interactions.ts:1-700()`*

* `parseBlockActionsPayload` normalizes shared and native block action payloads, extracting team IDs, user handles, message blocks, and action definitions [packages/eve/src/public/channels/slack/interactions.ts:81-168]().
* Answered HITL cards are updated in-place via `updateAnsweredHitlCard` and `updateAnsweredFreeformCard` to remove interactive elements after submission [packages/eve/src/public/channels/slack/interactions.ts:34-36]().

Sources:
- `packages/eve/src/public/channels/slack/interactions.ts:1-700`
- `packages/eve/src/public/channels/slack/slackChannel.ts:69-81`

---

## 5. Attachments & Upload Policy

The Slack channel handles inbound file attachments and executes multi-step external file uploads for outbound messages [packages/eve/src/public/channels/slack/api.ts:143-176]().

### Outbound Upload Flow (`uploadFiles`)
When `SlackHandle.uploadFiles` executes with binary attachments, it performs a strict three-step protocol:
1. **Request External URL**: Calls `files.getUploadURLExternal` to allocate a dedicated upload endpoint and file ID [packages/eve/src/public/channels/slack/api.test.ts:50-59]().
2. **Byte Transfer**: POSTs binary payload bytes directly to `upload_url` with `application/octet-stream` encoding [packages/eve/src/public/channels/slack/api.test.ts:60-62]().
3. **Completion**: Calls `files.completeUploadExternal` to attach the uploaded file to the target channel and thread [packages/eve/src/public/channels/slack/api.test.ts:63-71]().

### Upload Policy Merging
Upload limits and policies are resolved using `mergeUploadPolicy`, balancing channel constraints against agent-level configuration [packages/eve/src/public/channels/slack/slackChannel.ts:76-79]().

Sources:
- `packages/eve/src/public/channels/slack/api.ts:143-176`
- `packages/eve/src/public/channels/slack/slackChannel.ts:76-79`
- `packages/eve/src/public/channels/slack/api.test.ts:44-186`

---

## 6. API Limits & String Length Guards

Slack enforces strict size limits across its API surfaces. The channel includes dedicated length guards in `packages/eve/src/public/channels/slack/limits.ts` to truncate overlong strings before crossing the wire [packages/eve/src/public/channels/slack/limits.ts:1-142]().

| Constant Name | Maximum Length | Target API / Slack Surface |
| :--- | :--- | :--- |
| `SLACK_TYPING_STATUS_MAX_LENGTH` | 50 chars | `assistant.threads.setStatus` [packages/eve/src/public/channels/slack/limits.ts:18-18]() |
| `SLACK_BLOCK_KIT_PLAIN_TEXT_MAX_LENGTH` | 75 chars | `plain_text` options in selects/buttons [packages/eve/src/public/channels/slack/limits.ts:24-24]() |
| `SLACK_CARD_BODY_TEXT_MAX_LENGTH` | 200 chars | Card body text elements [packages/eve/src/public/channels/slack/limits.ts:35-35]() |
| `SLACK_MODAL_TITLE_MAX_LENGTH` | 24 chars | `views.open` modal titles [packages/eve/src/public/channels/slack/limits.ts:63-63]() |
| `SLACK_SECTION_TEXT_MAX_LENGTH` | 3,000 chars | Block Kit `section` block text [packages/eve/src/public/channels/slack/limits.ts:30-30]() |
| `SLACK_MARKDOWN_TEXT_MAX_LENGTH` | 12,000 chars | Native `markdown_text` in messages [packages/eve/src/public/channels/slack/limits.ts:52-52]() |
| `SLACK_MESSAGE_TEXT_MAX_LENGTH` | 40,000 chars | Top-level `chat.postMessage` text [packages/eve/src/public/channels/slack/limits.ts:45-45]() |
| `SLACK_MAX_BLOCKS_PER_MESSAGE` | 50 blocks | Maximum blocks per message payload [packages/eve/src/public/channels/slack/limits.ts:58-58]() |

Sources:
- `packages/eve/src/public/channels/slack/limits.ts:1-143`

---

## 7. Activity Progress & Typing Indicators

Activity progress and reasoning states are rendered into Slack assistant threads using specialized renderers [packages/eve/src/public/channels/slack/activity.ts:1-120]().

* `experimental_slackActivityStatus` formats step progress and reasoning tokens into concise status updates [packages/eve/src/public/channels/slack/activity.ts:1-120]().
* Status updates are throttled and sanitized through `truncateTypingStatus` to ensure they remain within the 50-character limit expected by `assistant.threads.setStatus` [packages/eve/src/public/channels/slack/limits.ts:18-74]().

Sources:
- `packages/eve/src/public/channels/slack/activity.ts:1-120`
- `packages/eve/src/public/channels/slack/limits.ts:18-74`

---

