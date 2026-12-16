<!-- source: DeepWiki mcp.deepwiki.com · repo jMonkeyEngine/jmonkeyengine · page 8 Networking (SpiderMonkey) · fetched 2026-11-12 -->

# Networking (SpiderMonkey)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglAbstractDisplay.java
- jme3-networking/src/main/java/com/jme3/network/Client.java
- jme3-networking/src/main/java/com/jme3/network/Server.java
- jme3-networking/src/main/java/com/jme3/network/base/ConnectorAdapter.java
- jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java
- jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java
- jme3-networking/src/main/java/com/jme3/network/base/KernelAdapter.java
- jme3-networking/src/main/java/com/jme3/network/base/MessageBuffer.java
- jme3-networking/src/main/java/com/jme3/network/base/MessageListenerRegistry.java
- jme3-networking/src/main/java/com/jme3/network/base/MessageProtocol.java
- jme3-networking/src/main/java/com/jme3/network/kernel/AbstractKernel.java
- jme3-networking/src/main/java/com/jme3/network/kernel/tcp/SelectorKernel.java
- jme3-networking/src/main/java/com/jme3/network/kernel/udp/UdpConnector.java
- jme3-networking/src/main/java/com/jme3/network/kernel/udp/UdpKernel.java
- jme3-networking/src/main/java/com/jme3/network/message/SerializerRegistrationsMessage.java
- jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java
- jme3-networking/src/main/java/com/jme3/network/service/AbstractClientService.java
- jme3-networking/src/main/java/com/jme3/network/service/AbstractHostedConnectionService.java
- jme3-networking/src/main/java/com/jme3/network/service/AbstractHostedService.java
- jme3-networking/src/main/java/com/jme3/network/service/AbstractService.java
- jme3-networking/src/main/java/com/jme3/network/service/ClientService.java
- jme3-networking/src/main/java/com/jme3/network/service/ClientServiceManager.java
- jme3-networking/src/main/java/com/jme3/network/service/HostedService.java
- jme3-networking/src/main/java/com/jme3/network/service/HostedServiceManager.java
- jme3-networking/src/main/java/com/jme3/network/service/Service.java
- jme3-networking/src/main/java/com/jme3/network/service/ServiceManager.java
- jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcClientService.java
- jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcConnection.java
- jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcHostedService.java
- jme3-networking/src/main/java/com/jme3/network/service/rpc/msg/RpcResponseMessage.java
- jme3-networking/src/main/java/com/jme3/network/service/serializer/ClientSerializerRegistrationsService.java
- jme3-networking/src/main/java/com/jme3/network/service/serializer/ServerSerializerRegistrationsService.java
- jme3-networking/src/main/java/com/jme3/network/util/AbstractMessageDelegator.java
- jme3-networking/src/main/java/com/jme3/network/util/ObjectMessageDelegator.java
- jme3-networking/src/main/java/com/jme3/network/util/SessionDataDelegator.java

</details>



The jMonkeyEngine networking library, codenamed "SpiderMonkey," provides a robust framework for building client-server applications. It handles the complexities of network communication, including connection management, message serialization, and a flexible service layer for higher-level features like Remote Procedure Calls (RPC). This page offers a high-level overview of the SpiderMonkey architecture, with links to child pages for detailed explanations of its core components and service-oriented design.

## Client/Server Architecture

SpiderMonkey implements a traditional client-server model. The `Client` interface [jme3-networking/src/main/java/com/jme3/network/Client.java]() and `Server` interface [jme3-networking/src/main/java/com/jme3/network/Server.java]() define the primary roles.

The `DefaultClient` [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java]() and `DefaultServer` [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java]() classes provide concrete implementations, managing connections, message dispatching, and integrating with the underlying network kernels.

### Client-Server Interaction Flow

The following diagram illustrates the basic flow of a client connecting to a server and exchanging messages:

