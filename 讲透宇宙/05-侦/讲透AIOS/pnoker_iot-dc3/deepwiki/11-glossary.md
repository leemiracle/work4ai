<!-- source: DeepWiki mcp.deepwiki.com · repo pnoker/iot-dc3 · page 11 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.txt](LICENSE.txt)
- [Makefile](Makefile)
- [README.ai.md](README.ai.md)
- [README.es.md](README.es.md)
- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.ru.md](README.ru.md)
- [README.vi.md](README.vi.md)
- [README.zh.md](README.zh.md)
- [dc3-center/dc3-center-auth/pom.xml](dc3-center/dc3-center-auth/pom.xml)
- [dc3-center/dc3-center-data/pom.xml](dc3-center/dc3-center-data/pom.xml)
- [dc3-center/dc3-center-manager/pom.xml](dc3-center/dc3-center-manager/pom.xml)
- [dc3-center/pom.xml](dc3-center/pom.xml)
- [dc3-common/dc3-common-agentic/pom.xml](dc3-common/dc3-common-agentic/pom.xml)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/ChatClientConfig.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/ChatClientConfig.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/ChatClientFactory.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/ChatClientFactory.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/MessageChatMemoryRepository.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/MessageChatMemoryRepository.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/model/AgenticMessageContent.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/model/AgenticMessageContent.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticChatRequestPreparer.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticChatRequestPreparer.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticChatResponseCodec.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticChatResponseCodec.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticMessageRecorder.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticMessageRecorder.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticPromptBuilder.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticPromptBuilder.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/AgenticChatServiceImpl.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/AgenticChatServiceImpl.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/runtime/AgenticToolTracingCallback.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/runtime/AgenticToolTracingCallback.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/runtime/AgenticToolTracingCallbackProvider.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/runtime/AgenticToolTracingCallbackProvider.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/tools/PointValueTool.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/tools/PointValueTool.java)
- [dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/config/ChatClientConfigTest.java](dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/config/ChatClientConfigTest.java)
- [dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/chat/AgenticChatResponseCodecTest.java](dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/chat/AgenticChatResponseCodecTest.java)
- [dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/chat/AgenticPromptBuilderTest.java](dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/chat/AgenticPromptBuilderTest.java)
- [dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/runtime/AgenticToolTracingCallbackTest.java](dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/runtime/AgenticToolTracingCallbackTest.java)
- [dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/tools/PointValueToolTest.java](dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/tools/PointValueToolTest.java)
- [dc3-common/dc3-common-api/pom.xml](dc3-common/dc3-common-api/pom.xml)
- [dc3-common/dc3-common-auth/pom.xml](dc3-common/dc3-common-auth/pom.xml)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/OAuthMcpRuntimeService.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/OAuthMcpRuntimeService.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImpl.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImpl.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/McpManagementController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/McpManagementController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/OAuthController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/OAuthController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpAuditCommand.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpAuditCommand.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpConnectionRecord.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpConnectionRecord.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpToolRecord.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpToolRecord.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/OAuthClientRegistrationRequestVO.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/OAuthClientRegistrationRequestVO.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/OAuthClientRegistrationResponseVO.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/OAuthClientRegistrationResponseVO.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/mapper/OAuthMcpMapper.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/mapper/OAuthMcpMapper.java)
- [dc3-common/dc3-common-auth/src/main/resources/mapping/IdentityAuditLogMapper.xml](dc3-common/dc3-common-auth/src/main/resources/mapping/IdentityAuditLogMapper.xml)
- [dc3-common/dc3-common-auth/src/main/resources/mapping/OAuthMcpMapper.xml](dc3-common/dc3-common-auth/src/main/resources/mapping/OAuthMcpMapper.xml)
- [dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImplTest.java](dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImplTest.java)
- [dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/ToolQualityMergeTest.java](dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/ToolQualityMergeTest.java)
- [dc3-common/dc3-common-constant/pom.xml](dc3-common/dc3-common-constant/pom.xml)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/service/AgenticConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/service/AgenticConstant.java)
- [dc3-common/dc3-common-dal/pom.xml](dc3-common/dc3-common-dal/pom.xml)
- [dc3-common/dc3-common-data/pom.xml](dc3-common/dc3-common-data/pom.xml)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/DashboardService.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/DashboardService.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/SystemHealthService.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/SystemHealthService.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/MessageRenderServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/MessageRenderServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DashboardServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DashboardServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/SystemHealthServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/SystemHealthServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DashboardController.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DashboardController.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertActivityCellVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertActivityCellVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertBulkConfirmVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertBulkConfirmVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertItemVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertItemVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertStatsVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertStatsVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertTypeBucketVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertTypeBucketVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/LatestPointValueVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/LatestPointValueVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/SystemHealthVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/SystemHealthVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/TimeseriesPointVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/TimeseriesPointVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/TopEntityVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/TopEntityVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/mapper/AlertMapper.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/mapper/AlertMapper.java)
- [dc3-common/dc3-common-data/src/main/resources/mapping/AlertMapper.xml](dc3-common/dc3-common-data/src/main/resources/mapping/AlertMapper.xml)
- [dc3-common/dc3-common-driver/pom.xml](dc3-common/dc3-common-driver/pom.xml)
- [dc3-common/dc3-common-gateway/pom.xml](dc3-common/dc3-common-gateway/pom.xml)
- [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/mcp/McpGatewayController.java](dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/mcp/McpGatewayController.java)
- [dc3-common/dc3-common-gateway/src/main/resources/application-gateway.yml](dc3-common/dc3-common-gateway/src/main/resources/application-gateway.yml)
- [dc3-common/dc3-common-gateway/src/test/java/io/github/pnoker/common/gateway/mcp/McpGatewayControllerTest.java](dc3-common/dc3-common-gateway/src/test/java/io/github/pnoker/common/gateway/mcp/McpGatewayControllerTest.java)
- [dc3-common/dc3-common-gateway/src/test/java/io/github/pnoker/common/gateway/mcp/McpGatewayPropertiesTest.java](dc3-common/dc3-common-gateway/src/test/java/io/github/pnoker/common/gateway/mcp/McpGatewayPropertiesTest.java)
- [dc3-common/dc3-common-manager/pom.xml](dc3-common/dc3-common-manager/pom.xml)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/entity/vo/TopicVO.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/entity/vo/TopicVO.java)
- [dc3-common/dc3-common-model/pom.xml](dc3-common/dc3-common-model/pom.xml)
- [dc3-common/dc3-common-model/src/main/java/io/github/pnoker/common/entity/dto/McpIntrospectResponseDTO.java](dc3-common/dc3-common-model/src/main/java/io/github/pnoker/common/entity/dto/McpIntrospectResponseDTO.java)
- [dc3-common/dc3-common-mqtt/pom.xml](dc3-common/dc3-common-mqtt/pom.xml)
- [dc3-common/dc3-common-public/pom.xml](dc3-common/dc3-common-public/pom.xml)
- [dc3-common/dc3-common-thread/pom.xml](dc3-common/dc3-common-thread/pom.xml)
- [dc3-common/dc3-common-web/pom.xml](dc3-common/dc3-common-web/pom.xml)
- [dc3-common/pom.xml](dc3-common/pom.xml)
- [dc3-db/dc3-db-core/README.md](dc3-db/dc3-db-core/README.md)
- [dc3-db/dc3-db-mariadb/README.md](dc3-db/dc3-db-mariadb/README.md)
- [dc3-db/dc3-db-mysql/README.md](dc3-db/dc3-db-mysql/README.md)
- [dc3-db/dc3-db-mysql/src/main/resources/META-INF/spring.factories](dc3-db/dc3-db-mysql/src/main/resources/META-INF/spring.factories)
- [dc3-db/dc3-db-mysql/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports](dc3-db/dc3-db-mysql/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports)
- [dc3-db/dc3-db-postgres/README.md](dc3-db/dc3-db-postgres/README.md)
- [dc3-db/dc3-db-postgres/pom.xml](dc3-db/dc3-db-postgres/pom.xml)
- [dc3-db/dc3-db-postgres/src/main/java/io/github/pnoker/common/config/ActivePostgresProfileConfig.java](dc3-db/dc3-db-postgres/src/main/java/io/github/pnoker/common/config/ActivePostgresProfileConfig.java)
- [dc3-db/dc3-db-postgres/src/main/java/io/github/pnoker/common/config/PostgresDbAutoConfiguration.java](dc3-db/dc3-db-postgres/src/main/java/io/github/pnoker/common/config/PostgresDbAutoConfiguration.java)
- [dc3-db/dc3-db-postgres/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports](dc3-db/dc3-db-postgres/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports)
- [dc3-db/dc3-db-tck/README.md](dc3-db/dc3-db-tck/README.md)
- [dc3-driver/dc3-driver-can/src/main/java/io/github/pnoker/driver/service/impl/CanDriverCustomServiceImpl.java](dc3-driver/dc3-driver-can/src/main/java/io/github/pnoker/driver/service/impl/CanDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-http/src/main/java/io/github/pnoker/driver/service/impl/HttpDriverCustomServiceImpl.java](dc3-driver/dc3-driver-http/src/main/java/io/github/pnoker/driver/service/impl/HttpDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-listening-virtual/pom.xml](dc3-driver/dc3-driver-listening-virtual/pom.xml)
- [dc3-driver/dc3-driver-modbus-tcp/pom.xml](dc3-driver/dc3-driver-modbus-tcp/pom.xml)
- [dc3-driver/dc3-driver-mqtt/pom.xml](dc3-driver/dc3-driver-mqtt/pom.xml)
- [dc3-driver/dc3-driver-opc-da/pom.xml](dc3-driver/dc3-driver-opc-da/pom.xml)
- [dc3-driver/dc3-driver-opc-ua/pom.xml](dc3-driver/dc3-driver-opc-ua/pom.xml)
- [dc3-driver/dc3-driver-plcs7/pom.xml](dc3-driver/dc3-driver-plcs7/pom.xml)
- [dc3-driver/dc3-driver-virtual/pom.xml](dc3-driver/dc3-driver-virtual/pom.xml)
- [dc3-driver/pom.xml](dc3-driver/pom.xml)
- [dc3-gateway/pom.xml](dc3-gateway/pom.xml)
- [dc3-mq/dc3-mq-activemq/README.md](dc3-mq/dc3-mq-activemq/README.md)
- [dc3-mq/dc3-mq-core/README.md](dc3-mq/dc3-mq-core/README.md)
- [dc3-mq/dc3-mq-kafka/README.md](dc3-mq/dc3-mq-kafka/README.md)
- [dc3-mq/dc3-mq-mqtt/README.md](dc3-mq/dc3-mq-mqtt/README.md)
- [dc3-mq/dc3-mq-pulsar/README.md](dc3-mq/dc3-mq-pulsar/README.md)
- [dc3-mq/dc3-mq-rabbitmq/README.md](dc3-mq/dc3-mq-rabbitmq/README.md)
- [dc3-tsdb/dc3-tsdb-tck/pom.xml](dc3-tsdb/dc3-tsdb-tck/pom.xml)
- [dc3-tsdb/dc3-tsdb-tck/src/test/java/io/github/pnoker/common/tsdb/tck/TdengineContractTest.java](dc3-tsdb/dc3-tsdb-tck/src/test/java/io/github/pnoker/common/tsdb/tck/TdengineContractTest.java)
- [dc3-tsdb/dc3-tsdb-tdengine/pom.xml](dc3-tsdb/dc3-tsdb-tdengine/pom.xml)
- [dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/TdengineTsdbStore.java](dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/TdengineTsdbStore.java)
- [dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/config/TdengineTsdbAutoConfiguration.java](dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/config/TdengineTsdbAutoConfiguration.java)
- [dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/config/TdengineTsdbProperties.java](dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/config/TdengineTsdbProperties.java)
- [dc3-tsdb/dc3-tsdb-tdengine/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports](dc3-tsdb/dc3-tsdb-tdengine/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports)
- [dc3-tsdb/pom.xml](dc3-tsdb/pom.xml)
- [dc3/bin/changelog.py](dc3/bin/changelog.py)
- [dc3/doc/CHANGE.md](dc3/doc/CHANGE.md)
- [dc3/doc/DEPLOYMENT.md](dc3/doc/DEPLOYMENT.md)
- [dc3/doc/README.md](dc3/doc/README.md)
- [dc3/doc/TITLE.md](dc3/doc/TITLE.md)
- [dc3/doc/USAGE.md](dc3/doc/USAGE.md)
- [docs/design/mq-abstraction.md](docs/design/mq-abstraction.md)
- [docs/design/tsdb-abstraction.md](docs/design/tsdb-abstraction.md)
- [pom.xml](pom.xml)

