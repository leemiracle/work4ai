<!-- source: DeepWiki mcp.deepwiki.com · repo n8n-io/n8n · extra page Agents Backend Module and Execution Orchestration · fetched 2026-11-13 -->

# Agents Backend Module and Execution Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/generated/postgres-schema/public.agent_background_job.md](docs/generated/postgres-schema/public.agent_background_job.md)
- [docs/generated/sqlite-schema/agent_background_job.md](docs/generated/sqlite-schema/agent_background_job.md)
- [packages/@n8n/api-types/src/agents/__tests__/agent-json-config.schema.test.ts](packages/@n8n/api-types/src/agents/__tests__/agent-json-config.schema.test.ts)
- [packages/@n8n/api-types/src/agents/__tests__/agent-message-origin.schema.test.ts](packages/@n8n/api-types/src/agents/__tests__/agent-message-origin.schema.test.ts)
- [packages/@n8n/api-types/src/agents/__tests__/sanitize-agent-json-config.test.ts](packages/@n8n/api-types/src/agents/__tests__/sanitize-agent-json-config.test.ts)
- [packages/@n8n/api-types/src/agents/agent-json-config.schema.ts](packages/@n8n/api-types/src/agents/agent-json-config.schema.ts)
- [packages/@n8n/api-types/src/agents/agent-message-origin.schema.ts](packages/@n8n/api-types/src/agents/agent-message-origin.schema.ts)
- [packages/@n8n/api-types/src/agents/background-job.ts](packages/@n8n/api-types/src/agents/background-job.ts)
- [packages/@n8n/api-types/src/agents/dto.ts](packages/@n8n/api-types/src/agents/dto.ts)
- [packages/@n8n/api-types/src/agents/sanitize-agent-json-config.ts](packages/@n8n/api-types/src/agents/sanitize-agent-json-config.ts)
- [packages/@n8n/api-types/src/agents/types.ts](packages/@n8n/api-types/src/agents/types.ts)
- [packages/@n8n/config/src/configs/agents.config.ts](packages/@n8n/config/src/configs/agents.config.ts)
- [packages/cli/src/modules/agents/__tests__/agent-chat.controller.test.ts](packages/cli/src/modules/agents/__tests__/agent-chat.controller.test.ts)
- [packages/cli/src/modules/agents/__tests__/agent-config.service.test.ts](packages/cli/src/modules/agents/__tests__/agent-config.service.test.ts)
- [packages/cli/src/modules/agents/__tests__/agent-execution-orchestrator.service.test.ts](packages/cli/src/modules/agents/__tests__/agent-execution-orchestrator.service.test.ts)
- [packages/cli/src/modules/agents/__tests__/agent-execution.service.test.ts](packages/cli/src/modules/agents/__tests__/agent-execution.service.test.ts)
- [packages/cli/src/modules/agents/__tests__/agent-file-bridge.service.test.ts](packages/cli/src/modules/agents/__tests__/agent-file-bridge.service.test.ts)
- [packages/cli/src/modules/agents/__tests__/agent-json-config.test.ts](packages/cli/src/modules/agents/__tests__/agent-json-config.test.ts)
- [packages/cli/src/modules/agents/__tests__/agent-knowledge-mirror.service.test.ts](packages/cli/src/modules/agents/__tests__/agent-knowledge-mirror.service.test.ts)
- [packages/cli/src/modules/agents/__tests__/agent-knowledge-usage-tracker.test.ts](packages/cli/src/modules/agents/__tests__/agent-knowledge-usage-tracker.test.ts)
- [packages/cli/src/modules/agents/__tests__/agent-knowledge.service.test.ts](packages/cli/src/modules/agents/__tests__/agent-knowledge.service.test.ts)
- [packages/cli/src/modules/agents/__tests__/agent-message-queue-consumer.service.test.ts](packages/cli/src/modules/agents/__tests__/agent-message-queue-consumer.service.test.ts)
- [packages/cli/src/modules/agents/__tests__/agent-message-queue.service.test.ts](packages/cli/src/modules/agents/__tests__/agent-message-queue.service.test.ts)
- [packages/cli/src/modules/agents/__tests__/agent-publish.service.test.ts](packages/cli/src/modules/agents/__tests__/agent-publish.service.test.ts)
- [packages/cli/src/modules/agents/__tests__/agent-runtime-cache.service.test.ts](packages/cli/src/modules/agents/__tests__/agent-runtime-cache.service.test.ts)
- [packages/cli/src/modules/agents/__tests__/agent-runtime-reconstruction-integration-tools.test.ts](packages/cli/src/modules/agents/__tests__/agent-runtime-reconstruction-integration-tools.test.ts)
- [packages/cli/src/modules/agents/__tests__/agent-runtime-reconstruction-tool-filtering.test.ts](packages/cli/src/modules/agents/__tests__/agent-runtime-reconstruction-tool-filtering.test.ts)
- [packages/cli/src/modules/agents/__tests__/agent-task-cancellation.service.test.ts](packages/cli/src/modules/agents/__tests__/agent-task-cancellation.service.test.ts)
- [packages/cli/src/modules/agents/__tests__/agent-test-run.service.test.ts](packages/cli/src/modules/agents/__tests__/agent-test-run.service.test.ts)
- [packages/cli/src/modules/agents/__tests__/agent-workflow-execution.service.test.ts](packages/cli/src/modules/agents/__tests__/agent-workflow-execution.service.test.ts)
- [packages/cli/src/modules/agents/__tests__/agents-builder-tools.service.test.ts](packages/cli/src/modules/agents/__tests__/agents-builder-tools.service.test.ts)
- [packages/cli/src/modules/agents/__tests__/agents-service-reconstruct-gating.test.ts](packages/cli/src/modules/agents/__tests__/agents-service-reconstruct-gating.test.ts)
- [packages/cli/src/modules/agents/__tests__/agents.controller.test.ts](packages/cli/src/modules/agents/__tests__/agents.controller.test.ts)
- [packages/cli/src/modules/agents/__tests__/agents.service.test.ts](packages/cli/src/modules/agents/__tests__/agents.service.test.ts)
- [packages/cli/src/modules/agents/__tests__/from-json-config.test.ts](packages/cli/src/modules/agents/__tests__/from-json-config.test.ts)
- [packages/cli/src/modules/agents/__tests__/workflow-tool-factory.test.ts](packages/cli/src/modules/agents/__tests__/workflow-tool-factory.test.ts)
- [packages/cli/src/modules/agents/agent-chat.controller.ts](packages/cli/src/modules/agents/agent-chat.controller.ts)
- [packages/cli/src/modules/agents/agent-config.service.ts](packages/cli/src/modules/agents/agent-config.service.ts)
- [packages/cli/src/modules/agents/agent-execution-orchestrator.service.ts](packages/cli/src/modules/agents/agent-execution-orchestrator.service.ts)
- [packages/cli/src/modules/agents/agent-execution.service.ts](packages/cli/src/modules/agents/agent-execution.service.ts)
- [packages/cli/src/modules/agents/agent-file-bridge.service.ts](packages/cli/src/modules/agents/agent-file-bridge.service.ts)
- [packages/cli/src/modules/agents/agent-knowledge-mirror.service.ts](packages/cli/src/modules/agents/agent-knowledge-mirror.service.ts)
- [packages/cli/src/modules/agents/agent-knowledge-retrieval.ts](packages/cli/src/modules/agents/agent-knowledge-retrieval.ts)
- [packages/cli/src/modules/agents/agent-knowledge-snapshot.service.ts](packages/cli/src/modules/agents/agent-knowledge-snapshot.service.ts)
- [packages/cli/src/modules/agents/agent-knowledge-usage-tracker.ts](packages/cli/src/modules/agents/agent-knowledge-usage-tracker.ts)
- [packages/cli/src/modules/agents/agent-knowledge.service.ts](packages/cli/src/modules/agents/agent-knowledge.service.ts)
- [packages/cli/src/modules/agents/agent-message-queue-consumer.service.ts](packages/cli/src/modules/agents/agent-message-queue-consumer.service.ts)
- [packages/cli/src/modules/agents/agent-message-queue.service.ts](packages/cli/src/modules/agents/agent-message-queue.service.ts)
- [packages/cli/src/modules/agents/agent-publish.service.ts](packages/cli/src/modules/agents/agent-publish.service.ts)
- [packages/cli/src/modules/agents/agent-runtime-cache.service.ts](packages/cli/src/modules/agents/agent-runtime-cache.service.ts)
- [packages/cli/src/modules/agents/agent-runtime-reconstruction.service.ts](packages/cli/src/modules/agents/agent-runtime-reconstruction.service.ts)
- [packages/cli/src/modules/agents/agent-task-cancellation.service.ts](packages/cli/src/modules/agents/agent-task-cancellation.service.ts)
- [packages/cli/src/modules/agents/agent-test-run.service.ts](packages/cli/src/modules/agents/agent-test-run.service.ts)
- [packages/cli/src/modules/agents/agent-turn-execution.service.ts](packages/cli/src/modules/agents/agent-turn-execution.service.ts)
- [packages/cli/src/modules/agents/agent-workflow-execution.service.ts](packages/cli/src/modules/agents/agent-workflow-execution.service.ts)
- [packages/cli/src/modules/agents/agents.controller.ts](packages/cli/src/modules/agents/agents.controller.ts)
- [packages/cli/src/modules/agents/agents.service.ts](packages/cli/src/modules/agents/agents.service.ts)
- [packages/cli/src/modules/agents/background/__tests__/agent-background-job.service.test.ts](packages/cli/src/modules/agents/background/__tests__/agent-background-job.service.test.ts)
- [packages/cli/src/modules/agents/background/__tests__/agent-wake.service.test.ts](packages/cli/src/modules/agents/background/__tests__/agent-wake.service.test.ts)
- [packages/cli/src/modules/agents/background/__tests__/background-job-tools.test.ts](packages/cli/src/modules/agents/background/__tests__/background-job-tools.test.ts)
- [packages/cli/src/modules/agents/background/agent-background-job.service.ts](packages/cli/src/modules/agents/background/agent-background-job.service.ts)
- [packages/cli/src/modules/agents/background/agent-wake.service.ts](packages/cli/src/modules/agents/background/agent-wake.service.ts)
- [packages/cli/src/modules/agents/background/background-job-messages.ts](packages/cli/src/modules/agents/background/background-job-messages.ts)
- [packages/cli/src/modules/agents/background/background-job-tools.ts](packages/cli/src/modules/agents/background/background-job-tools.ts)
- [packages/cli/src/modules/agents/builder/agents-builder-tools.service.ts](packages/cli/src/modules/agents/builder/agents-builder-tools.service.ts)
- [packages/cli/src/modules/agents/builder/builder-tool-names.ts](packages/cli/src/modules/agents/builder/builder-tool-names.ts)
- [packages/cli/src/modules/agents/builder/interactive/__tests__/finish-setup.tool.test.ts](packages/cli/src/modules/agents/builder/interactive/__tests__/finish-setup.tool.test.ts)
- [packages/cli/src/modules/agents/builder/interactive/finish-setup.tool.ts](packages/cli/src/modules/agents/builder/interactive/finish-setup.tool.ts)
- [packages/cli/src/modules/agents/builder/prompts/config-mutation.prompt.ts](packages/cli/src/modules/agents/builder/prompts/config-mutation.prompt.ts)
- [packages/cli/src/modules/agents/builder/prompts/config-rules.prompt.ts](packages/cli/src/modules/agents/builder/prompts/config-rules.prompt.ts)
- [packages/cli/src/modules/agents/builder/prompts/initial-build.prompt.ts](packages/cli/src/modules/agents/builder/prompts/initial-build.prompt.ts)
- [packages/cli/src/modules/agents/builder/skills/external-services.skill.ts](packages/cli/src/modules/agents/builder/skills/external-services.skill.ts)
- [packages/cli/src/modules/agents/builder/skills/index.ts](packages/cli/src/modules/agents/builder/skills/index.ts)
- [packages/cli/src/modules/agents/builder/skills/memory.skill.ts](packages/cli/src/modules/agents/builder/skills/memory.skill.ts)
- [packages/cli/src/modules/agents/builder/skills/node-tools.skill.ts](packages/cli/src/modules/agents/builder/skills/node-tools.skill.ts)
- [packages/cli/src/modules/agents/builder/skills/target-skills.skill.ts](packages/cli/src/modules/agents/builder/skills/target-skills.skill.ts)
- [packages/cli/src/modules/agents/builder/skills/target-tasks.skill.ts](packages/cli/src/modules/agents/builder/skills/target-tasks.skill.ts)
- [packages/cli/src/modules/agents/entities/agent-background-job.entity.ts](packages/cli/src/modules/agents/entities/agent-background-job.entity.ts)
- [packages/cli/src/modules/agents/evaluation/__tests__/agent-evaluation.service.test.ts](packages/cli/src/modules/agents/evaluation/__tests__/agent-evaluation.service.test.ts)
- [packages/cli/src/modules/agents/evaluation/agent-evaluation.contracts.ts](packages/cli/src/modules/agents/evaluation/agent-evaluation.contracts.ts)
- [packages/cli/src/modules/agents/evaluation/agent-evaluation.service.ts](packages/cli/src/modules/agents/evaluation/agent-evaluation.service.ts)
- [packages/cli/src/modules/agents/integrations/__tests__/agent-chat-bridge.test.ts](packages/cli/src/modules/agents/integrations/__tests__/agent-chat-bridge.test.ts)
- [packages/cli/src/modules/agents/integrations/__tests__/agent-chat-message-context.test.ts](packages/cli/src/modules/agents/integrations/__tests__/agent-chat-message-context.test.ts)
- [packages/cli/src/modules/agents/integrations/__tests__/agent-chat-stream-consumer.test.ts](packages/cli/src/modules/agents/integrations/__tests__/agent-chat-stream-consumer.test.ts)
- [packages/cli/src/modules/agents/integrations/__tests__/channel-episodic-scope.test.ts](packages/cli/src/modules/agents/integrations/__tests__/channel-episodic-scope.test.ts)
- [packages/cli/src/modules/agents/integrations/__tests__/channel-rate-limit.test.ts](packages/cli/src/modules/agents/integrations/__tests__/channel-rate-limit.test.ts)
- [packages/cli/src/modules/agents/integrations/__tests__/discord-integration.test.ts](packages/cli/src/modules/agents/integrations/__tests__/discord-integration.test.ts)
- [packages/cli/src/modules/agents/integrations/__tests__/helpers/replay-test-helpers.ts](packages/cli/src/modules/agents/integrations/__tests__/helpers/replay-test-helpers.ts)
- [packages/cli/src/modules/agents/integrations/__tests__/helpers/slack/replay-test-context.ts](packages/cli/src/modules/agents/integrations/__tests__/helpers/slack/replay-test-context.ts)
- [packages/cli/src/modules/agents/integrations/__tests__/helpers/telegram/replay-test-context.ts](packages/cli/src/modules/agents/integrations/__tests__/helpers/telegram/replay-test-context.ts)
- [packages/cli/src/modules/agents/integrations/__tests__/helpers/whatsapp/replay-test-context.ts](packages/cli/src/modules/agents/integrations/__tests__/helpers/whatsapp/replay-test-context.ts)
- [packages/cli/src/modules/agents/integrations/__tests__/integration-action-executor.test.ts](packages/cli/src/modules/agents/integrations/__tests__/integration-action-executor.test.ts)
- [packages/cli/src/modules/agents/integrations/__tests__/integration-context-query-executor.test.ts](packages/cli/src/modules/agents/integrations/__tests__/integration-context-query-executor.test.ts)
- [packages/cli/src/modules/agents/integrations/__tests__/integration-message-context.service.test.ts](packages/cli/src/modules/agents/integrations/__tests__/integration-message-context.service.test.ts)
- [packages/cli/src/modules/agents/integrations/__tests__/integration-origin.test.ts](packages/cli/src/modules/agents/integrations/__tests__/integration-origin.test.ts)
- [packages/cli/src/modules/agents/integrations/__tests__/integration-tools.test.ts](packages/cli/src/modules/agents/integrations/__tests__/integration-tools.test.ts)
- [packages/cli/src/modules/agents/integrations/__tests__/linear-integration.test.ts](packages/cli/src/modules/agents/integrations/__tests__/linear-integration.test.ts)
- [packages/cli/src/modules/agents/integrations/__tests__/message-split.test.ts](packages/cli/src/modules/agents/integrations/__tests__/message-split.test.ts)
- [packages/cli/src/modules/agents/integrations/__tests__/slack-integration.test.ts](packages/cli/src/modules/agents/integrations/__tests__/slack-integration.test.ts)
- [packages/cli/src/modules/agents/integrations/agent-chat-bridge.ts](packages/cli/src/modules/agents/integrations/agent-chat-bridge.ts)
- [packages/cli/src/modules/agents/integrations/agent-chat-hitl-resume-handler.ts](packages/cli/src/modules/agents/integrations/agent-chat-hitl-resume-handler.ts)
- [packages/cli/src/modules/agents/integrations/agent-chat-integration.ts](packages/cli/src/modules/agents/integrations/agent-chat-integration.ts)
- [packages/cli/src/modules/agents/integrations/agent-chat-message-context.ts](packages/cli/src/modules/agents/integrations/agent-chat-message-context.ts)
- [packages/cli/src/modules/agents/integrations/agent-chat-stream-consumer.ts](packages/cli/src/modules/agents/integrations/agent-chat-stream-consumer.ts)
- [packages/cli/src/modules/agents/integrations/channel-rate-limit.ts](packages/cli/src/modules/agents/integrations/channel-rate-limit.ts)
- [packages/cli/src/modules/agents/integrations/component-mapper.ts](packages/cli/src/modules/agents/integrations/component-mapper.ts)
- [packages/cli/src/modules/agents/integrations/integration-action-executor.ts](packages/cli/src/modules/agents/integrations/integration-action-executor.ts)
- [packages/cli/src/modules/agents/integrations/integration-context-query-executor.ts](packages/cli/src/modules/agents/integrations/integration-context-query-executor.ts)
- [packages/cli/src/modules/agents/integrations/integration-error-codes.ts](packages/cli/src/modules/agents/integrations/integration-error-codes.ts)
- [packages/cli/src/modules/agents/integrations/integration-helpers.ts](packages/cli/src/modules/agents/integrations/integration-helpers.ts)
- [packages/cli/src/modules/agents/integrations/integration-message-context.ts](packages/cli/src/modules/agents/integrations/integration-message-context.ts)
- [packages/cli/src/modules/agents/integrations/integration-origin-support.ts](packages/cli/src/modules/agents/integrations/integration-origin-support.ts)
- [packages/cli/src/modules/agents/integrations/integration-origin.ts](packages/cli/src/modules/agents/integrations/integration-origin.ts)
- [packages/cli/src/modules/agents/integrations/integration-tool-definitions.ts](packages/cli/src/modules/agents/integrations/integration-tool-definitions.ts)
- [packages/cli/src/modules/agents/integrations/integration-tool-descriptions.ts](packages/cli/src/modules/agents/integrations/integration-tool-descriptions.ts)
- [packages/cli/src/modules/agents/integrations/integration-tool-execution.ts](packages/cli/src/modules/agents/integrations/integration-tool-execution.ts)
- [packages/cli/src/modules/agents/integrations/integration-tool-factory.ts](packages/cli/src/modules/agents/integrations/integration-tool-factory.ts)
- [packages/cli/src/modules/agents/integrations/integration-tool-schema.ts](packages/cli/src/modules/agents/integrations/integration-tool-schema.ts)
- [packages/cli/src/modules/agents/integrations/integration-tool-types.ts](packages/cli/src/modules/agents/integrations/integration-tool-types.ts)
- [packages/cli/src/modules/agents/integrations/message-split.ts](packages/cli/src/modules/agents/integrations/message-split.ts)
- [packages/cli/src/modules/agents/integrations/platforms/__tests__/slack/stream-delivery.test.ts](packages/cli/src/modules/agents/integrations/platforms/__tests__/slack/stream-delivery.test.ts)
- [packages/cli/src/modules/agents/integrations/platforms/__tests__/telegram/bridge-behavior.test.ts](packages/cli/src/modules/agents/integrations/platforms/__tests__/telegram/bridge-behavior.test.ts)
- [packages/cli/src/modules/agents/integrations/platforms/__tests__/telegram/synthetic-integration.test.ts](packages/cli/src/modules/agents/integrations/platforms/__tests__/telegram/synthetic-integration.test.ts)
- [packages/cli/src/modules/agents/integrations/platforms/__tests__/whatsapp/synthetic-integration.test.ts](packages/cli/src/modules/agents/integrations/platforms/__tests__/whatsapp/synthetic-integration.test.ts)
- [packages/cli/src/modules/agents/integrations/platforms/discord/discord-integration.ts](packages/cli/src/modules/agents/integrations/platforms/discord/discord-integration.ts)
- [packages/cli/src/modules/agents/integrations/platforms/discord/discord-origin.ts](packages/cli/src/modules/agents/integrations/platforms/discord/discord-origin.ts)
- [packages/cli/src/modules/agents/integrations/platforms/linear/linear-integration.ts](packages/cli/src/modules/agents/integrations/platforms/linear/linear-integration.ts)
- [packages/cli/src/modules/agents/integrations/platforms/linear/linear-origin.ts](packages/cli/src/modules/agents/integrations/platforms/linear/linear-origin.ts)
- [packages/cli/src/modules/agents/integrations/platforms/slack/slack-bridge-behavior.ts](packages/cli/src/modules/agents/integrations/platforms/slack/slack-bridge-behavior.ts)
- [packages/cli/src/modules/agents/integrations/platforms/slack/slack-integration.ts](packages/cli/src/modules/agents/integrations/platforms/slack/slack-integration.ts)
- [packages/cli/src/modules/agents/integrations/platforms/slack/slack-origin.ts](packages/cli/src/modules/agents/integrations/platforms/slack/slack-origin.ts)
- [packages/cli/src/modules/agents/integrations/platforms/telegram/telegram-integration.ts](packages/cli/src/modules/agents/integrations/platforms/telegram/telegram-integration.ts)
- [packages/cli/src/modules/agents/integrations/platforms/whatsapp/whatsapp-integration.ts](packages/cli/src/modules/agents/integrations/platforms/whatsapp/whatsapp-integration.ts)
- [packages/cli/src/modules/agents/integrations/platforms/whatsapp/whatsapp-option-pages.store.ts](packages/cli/src/modules/agents/integrations/platforms/whatsapp/whatsapp-option-pages.store.ts)
- [packages/cli/src/modules/agents/json-config/from-json-config.ts](packages/cli/src/modules/agents/json-config/from-json-config.ts)
- [packages/cli/src/modules/agents/repositories/agent-background-job.repository.ts](packages/cli/src/modules/agents/repositories/agent-background-job.repository.ts)
- [packages/cli/src/modules/agents/repositories/agent-execution-thread.repository.ts](packages/cli/src/modules/agents/repositories/agent-execution-thread.repository.ts)
- [packages/cli/src/modules/agents/repositories/agent-execution.repository.ts](packages/cli/src/modules/agents/repositories/agent-execution.repository.ts)
- [packages/cli/src/modules/agents/repositories/agent-file.repository.ts](packages/cli/src/modules/agents/repositories/agent-file.repository.ts)
- [packages/cli/src/modules/agents/sub-agents/__tests__/sub-agent-runner.test.ts](packages/cli/src/modules/agents/sub-agents/__tests__/sub-agent-runner.test.ts)
- [packages/cli/src/modules/agents/sub-agents/sub-agent-runner.ts](packages/cli/src/modules/agents/sub-agents/sub-agent-runner.ts)
- [packages/cli/src/modules/agents/tools/__tests__/node-tool-factory.test.ts](packages/cli/src/modules/agents/tools/__tests__/node-tool-factory.test.ts)
- [packages/cli/src/modules/agents/tools/__tests__/workflow-tool-factory.test.ts](packages/cli/src/modules/agents/tools/__tests__/workflow-tool-factory.test.ts)
- [packages/cli/src/modules/agents/tools/knowledge/__tests__/search-knowledge.tool.test.ts](packages/cli/src/modules/agents/tools/knowledge/__tests__/search-knowledge.tool.test.ts)
- [packages/cli/src/modules/agents/tools/knowledge/search-knowledge.tool.ts](packages/cli/src/modules/agents/tools/knowledge/search-knowledge.tool.ts)
- [packages/cli/src/modules/agents/tools/node-tool-factory.ts](packages/cli/src/modules/agents/tools/node-tool-factory.ts)
- [packages/cli/src/modules/agents/tools/workflow-tool-factory.ts](packages/cli/src/modules/agents/tools/workflow-tool-factory.ts)
- [packages/cli/src/modules/agents/types/agent-task-stop.ts](packages/cli/src/modules/agents/types/agent-task-stop.ts)
- [packages/cli/src/modules/agents/utils/agent-memory-scope.ts](packages/cli/src/modules/agents/utils/agent-memory-scope.ts)
- [packages/cli/src/modules/instance-ai/eval/__tests__/agent-execution.service.test.ts](packages/cli/src/modules/instance-ai/eval/__tests__/agent-execution.service.test.ts)
- [packages/cli/src/modules/instance-ai/eval/agent-execution.service.ts](packages/cli/src/modules/instance-ai/eval/agent-execution.service.ts)
- [packages/cli/src/modules/mcp/__tests__/agent-tools.service.test.ts](packages/cli/src/modules/mcp/__tests__/agent-tools.service.test.ts)
- [packages/cli/src/modules/mcp/tools/agents/agent-reference.ts](packages/cli/src/modules/mcp/tools/agents/agent-reference.ts)
- [packages/cli/src/modules/mcp/tools/agents/agent-tools.service.ts](packages/cli/src/modules/mcp/tools/agents/agent-tools.service.ts)
- [packages/cli/test/integration/database/repositories/agent-background-job.repository.test.ts](packages/cli/test/integration/database/repositories/agent-background-job.repository.test.ts)
- [packages/cli/test/integration/database/repositories/agent-execution.repository.test.ts](packages/cli/test/integration/database/repositories/agent-execution.repository.test.ts)
- [packages/cli/test/integration/database/repositories/agent-file.repository.test.ts](packages/cli/test/integration/database/repositories/agent-file.repository.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/useAgentApi.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/useAgentApi.test.ts)
- [packages/frontend/editor-ui/src/features/agents/composables/useAgentApi.ts](packages/frontend/editor-ui/src/features/agents/composables/useAgentApi.ts)
- [packages/quality/testing/playwright/tests/e2e/agents/background-workflow-stop.spec.ts](packages/quality/testing/playwright/tests/e2e/agents/background-workflow-stop.spec.ts)