```mermaid
graph TD
    subgraph Client
        ClientApp[("Client Application")]
        ClientServiceManager(ClientServiceManager)
        DefaultClient(DefaultClient)
        ConnectorAdapter(ConnectorAdapter)
        ClientConnector(Connector)
    end

    subgraph Server
        ServerApp[("Server Application")]
        HostedServiceManager(HostedServiceManager)
        DefaultServer(DefaultServer)
        KernelAdapter(KernelAdapter)
        ServerKernel(Kernel)
    end

    ClientApp --> DefaultClient
    DefaultClient --> ClientServiceManager
    DefaultClient -- "connect()" --> ConnectorAdapter
    ConnectorAdapter -- "start()" --> ClientConnector

    ServerApp --> DefaultServer
    DefaultServer --> HostedServiceManager
    DefaultServer -- "start()" --> KernelAdapter
    KernelAdapter -- "initialize()" --> ServerKernel

    ClientConnector -- "TCP/UDP" --> ServerKernel
    ClientConnector -- "send(Message)" --> ConnectorAdapter
    ConnectorAdapter -- "toByteBuffer()" --> MessageProtocol
    MessageProtocol -- "send bytes" --> ClientConnector

    ServerKernel -- "receive bytes" --> KernelAdapter
    KernelAdapter -- "toMessage()" --> MessageProtocol
    MessageProtocol -- "dispatch Message" --> DefaultServer
    DefaultServer -- "notify MessageListeners" --> HostedServiceManager

    HostedServiceManager -- "process Message" --> ServerApp
    ServerApp -- "send(Message)" --> DefaultServer
    DefaultServer -- "toByteBuffer()" --> MessageProtocol
    MessageProtocol -- "send bytes" --> ServerKernel

    ServerKernel -- "TCP/UDP" --> ClientConnector
    ClientConnector -- "receive bytes" --> ConnectorAdapter
    ConnectorAdapter -- "toMessage()" --> MessageProtocol
    MessageProtocol -- "dispatch Message" --> DefaultClient
    DefaultClient -- "notify MessageListeners" --> ClientServiceManager
    ClientServiceManager -- "process Message" --> ClientApp

    style ClientApp fill:#fff,stroke:#333,stroke-width:2px
    style ServerApp fill:#fff,stroke:#333,stroke-width:2px
    style DefaultClient fill:#f9f,stroke:#333,stroke-width:2px
    style DefaultServer fill:#f9f,stroke:#333,stroke-width:2px
    style ClientServiceManager fill:#ccf,stroke:#333,stroke-width:2px
    style HostedServiceManager fill:#ccf,stroke:#333,stroke-width:2px
    style ConnectorAdapter fill:#afa,stroke:#333,stroke-width:2px
    style KernelAdapter fill:#afa,stroke:#333,stroke-width:2px
    style ClientConnector fill:#ffc,stroke:#333,stroke-width:2px
    style ServerKernel fill:#ffc,stroke:#333,stroke-width:2px
    style MessageProtocol fill:#fcc,stroke:#333,stroke-width:2px
```
Sources:
- [jme3-networking/src/main/java/com/jme3/network/Client.java]()
- [jme3-networking/src/main/java/com/jme3/network/Server.java]()
- [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java]()
- [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java]()
- [jme3-networking/src/main/java/com/jme3/network/base/ConnectorAdapter.java]()
- [jme3-networking/src/main/java/com/jme3/network/base/KernelAdapter.java]()
- [jme3-networking/src/main/java/com/jme3/network/base/MessageProtocol.java]()

## Message Serialization

Central to SpiderMonkey's communication is the `Serializer` class [jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java:57-57](), which handles converting Java objects into byte buffers for network transmission and vice-versa. This allows arbitrary Java objects to be sent as messages.