</details>



This glossary provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the IoT-DC3 platform. It serves as a technical reference for onboarding engineers to bridge the gap between industrial IoT domain knowledge and the specific architectural implementation of this platform.

## Core System Entities

### Device
A physical or logical entity that provides data or accepts commands. In IoT-DC3, a `Device` is an instance of a `Profile` and is associated with a specific `Driver`.
*   **Implementation**: Represented by the `Device` model in `dc3-common-model`.
*   **Sources**: [AGENTS.md:36-36](), [README.md:97-110]()

### Driver
A protocol adapter responsible for communicating with field devices. Drivers are built using the `dc3-common-driver` SDK and handle the translation between protocol-specific payloads (e.g., Modbus, OPC UA) and the internal IoT-DC3 data format.
*   **Implementation**: Modules under `dc3-driver/` (e.g., `dc3-driver-mqtt`, `dc3-driver-modbus-tcp`).
*   **Sources**: [dc3-driver/pom.xml:31-33](), [AGENTS.md:39-39]()

### Profile
A template or blueprint that defines a set of `Points` (data points). Multiple `Devices` can share the same `Profile` to inherit its data structure and configuration.
*   **Implementation**: Managed by `dc3-center-manager`.
*   **Sources**: [AGENTS.md:36-36]()

### Point
The smallest unit of telemetry data, representing a single sensor value or state (e.g., temperature, humidity, switch status).
*   **Implementation**: Defined in `dc3-common-model` and collected by drivers.
*   **Sources**: [AGENTS.md:36-36](), [dc3-center/dc3-center-data/pom.xml:31-34]()