</details>



This page details the backend architecture and execution orchestration for n8n's AI Agents feature. It covers the core services responsible for agent management, configuration, runtime reconstruction, execution, and integration with chat platforms.

## Purpose and Scope

The agents backend module (`packages/cli/src/modules/agents/`) handles all server-side logic for configuring, building, publishing, and executing AI agents within n8n. This spans persistence entities, configuration validation, runtime dependency injection, tool integration, message queuing, and multi-channel chat routing (Slack, WhatsApp, etc.).

Sources:
- [packages/cli/src/modules/agents/agents.service.ts:130-949]()

---

## AgentsService

The `AgentsService` [packages/cli/src/modules/agents/agents.service.ts:130-949]() is the central service for managing agent entities. It handles CRUD operations for agents, including creation, retrieval, updating, and deletion. It orchestrates interactions with various other services to manage agent configurations, skills, integrations, and execution.

Key responsibilities include:
*   **Agent Creation**: The `create` method handles the initial setup of an agent, including its configuration, skills, and integrations. It supports `adoptOnCollision` for scenarios like the Agent Builder where an agent ID might be pre-minted.
*   **Agent Configuration Management**: It interacts with `AgentConfigPreparationService` to prepare agent configurations and `AgentSaveCompletionService` for saving.
*   **Agent Lifecycle**: Manages the lifecycle of agents, including publishing and deactivating.
*   **Integration with other services**: Coordinates with `AgentKnowledgeService` for knowledge bases, `AgentRuntimeCacheService` for caching, `AgentExecutionService` for execution, and `ChatIntegrationService` for chat platform integrations.

