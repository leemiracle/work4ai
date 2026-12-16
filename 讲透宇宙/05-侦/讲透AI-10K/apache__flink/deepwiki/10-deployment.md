<!-- source: DeepWiki mcp.deepwiki.com · repo apache/flink · page 10 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content.zh/docs/deployment/ha/kubernetes_ha.md](docs/content.zh/docs/deployment/ha/kubernetes_ha.md)
- [docs/content.zh/docs/deployment/ha/zookeeper_ha.md](docs/content.zh/docs/deployment/ha/zookeeper_ha.md)
- [docs/content.zh/docs/deployment/memory/mem_trouble.md](docs/content.zh/docs/deployment/memory/mem_trouble.md)
- [docs/content.zh/docs/deployment/resource-providers/native_kubernetes.md](docs/content.zh/docs/deployment/resource-providers/native_kubernetes.md)
- [docs/content.zh/docs/deployment/resource-providers/standalone/docker.md](docs/content.zh/docs/deployment/resource-providers/standalone/docker.md)
- [docs/content.zh/docs/deployment/resource-providers/standalone/kubernetes.md](docs/content.zh/docs/deployment/resource-providers/standalone/kubernetes.md)
- [docs/content.zh/docs/deployment/resource-providers/yarn.md](docs/content.zh/docs/deployment/resource-providers/yarn.md)
- [docs/content.zh/docs/ops/debugging/debugging_classloading.md](docs/content.zh/docs/ops/debugging/debugging_classloading.md)
- [docs/content/docs/deployment/ha/kubernetes_ha.md](docs/content/docs/deployment/ha/kubernetes_ha.md)
- [docs/content/docs/deployment/ha/zookeeper_ha.md](docs/content/docs/deployment/ha/zookeeper_ha.md)
- [docs/content/docs/deployment/memory/mem_trouble.md](docs/content/docs/deployment/memory/mem_trouble.md)
- [docs/content/docs/deployment/resource-providers/native_kubernetes.md](docs/content/docs/deployment/resource-providers/native_kubernetes.md)
- [docs/content/docs/deployment/resource-providers/standalone/docker.md](docs/content/docs/deployment/resource-providers/standalone/docker.md)
- [docs/content/docs/deployment/resource-providers/standalone/kubernetes.md](docs/content/docs/deployment/resource-providers/standalone/kubernetes.md)
- [docs/content/docs/deployment/resource-providers/standalone/overview.md](docs/content/docs/deployment/resource-providers/standalone/overview.md)
- [docs/content/docs/deployment/resource-providers/yarn.md](docs/content/docs/deployment/resource-providers/yarn.md)
- [docs/content/docs/ops/debugging/debugging_classloading.md](docs/content/docs/ops/debugging/debugging_classloading.md)
- [docs/layouts/shortcodes/generated/environment_configuration.html](docs/layouts/shortcodes/generated/environment_configuration.html)
- [docs/layouts/shortcodes/generated/kubernetes_config_configuration.html](docs/layouts/shortcodes/generated/kubernetes_config_configuration.html)
- [docs/layouts/shortcodes/generated/yarn_config_configuration.html](docs/layouts/shortcodes/generated/yarn_config_configuration.html)
- [flink-core/src/main/java/org/apache/flink/configuration/ConfigConstants.java](flink-core/src/main/java/org/apache/flink/configuration/ConfigConstants.java)
- [flink-core/src/main/java/org/apache/flink/configuration/CoreOptions.java](flink-core/src/main/java/org/apache/flink/configuration/CoreOptions.java)
- [flink-core/src/main/java/org/apache/flink/configuration/TaskManagerOptionsInternal.java](flink-core/src/main/java/org/apache/flink/configuration/TaskManagerOptionsInternal.java)
- [flink-dist/src/main/flink-bin/bin/config.sh](flink-dist/src/main/flink-bin/bin/config.sh)
- [flink-dist/src/main/flink-bin/bin/flink-console.sh](flink-dist/src/main/flink-bin/bin/flink-console.sh)
- [flink-dist/src/main/flink-bin/bin/flink-daemon.sh](flink-dist/src/main/flink-bin/bin/flink-daemon.sh)
- [flink-dist/src/main/flink-bin/conf/log4j-cli.properties](flink-dist/src/main/flink-bin/conf/log4j-cli.properties)
- [flink-dist/src/main/flink-bin/conf/log4j-console.properties](flink-dist/src/main/flink-bin/conf/log4j-console.properties)
- [flink-dist/src/main/flink-bin/conf/log4j-session.properties](flink-dist/src/main/flink-bin/conf/log4j-session.properties)
- [flink-dist/src/main/flink-bin/conf/log4j.properties](flink-dist/src/main/flink-bin/conf/log4j.properties)
- [flink-dist/src/main/flink-bin/conf/logback-console.xml](flink-dist/src/main/flink-bin/conf/logback-console.xml)
- [flink-dist/src/main/flink-bin/conf/logback-session.xml](flink-dist/src/main/flink-bin/conf/logback-session.xml)
- [flink-dist/src/main/flink-bin/conf/logback.xml](flink-dist/src/main/flink-bin/conf/logback.xml)
- [flink-end-to-end-tests/flink-end-to-end-tests-common/src/main/java/org/apache/flink/tests/util/flink/FlinkResourceSetup.java](flink-end-to-end-tests/flink-end-to-end-tests-common/src/main/java/org/apache/flink/tests/util/flink/FlinkResourceSetup.java)
- [flink-end-to-end-tests/flink-end-to-end-tests-common/src/main/java/org/apache/flink/tests/util/flink/JarAddition.java](flink-end-to-end-tests/flink-end-to-end-tests-common/src/main/java/org/apache/flink/tests/util/flink/JarAddition.java)
- [flink-end-to-end-tests/flink-end-to-end-tests-common/src/main/java/org/apache/flink/tests/util/flink/LocalStandaloneFlinkResource.java](flink-end-to-end-tests/flink-end-to-end-tests-common/src/main/java/org/apache/flink/tests/util/flink/LocalStandaloneFlinkResource.java)
- [flink-kubernetes/pom.xml](flink-kubernetes/pom.xml)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/KubernetesResourceManagerDriver.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/KubernetesResourceManagerDriver.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/cli/KubernetesSessionCli.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/cli/KubernetesSessionCli.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/configuration/KubernetesConfigOptions.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/configuration/KubernetesConfigOptions.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/configuration/KubernetesResourceManagerDriverConfiguration.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/configuration/KubernetesResourceManagerDriverConfiguration.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/entrypoint/KubernetesEntrypointUtils.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/entrypoint/KubernetesEntrypointUtils.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/entrypoint/KubernetesResourceManagerFactory.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/entrypoint/KubernetesResourceManagerFactory.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/Fabric8FlinkKubeClient.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/Fabric8FlinkKubeClient.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/FlinkKubeClient.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/FlinkKubeClient.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/FlinkKubeClientFactory.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/FlinkKubeClientFactory.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/decorators/CmdJobManagerDecorator.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/decorators/CmdJobManagerDecorator.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/decorators/CmdTaskManagerDecorator.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/decorators/CmdTaskManagerDecorator.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/decorators/ExternalServiceDecorator.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/decorators/ExternalServiceDecorator.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/decorators/InitJobManagerDecorator.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/decorators/InitJobManagerDecorator.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/decorators/InitTaskManagerDecorator.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/decorators/InitTaskManagerDecorator.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/decorators/InternalServiceDecorator.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/decorators/InternalServiceDecorator.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/decorators/PersistentVolumeClaimMountDecorator.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/decorators/PersistentVolumeClaimMountDecorator.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/factory/KubernetesJobManagerFactory.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/factory/KubernetesJobManagerFactory.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/factory/KubernetesTaskManagerFactory.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/factory/KubernetesTaskManagerFactory.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/parameters/AbstractKubernetesParameters.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/parameters/AbstractKubernetesParameters.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/parameters/KubernetesJobManagerParameters.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/parameters/KubernetesJobManagerParameters.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/parameters/KubernetesTaskManagerParameters.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/parameters/KubernetesTaskManagerParameters.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/resources/KubernetesLeaderElector.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/resources/KubernetesLeaderElector.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/resources/KubernetesService.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/resources/KubernetesService.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/services/ClusterIPService.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/services/ClusterIPService.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/services/HeadlessClusterIPService.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/services/HeadlessClusterIPService.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/services/LoadBalancerService.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/services/LoadBalancerService.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/services/NodePortService.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/services/NodePortService.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/services/ServiceType.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/services/ServiceType.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/taskmanager/KubernetesTaskExecutorRunner.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/taskmanager/KubernetesTaskExecutorRunner.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/utils/Constants.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/utils/Constants.java)
- [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/utils/KubernetesUtils.java](flink-kubernetes/src/main/java/org/apache/flink/kubernetes/utils/KubernetesUtils.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/KubernetesClientTestBase.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/KubernetesClientTestBase.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/KubernetesPodTemplateTestUtils.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/KubernetesPodTemplateTestUtils.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/KubernetesResourceManagerDriverTest.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/KubernetesResourceManagerDriverTest.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/KubernetesTestBase.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/KubernetesTestBase.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/MixedDispatcher.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/MixedDispatcher.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/MixedKubernetesServerExtension.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/MixedKubernetesServerExtension.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/entrypoint/KubernetesWorkerResourceSpecFactoryTest.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/entrypoint/KubernetesWorkerResourceSpecFactoryTest.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/Fabric8FlinkKubeClientTest.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/Fabric8FlinkKubeClientTest.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/KubernetesJobManagerTestBase.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/KubernetesJobManagerTestBase.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/KubernetesTaskManagerTestBase.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/KubernetesTaskManagerTestBase.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/TestingFlinkKubeClient.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/TestingFlinkKubeClient.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/decorators/CmdJobManagerDecoratorTest.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/decorators/CmdJobManagerDecoratorTest.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/decorators/CmdTaskManagerDecoratorTest.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/decorators/CmdTaskManagerDecoratorTest.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/decorators/DecoratorWithPodTemplateTestBase.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/decorators/DecoratorWithPodTemplateTestBase.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/decorators/ExternalServiceDecoratorTest.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/decorators/ExternalServiceDecoratorTest.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/decorators/InitJobManagerDecoratorTest.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/decorators/InitJobManagerDecoratorTest.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/decorators/InitTaskManagerDecoratorTest.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/decorators/InitTaskManagerDecoratorTest.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/decorators/InternalServiceDecoratorTest.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/decorators/InternalServiceDecoratorTest.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/decorators/PersistentVolumeClaimMountDecoratorTest.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/decorators/PersistentVolumeClaimMountDecoratorTest.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/factory/KubernetesJobManagerFactoryTest.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/factory/KubernetesJobManagerFactoryTest.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/factory/KubernetesTaskManagerFactoryTest.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/factory/KubernetesTaskManagerFactoryTest.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/parameters/AbstractKubernetesParametersTest.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/parameters/AbstractKubernetesParametersTest.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/parameters/KubernetesJobManagerParametersTest.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/parameters/KubernetesJobManagerParametersTest.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/parameters/KubernetesTaskManagerParametersTest.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/parameters/KubernetesTaskManagerParametersTest.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/resources/KubernetesLeaderElectorITCase.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/kubeclient/resources/KubernetesLeaderElectorITCase.java)
- [flink-kubernetes/src/test/java/org/apache/flink/kubernetes/utils/KubernetesUtilsTest.java](flink-kubernetes/src/test/java/org/apache/flink/kubernetes/utils/KubernetesUtilsTest.java)
- [flink-kubernetes/src/test/resources/testing-nospec-pod-template.yaml](flink-kubernetes/src/test/resources/testing-nospec-pod-template.yaml)
- [flink-kubernetes/src/test/resources/testing-pod-template.yaml](flink-kubernetes/src/test/resources/testing-pod-template.yaml)
- [flink-runtime/src/main/java/org/apache/flink/runtime/clusterframework/ContaineredTaskManagerParameters.java](flink-runtime/src/main/java/org/apache/flink/runtime/clusterframework/ContaineredTaskManagerParameters.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/taskmanager/TaskManagerLocation.java](flink-runtime/src/main/java/org/apache/flink/runtime/taskmanager/TaskManagerLocation.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/taskmanager/UnresolvedTaskManagerLocation.java](flink-runtime/src/main/java/org/apache/flink/runtime/taskmanager/UnresolvedTaskManagerLocation.java)
- [flink-table/flink-sql-gateway/bin/sql-gateway.sh](flink-table/flink-sql-gateway/bin/sql-gateway.sh)
- [flink-yarn/src/main/java/org/apache/flink/yarn/Utils.java](flink-yarn/src/main/java/org/apache/flink/yarn/Utils.java)
- [flink-yarn/src/main/java/org/apache/flink/yarn/YarnClusterDescriptor.java](flink-yarn/src/main/java/org/apache/flink/yarn/YarnClusterDescriptor.java)
- [flink-yarn/src/main/java/org/apache/flink/yarn/configuration/YarnConfigOptions.java](flink-yarn/src/main/java/org/apache/flink/yarn/configuration/YarnConfigOptions.java)
- [flink-yarn/src/main/java/org/apache/flink/yarn/entrypoint/YarnApplicationClusterEntryPoint.java](flink-yarn/src/main/java/org/apache/flink/yarn/entrypoint/YarnApplicationClusterEntryPoint.java)
- [flink-yarn/src/test/java/org/apache/flink/yarn/UtilsTest.java](flink-yarn/src/test/java/org/apache/flink/yarn/UtilsTest.java)
- [flink-yarn/src/test/java/org/apache/flink/yarn/YarnClusterDescriptorTest.java](flink-yarn/src/test/java/org/apache/flink/yarn/YarnClusterDescriptorTest.java)
- [flink-yarn/src/test/java/org/apache/flink/yarn/entrypoint/YarnApplicationClusterEntryPointTest.java](flink-yarn/src/test/java/org/apache/flink/yarn/entrypoint/YarnApplicationClusterEntryPointTest.java)
- [flink-yarn/src/test/java/org/apache/flink/yarn/token/TestYarnAMDelegationTokenProvider.java](flink-yarn/src/test/java/org/apache/flink/yarn/token/TestYarnAMDelegationTokenProvider.java)
- [flink-yarn/src/test/java/org/apache/flink/yarn/token/TestYarnAMDelegationTokenReceiver.java](flink-yarn/src/test/java/org/apache/flink/yarn/token/TestYarnAMDelegationTokenReceiver.java)
- [flink-yarn/src/test/resources/META-INF/services/org.apache.flink.core.security.token.DelegationTokenProvider](flink-yarn/src/test/resources/META-INF/services/org.apache.flink.core.security.token.DelegationTokenProvider)
- [flink-yarn/src/test/resources/META-INF/services/org.apache.flink.core.security.token.DelegationTokenReceiver](flink-yarn/src/test/resources/META-INF/services/org.apache.flink.core.security.token.DelegationTokenReceiver)