The `Serializer` maintains a registry of classes and their corresponding serialization logic. It supports primitive types, common Java collections, and custom `Serializable` classes. For details on how to register custom classes and the underlying serialization mechanisms, see [Network Core](#8.1).

The `MessageProtocol` interface [jme3-networking/src/main/java/com/jme3/network/base/MessageProtocol.java:50-72]() defines the contract for converting `Message` objects to `ByteBuffer` and back, and for creating `MessageBuffer` instances to handle rolling message accumulation. The `SerializerMessageProtocol` (used by `DefaultClient` [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java:87-87] and `DefaultServer` [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:92-92]) is the default implementation that leverages the `Serializer` for this purpose.

### Dynamic Serializer Registration

To ensure compatibility between clients and servers, especially when dealing with dynamically loaded or service-provided classes, SpiderMonkey includes a mechanism for dynamic serializer registration. The `SerializerRegistrationsMessage` [jme3-networking/src/main/java/com/jme3/network/message/SerializerRegistrationsMessage.java]() is used to send serializer registration information from the server to connected clients.

The `ServerSerializerRegistrationsService` [jme3-networking/src/main/java/com/jme3/network/service/serializer/ServerSerializerRegistrationsService.java]() on the server compiles the current serializer registry into a `SerializerRegistrationsMessage` [jme3-networking/src/main/java/com/jme3/network/message/SerializerRegistrationsMessage.java:154-179]() and sends it to new clients. The `ClientSerializerRegistrationsService` [jme3-networking/src/main/java/com/jme3/network/service/serializer/ClientSerializerRegistrationsService.java]() on the client receives this message and applies the registrations, ensuring that both ends of the connection can correctly serialize and deserialize messages.

Sources:
- [jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java]()
- [jme3-networking/src/main/java/com/jme3/network/base/MessageProtocol.java]()
- [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java]()
- [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java]()
- [jme3-networking/src/main/java/com/jme3/network/message/SerializerRegistrationsMessage.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/serializer/ServerSerializerRegistrationsService.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/serializer/ClientSerializerRegistrationsService.java]()

## The Service Layer

The SpiderMonkey networking library provides a flexible service layer built around `ServiceManager` [jme3-networking/src/main/java/com/jme3/network/service/ServiceManager.java]() instances. This layer allows for modular extension of networking functionality, such as RPC, without modifying the core client/server implementations.

`ClientServiceManager` [jme3-networking/src/main/java/com/jme3/network/service/ClientServiceManager.java]() and `HostedServiceManager` [jme3-networking/src/main/java/com/jme3/network/service/HostedServiceManager.java]() manage `ClientService` [jme3-networking/src/main/java/com/jme3/network/service/ClientService.java]() and `HostedService` [jme3-networking/src/main/java/com/jme3/network/service/HostedService.java]() implementations, respectively. These services can listen for messages, send messages, and interact with the underlying `Client` or `Server` objects.

### Remote Procedure Calls (RPC)

A key feature of the service layer is its support for Remote Procedure Calls (RPC). The `RpcConnection` class [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcConnection.java]() wraps a `MessageConnection` to provide RPC capabilities. It handles the marshalling of method calls and arguments into `RpcCallMessage` [jme3-networking/src/main/java/com/jme3/network/service/rpc/msg/RpcCallMessage.java]() and the unmarshalling of results or exceptions from `RpcResponseMessage` [jme3-networking/src/main/java/com/jme3/network/service/rpc/msg/RpcResponseMessage.java]().

The `RpcClientService` [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcClientService.java]() and `RpcHostedService` [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcHostedService.java]() are concrete service implementations that leverage `RpcConnection` to enable RPC between clients and servers. This allows developers to define interfaces and have their methods called remotely as if they were local.

For a detailed guide on how to implement and use network services and RPC, see [Network Services and RPC](#8.2).

Sources:
- [jme3-networking/src/main/java/com/jme3/network/service/ServiceManager.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/ClientServiceManager.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/HostedServiceManager.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/ClientService.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/HostedService.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcConnection.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/rpc/msg/RpcCallMessage.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/rpc/msg/RpcResponseMessage.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcClientService.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcHostedService.java]()

## Further Reading

For a deeper dive into the core components of the SpiderMonkey networking library, including the `Network` API, `MessageProtocol`, and `Serializer` framework, refer to:
- [Network Core](#8.1)

To understand how to build higher-level networking features using the service layer, including RPC and custom services, consult:
- [Network Services and RPC](#8.2)

---