The `AgentsService` relies heavily on the `AgentRepository` for database interactions related to `Agent` entities.

```mermaid
graph TD
    subgraph "Code Entity Space"
        AgentsController["AgentsController"] --> AgentsService["AgentsService"]
        AgentsService --> AgentRepository["AgentRepository"]
        AgentsService --> AgentConfigPreparationService["AgentConfigPreparationService"]
        AgentsService --> AgentSaveCompletionService["AgentSaveCompletionService"]
        AgentsService --> AgentKnowledgeService["AgentKnowledgeService"]
        AgentsService --> AgentRuntimeCacheService["AgentRuntimeCacheService"]
        AgentsService --> AgentExecutionService["AgentExecutionService"]
        AgentsService --> ChatIntegrationService["ChatIntegrationService"]
    end
```
**Diagram: AgentsService Architecture and Dependencies**
Sources:
- [packages/cli/src/modules/agents/agents.service.ts:130-949]()

---

## Agent Configuration and Publish Services

Agent configuration is managed through `AgentConfigPreparationService` and `AgentPublishService`.

### AgentConfigPreparationService

This service is responsible for preparing the agent's configuration before it is saved or used. It handles:
*   **Credential Resolution**: Resolves credentials used by the agent's tools.
*   **Workflow Tool Resolution**: Identifies and validates workflows used as tools.
*   **Skill Resolution**: Resolves references to skills.
*   **Policy Enforcement**: Applies policies to the agent's configuration.