</details>



This document provides a high-level overview of Apache Flink's deployment infrastructure, including resource provider integrations (Kubernetes, YARN, Standalone), binary distribution packaging, and high availability mechanisms.

## Overview

Flink is designed to be a versatile framework that supports various deployment scenarios. Every Flink cluster consists of three main components:
1.  **Flink Client**: Compiles applications into a `JobGraph` and submits them to the JobManager.
2.  **JobManager**: The central coordination component. It manages resource allocation and job execution.
3.  **TaskManager**: The worker nodes that execute the actual dataflow operators.

### Deployment Modes

Flink supports two primary modes for job submission:
*   **Application Mode**: The cluster is dedicated to a single application, and the user's `main()` method runs on the JobManager [docs/content/docs/deployment/resource-providers/standalone/docker.md:110-117]().
*   **Session Mode**: A long-running cluster that manages multiple jobs sharing the same TaskManagers [docs/content/docs/deployment/resource-providers/standalone/docker.md:43-46]().

### Process Lifecycle and Entrypoints
The startup logic for different environments is encapsulated in `ClusterEntrypoint` implementations. For example, `YarnSessionClusterEntrypoint` handles session clusters on YARN, while `YarnApplicationClusterEntryPoint` is used for application mode [flink-yarn/src/main/java/org/apache/flink/yarn/YarnClusterDescriptor.java:71-72]().