## Architectural Concepts

### Agentic Center
An AI-powered orchestration layer based on **Spring AI**. it enables natural-language interaction with the IoT platform, allowing Large Language Models (LLMs) to query device data and execute commands via Tool Calling.
*   **Key Classes**: `AgenticChatServiceImpl` [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/AgenticChatServiceImpl.java:1-30](), `ChatClientConfig` [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/ChatClientConfig.java:1-25]().
*   **Sources**: [README.md:112-123](), [AGENTS.md:38-38]()

### Facade
A design pattern used for inter-service communication. All cross-service calls (e.g., between `dc3-center-data` and `dc3-center-manager`) must go through a `Facade` interface, typically implemented using gRPC.
*   **Module**: `dc3-common-facade` and `dc3-common-facade-grpc`.
*   **Sources**: [README.md:88-90](), [AGENTS.md:49-49]()

### Multi-Tenancy
A hard requirement where data and access are isolated by `tenantId`. Isolation is enforced across the database (PostgreSQL), cache (Redis), and API layers.
*   **Implementation**: `TenantOwned` marker interface in `dc3-common-public`.
*   **Sources**: [AGENTS.md:115-122](), [README.md:134-139]()

## Domain to Code Mapping

The following diagrams illustrate how natural language concepts map to specific code entities and service boundaries.