### AgentPublishService

The `AgentPublishService` handles the publication of agent configurations. When an agent is published, its configuration is finalized and made available for execution. This involves:
*   **Version Management**: Creating new versions of agent configurations.
*   **Snapshotting**: Creating immutable snapshots of agent configurations, skills, and tools.
*   **Activation**: Making the published agent active for production environments.

```mermaid
graph TD
    subgraph "Configuration & Publish Services"
        AgentsService["AgentsService"] --> AgentConfigPreparationService["AgentConfigPreparationService"]
        AgentsService --> AgentPublishService["AgentPublishService"]
        AgentConfigPreparationService --> CredentialsService["CredentialsService"]
        AgentConfigPreparationService --> WorkflowRepository["WorkflowRepository"]
        AgentPublishService --> AgentRepository["AgentRepository"]
    end
```
**Diagram: Agent Configuration and Publication Flow**
Sources:
- [packages/cli/src/modules/agents/agents.service.ts:130-949]()
- [packages/cli/src/modules/agents/agent-publish.service.ts:1-100]()

---

## Runtime Reconstruction and Caching

The `AgentRuntimeReconstructionService` [packages/cli/src/modules/agents/agent-runtime-reconstruction.service.ts:123-1484]() is crucial for building an executable `RuntimeAgent` instance from a stored `AgentJsonConfig`. This process involves:
*   **Tool Resolution**: Resolving and building all tools referenced in the agent's configuration, including workflow tools, custom tools, and integration-specific tools.
*   **Credential Provisioning**: Setting up a `CredentialProvider` to allow the agent to access necessary credentials securely.
*   **Memory Configuration**: Configuring the agent's memory system using `N8nMemory` for persistent conversation history.
*   **Sandbox Setup**: Preparing the execution environment via `AgentSandboxRuntimeService`.
*   **Sub-Agent Delegation**: Handling delegation to sub-agents by creating delegate sub-agent tool instances.