```mermaid
graph TD
    subgraph "Deployment Targets"
        K8s["Kubernetes"]
        YARN["YARN"]
        Standalone["Standalone / Docker"]
    end

    subgraph "Flink Cluster"
        JM["JobManager<br/>(ClusterEntrypoint)"]
        TM1["TaskManager"]
        TM2["TaskManager"]
    end

    Client["Flink Client<br/>(CLI / REST / SQL)"] -- "Submit JobGraph" --> JM
    JM -- "Deploy Tasks" --> TM1
    JM -- "Deploy Tasks" --> TM2

    K8s -.-> JM
    YARN -.-> JM
    Standalone -.-> JM
```
Sources: [flink-yarn/src/main/java/org/apache/flink/yarn/YarnClusterDescriptor.java:49-50](), [docs/content/docs/deployment/resource-providers/standalone/docker.md:87-114]()

## Kubernetes Deployment

Flink provides native integration with Kubernetes, allowing the JobManager to communicate directly with the Kubernetes API server to allocate and release TaskManager pods on demand.

*   **Native Integration**: Uses the `Fabric8FlinkKubeClient` (built on the `fabric8` library) to manage resources like Pods, Services, and ConfigMaps [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/Fabric8FlinkKubeClient.java:77-124]().
*   **Configuration**: Extensive options are provided via `KubernetesConfigOptions`, including image pull policies, service accounts, and pod templates [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/configuration/KubernetesConfigOptions.java:49-124]().
*   **Operator**: For production environments, the Flink Kubernetes Operator is the recommended way to manage Flink deployments.

