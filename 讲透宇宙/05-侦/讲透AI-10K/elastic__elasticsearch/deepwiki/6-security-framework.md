<!-- source: DeepWiki mcp.deepwiki.com · repo elastic/elasticsearch · page 6 Security Framework · fetched 2026-11-19 -->

# Security Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/elasticsearch-plugins/discovery-ec2-usage.md](docs/reference/elasticsearch-plugins/discovery-ec2-usage.md)
- [docs/reference/elasticsearch-plugins/index.md](docs/reference/elasticsearch-plugins/index.md)
- [docs/reference/elasticsearch/configuration-reference/index.md](docs/reference/elasticsearch/configuration-reference/index.md)
- [docs/reference/elasticsearch/configuration-reference/indexing-pressure-settings.md](docs/reference/elasticsearch/configuration-reference/indexing-pressure-settings.md)
- [docs/reference/elasticsearch/configuration-reference/path.md](docs/reference/elasticsearch/configuration-reference/path.md)
- [docs/reference/elasticsearch/index-lifecycle-actions/index.md](docs/reference/elasticsearch/index-lifecycle-actions/index.md)
- [docs/reference/elasticsearch/index-settings/_snippets/serverless-availability.md](docs/reference/elasticsearch/index-settings/_snippets/serverless-availability.md)
- [docs/reference/elasticsearch/index-settings/data-tier-allocation.md](docs/reference/elasticsearch/index-settings/data-tier-allocation.md)
- [docs/reference/elasticsearch/index-settings/history-retention.md](docs/reference/elasticsearch/index-settings/history-retention.md)
- [docs/reference/elasticsearch/index-settings/index.md](docs/reference/elasticsearch/index-settings/index.md)
- [docs/reference/elasticsearch/index-settings/store.md](docs/reference/elasticsearch/index-settings/store.md)
- [docs/reference/elasticsearch/mapping-reference/index.md](docs/reference/elasticsearch/mapping-reference/index.md)
- [docs/reference/elasticsearch/mapping-reference/mapping-source-field.md](docs/reference/elasticsearch/mapping-reference/mapping-source-field.md)
- [docs/reference/elasticsearch/roles.md](docs/reference/elasticsearch/roles.md)
- [docs/reference/elasticsearch/security-privileges.md](docs/reference/elasticsearch/security-privileges.md)
- [docs/reference/query-languages/eql/eql-function-ref.md](docs/reference/query-languages/eql/eql-function-ref.md)
- [docs/reference/query-languages/index.md](docs/reference/query-languages/index.md)
- [docs/reference/search/search-your-data/semantic-text-hybrid-search](docs/reference/search/search-your-data/semantic-text-hybrid-search)
- [modules/apm/src/main/java/org/elasticsearch/telemetry/apm/internal/instrumentation/OtelAttributesGetter.java](modules/apm/src/main/java/org/elasticsearch/telemetry/apm/internal/instrumentation/OtelAttributesGetter.java)
- [modules/apm/src/test/java/org/elasticsearch/telemetry/apm/internal/instrumentation/APMHttpServerInstrumentationTests.java](modules/apm/src/test/java/org/elasticsearch/telemetry/apm/internal/instrumentation/APMHttpServerInstrumentationTests.java)
- [modules/kibana/build.gradle](modules/kibana/build.gradle)
- [modules/kibana/src/internalClusterTest/java/org/elasticsearch/kibana/KibanaThreadPoolIT.java](modules/kibana/src/internalClusterTest/java/org/elasticsearch/kibana/KibanaThreadPoolIT.java)
- [modules/kibana/src/javaRestTest/java/org/elasticsearch/kibana/KibanaSystemIndexIT.java](modules/kibana/src/javaRestTest/java/org/elasticsearch/kibana/KibanaSystemIndexIT.java)
- [modules/kibana/src/main/java/module-info.java](modules/kibana/src/main/java/module-info.java)
- [modules/kibana/src/main/java/org/elasticsearch/kibana/KibanaPlugin.java](modules/kibana/src/main/java/org/elasticsearch/kibana/KibanaPlugin.java)
- [modules/kibana/src/main/resources/org/elasticsearch/kibana/kibana-change-history.json](modules/kibana/src/main/resources/org/elasticsearch/kibana/kibana-change-history.json)
- [modules/kibana/src/main/resources/org/elasticsearch/kibana/workflows-events.json](modules/kibana/src/main/resources/org/elasticsearch/kibana/workflows-events.json)
- [modules/kibana/src/main/resources/org/elasticsearch/kibana/workflows-execution-data-stream-logs.json](modules/kibana/src/main/resources/org/elasticsearch/kibana/workflows-execution-data-stream-logs.json)
- [modules/kibana/src/test/java/org/elasticsearch/kibana/KibanaPluginTests.java](modules/kibana/src/test/java/org/elasticsearch/kibana/KibanaPluginTests.java)
- [modules/transport-netty4/src/main/java/org/elasticsearch/http/netty4/Netty4HttpRequest.java](modules/transport-netty4/src/main/java/org/elasticsearch/http/netty4/Netty4HttpRequest.java)
- [modules/transport-netty4/src/test/java/org/elasticsearch/http/netty4/Netty4HttpRequestTests.java](modules/transport-netty4/src/test/java/org/elasticsearch/http/netty4/Netty4HttpRequestTests.java)
- [qa/ccs-common-rest/src/yamlRestTest/resources/roles.yml](qa/ccs-common-rest/src/yamlRestTest/resources/roles.yml)
- [qa/custom-rest-controller/src/javaRestTest/java/co/elastic/elasticsearch/test/CustomRestPlugin.java](qa/custom-rest-controller/src/javaRestTest/java/co/elastic/elasticsearch/test/CustomRestPlugin.java)
- [qa/rolling-upgrade/src/javaRestTest/java/org/elasticsearch/upgrades/FailureStoreUpgradeIT.java](qa/rolling-upgrade/src/javaRestTest/java/org/elasticsearch/upgrades/FailureStoreUpgradeIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/document/DocumentActionsIT.java](server/src/internalClusterTest/java/org/elasticsearch/document/DocumentActionsIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/explain/ExplainActionIT.java](server/src/internalClusterTest/java/org/elasticsearch/explain/ExplainActionIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/get/GetActionIT.java](server/src/internalClusterTest/java/org/elasticsearch/get/GetActionIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/mget/SimpleMgetIT.java](server/src/internalClusterTest/java/org/elasticsearch/mget/SimpleMgetIT.java)
- [server/src/main/java/org/elasticsearch/action/ActionModule.java](server/src/main/java/org/elasticsearch/action/ActionModule.java)
- [server/src/main/java/org/elasticsearch/action/IndicesRequest.java](server/src/main/java/org/elasticsearch/action/IndicesRequest.java)
- [server/src/main/java/org/elasticsearch/action/ResolvedIndexExpression.java](server/src/main/java/org/elasticsearch/action/ResolvedIndexExpression.java)
- [server/src/main/java/org/elasticsearch/action/ResolvedIndexExpressions.java](server/src/main/java/org/elasticsearch/action/ResolvedIndexExpressions.java)
- [server/src/main/java/org/elasticsearch/action/admin/cluster/shards/TransportClusterSearchShardsAction.java](server/src/main/java/org/elasticsearch/action/admin/cluster/shards/TransportClusterSearchShardsAction.java)
- [server/src/main/java/org/elasticsearch/action/admin/indices/resolve/ResolveIndexAction.java](server/src/main/java/org/elasticsearch/action/admin/indices/resolve/ResolveIndexAction.java)
- [server/src/main/java/org/elasticsearch/action/bulk/BulkRequestParser.java](server/src/main/java/org/elasticsearch/action/bulk/BulkRequestParser.java)
- [server/src/main/java/org/elasticsearch/cluster/metadata/IndexAbstractionResolver.java](server/src/main/java/org/elasticsearch/cluster/metadata/IndexAbstractionResolver.java)
- [server/src/main/java/org/elasticsearch/cluster/metadata/IndexNameExpressionResolver.java](server/src/main/java/org/elasticsearch/cluster/metadata/IndexNameExpressionResolver.java)
- [server/src/main/java/org/elasticsearch/http/HttpRequest.java](server/src/main/java/org/elasticsearch/http/HttpRequest.java)
- [server/src/main/java/org/elasticsearch/plugins/interceptor/RestServerActionPlugin.java](server/src/main/java/org/elasticsearch/plugins/interceptor/RestServerActionPlugin.java)
- [server/src/main/java/org/elasticsearch/rest/action/document/RestBulkAction.java](server/src/main/java/org/elasticsearch/rest/action/document/RestBulkAction.java)
- [server/src/main/java/org/elasticsearch/search/crossproject/CrossProjectIndexExpressionsRewriter.java](server/src/main/java/org/elasticsearch/search/crossproject/CrossProjectIndexExpressionsRewriter.java)
- [server/src/main/java/org/elasticsearch/search/crossproject/CrossProjectIndexResolutionValidator.java](server/src/main/java/org/elasticsearch/search/crossproject/CrossProjectIndexResolutionValidator.java)
- [server/src/main/java/org/elasticsearch/search/crossproject/CrossProjectModeDecider.java](server/src/main/java/org/elasticsearch/search/crossproject/CrossProjectModeDecider.java)
- [server/src/main/java/org/elasticsearch/search/crossproject/NoMatchingProjectException.java](server/src/main/java/org/elasticsearch/search/crossproject/NoMatchingProjectException.java)
- [server/src/main/java/org/elasticsearch/search/crossproject/ProjectRoutingInfo.java](server/src/main/java/org/elasticsearch/search/crossproject/ProjectRoutingInfo.java)
- [server/src/main/java/org/elasticsearch/search/crossproject/ProjectTags.java](server/src/main/java/org/elasticsearch/search/crossproject/ProjectTags.java)
- [server/src/main/resources/transport/definitions/referable/esql_datasource_privilege.csv](server/src/main/resources/transport/definitions/referable/esql_datasource_privilege.csv)
- [server/src/main/resources/transport/definitions/referable/no_matching_project_exception.csv](server/src/main/resources/transport/definitions/referable/no_matching_project_exception.csv)
- [server/src/main/resources/transport/definitions/referable/resolved_index_expressions_auth_template.csv](server/src/main/resources/transport/definitions/referable/resolved_index_expressions_auth_template.csv)
- [server/src/test/java/org/elasticsearch/action/ActionModuleTests.java](server/src/test/java/org/elasticsearch/action/ActionModuleTests.java)
- [server/src/test/java/org/elasticsearch/action/ResolvedIndexExpressionsTests.java](server/src/test/java/org/elasticsearch/action/ResolvedIndexExpressionsTests.java)
- [server/src/test/java/org/elasticsearch/action/admin/indices/resolve/ResolveIndexTests.java](server/src/test/java/org/elasticsearch/action/admin/indices/resolve/ResolveIndexTests.java)
- [server/src/test/java/org/elasticsearch/action/bulk/BulkRequestParserTests.java](server/src/test/java/org/elasticsearch/action/bulk/BulkRequestParserTests.java)
- [server/src/test/java/org/elasticsearch/action/bulk/BulkRequestTests.java](server/src/test/java/org/elasticsearch/action/bulk/BulkRequestTests.java)
- [server/src/test/java/org/elasticsearch/cluster/metadata/DateMathExpressionResolverTests.java](server/src/test/java/org/elasticsearch/cluster/metadata/DateMathExpressionResolverTests.java)
- [server/src/test/java/org/elasticsearch/cluster/metadata/IndexAbstractionResolverTests.java](server/src/test/java/org/elasticsearch/cluster/metadata/IndexAbstractionResolverTests.java)
- [server/src/test/java/org/elasticsearch/cluster/metadata/IndexAbstractionTests.java](server/src/test/java/org/elasticsearch/cluster/metadata/IndexAbstractionTests.java)
- [server/src/test/java/org/elasticsearch/cluster/metadata/IndexNameExpressionResolverTests.java](server/src/test/java/org/elasticsearch/cluster/metadata/IndexNameExpressionResolverTests.java)
- [server/src/test/java/org/elasticsearch/cluster/metadata/WildcardExpressionResolverTests.java](server/src/test/java/org/elasticsearch/cluster/metadata/WildcardExpressionResolverTests.java)
- [server/src/test/java/org/elasticsearch/http/AbstractHttpServerTransportTests.java](server/src/test/java/org/elasticsearch/http/AbstractHttpServerTransportTests.java)
- [server/src/test/java/org/elasticsearch/http/TestHttpRequest.java](server/src/test/java/org/elasticsearch/http/TestHttpRequest.java)
- [server/src/test/java/org/elasticsearch/rest/action/document/RestBulkActionTests.java](server/src/test/java/org/elasticsearch/rest/action/document/RestBulkActionTests.java)
- [server/src/test/java/org/elasticsearch/search/crossproject/CrossProjectIndexExpressionsRewriterTests.java](server/src/test/java/org/elasticsearch/search/crossproject/CrossProjectIndexExpressionsRewriterTests.java)
- [server/src/test/java/org/elasticsearch/search/crossproject/CrossProjectIndexResolutionValidatorTests.java](server/src/test/java/org/elasticsearch/search/crossproject/CrossProjectIndexResolutionValidatorTests.java)
- [server/src/test/java/org/elasticsearch/search/crossproject/CrossProjectModeDeciderTests.java](server/src/test/java/org/elasticsearch/search/crossproject/CrossProjectModeDeciderTests.java)
- [test/framework/src/main/java/org/elasticsearch/test/rest/FakeRestRequest.java](test/framework/src/main/java/org/elasticsearch/test/rest/FakeRestRequest.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/ilm/OperationMode.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/ilm/OperationMode.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/action/role/RoleDescriptorRequestValidator.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/action/role/RoleDescriptorRequestValidator.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/action/rolemapping/GetRoleMappingsResponse.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/action/rolemapping/GetRoleMappingsResponse.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/action/rolemapping/PutRoleMappingRequest.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/action/rolemapping/PutRoleMappingRequest.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/action/rolemapping/PutRoleMappingRequestBuilder.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/action/rolemapping/PutRoleMappingRequestBuilder.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authz/AuthorizationEngine.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authz/AuthorizationEngine.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authz/RoleMappingMetadata.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authz/RoleMappingMetadata.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authz/permission/IndicesPermission.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authz/permission/IndicesPermission.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authz/privilege/ClusterPrivilegeResolver.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authz/privilege/ClusterPrivilegeResolver.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authz/privilege/ConfigurableClusterPrivileges.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authz/privilege/ConfigurableClusterPrivileges.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authz/privilege/IndexPrivilege.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authz/privilege/IndexPrivilege.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authz/store/KibanaOwnedReservedRoleDescriptors.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authz/store/KibanaOwnedReservedRoleDescriptors.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authz/store/ReservedRolesStore.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authz/store/ReservedRolesStore.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/user/InternalUsers.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/user/InternalUsers.java)
- [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/user/UsernamesField.java](x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/user/UsernamesField.java)
- [x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/security/action/role/RoleDescriptorRequestValidatorTests.java](x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/security/action/role/RoleDescriptorRequestValidatorTests.java)
- [x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/security/authz/permission/LimitedRoleTests.java](x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/security/authz/permission/LimitedRoleTests.java)
- [x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/security/authz/permission/SimpleRoleTests.java](x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/security/authz/permission/SimpleRoleTests.java)
- [x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/security/authz/privilege/IndexPrivilegeTests.java](x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/security/authz/privilege/IndexPrivilegeTests.java)
- [x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/security/authz/privilege/ManageRolesPrivilegesTests.java](x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/security/authz/privilege/ManageRolesPrivilegesTests.java)
- [x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/security/authz/privilege/PrivilegeTests.java](x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/security/authz/privilege/PrivilegeTests.java)
- [x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/security/authz/store/ReservedRolesStoreTests.java](x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/security/authz/store/ReservedRolesStoreTests.java)
- [x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/security/support/AutomatonPatternsTests.java](x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/security/support/AutomatonPatternsTests.java)
- [x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/security/user/InternalUsersTests.java](x-pack/plugin/core/src/test/java/org/elasticsearch/xpack/core/security/user/InternalUsersTests.java)
- [x-pack/plugin/security/qa/multi-cluster/src/javaRestTest/java/org/elasticsearch/xpack/remotecluster/CrossClusterEsqlRCS1UnavailableRemotesIT.java](x-pack/plugin/security/qa/multi-cluster/src/javaRestTest/java/org/elasticsearch/xpack/remotecluster/CrossClusterEsqlRCS1UnavailableRemotesIT.java)
- [x-pack/plugin/security/qa/multi-cluster/src/javaRestTest/java/org/elasticsearch/xpack/remotecluster/CrossClusterEsqlRCS2UnavailableRemotesIT.java](x-pack/plugin/security/qa/multi-cluster/src/javaRestTest/java/org/elasticsearch/xpack/remotecluster/CrossClusterEsqlRCS2UnavailableRemotesIT.java)
- [x-pack/plugin/security/qa/security-trial/src/javaRestTest/java/org/elasticsearch/xpack/security/failurestore/FailureStoreSecurityRestIT.java](x-pack/plugin/security/qa/security-trial/src/javaRestTest/java/org/elasticsearch/xpack/security/failurestore/FailureStoreSecurityRestIT.java)
- [x-pack/plugin/security/qa/security-trial/src/javaRestTest/java/org/elasticsearch/xpack/security/role/PutRoleRestIT.java](x-pack/plugin/security/qa/security-trial/src/javaRestTest/java/org/elasticsearch/xpack/security/role/PutRoleRestIT.java)
- [x-pack/plugin/security/src/internalClusterTest/java/org/elasticsearch/integration/RoleMappingFileSettingsIT.java](x-pack/plugin/security/src/internalClusterTest/java/org/elasticsearch/integration/RoleMappingFileSettingsIT.java)
- [x-pack/plugin/security/src/internalClusterTest/java/org/elasticsearch/xpack/security/FileSettingsRoleMappingsRestartIT.java](x-pack/plugin/security/src/internalClusterTest/java/org/elasticsearch/xpack/security/FileSettingsRoleMappingsRestartIT.java)
- [x-pack/plugin/security/src/internalClusterTest/java/org/elasticsearch/xpack/security/authc/jwt/JwtRoleMappingsIntegTests.java](x-pack/plugin/security/src/internalClusterTest/java/org/elasticsearch/xpack/security/authc/jwt/JwtRoleMappingsIntegTests.java)
- [x-pack/plugin/security/src/internalClusterTest/java/org/elasticsearch/xpack/security/profile/ProfileCancellationIntegTests.java](x-pack/plugin/security/src/internalClusterTest/java/org/elasticsearch/xpack/security/profile/ProfileCancellationIntegTests.java)
- [x-pack/plugin/security/src/internalClusterTest/java/org/elasticsearch/xpack/security/profile/SecurityDomainIntegTests.java](x-pack/plugin/security/src/internalClusterTest/java/org/elasticsearch/xpack/security/profile/SecurityDomainIntegTests.java)
- [x-pack/plugin/security/src/main/java/module-info.java](x-pack/plugin/security/src/main/java/module-info.java)
- [x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/Security.java](x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/Security.java)
- [x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/action/role/TransportDeleteRoleAction.java](x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/action/role/TransportDeleteRoleAction.java)
- [x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/action/rolemapping/ReservedRoleMappingAction.java](x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/action/rolemapping/ReservedRoleMappingAction.java)
- [x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/action/rolemapping/TransportDeleteRoleMappingAction.java](x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/action/rolemapping/TransportDeleteRoleMappingAction.java)
- [x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/action/rolemapping/TransportGetRoleMappingsAction.java](x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/action/rolemapping/TransportGetRoleMappingsAction.java)
- [x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/action/rolemapping/TransportPutRoleMappingAction.java](x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/action/rolemapping/TransportPutRoleMappingAction.java)
- [x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/authz/AuthorizationService.java](x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/authz/AuthorizationService.java)
- [x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/authz/IndicesAndAliasesResolver.java](x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/authz/IndicesAndAliasesResolver.java)
- [x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/authz/RBACEngine.java](x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/authz/RBACEngine.java)
- [x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/rest/action/rolemapping/RestPutRoleMappingAction.java](x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/rest/action/rolemapping/RestPutRoleMappingAction.java)
- [x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/support/ExtensionComponents.java](x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/support/ExtensionComponents.java)
- [x-pack/plugin/security/src/test/java/org/elasticsearch/test/SecuritySettingsSource.java](x-pack/plugin/security/src/test/java/org/elasticsearch/test/SecuritySettingsSource.java)
- [x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/AbstractLocalStateSecurity.java](x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/AbstractLocalStateSecurity.java)
- [x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/LocalStateSecurity.java](x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/LocalStateSecurity.java)
- [x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/SecurityTests.java](x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/SecurityTests.java)
- [x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/action/reservedstate/ReservedRoleMappingActionTests.java](x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/action/reservedstate/ReservedRoleMappingActionTests.java)
- [x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/action/role/TransportDeleteRoleActionTests.java](x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/action/role/TransportDeleteRoleActionTests.java)
- [x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/action/rolemapping/TransportGetRoleMappingsActionTests.java](x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/action/rolemapping/TransportGetRoleMappingsActionTests.java)
- [x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/action/rolemapping/TransportPutRoleMappingActionTests.java](x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/action/rolemapping/TransportPutRoleMappingActionTests.java)
- [x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/action/user/TransportHasPrivilegesActionTests.java](x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/action/user/TransportHasPrivilegesActionTests.java)
- [x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/authz/AuthorizationServiceTests.java](x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/authz/AuthorizationServiceTests.java)
- [x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/authz/AuthorizedIndicesTests.java](x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/authz/AuthorizedIndicesTests.java)
- [x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/authz/IndicesAndAliasesResolverTests.java](x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/authz/IndicesAndAliasesResolverTests.java)
- [x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/authz/RBACEngineTests.java](x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/authz/RBACEngineTests.java)
- [x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/authz/accesscontrol/IndicesPermissionTests.java](x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/authz/accesscontrol/IndicesPermissionTests.java)
- [x-pack/plugin/src/yamlRestTest/resources/rest-api-spec/test/privileges/11_builtin.yml](x-pack/plugin/src/yamlRestTest/resources/rest-api-spec/test/privileges/11_builtin.yml)