The `AgentRuntimeCacheService` stores reconstructed agent runtimes to avoid redundant reconstruction overhead. It caches `RuntimeAgent` instances based on the agent's configuration hash and runtime profile (`top-level`, `sub-agent`, `inline`) [packages/cli/src/modules/agents/agent-runtime-reconstruction.service.ts:123-1484]().

```mermaid
graph TD
    subgraph "Runtime Space"
        AgentExecutionOrchestratorService["AgentExecutionOrchestratorService"] --> AgentRuntimeCacheService["AgentRuntimeCacheService"]
        AgentRuntimeCacheService -->|Cache Miss| AgentRuntimeReconstructionService["AgentRuntimeReconstructionService"]
        AgentRuntimeReconstructionService --> RuntimeAgent["RuntimeAgent"]
        AgentRuntimeReconstructionService --> ToolRegistry["ToolRegistry"]
        AgentRuntimeReconstructionService --> N8nMemory["N8nMemory"]
    end
```
**Diagram: Agent Runtime Reconstruction and Caching**
Sources:
- [packages/cli/src/modules/agents/agent-runtime-reconstruction.service.ts:123-1484]()
- [packages/cli/src/modules/agents/agent-runtime-cache.service.ts:1-100]()

---

## Execution Orchestrator

The `AgentExecutionOrchestratorService` [packages/cli/src/modules/agents/agent-execution-orchestrator.service.ts:39-1887]() is the core component for managing the execution of agent turns. It acts as the central coordinator for all agent interactions.