For details, see [Kubernetes Deployment](#10.1).

Sources: [flink-kubernetes/pom.xml:66-85](), [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/Fabric8FlinkKubeClient.java:126-141]()

## YARN Deployment

In YARN environments, Flink acts as a YARN application. The `YarnClusterDescriptor` handles the interaction with the YARN ResourceManager to start the Flink Application Master (JobManager).

*   **Cluster Descriptor**: `YarnClusterDescriptor` is responsible for uploading Flink jars, configuration, and shipping files to HDFS before launching the Application Master [flink-yarn/src/main/java/org/apache/flink/yarn/YarnClusterDescriptor.java:23-73]().
*   **Configuration**: Managed via `YarnConfigOptions`, covering settings like vcores, application priority, and classpath inclusion for user jars [flink-yarn/src/main/java/org/apache/flink/yarn/configuration/YarnConfigOptions.java:44-125]().
*   **Hadoop Integration**: Flink uses `HadoopUtils` and `KerberosLoginProvider` to handle security and delegation tokens in secure clusters [flink-yarn/src/main/java/org/apache/flink/yarn/YarnClusterDescriptor.java:58-60]().

For details, see [YARN Deployment](#10.3).

Sources: [flink-yarn/src/main/java/org/apache/flink/yarn/YarnClusterDescriptor.java:1-143](), [docs/layouts/shortcodes/generated/yarn_config_configuration.html:1-100]()

## Standalone and Docker

Standalone mode is the simplest way to deploy Flink, requiring only a JVM on each node. It is often used for local development or within static container environments.

*   **Docker**: Official images are available on Docker Hub. Users can start a session cluster using `docker-compose` or individual `docker run` commands for JobManagers and TaskManagers [docs/content/docs/deployment/resource-providers/standalone/docker.md:30-74]().
*   **Application Mode on Docker**: Users can package their job JARs into the `/opt/flink/usrlib` directory of the image to create a self-contained application container [docs/content/docs/deployment/resource-providers/standalone/docker.md:123-148]().

Sources: [docs/content/docs/deployment/resource-providers/standalone/docker.md:43-86](), [docs/content.zh/docs/deployment/resource-providers/standalone/docker.md:43-86]()

## Packaging and Distribution

The Flink distribution is a self-contained directory structure created by the `flink-dist` module.

*   **Directory Structure**: The standard layout includes `bin/` for scripts, `lib/` for core jars (like `flink-dist*.jar`), and `opt/` for optional components like the SQL Gateway [flink-dist/src/main/flink-bin/bin/config.sh:20-67]().
*   **Environment Setup**: The `config.sh` script is central to setting up the `FLINK_CLASSPATH` and identifying necessary JARs like `flink-python*.jar` for PyFlink [flink-dist/src/main/flink-bin/bin/config.sh:69-86]().

For details, see [Packaging and Distribution](#10.2).

Sources: [flink-dist/src/main/flink-bin/bin/config.sh:1-160](), [flink-core/src/main/java/org/apache/flink/configuration/ConfigConstants.java:135-137]()

## High Availability (HA)

To prevent the JobManager from being a single point of failure, Flink supports High Availability.

*   **Leader Election**: Flink components use `KubernetesLeaderElector` or ZooKeeper-based equivalents to coordinate leadership [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/resources/KubernetesLeaderElector.java:28-50]().
*   **Persistence**: Kubernetes HA uses ConfigMaps to store leader information, including `leader-address` and `leader-session-id` [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/utils/Constants.java:96-97]().

For details, see [High Availability](#10.4).

Sources: [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/utils/KubernetesUtils.java:90-100](), [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/resources/KubernetesLeaderElector.java:28-50]()

## Component-to-Code Mapping

The following diagram maps high-level deployment concepts to their primary implementing classes in the Flink codebase.

```mermaid
classDiagram
    class ClusterDescriptor {
        <<Interface>>
        +deploySessionCluster()
        +deployApplicationCluster()
    }
    class KubernetesClusterDescriptor {
        +flinkKubeClient: Fabric8FlinkKubeClient
    }
    class YarnClusterDescriptor {
        +yarnClient: YarnClient
        +deploySessionCluster(ClusterSpecification)
        +deployApplicationCluster(ApplicationConfiguration)
    }
    class FlinkKubeClient {
        <<Interface>>
        +createJobManagerComponent()
        +createTaskManagerPod()
    }
    class Fabric8FlinkKubeClient {
        -internalClient: NamespacedKubernetesClient
    }

    ClusterDescriptor <|-- KubernetesClusterDescriptor
    ClusterDescriptor <|-- YarnClusterDescriptor
    FlinkKubeClient <|-- Fabric8FlinkKubeClient

    KubernetesClusterDescriptor --> Fabric8FlinkKubeClient : "uses"
    YarnClusterDescriptor --> YarnConfigOptions : "references"
    Fabric8FlinkKubeClient --> KubernetesConfigOptions : "reads"
```
Sources: [flink-yarn/src/main/java/org/apache/flink/yarn/YarnClusterDescriptor.java:23-73](), [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/kubeclient/Fabric8FlinkKubeClient.java:77-124](), [flink-kubernetes/src/main/java/org/apache/flink/kubernetes/configuration/KubernetesConfigOptions.java:49-124]()

---