</details>



## Purpose and Scope

The Security Framework provides the authentication and authorization infrastructure for Elasticsearch. It manages user identity verification, Role-Based Access Control (RBAC), and privilege enforcement across cluster operations and index access. 

This page provides a high-level overview of the framework's components, including the security plugin initialization, the core identity model, and the relationship between authentication and authorization.

For detailed information on how roles are resolved and enforced, see [Authorization and Reserved Roles](#6.1). For details on credential verification, realms, and token management, see [Authentication and Token Management](#6.2).

---

## Architecture Overview

The security functionality is primarily implemented in the `security` x-pack plugin. The `Security` class serves as the entry point, coordinating the initialization of various security services, transport interceptors, and action filters.

### System Entry Points Diagram
This diagram maps high-level security processes to the core classes responsible for their execution.

```mermaid
graph TD
    subgraph "Entry Point"
        Security["Security.java<br/>Plugin Initialization"]
    end

    subgraph "Authentication Layer"
        AuthcService["AuthenticationService<br/>Identity Verification"]
        Realms["Realms<br/>LDAP, AD, Native, PKI, etc."]
        TokenService["TokenService<br/>JWT & Session Tokens"]
        ApiKeyService["ApiKeyService<br/>ApiKeyService"]
    end

    subgraph "Identity Model"
        Authentication["Authentication Object<br/>Authenticating & Effective Subjects"]
        Subject["Subject<br/>User + Realm Metadata"]
        User["User<br/>Principal + Roles"]
    end

    subgraph "Authorization Layer"
        AuthzService["AuthorizationService<br/>Privilege Enforcement"]
        RolesStore["CompositeRolesStore<br/>Role Resolution"]
        RBAC["RBACEngine<br/>Access Decisions"]
    end

    Security --> AuthcService
    Security --> AuthzService
    AuthcService --> Realms
    AuthcService --> TokenService
    AuthcService --> Authentication
    Authentication --> Subject
    Subject --> User
    AuthzService --> RolesStore
    RolesStore --> RBAC
    RBAC --> Authentication
```

**Sources:** [x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/Security.java:127-250](), [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authc/Authentication.java:113-150]()

---

## Core Security Components

### Plugin Initialization
The `Security` plugin integrates into the Elasticsearch node lifecycle, registering transport interceptors, REST handlers, and action filters to intercept and secure every request.

*   **Transport Interceptors**: Injects `SecurityServerTransportInterceptor` to verify credentials on inter-node communication [x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/Security.java:1120-1135]().
*   **REST Interceptors**: Uses `RestInterceptor` implementations to authenticate incoming HTTP requests [x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/Security.java:101-103]().
*   **Action Filters**: Implements `SecurityActionFilter` to enforce authorization before any action is executed [x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/Security.java:1050-1065]().

**Sources:** [x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/Security.java:127-1400]()

### The Authentication Model
The `Authentication` class is the central object representing a verified identity. It distinguishes between the "authenticating subject" (who provided the credentials) and the "effective subject" (the identity being acted upon, relevant for "run-as" impersonation).

| Class | Role |
| :--- | :--- |
| `Authentication` | Encapsulates identity info created after successful authentication [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authc/Authentication.java:113](). |
| `Subject` | Represents a single identity, combining a `User` with the `RealmRef` that authenticated them [x-pack/plugin/security/src/test/java/org/elasticsearch/xpack/security/authz/IndicesAndAliasesResolverTests.java:79](). |
| `User` | The basic principal containing a username and a set of assigned roles [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/user/User.java:30](). |
| `InternalUser` | Specialized system users like `ASYNC_SEARCH_USER` or `XPACK_SECURITY_USER` with hardcoded role descriptors [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/user/InternalUsers.java:58-141](). |

**Sources:** [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authc/Authentication.java:97-112](), [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/user/InternalUsers.java:53-160]()

---

## Authorization and Index Resolution

Once a user is authenticated, the framework determines if they are authorized to perform the requested action. This involves resolving roles into concrete permissions and validating index access.

### Index Resolution Pipeline
Authorization frequently requires resolving index patterns (e.g., `logs-*`) to actual index names while respecting security constraints. This is handled by the `IndicesAndAliasesResolver`, which interacts with the `IndexNameExpressionResolver`.

### Resolution Data Flow
This diagram illustrates how a `TransportRequest` is processed to resolve authorized indices.

```mermaid
graph LR
    subgraph "Input"
        Req["TransportRequest<br/>(e.g. SearchRequest)"]
        Auth["Authentication<br/>(Effective Subject)"]
    end

    subgraph "Resolution Logic"
        Resolver["IndicesAndAliasesResolver<br/>resolve()"]
        INER["IndexNameExpressionResolver<br/>concreteIndexNames()"]
        CPV["CrossProjectIndexResolutionValidator<br/>validate()"]
    end

    subgraph "Metadata"
        PM["ProjectMetadata"]
        IM["IndexMetadata"]
    end

    Req --> Resolver
    Auth --> Resolver
    Resolver --> INER
    INER --> PM
    INER --> IM
    Resolver --> CPV
    CPV --> Result["ResolvedIndices"]
```

*   **IndicesAndAliasesResolver**: Resolves wildcards to concrete index names and handles Cross-Project Search (CPS) routing [x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/authz/IndicesAndAliasesResolver.java:126-136]().
*   **IndexNameExpressionResolver**: The core server-side utility for expanding index expressions and data streams based on `ClusterState` [server/src/main/java/org/elasticsearch/cluster/metadata/IndexNameExpressionResolver.java:78-99]().
*   **CrossProjectIndexResolutionValidator**: Ensures that index resolution results across different projects comply with the requested `IndicesOptions` and security boundaries [server/src/main/java/org/elasticsearch/search/crossproject/CrossProjectIndexResolutionValidator.java:99-105]().

**Sources:** [x-pack/plugin/security/src/main/java/org/elasticsearch/xpack/security/authz/IndicesAndAliasesResolver.java:67-136](), [server/src/main/java/org/elasticsearch/cluster/metadata/IndexNameExpressionResolver.java:132-150]()

---

## Reserved Roles and System Indices

The framework defines "Reserved Roles" that are built-in and cannot be modified. These roles often provide the necessary permissions for system components (like Kibana) to interact with protected system indices.

*   **ReservedRolesStore**: Manages built-in roles such as `superuser`, `kibana_system`, and `apm_system` [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authz/store/ReservedRolesStore.java:99-130]().
*   **KibanaOwnedReservedRoleDescriptors**: Specifically defines roles required for Kibana operations, including access to `.kibana` and `.reporting` indices [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authz/store/KibanaOwnedReservedRoleDescriptors.java:43-113]().

**Sources:** [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authz/store/ReservedRolesStore.java:43-130](), [x-pack/plugin/core/src/main/java/org/elasticsearch/xpack/core/security/authz/store/KibanaOwnedReservedRoleDescriptors.java:40-146]()

---

## Child Pages

*   [Authorization and Reserved Roles](#6.1) — Detailed explanation of the `AuthorizationService`, `RBACEngine`, system index protection, `IndicesPermission` (DLS/FLS), and built-in roles.
*   [Authentication and Token Management](#6.2) — Covers the `AuthenticationService`, various realms (LDAP, Native, PKI), `TokenService` for JWTs/session tokens, and `ApiKeyService`.

---