Key functionalities include:
*   **Turn Execution**: Delegates turn execution to `AgentTurnExecutionService`.
*   **Runtime Acquisition**: Obtains the appropriate `RuntimeAgent` instance.
*   **Execution Recording**: Records interactions using `AgentExecutionService`.
*   **Budget Guardrails**: Applies budget limits using `withBudgetGuardrail` [packages/cli/src/modules/agents/agent-execution-orchestrator.service.ts:61-61]().
*   **Concurrency Control**: Uses `LockService` to prevent concurrent turns on the same thread.

```mermaid
graph TD
    subgraph "Execution Pipeline"
        Client["Client / Integration"] --> AgentExecutionOrchestratorService["AgentExecutionOrchestratorService"]
        AgentExecutionOrchestratorService --> AgentRuntimeCacheService["AgentRuntimeCacheService"]
        AgentExecutionOrchestratorService --> AgentTurnExecutionService["AgentTurnExecutionService"]
        AgentExecutionOrchestratorService --> AgentExecutionService["AgentExecutionService"]
    end
```
**Diagram: Execution Orchestrator Flow**
Sources:
- [packages/cli/src/modules/agents/agent-execution-orchestrator.service.ts:39-1887]()

---

## Turn Execution

The `AgentTurnExecutionService` executes a single turn of an agent's interaction. It takes a `RuntimeAgent` and an input message, coordinating reasoning, tool calls, and response generation.

