<!-- source: DeepWiki mcp.deepwiki.com · repo elastic/elasticsearch · page 10 Development Infrastructure · fetched 2026-11-19 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.backportrc.json](.backportrc.json)
- [.buildkite/.nvmrc](.buildkite/.nvmrc)
- [.buildkite/hooks/pre-command.bat](.buildkite/hooks/pre-command.bat)
- [.buildkite/packer_cache.sh](.buildkite/packer_cache.sh)
- [.buildkite/pipelines/intake.yml](.buildkite/pipelines/intake.yml)
- [.buildkite/pipelines/periodic-java-ea.bwc.template.yml](.buildkite/pipelines/periodic-java-ea.bwc.template.yml)
- [.buildkite/pipelines/periodic-java-ea.template.yml](.buildkite/pipelines/periodic-java-ea.template.yml)
- [.buildkite/pipelines/periodic-java-ea.yml](.buildkite/pipelines/periodic-java-ea.yml)
- [.buildkite/pipelines/periodic-packaging.yml](.buildkite/pipelines/periodic-packaging.yml)
- [.buildkite/pipelines/periodic.yml](.buildkite/pipelines/periodic.yml)
- [.buildkite/scripts/setup-monitoring.sh](.buildkite/scripts/setup-monitoring.sh)
- [.buildkite/scripts/windows-run-gradle.sh](.buildkite/scripts/windows-run-gradle.sh)
- [.ci/bwcVersions](.ci/bwcVersions)
- [.ci/init.gradle](.ci/init.gradle)
- [.ci/scripts/run-gradle.sh](.ci/scripts/run-gradle.sh)
- [.ci/snapshotBwcVersions](.ci/snapshotBwcVersions)
- [TESTING.asciidoc](TESTING.asciidoc)
- [build-conventions/build.gradle](build-conventions/build.gradle)
- [build-conventions/settings.gradle](build-conventions/settings.gradle)
- [build-tools-internal/build.gradle](build-tools-internal/build.gradle)
- [build-tools-internal/settings.gradle](build-tools-internal/settings.gradle)
- [build-tools-internal/src/integTest/groovy/org/elasticsearch/gradle/fixtures/AbstractGitAwareGradleFuncTest.groovy](build-tools-internal/src/integTest/groovy/org/elasticsearch/gradle/fixtures/AbstractGitAwareGradleFuncTest.groovy)
- [build-tools-internal/src/integTest/groovy/org/elasticsearch/gradle/internal/ElasticsearchJavadocPluginFuncTest.groovy](build-tools-internal/src/integTest/groovy/org/elasticsearch/gradle/internal/ElasticsearchJavadocPluginFuncTest.groovy)
- [build-tools-internal/src/integTest/groovy/org/elasticsearch/gradle/internal/InternalBwcGitPluginFuncTest.groovy](build-tools-internal/src/integTest/groovy/org/elasticsearch/gradle/internal/InternalBwcGitPluginFuncTest.groovy)
- [build-tools-internal/src/integTest/groovy/org/elasticsearch/gradle/internal/InternalDistributionBwcSetupPluginFuncTest.groovy](build-tools-internal/src/integTest/groovy/org/elasticsearch/gradle/internal/InternalDistributionBwcSetupPluginFuncTest.groovy)
- [build-tools-internal/src/integTest/groovy/org/elasticsearch/gradle/internal/InternalDistributionDownloadPluginFuncTest.groovy](build-tools-internal/src/integTest/groovy/org/elasticsearch/gradle/internal/InternalDistributionDownloadPluginFuncTest.groovy)
- [build-tools-internal/src/integTest/groovy/org/elasticsearch/gradle/internal/JdkDownloadPluginFuncTest.groovy](build-tools-internal/src/integTest/groovy/org/elasticsearch/gradle/internal/JdkDownloadPluginFuncTest.groovy)
- [build-tools-internal/src/integTest/groovy/org/elasticsearch/gradle/internal/StringTemplatePluginFuncTest.groovy](build-tools-internal/src/integTest/groovy/org/elasticsearch/gradle/internal/StringTemplatePluginFuncTest.groovy)
- [build-tools-internal/src/integTest/groovy/org/elasticsearch/gradle/internal/archunit/IntegTestCoverageArchUnitSpec.groovy](build-tools-internal/src/integTest/groovy/org/elasticsearch/gradle/internal/archunit/IntegTestCoverageArchUnitSpec.groovy)
- [build-tools-internal/src/integTest/groovy/org/elasticsearch/gradle/internal/foreign/ForeignLibraryPluginFuncTest.groovy](build-tools-internal/src/integTest/groovy/org/elasticsearch/gradle/internal/foreign/ForeignLibraryPluginFuncTest.groovy)
- [build-tools-internal/src/integTest/groovy/org/elasticsearch/gradle/internal/test/rest/LegacyYamlRestCompatTestPluginFuncTest.groovy](build-tools-internal/src/integTest/groovy/org/elasticsearch/gradle/internal/test/rest/LegacyYamlRestCompatTestPluginFuncTest.groovy)
- [build-tools-internal/src/integTest/resources/org/elasticsearch/gradle/internal/fake_git/remote/settings.gradle](build-tools-internal/src/integTest/resources/org/elasticsearch/gradle/internal/fake_git/remote/settings.gradle)
- [build-tools-internal/src/integTest/resources/org/elasticsearch/gradle/internal/fake_zulu_macos.tar.gz](build-tools-internal/src/integTest/resources/org/elasticsearch/gradle/internal/fake_zulu_macos.tar.gz)
- [build-tools-internal/src/main/groovy/elasticsearch.build-scan.gradle](build-tools-internal/src/main/groovy/elasticsearch.build-scan.gradle)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/BwcSetupExtension.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/BwcSetupExtension.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/BwcVersions.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/BwcVersions.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/DraSnapshotBuildIdValueSource.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/DraSnapshotBuildIdValueSource.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/ElasticsearchBuildCompletePlugin.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/ElasticsearchBuildCompletePlugin.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/InternalBwcGitPlugin.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/InternalBwcGitPlugin.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/InternalDistributionBwcSetupPlugin.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/InternalDistributionBwcSetupPlugin.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/Jdk.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/Jdk.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/JdkDownloadPlugin.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/JdkDownloadPlugin.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/MrjarPlugin.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/MrjarPlugin.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/foreign/AugmentForeignModuleInfoTask.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/foreign/AugmentForeignModuleInfoTask.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/foreign/ForeignLibraryPlugin.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/foreign/ForeignLibraryPlugin.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/info/RuntimeJava.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/info/RuntimeJava.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/release/BundleChangelogsTask.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/release/BundleChangelogsTask.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/release/ChangelogBundle.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/release/ChangelogBundle.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/release/ChangelogEntry.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/release/ChangelogEntry.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/release/GenerateReleaseNotesTask.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/release/GenerateReleaseNotesTask.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/release/GitWrapper.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/release/GitWrapper.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/release/ReleaseNotesGenerator.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/release/ReleaseNotesGenerator.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/snyk/UploadSnykDependenciesGraph.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/snyk/UploadSnykDependenciesGraph.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/test/StandaloneRestTestPlugin.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/test/StandaloneRestTestPlugin.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/test/TestUtil.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/test/TestUtil.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/test/rest/compat/compat/AbstractYamlRestCompatTestPlugin.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/test/rest/compat/compat/AbstractYamlRestCompatTestPlugin.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/toolchain/EarlyAccessCatalogJdkToolchainResolver.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/toolchain/EarlyAccessCatalogJdkToolchainResolver.java)
- [build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/util/CiUtils.java](build-tools-internal/src/main/java/org/elasticsearch/gradle/internal/util/CiUtils.java)
- [build-tools-internal/src/main/resources/external-changelog-sources.yml](build-tools-internal/src/main/resources/external-changelog-sources.yml)
- [build-tools-internal/src/main/resources/templates/breaking-changes.md](build-tools-internal/src/main/resources/templates/breaking-changes.md)
- [build-tools-internal/src/main/resources/templates/deprecations.md](build-tools-internal/src/main/resources/templates/deprecations.md)
- [build-tools-internal/src/main/resources/templates/index.md](build-tools-internal/src/main/resources/templates/index.md)
- [build-tools-internal/src/test/groovy/org/elasticsearch/gradle/internal/BwcVersionsSpec.groovy](build-tools-internal/src/test/groovy/org/elasticsearch/gradle/internal/BwcVersionsSpec.groovy)
- [build-tools-internal/src/test/groovy/org/elasticsearch/gradle/internal/foreign/ForeignLibraryPluginSpec.groovy](build-tools-internal/src/test/groovy/org/elasticsearch/gradle/internal/foreign/ForeignLibraryPluginSpec.groovy)
- [build-tools-internal/src/test/groovy/org/elasticsearch/gradle/internal/toolchain/EarlyAccessCatalogJdkToolchainResolverSpec.groovy](build-tools-internal/src/test/groovy/org/elasticsearch/gradle/internal/toolchain/EarlyAccessCatalogJdkToolchainResolverSpec.groovy)
- [build-tools-internal/src/test/java/org/elasticsearch/gradle/AbstractDistributionDownloadPluginTests.java](build-tools-internal/src/test/java/org/elasticsearch/gradle/AbstractDistributionDownloadPluginTests.java)
- [build-tools-internal/src/test/java/org/elasticsearch/gradle/internal/release/ExternalChangelogSourceTests.java](build-tools-internal/src/test/java/org/elasticsearch/gradle/internal/release/ExternalChangelogSourceTests.java)
- [build-tools-internal/src/test/java/org/elasticsearch/gradle/internal/release/ReleaseNotesGeneratorTest.java](build-tools-internal/src/test/java/org/elasticsearch/gradle/internal/release/ReleaseNotesGeneratorTest.java)
- [build-tools-internal/src/test/resources/org/elasticsearch/gradle/internal/release/ReleaseNotesGeneratorTest.breaking-changes.md](build-tools-internal/src/test/resources/org/elasticsearch/gradle/internal/release/ReleaseNotesGeneratorTest.breaking-changes.md)
- [build-tools-internal/src/test/resources/org/elasticsearch/gradle/internal/release/ReleaseNotesGeneratorTest.deprecations.md](build-tools-internal/src/test/resources/org/elasticsearch/gradle/internal/release/ReleaseNotesGeneratorTest.deprecations.md)
- [build-tools-internal/src/test/resources/org/elasticsearch/gradle/internal/release/ReleaseNotesGeneratorTest.index.md](build-tools-internal/src/test/resources/org/elasticsearch/gradle/internal/release/ReleaseNotesGeneratorTest.index.md)
- [build-tools-internal/src/test/resources/org/elasticsearch/gradle/internal/release/ReleaseNotesGeneratorTest.index.no-highlights.md](build-tools-internal/src/test/resources/org/elasticsearch/gradle/internal/release/ReleaseNotesGeneratorTest.index.no-highlights.md)
- [build-tools-internal/version.properties](build-tools-internal/version.properties)
- [build-tools/build.gradle](build-tools/build.gradle)
- [build-tools/gradle-runner/build.gradle](build-tools/gradle-runner/build.gradle)
- [build-tools/reaper/build.gradle](build-tools/reaper/build.gradle)
- [build-tools/settings.gradle](build-tools/settings.gradle)
- [build-tools/src/integTest/groovy/org/elasticsearch/gradle/DistributionDownloadPluginFuncTest.groovy](build-tools/src/integTest/groovy/org/elasticsearch/gradle/DistributionDownloadPluginFuncTest.groovy)
- [build-tools/src/main/java/org/elasticsearch/gradle/test/GradleTestPolicySetupPlugin.java](build-tools/src/main/java/org/elasticsearch/gradle/test/GradleTestPolicySetupPlugin.java)
- [build-tools/src/main/java/org/elasticsearch/gradle/testclusters/MockApmServer.java](build-tools/src/main/java/org/elasticsearch/gradle/testclusters/MockApmServer.java)
- [build-tools/src/main/java/org/elasticsearch/gradle/testclusters/RunTask.java](build-tools/src/main/java/org/elasticsearch/gradle/testclusters/RunTask.java)
- [build-tools/src/main/java/org/elasticsearch/gradle/util/GradleUtils.java](build-tools/src/main/java/org/elasticsearch/gradle/util/GradleUtils.java)
- [build-tools/src/testFixtures/groovy/org/elasticsearch/gradle/fixtures/AbstractGradleFuncTest.groovy](build-tools/src/testFixtures/groovy/org/elasticsearch/gradle/fixtures/AbstractGradleFuncTest.groovy)
- [build.gradle](build.gradle)
- [distribution/tools/java-version-checker/build.gradle](distribution/tools/java-version-checker/build.gradle)
- [distribution/tools/java-version-checker/src/main/java/org/elasticsearch/tools/java_version_checker/JavaVersionChecker.java](distribution/tools/java-version-checker/src/main/java/org/elasticsearch/tools/java_version_checker/JavaVersionChecker.java)
- [distribution/tools/server-cli/src/main/java/org/elasticsearch/server/cli/SystemJvmOptions.java](distribution/tools/server-cli/src/main/java/org/elasticsearch/server/cli/SystemJvmOptions.java)
- [distribution/tools/server-cli/src/test/java/org/elasticsearch/server/cli/JvmOptionsParserTests.java](distribution/tools/server-cli/src/test/java/org/elasticsearch/server/cli/JvmOptionsParserTests.java)
- [docs/Versions.asciidoc](docs/Versions.asciidoc)
- [docs/release-notes/breaking-changes.md](docs/release-notes/breaking-changes.md)
- [docs/release-notes/changelog-bundles/9.0.5.yml](docs/release-notes/changelog-bundles/9.0.5.yml)
- [docs/release-notes/changelog-bundles/9.0.6.yml](docs/release-notes/changelog-bundles/9.0.6.yml)
- [docs/release-notes/changelog-bundles/9.0.8.yml](docs/release-notes/changelog-bundles/9.0.8.yml)
- [docs/release-notes/changelog-bundles/9.1.0.yml](docs/release-notes/changelog-bundles/9.1.0.yml)
- [docs/release-notes/changelog-bundles/9.1.1.yml](docs/release-notes/changelog-bundles/9.1.1.yml)
- [docs/release-notes/changelog-bundles/9.1.3.yml](docs/release-notes/changelog-bundles/9.1.3.yml)
- [docs/release-notes/changelog-bundles/9.1.5.yml](docs/release-notes/changelog-bundles/9.1.5.yml)
- [docs/release-notes/changelog-bundles/9.1.9.yml](docs/release-notes/changelog-bundles/9.1.9.yml)
- [docs/release-notes/changelog-bundles/9.2.0.yml](docs/release-notes/changelog-bundles/9.2.0.yml)
- [docs/release-notes/changelog-bundles/9.2.6.yml](docs/release-notes/changelog-bundles/9.2.6.yml)
- [docs/release-notes/changelog-bundles/9.2.7.yml](docs/release-notes/changelog-bundles/9.2.7.yml)
- [docs/release-notes/changelog-bundles/9.3.0.yml](docs/release-notes/changelog-bundles/9.3.0.yml)
- [docs/release-notes/changelog-bundles/9.3.1.yml](docs/release-notes/changelog-bundles/9.3.1.yml)
- [docs/release-notes/changelog-bundles/9.3.2.yml](docs/release-notes/changelog-bundles/9.3.2.yml)
- [docs/release-notes/changelog-bundles/9.3.3.yml](docs/release-notes/changelog-bundles/9.3.3.yml)
- [docs/release-notes/changelog-bundles/9.3.4.yml](docs/release-notes/changelog-bundles/9.3.4.yml)
- [docs/release-notes/changelog-bundles/9.3.5.yml](docs/release-notes/changelog-bundles/9.3.5.yml)
- [docs/release-notes/changelog-bundles/9.3.8.yml](docs/release-notes/changelog-bundles/9.3.8.yml)
- [docs/release-notes/changelog-bundles/9.4.0.yml](docs/release-notes/changelog-bundles/9.4.0.yml)
- [docs/release-notes/changelog-bundles/9.4.1.yml](docs/release-notes/changelog-bundles/9.4.1.yml)
- [docs/release-notes/changelog-bundles/9.4.4.yml](docs/release-notes/changelog-bundles/9.4.4.yml)
- [docs/release-notes/deprecations.md](docs/release-notes/deprecations.md)
- [docs/release-notes/index.md](docs/release-notes/index.md)
- [gradle/build.versions.toml](gradle/build.versions.toml)
- [gradle/verification-metadata.xml](gradle/verification-metadata.xml)
- [libs/entitlement/src/main/java/org/elasticsearch/entitlement/bootstrap/EntitlementBootstrap.java](libs/entitlement/src/main/java/org/elasticsearch/entitlement/bootstrap/EntitlementBootstrap.java)
- [libs/entitlement/src/main/java/org/elasticsearch/entitlement/bootstrap/HardcodedEntitlements.java](libs/entitlement/src/main/java/org/elasticsearch/entitlement/bootstrap/HardcodedEntitlements.java)
- [libs/entitlement/src/main/java/org/elasticsearch/entitlement/initialization/EntitlementInitialization.java](libs/entitlement/src/main/java/org/elasticsearch/entitlement/initialization/EntitlementInitialization.java)
- [libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/FileAccessTree.java](libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/FileAccessTree.java)
- [libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/PathLookup.java](libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/PathLookup.java)
- [libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/PathLookupImpl.java](libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/PathLookupImpl.java)
- [libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/PolicyManager.java](libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/PolicyManager.java)
- [libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/PolicyParser.java](libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/PolicyParser.java)
- [libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/entitlements/FilesEntitlement.java](libs/entitlement/src/main/java/org/elasticsearch/entitlement/runtime/policy/entitlements/FilesEntitlement.java)
- [libs/entitlement/src/test/java/org/elasticsearch/entitlement/bootstrap/FilesEntitlementsValidationTests.java](libs/entitlement/src/test/java/org/elasticsearch/entitlement/bootstrap/FilesEntitlementsValidationTests.java)
- [libs/entitlement/src/test/java/org/elasticsearch/entitlement/runtime/policy/FileAccessTreeTests.java](libs/entitlement/src/test/java/org/elasticsearch/entitlement/runtime/policy/FileAccessTreeTests.java)
- [libs/entitlement/src/test/java/org/elasticsearch/entitlement/runtime/policy/PolicyManagerTests.java](libs/entitlement/src/test/java/org/elasticsearch/entitlement/runtime/policy/PolicyManagerTests.java)
- [libs/entitlement/src/test/java/org/elasticsearch/entitlement/runtime/policy/PolicyParserFailureTests.java](libs/entitlement/src/test/java/org/elasticsearch/entitlement/runtime/policy/PolicyParserFailureTests.java)
- [libs/entitlement/src/test/java/org/elasticsearch/entitlement/runtime/policy/PolicyParserTests.java](libs/entitlement/src/test/java/org/elasticsearch/entitlement/runtime/policy/PolicyParserTests.java)
- [libs/entitlement/src/test/java/org/elasticsearch/entitlement/runtime/policy/entitlements/FilesEntitlementTests.java](libs/entitlement/src/test/java/org/elasticsearch/entitlement/runtime/policy/entitlements/FilesEntitlementTests.java)
- [libs/native/build.gradle](libs/native/build.gradle)
- [libs/native/src/test/java/org/elasticsearch/nativeaccess/VectorSystemPropertyTests.java](libs/native/src/test/java/org/elasticsearch/nativeaccess/VectorSystemPropertyTests.java)
- [libs/ssl-config/build.gradle](libs/ssl-config/build.gradle)
- [libs/ssl-config/src/main/java/module-info.java](libs/ssl-config/src/main/java/module-info.java)
- [plugins/examples/settings.gradle](plugins/examples/settings.gradle)
- [plugins/store-smb/src/main/plugin-metadata/entitlement-policy.yaml](plugins/store-smb/src/main/plugin-metadata/entitlement-policy.yaml)
- [server/src/main/java/org/elasticsearch/Version.java](server/src/main/java/org/elasticsearch/Version.java)
- [server/src/main/java/org/elasticsearch/bootstrap/Bootstrap.java](server/src/main/java/org/elasticsearch/bootstrap/Bootstrap.java)
- [server/src/main/java/org/elasticsearch/bootstrap/BootstrapChecks.java](server/src/main/java/org/elasticsearch/bootstrap/BootstrapChecks.java)
- [server/src/main/java/org/elasticsearch/bootstrap/Elasticsearch.java](server/src/main/java/org/elasticsearch/bootstrap/Elasticsearch.java)
- [server/src/main/java/org/elasticsearch/plugins/internal/SettingsExtension.java](server/src/main/java/org/elasticsearch/plugins/internal/SettingsExtension.java)
- [server/src/main/resources/org/elasticsearch/TransportVersions.csv](server/src/main/resources/org/elasticsearch/TransportVersions.csv)
- [server/src/main/resources/org/elasticsearch/index/IndexVersions.csv](server/src/main/resources/org/elasticsearch/index/IndexVersions.csv)
- [server/src/main/resources/transport/upper_bounds/8.19.csv](server/src/main/resources/transport/upper_bounds/8.19.csv)
- [server/src/main/resources/transport/upper_bounds/9.2.csv](server/src/main/resources/transport/upper_bounds/9.2.csv)
- [server/src/main/resources/transport/upper_bounds/9.3.csv](server/src/main/resources/transport/upper_bounds/9.3.csv)
- [server/src/test/java/org/elasticsearch/bootstrap/BootstrapChecksTests.java](server/src/test/java/org/elasticsearch/bootstrap/BootstrapChecksTests.java)
- [settings.gradle](settings.gradle)
- [x-pack/plugin/esql/qa/testFixtures/src/main/resources/data/host_info_lookup.csv](x-pack/plugin/esql/qa/testFixtures/src/main/resources/data/host_info_lookup.csv)
- [x-pack/plugin/esql/qa/testFixtures/src/main/resources/index/mappings/mapping-host_info_lookup.json](x-pack/plugin/esql/qa/testFixtures/src/main/resources/index/mappings/mapping-host_info_lookup.json)
- [x-pack/plugin/searchable-snapshots/src/main/plugin-metadata/entitlement-policy.yaml](x-pack/plugin/searchable-snapshots/src/main/plugin-metadata/entitlement-policy.yaml)
- [x-pack/plugin/security/qa/security-trial/src/javaRestTest/java/org/elasticsearch/xpack/security/ssl/SslEntitlementRestIT.java](x-pack/plugin/security/qa/security-trial/src/javaRestTest/java/org/elasticsearch/xpack/security/ssl/SslEntitlementRestIT.java)
- [x-pack/plugin/src/yamlRestTest/resources/rest-api-spec/test/esql/261_flattened.yml](x-pack/plugin/src/yamlRestTest/resources/rest-api-spec/test/esql/261_flattened.yml)
- [x-pack/qa/security-example-spi-extension/src/main/java/org/elasticsearch/example/ExampleSecurityExtension.java](x-pack/qa/security-example-spi-extension/src/main/java/org/elasticsearch/example/ExampleSecurityExtension.java)