### Telemetry Data Flow
Title: "Telemetry Data Path: Device to Storage"
```mermaid
graph TD
    subgraph "Field Layer"
        "Physical Device" -- "Protocol (Modbus/MQTT)" --> DRV["dc3-driver-*"]
    end

    subgraph "Driver SDK (dc3-common-driver)"
        DRV -->|"PointValue"| MQ_PUB["MqTopic (Logical Topic)"]
    end

    subgraph "Messaging Layer"
        MQ_PUB -->|"AMQP/Kafka"| MQ_BROKER["Message Broker (RabbitMQ)"]
    end

    subgraph "Center Layer"
        MQ_BROKER --> DATA_SVC["dc3-center-data"]
        DATA_SVC -->|"TsdbStore SPI"| TSDB["Time-Series DB (TimescaleDB)"]
    end
```
**Sources**: [dc3-center/dc3-center-data/pom.xml:31-34](), [README.md:134-136](), [AGENTS.md:58-60]()

### AI Command Execution
Title: "AI Agentic Tool Calling Flow"
```mermaid
graph LR
    subgraph "Client Space"
        User["Natural Language Query"] --> WEB["dc3-web (Vue 3)"]
    end

    subgraph "Agentic Center (dc3-center-agentic)"
        WEB --> AGENT["AgenticChatServiceImpl"]
        AGENT -->|"Spring AI"| LLM["Large Language Model"]
        LLM -->|"Tool Call"| TOOL["DeviceControlTool"]
    end

    subgraph "Manager & Data Centers"
        TOOL -->|"gRPC Facade"| MGR["dc3-center-manager"]
        TOOL -->|"gRPC Facade"| DATA["dc3-center-data"]
    end
```
**Sources**: [README.md:112-123](), [AGENTS.md:38-38](), [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/AgenticChatServiceImpl.java:1-30]()

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BO** | Business Object. Used within the `Service` layer for business logic. | `BaseBO` [AGENTS.md:90-90]() |
| **DO** | Data Object. Used by MyBatis-Plus `Mapper` for database persistence. | `BaseMapper<DO>` [AGENTS.md:79-80]() |
| **VO** | View Object. The data shape returned by REST `Controllers`. | `BaseVO` [AGENTS.md:90-90]() |
| **MCP** | Model Context Protocol. Used for AI agent tool integration. | `McpGatewayController` [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/mcp/McpGatewayController.java:1-25]() |
| **TSDB** | Time-Series Database. Pluggable storage for point values. | `dc3-tsdb` [AGENTS.md:59-59]() |
| **MQ** | Message Queue. Pluggable abstraction for service communication. | `dc3-mq` [AGENTS.md:58-58]() |
| **DAL** | Data Access Layer. Shared services for groups and labels. | `dc3-common-dal` [AGENTS.md:85-85]() |

**Sources**: [AGENTS.md:73-81](), [AGENTS.md:85-93](), [README.md:88-90]()