Key steps:
1.  **Input Processing**: Prepares user messages and attachments.
2.  **Agent Run**: Invokes `RuntimeAgent.run()` or `RuntimeAgent.resume()`.
3.  **Tool Execution**: Facilitates execution of invoked tools.
4.  **Checkpointing**: Uses `N8NCheckpointStorage` for suspensions.
5.  **Output Streaming**: Streams output chunks as `AgentExecutionStreamChunk`.

```mermaid
graph TD
    subgraph "Turn Execution Pipeline"
        AgentExecutionOrchestratorService --> AgentTurnExecutionService["AgentTurnExecutionService"]
        AgentTurnExecutionService --> RuntimeAgent["RuntimeAgent"]
        RuntimeAgent --> N8NCheckpointStorage["N8NCheckpointStorage"]
    end
```
**Diagram: Turn Execution Flow**
Sources:
- [packages/cli/src/modules/agents/agent-turn-execution.service.ts:1-150]()

---

## Message Queue

The `AgentMessageQueueService` handles inbound messages from chat integrations asynchronously and reliably.

*   **Enqueueing**: Messages are added via `enqueue`.
*   **Claiming**: Workers claim messages for processing.
*   **Consumption**: `consumeQueuedMessage` processes messages into agent turns.
*   **Persistence**: Backed by `AgentMessageQueueRepository`.