</details>



This page documents the build system, testing frameworks, Docker image generation, and distribution processes that support Elasticsearch development. For information about version compatibility and backward compatibility testing specifically, see [BWC Testing and CI Pipelines](#10.2). For details about the release notes generation process, see [Release Notes and Documentation](#10.3).

## Overview

The Elasticsearch development infrastructure is built on Gradle and supports:

- **Multi-project Gradle build** with over 180 subprojects organized into modules, plugins, distribution packages, and test fixtures.
- **Multiple Docker image variants** serving different deployment contexts (UBI-based, Wolfi, Cloud ESS, FIPS-compliant, Iron Bank).
- **Comprehensive testing infrastructure** including unit tests, integration tests, BWC tests, and packaging tests across multiple operating systems.
- **Dependency verification** using cryptographic checksums for all external dependencies to ensure supply chain security.
- **CI/CD pipelines** via Buildkite for pre-merge validation (intake) and periodic comprehensive testing (packaging, BWC, Java EA).

Sources: [build.gradle:1-593](), [settings.gradle:1-184](), [.buildkite/pipelines/intake.yml:1-125]()

## Gradle Build System Architecture

### Build Structure and Included Builds

The build uses Gradle's composite build feature to organize build logic into separate, reusable components. This modularity allows the build logic to be tested and versioned independently of the main server code.

Title: Gradle Composite Build Structure
```mermaid
graph TB
    RootBuild["Root Build<br/>(elasticsearch)"]
    BuildConventions["build-conventions<br/>Base conventions"]
    BuildTools["build-tools<br/>Core plugins"]
    BuildToolsInternal["build-tools-internal<br/>Internal plugins"]
    
    RootBuild --> BuildConventions
    RootBuild --> BuildTools
    RootBuild --> BuildToolsInternal
    BuildTools --> BuildConventions
    BuildToolsInternal --> BuildConventions
    BuildToolsInternal --> BuildTools
    
    RootBuild --> SubProjects["180+ Subprojects<br/>libs/, modules/, plugins/<br/>x-pack/, distribution/, qa/"]
```

The root build includes three composite builds:
- **`build-conventions`**: Foundational conventions including licensing, publishing, and code formatting ([build-conventions/build.gradle:1-111]()).
- **`build-tools`**: Core plugins like `elasticsearch.esplugin` and `elasticsearch.testclusters` ([build-tools/build.gradle:1-200]()).
- **`build-tools-internal`**: Internal-only plugins for Docker support, distro testing, and internal distribution management ([build-tools-internal/build.gradle:1-412]()).

Sources: [settings.gradle:6-15](), [build.gradle:547-571]()

### Version Management

All version information is centralized to ensure consistency across the distributed system.

**`build-tools-internal/version.properties`** defines the core project versions and dependency versions:
```properties
elasticsearch     = 9.6.0
lucene            = 10.5.0
bundled_jdk       = 26.0.1+8@458fda22e4c54d5ba572ab8d2b22eb83
```
[build-tools-internal/version.properties:1-5]()

**`gradle/build.versions.toml`** manages build tool dependencies using Gradle's version catalog.

Sources: [build-tools-internal/version.properties:1-77](), [gradle/build.versions.toml:1-56]()

### Dependency Verification

Elasticsearch uses Gradle's dependency verification to ensure supply chain security through cryptographic checksums of all external dependencies. **`gradle/verification-metadata.xml`** contains SHA-256 checksums for every dependency artifact.

```xml
<verification-metadata>
   <configuration>
      <verify-metadata>false</verify-metadata>
      <verify-signatures>false</verify-signatures>
      <trusted-artifacts>
         <trust group="org.elasticsearch"/>
         <trust group="openjdk_.*" regex="true"/>
      </trusted-artifacts>
   </configuration>
   <components>
      <component group="adoptium_16" name="linux" version="16.0.2">
         <artifact name="linux-16.0.2-x64.tar.gz">
            <sha256 value="323d6d7474a359a28eff7ddd0df8e65bd61554a8ed12ef42fd9365349e573c2c"/>
         </artifact>
      </component>
   </components>
</verification-metadata>
```
[gradle/verification-metadata.xml:1-25]()

Sources: [gradle/verification-metadata.xml:1-69]()

## Docker Image Variants

Elasticsearch produces multiple Docker image variants, each serving different deployment contexts, managed via the `DockerBase` enum and `distribution/docker/build.gradle`.

Title: Docker Image Variant Hierarchy
```mermaid
graph LR
    subgraph "Production Images"
        DEFAULT["DEFAULT<br/>redhat/ubi9-minimal<br/>microdnf"]
        WOLFI["WOLFI<br/>chainguard-base<br/>apk"]
    end
    
    subgraph "Cloud Images"
        CLOUD_ESS["CLOUD_ESS<br/>Extends WOLFI<br/>+ All plugins<br/>+ Beats"]
        CLOUD_ESS_FIPS["CLOUD_ESS_FIPS<br/>chainguard-base-fips<br/>FIPS 140-2/3"]
    end
    
    subgraph "Special Purpose"
        IRON_BANK["IRON_BANK<br/>Parameterized UBI<br/>DoD hardened"]
    end
    
    WOLFI --> CLOUD_ESS
```

| Variant | Base Image | Package Manager | Use Case |
|---------|-----------|-----------------|----------|
| DEFAULT | `redhat/ubi9-minimal` | microdnf | General production use |
| WOLFI | `chainguard-base` | apk | Minimal, security-focused |
| CLOUD_ESS | Extends WOLFI | apk | Elastic Cloud (ESS) with all plugins |
| CLOUD_ESS_FIPS | `chainguard-base-fips` | apk | FIPS 140-2/140-3 compliance |
| IRON_BANK | Parameterized UBI | yum | US DoD hardened environments |

For more details on the build process and variants, see [Build System and Docker Images](#10.1).

Sources: [build.gradle:39-40](), [build-tools-internal/version.properties:4-5]()

## Testing and CI Infrastructure

### CI Pipelines (Buildkite)

The CI infrastructure is organized into several pipelines to balance feedback speed and thoroughness.

- **Intake Pipeline**: Runs on every PR. Includes sanity checks, `checkPart1` through `checkPart6` (splitting the 180+ projects), and snapshot BWC tests ([.buildkite/pipelines/intake.yml:1-125]()).
- **Periodic Pipeline**: Runs scheduled BWC tests against a matrix of ~25 historical versions, including `8.0.1` through the latest releases ([.buildkite/pipelines/periodic.yml:1-181](), [.ci/bwcVersions:1-27]()).
- **Packaging Pipeline**: Runs "destructive" packaging tests on a wide array of Linux distributions (Debian, Ubuntu, RHEL, Rocky, AlmaLinux, SLES) to ensure installation and upgrade paths work ([.buildkite/pipelines/periodic-packaging.yml:1-213]()).

### BWC and Version Validation

Elasticsearch maintains a rigorous backward compatibility (BWC) matrix. The build generates version lists for CI consumption:
- **`bwcVersions`**: Full list of index-compatible versions for BWC testing ([.ci/bwcVersions:1-27]()).
- **`snapshotBwcVersions`**: Subset of unreleased versions for snapshot testing ([.ci/snapshotBwcVersions:1-6]()).

The `Version` class and `TransportVersions.csv` act as the source of truth for all internal version identifiers used in cluster communication and storage.

Title: Versioning Code Entity Mapping
```mermaid
graph LR
    CSV["TransportVersions.csv<br/>(Raw Mappings)"]
    IV_CSV["IndexVersions.csv<br/>(Storage Mappings)"]
    V_CLASS["Version.java<br/>(Java Constants)"]
    GRADLE["build.gradle<br/>(CI Pipeline Generation)"]

    CSV --> V_CLASS
    IV_CSV --> V_CLASS
    V_CLASS --> GRADLE
    GRADLE --> BK_YML[".buildkite/pipelines/*.yml"]
```

For details on how BWC tests are executed, see [BWC Testing and CI Pipelines](#10.2).

Sources: [server/src/main/java/org/elasticsearch/Version.java:35-126](), [server/src/main/resources/org/elasticsearch/TransportVersions.csv:1-226](), [server/src/main/resources/org/elasticsearch/index/IndexVersions.csv:1-226](), [build.gradle:118-188]()

## Release Processes

### Release Notes Generation

Release notes are managed through a decentralized system of YAML "bundles" located in `docs/changelog/`. This allows developers to submit changelog entries alongside their code changes, avoiding merge conflicts in a single large file.

The system tracks:
- **Breaking changes**: Documented in `docs/release-notes/breaking-changes.md` ([docs/release-notes/breaking-changes.md:1-30]()).
- **Deprecations**: Documented in `docs/release-notes/deprecations.md` ([docs/release-notes/deprecations.md:1-22]()).
- **Features and enhancements**: Summarized in versioned release notes ([docs/release-notes/index.md:23-28]()).

For details on the YAML schema and generation process, see [Release Notes and Documentation](#10.3).

Sources: [docs/release-notes/index.md:1-100](), [docs/release-notes/breaking-changes.md:1-100](), [docs/release-notes/deprecations.md:1-100]()

## Child Pages

- [Build System and Docker Images](#10.1) — Gradle build architecture, Docker image variants (UBI9, Wolfi, Cloud ESS, FIPS, Iron Bank), and dependency verification.
- [BWC Testing and CI Pipelines](#10.2) — Backward compatibility testing across 25+ versions and Buildkite pipeline configurations.
- [Release Notes and Documentation](#10.3) — Structured changelog system using YAML bundles and release notes generation.
- [Runtime Libraries (libs/)](#10.4) — Document key shared libraries under `libs/`: security sandboxing, native bindings, and SIMD utilities.
- [Distribution, Packaging, and Server CLI (distribution/)](#10.5) — How Elasticsearch is packaged and launched via server-cli and distribution scripts.
- [Client Libraries and External Integrations (client/)](#10.6) — In-repo Java Low Level REST Client and external testing infrastructure.

---