```mermaid
graph TD
    subgraph "Messaging Infrastructure"
        ChatIntegration --> AgentMessageQueueService["AgentMessageQueueService"]
        AgentMessageQueueService --> AgentMessageQueueRepository["AgentMessageQueueRepository"]
        AgentMessageQueueRepository --> Database["Database"]
    end
```
**Diagram: Message Queue Flow**
Sources:
- [packages/cli/src/modules/agents/agent-message-queue.service.ts:1-100]()

---

## Skills Service

The `AgentSkillRefsService` manages skills associated with agents.

*   **Skill Resolution**: Resolves tool/skill implementations during runtime reconstruction.
*   **Skill Management**: Supports CRUD operations for agent skills.

```mermaid
graph TD
    subgraph "Skills Subsystem"
        AgentsService --> AgentSkillRefsService["AgentSkillRefsService"]
        AgentSkillRefsService --> AgentRuntimeReconstructionService["AgentRuntimeReconstructionService"]
    end
```
**Diagram: Skills Management Architecture**
Sources:
- [packages/cli/src/modules/agents/agents.service.ts:130-949]()

---

## Builder Tools

The `AgentsBuilderToolsService` [packages/cli/src/modules/agents/builder/agents-builder-tools.service.ts:43-1825]() provides tools for the Agent Builder UI.

Examples include:
*   `agent_builder_write_config`
*   `agent_builder_patch_config`
*   `agent_builder_create_skills`
*   `agent_builder_verify_mcp_server`

```mermaid
graph TD
    subgraph "Builder Tools Subsystem"
        AgentBuilderUI["Frontend Editor UI"] --> AgentsBuilderToolsService["AgentsBuilderToolsService"]
        AgentsBuilderToolsService --> AgentConfigService["AgentConfigService"]
        AgentsBuilderToolsService --> AgentSkillsService["AgentSkillsService"]
    end
```
**Diagram: Builder Tools Interaction**
Sources:
- [packages/cli/src/modules/agents/builder/agents-builder-tools.service.ts:43-1825]()

---

## Chat Integrations (Slack, WhatsApp) via Agent Chat Bridge

The `AgentChatBridge` [packages/cli/src/modules/agents/integrations/agent-chat-bridge.ts:67-1525]() connects n8n agents to external chat platforms (Slack, WhatsApp, etc.).

*   **Inbound Message Handling**: Processes incoming platform messages, checks for commands like `/new`.
*   **Outbound Message Streaming**: Consumes stream chunks and translates them via `ComponentMapper`.
*   **Session Management**: Rotates and tracks conversation thread IDs.
*   **HITL Approvals**: Handles suspensions for human-in-the-loop actions.

```mermaid
graph TD
    subgraph "Chat Bridge Subsystem"
        ChatPlatform["Chat Platform (Slack/WhatsApp)"] --> ChatIntegrationRegistry["ChatIntegrationRegistry"]
        ChatIntegrationRegistry --> AgentChatBridge["AgentChatBridge"]
        AgentChatBridge --> AgentMessageQueueService["AgentMessageQueueService"]
        AgentChatBridge --> ComponentMapper["ComponentMapper"]
    end
```
**Diagram: Agent Chat Bridge Architecture**
Sources:
- [packages/cli/src/modules/agents/integrations/agent-chat-bridge.ts:67-1525]()

---

