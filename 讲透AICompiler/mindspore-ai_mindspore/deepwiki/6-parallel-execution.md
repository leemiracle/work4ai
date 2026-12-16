<!-- source: DeepWiki mcp.deepwiki.com · repo mindspore-ai/mindspore · page 6 Parallel Execution · fetched 2026-11-17 -->

# Parallel Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mindspore/ccsrc/frontend/parallel/allreduce_fusion/allreduce_fusion.cc](mindspore/ccsrc/frontend/parallel/allreduce_fusion/allreduce_fusion.cc)
- [mindspore/ccsrc/frontend/parallel/allreduce_fusion/allreduce_fusion.h](mindspore/ccsrc/frontend/parallel/allreduce_fusion/allreduce_fusion.h)
- [mindspore/ccsrc/frontend/parallel/allreduce_fusion/step_allreduce_fusion.cc](mindspore/ccsrc/frontend/parallel/allreduce_fusion/step_allreduce_fusion.cc)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/costmodel.h](mindspore/ccsrc/frontend/parallel/auto_parallel/costmodel.h)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/dp_algo_costmodel.cc](mindspore/ccsrc/frontend/parallel/auto_parallel/dp_algo_costmodel.cc)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/dp_algo_costmodel.h](mindspore/ccsrc/frontend/parallel/auto_parallel/dp_algo_costmodel.h)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/edge_costmodel.cc](mindspore/ccsrc/frontend/parallel/auto_parallel/edge_costmodel.cc)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/edge_costmodel.h](mindspore/ccsrc/frontend/parallel/auto_parallel/edge_costmodel.h)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/graph_costmodel.cc](mindspore/ccsrc/frontend/parallel/auto_parallel/graph_costmodel.cc)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/graph_costmodel.h](mindspore/ccsrc/frontend/parallel/auto_parallel/graph_costmodel.h)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/operator_costmodel.cc](mindspore/ccsrc/frontend/parallel/auto_parallel/operator_costmodel.cc)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/operator_costmodel.h](mindspore/ccsrc/frontend/parallel/auto_parallel/operator_costmodel.h)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_cost.cc](mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_cost.cc)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_cost.h](mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_cost.h)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_generate_strategy.cc](mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_generate_strategy.cc)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_generate_strategy.h](mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_generate_strategy.h)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_graph.h](mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_graph.h)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_parse_graph.cc](mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_parse_graph.cc)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_parse_graph.h](mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_parse_graph.h)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_partition.cc](mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_partition.cc)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_partition.h](mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_partition.h)
- [mindspore/ccsrc/frontend/parallel/costmodel_context.cc](mindspore/ccsrc/frontend/parallel/costmodel_context.cc)
- [mindspore/ccsrc/frontend/parallel/costmodel_context.h](mindspore/ccsrc/frontend/parallel/costmodel_context.h)
- [mindspore/ccsrc/frontend/parallel/device_manager.cc](mindspore/ccsrc/frontend/parallel/device_manager.cc)
- [mindspore/ccsrc/frontend/parallel/device_manager.h](mindspore/ccsrc/frontend/parallel/device_manager.h)
- [mindspore/ccsrc/frontend/parallel/dynamic_creator.h](mindspore/ccsrc/frontend/parallel/dynamic_creator.h)
- [mindspore/ccsrc/frontend/parallel/graph_util/node_info.cc](mindspore/ccsrc/frontend/parallel/graph_util/node_info.cc)
- [mindspore/ccsrc/frontend/parallel/graph_util/node_info.h](mindspore/ccsrc/frontend/parallel/graph_util/node_info.h)
- [mindspore/ccsrc/frontend/parallel/graph_util/pipeline_split_utils.cc](mindspore/ccsrc/frontend/parallel/graph_util/pipeline_split_utils.cc)
- [mindspore/ccsrc/frontend/parallel/graph_util/pipeline_split_utils.h](mindspore/ccsrc/frontend/parallel/graph_util/pipeline_split_utils.h)
- [mindspore/ccsrc/frontend/parallel/group_manager.cc](mindspore/ccsrc/frontend/parallel/group_manager.cc)
- [mindspore/ccsrc/frontend/parallel/group_manager.h](mindspore/ccsrc/frontend/parallel/group_manager.h)
- [mindspore/ccsrc/frontend/parallel/node_check.cc](mindspore/ccsrc/frontend/parallel/node_check.cc)
- [mindspore/ccsrc/frontend/parallel/node_check.h](mindspore/ccsrc/frontend/parallel/node_check.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/activation_info.cc](mindspore/ccsrc/frontend/parallel/ops_info/activation_info.cc)
- [mindspore/ccsrc/frontend/parallel/ops_info/activation_info.h](mindspore/ccsrc/frontend/parallel/ops_info/activation_info.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/arithmetic_info.cc](mindspore/ccsrc/frontend/parallel/ops_info/arithmetic_info.cc)
- [mindspore/ccsrc/frontend/parallel/ops_info/arithmetic_info.h](mindspore/ccsrc/frontend/parallel/ops_info/arithmetic_info.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/bias_add_info.cc](mindspore/ccsrc/frontend/parallel/ops_info/bias_add_info.cc)
- [mindspore/ccsrc/frontend/parallel/ops_info/bias_add_info.h](mindspore/ccsrc/frontend/parallel/ops_info/bias_add_info.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/concat_info.cc](mindspore/ccsrc/frontend/parallel/ops_info/concat_info.cc)
- [mindspore/ccsrc/frontend/parallel/ops_info/concat_info.h](mindspore/ccsrc/frontend/parallel/ops_info/concat_info.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/layer_norm_info.cc](mindspore/ccsrc/frontend/parallel/ops_info/layer_norm_info.cc)
- [mindspore/ccsrc/frontend/parallel/ops_info/layer_norm_info.h](mindspore/ccsrc/frontend/parallel/ops_info/layer_norm_info.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/matmul_info.cc](mindspore/ccsrc/frontend/parallel/ops_info/matmul_info.cc)
- [mindspore/ccsrc/frontend/parallel/ops_info/matmul_info.h](mindspore/ccsrc/frontend/parallel/ops_info/matmul_info.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/operator_info.cc](mindspore/ccsrc/frontend/parallel/ops_info/operator_info.cc)
- [mindspore/ccsrc/frontend/parallel/ops_info/operator_info.h](mindspore/ccsrc/frontend/parallel/ops_info/operator_info.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/ops_utils.h](mindspore/ccsrc/frontend/parallel/ops_info/ops_utils.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/stand_alone_info.cc](mindspore/ccsrc/frontend/parallel/ops_info/stand_alone_info.cc)
- [mindspore/ccsrc/frontend/parallel/ops_info/stand_alone_info.h](mindspore/ccsrc/frontend/parallel/ops_info/stand_alone_info.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/transpose_info.cc](mindspore/ccsrc/frontend/parallel/ops_info/transpose_info.cc)
- [mindspore/ccsrc/frontend/parallel/ops_info/transpose_info.h](mindspore/ccsrc/frontend/parallel/ops_info/transpose_info.h)
- [mindspore/ccsrc/frontend/parallel/parameter_manager.cc](mindspore/ccsrc/frontend/parallel/parameter_manager.cc)
- [mindspore/ccsrc/frontend/parallel/parameter_manager.h](mindspore/ccsrc/frontend/parallel/parameter_manager.h)
- [mindspore/ccsrc/frontend/parallel/pass/handle_group_info.cc](mindspore/ccsrc/frontend/parallel/pass/handle_group_info.cc)
- [mindspore/ccsrc/frontend/parallel/pass/handle_group_info.h](mindspore/ccsrc/frontend/parallel/pass/handle_group_info.h)
- [mindspore/ccsrc/frontend/parallel/pass/micro_interleaved_order_control.h](mindspore/ccsrc/frontend/parallel/pass/micro_interleaved_order_control.h)
- [mindspore/ccsrc/frontend/parallel/pass/overlap_opt_shard_in_pipeline.cc](mindspore/ccsrc/frontend/parallel/pass/overlap_opt_shard_in_pipeline.cc)
- [mindspore/ccsrc/frontend/parallel/pass/overlap_opt_shard_in_pipeline.h](mindspore/ccsrc/frontend/parallel/pass/overlap_opt_shard_in_pipeline.h)
- [mindspore/ccsrc/frontend/parallel/pass/swap_dp_allreduce_reducescatter.cc](mindspore/ccsrc/frontend/parallel/pass/swap_dp_allreduce_reducescatter.cc)
- [mindspore/ccsrc/frontend/parallel/pass/swap_dp_allreduce_reducescatter.h](mindspore/ccsrc/frontend/parallel/pass/swap_dp_allreduce_reducescatter.h)
- [mindspore/ccsrc/frontend/parallel/pipeline_transformer/pipeline_transformer.cc](mindspore/ccsrc/frontend/parallel/pipeline_transformer/pipeline_transformer.cc)
- [mindspore/ccsrc/frontend/parallel/pipeline_transformer/pipeline_transformer.h](mindspore/ccsrc/frontend/parallel/pipeline_transformer/pipeline_transformer.h)
- [mindspore/ccsrc/frontend/parallel/step_auto_parallel.cc](mindspore/ccsrc/frontend/parallel/step_auto_parallel.cc)
- [mindspore/ccsrc/frontend/parallel/step_auto_parallel.h](mindspore/ccsrc/frontend/parallel/step_auto_parallel.h)
- [mindspore/ccsrc/frontend/parallel/step_parallel.cc](mindspore/ccsrc/frontend/parallel/step_parallel.cc)
- [mindspore/ccsrc/frontend/parallel/step_parallel.h](mindspore/ccsrc/frontend/parallel/step_parallel.h)
- [mindspore/ccsrc/frontend/parallel/step_parallel_utils.cc](mindspore/ccsrc/frontend/parallel/step_parallel_utils.cc)
- [mindspore/ccsrc/frontend/parallel/step_parallel_utils.h](mindspore/ccsrc/frontend/parallel/step_parallel_utils.h)
- [mindspore/ccsrc/frontend/parallel/strategy.h](mindspore/ccsrc/frontend/parallel/strategy.h)
- [mindspore/python/mindspore/ops/_grad_experimental/grad_comm_ops.py](mindspore/python/mindspore/ops/_grad_experimental/grad_comm_ops.py)
- [mindspore/python/mindspore/parallel/_tensor.py](mindspore/python/mindspore/parallel/_tensor.py)
- [mindspore/python/mindspore/parallel/_utils.py](mindspore/python/mindspore/parallel/_utils.py)
- [tests/ut/cpp/parallel/auto_parallel/rec_partition_test.cc](tests/ut/cpp/parallel/auto_parallel/rec_partition_test.cc)
- [tests/ut/python/parallel/test_autoparallel_rec_shared_param_strmodif.py](tests/ut/python/parallel/test_autoparallel_rec_shared_param_strmodif.py)
- [tests/ut/python/parallel/test_concat.py](tests/ut/python/parallel/test_concat.py)
- [tests/ut/python/parallel/test_dynamic_data_sink.py](tests/ut/python/parallel/test_dynamic_data_sink.py)
- [tests/ut/python/parallel/test_layout_compare.py](tests/ut/python/parallel/test_layout_compare.py)
- [tests/ut/python/parallel/test_pipeline_inference.py](tests/ut/python/parallel/test_pipeline_inference.py)
- [tests/ut/python/parallel/test_pipeline_shared_parameter.py](tests/ut/python/parallel/test_pipeline_shared_parameter.py)
- [tests/ut/python/parallel/test_pipeline_split.py](tests/ut/python/parallel/test_pipeline_split.py)
- [tests/ut/python/parallel/test_stand_alone.py](tests/ut/python/parallel/test_stand_alone.py)

</details>



## Introduction

Parallel Execution in MindSpore refers to the framework and mechanisms that enable distributed training of neural networks across multiple devices and nodes. MindSpore supports various parallelism strategies including data parallelism, model parallelism, pipeline parallelism, and hybrid parallelism to address the challenges of training large-scale models efficiently.

This document explains the architecture, components, and principles of MindSpore's parallel execution subsystem, which enables automatic or semi-automatic partitioning of computation graphs and execution across multiple computing devices.

Sources:
- [mindspore/ccsrc/frontend/parallel/step_parallel.cc:1-243]()
- [mindspore/python/mindspore/parallel/_utils.py:1-42]()

## Parallel Execution Architecture

The parallel execution system in MindSpore consists of multiple interdependent components that work together to optimize and distribute neural network training across devices.

```mermaid
flowchart TB
    subgraph "Parallel Context Management"
        ParallelContext["ParallelContext"] --> ParallelMode{"Parallel Mode"}
        ParallelMode -->|"AUTO_PARALLEL"| AutoParallel["Auto Strategy Search"]
        ParallelMode -->|"SEMI_AUTO_PARALLEL"| SemiAutoParallel["Semi-auto Parallelism"]
        ParallelMode -->|"DATA_PARALLEL"| DataParallel["Data Parallelism"]
        ParallelMode -->|"HYBRID_PARALLEL"| HybridParallel["Hybrid Parallelism"]
        ParallelMode -->|"STAND_ALONE"| StandAlone["Stand Alone"]
    end

    subgraph "Device Management"
        DeviceManager["DeviceManager"] --> DeviceMatrix["Device Matrix"]
        DeviceManager --> DeviceNum["Device Number"]
        DeviceManager --> StageNum["Stage Number"]
        DeviceManager --> StageID["Stage ID"]
    end

    subgraph "Strategy Generation"
        StrategySearch["Strategy Search"] --> DP["Dynamic Programming"]
        StrategySearch --> RP["Recursive Programming"]
        StrategySearch --> SP["Sharding Propagation"]
        CostModel["Cost Model"] --> GraphCostModel["Graph Cost Model"]
        CostModel --> EdgeCostModel["Edge Cost Model"]
        CostModel --> OperatorCostModel["Operator Cost Model"]
    end

    subgraph "Graph Transformation"
        StepParallel["StepParallel"] --> StrategyApplication["Strategy Application"]
        StrategyApplication --> TensorRedistribution["Tensor Redistribution"]
        StrategyApplication --> CommOpInsertion["Communication Op Insertion"]
        PipelineTransformer["PipelineTransformer"] --> Coloring["Graph Coloring"]
        PipelineTransformer --> CutGraph["Graph Cutting"]
        PipelineTransformer --> MicroBatchInsertion["Micro-Batch Insertion"]
    end

    ParallelContext -- "Configure" --> DeviceManager
    ParallelContext -- "Select" --> StrategySearch
    StrategySearch -- "Uses" --> CostModel
    DeviceManager -- "Informs" --> StepParallel
    StepParallel -- "Transforms" --> PipelineTransformer

    classDef noColor fill:#fff;
    class ParallelContext,DeviceManager,StrategySearch,CostModel,StepParallel,PipelineTransformer,ParallelMode,AutoParallel,SemiAutoParallel,DataParallel,HybridParallel,StandAlone,DeviceMatrix,DeviceNum,StageNum,StageID,DP,RP,SP,GraphCostModel,EdgeCostModel,OperatorCostModel,StrategyApplication,TensorRedistribution,CommOpInsertion,Coloring,CutGraph,MicroBatchInsertion noColor;
```

Sources:
- [mindspore/ccsrc/frontend/parallel/step_parallel.cc:1-243]()
- [mindspore/ccsrc/frontend/parallel/device_manager.cc:1-100]()
- [mindspore/ccsrc/frontend/parallel/step_auto_parallel.cc:128-214]()
- [mindspore/ccsrc/frontend/parallel/pipeline_transformer/pipeline_transformer.cc:176-475]()

## Parallel Context

The Parallel Context is a central component that manages configurations for parallelism in MindSpore. It stores and provides access to various parameters that control how a model is distributed across devices.

```mermaid
classDiagram
    class ParallelContext {
        +parallel_mode: string
        +device_num: int
        +gradients_mean: bool
        +gradient_fp32_sync: bool
        +loss_repeated_mean: bool
        +auto_parallel_search_mode: string
        +strategy_ckpt_load_file: string
        +strategy_ckpt_save_file: string
        +set_parallel_mode()
        +set_device_num()
        +set_gradients_mean()
        +set_gradient_fp32_sync()
        +set_strategy_search_mode()
        +get_parallel_mode()
        +get_device_num()
        +get_gradient_fp32_sync()
        +get_strategy_search_mode()
    }
```

The Parallel Context can be configured with different parallel modes:

| Parallel Mode | Description |
|---------------|-------------|
| AUTO_PARALLEL | Automatically searches for the optimal parallelization strategy |
| SEMI_AUTO_PARALLEL | Partially specified by user, partially determined automatically |
| DATA_PARALLEL | Traditional data parallelism where each device processes different batches |
| HYBRID_PARALLEL | Combination of data, model and pipeline parallelism |
| STAND_ALONE | Single device execution without parallelism |

Sources:
- [mindspore/python/mindspore/parallel/_utils.py:33-36]()
- [mindspore/ccsrc/frontend/parallel/step_auto_parallel.cc:101-124]()

## Device Management

The Device Manager handles the allocation of devices for distributed execution. It manages the device matrix, which maps logical parallelism dimensions to physical devices.

```mermaid
classDiagram
    class DeviceManager {
        -RankList global_device_list
        -int64_t stage_num
        -int64_t device_num_per_stage
        -int64_t global_rank
        -int64_t stage_id
        +Init()
        +CreateGroupForPipelineParallel()
        +FindRankListByHashName()
        +GetDeviceListInThisStage()
        +GetDeviceListByStageId()
        +DeviceNum()
        +global_rank()
        +stage_id()
        +stage_num()
    }
```

For pipeline parallelism, the device manager also assigns devices to different pipeline stages.

Sources:
- [mindspore/ccsrc/frontend/parallel/device_manager.cc:1-100]()
- [mindspore/ccsrc/frontend/parallel/ops_info/operator_info.h:126-135]()

## Operator Information for Parallelism

Each operator in MindSpore's computational graph has associated parallelism information that describes how it should be partitioned across devices.

```mermaid
classDiagram
    class OperatorInfo {
        +std::string name
        +Shapes inputs_shape
        +Shapes outputs_shape
        +PrimitiveAttrs attrs
        +std::vector~bool~ is_parameter
        +Init()
        +GenerateStrategies()
        +SetCostUnderStrategy()
        +CheckStrategyByVector()
    }

    class MatMulInfo {
        -bool transpose_a
        -bool transpose_b
        -std::vector~int~ batch_dims
        +InferForwardCommunication()
        +GenerateStrategies()
        +GetCommonShape()
        +CheckStrategy()
    }

    class ActivationInfo {
        +GenerateStrategies()
        +SetCostUnderStrategy()
    }

    OperatorInfo <|-- MatMulInfo
    OperatorInfo <|-- ActivationInfo
```

The `OperatorInfo` base class defines methods for generating valid parallelization strategies and calculating their costs. Different operator types inherit from it and implement specialized logic.

Sources:
- [mindspore/ccsrc/frontend/parallel/ops_info/operator_info.h:117-599]()
- [mindspore/ccsrc/frontend/parallel/ops_info/matmul_info.cc:38-93]()
- [mindspore/ccsrc/frontend/parallel/ops_info/activation_info.cc:1-25]()

## Strategy Generation and Search

MindSpore supports several algorithms for searching and determining the best parallelization strategy.

```mermaid
flowchart TD
    subgraph "Strategy Search Process"
        Start["Start Strategy Search"] --> Mode{"Strategy Search Mode"}
        Mode -->|"Dynamic Programming"| DP["Dynamic Programming Search"]
        Mode -->|"Recursive Programming"| RP["Recursive Strategy Search"]
        Mode -->|"Sharding Propagation"| SP["Sharding Propagation"]
        
        DP --> CostModel["Operator Cost Models"]
        RP --> PropagateInputs["PropagateFromInputs()"]
        RP --> PropagateOutputs["PropagateFromOutputs()"]
        SP --> ShardingPropRules["Sharding Propagation Rules"]
        
        CostModel --> OptimalStrategy["Optimal Strategy"]
        PropagateInputs --> RPStrategy["RP Strategy"]
        PropagateOutputs --> RPStrategy
        ShardingPropRules --> SPStrategy["SP Strategy"]
        
        OptimalStrategy --> Apply["Apply Strategy"]
        RPStrategy --> Apply
        SPStrategy --> Apply
    end
```

The strategy search algorithms include:

| Search Mode | Description | Benefits |
|-------------|-------------|----------|
| Dynamic Programming | Uses cost models to find the optimal strategy | Optimal performance but higher search cost |
| Recursive Programming | Propagates strategies from inputs to outputs and vice versa | Faster than DP, good for large models |
| Sharding Propagation | Propagates sharding specifications through the graph | Efficient for very large models, works with limited memory |

Sources:
- [mindspore/ccsrc/frontend/parallel/step_auto_parallel.cc:65-88]()
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_generate_strategy.cc:111-120]()
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_generate_strategy.h:32-88]()

## Tensor Redistribution

When two connected operators have different parallelization strategies, tensor redistribution is needed to transform the data between them.

```mermaid
flowchart TB
    subgraph "Tensor Redistribution Process"
        direction TB
        OpA["Operator A with Strategy S1"] --> OutputTensor["Output Tensor with Layout L1"]
        OutputTensor --> Redistribution["Tensor Redistribution"]
        Redistribution --> InputTensor["Input Tensor with Layout L2"]
        InputTensor --> OpB["Operator B with Strategy S2"]
        
        Redistribution --> |"If needed"| AllGather["AllGather"]
        Redistribution --> |"If needed"| AllToAll["AllToAll"]
        Redistribution --> |"If needed"| Split["Split"]
        Redistribution --> |"If needed"| Concat["Concat"]
    end
```

This mechanism inserts the necessary communication operators (like AllGather, AllReduce, Split) when data needs to be rearranged between operators with different distribution patterns.

Sources:
- [mindspore/ccsrc/frontend/parallel/step_parallel.cc:514-607]()
- [mindspore/ccsrc/frontend/parallel/step_parallel_utils.cc:429-545]()

## Pipeline Parallelism

Pipeline parallelism splits the model vertically across stages, with each stage executing on different devices and processing data in a pipeline fashion.

```mermaid
flowchart LR
    subgraph "Pipeline Parallel Execution"
        direction TB
        Input["Input Data"] --> Micro["Micro Batch Division"]
        
        subgraph "Stage 0"
            S0L1["Layer 1"] --> S0L2["Layer 2"]
        end
        
        subgraph "Stage 1"
            S1L3["Layer 3"] --> S1L4["Layer 4"]
        end
        
        subgraph "Stage 2"
            S2L5["Layer 5"] --> S2L6["Layer 6"]
        end
        
        Micro -->|"Micro-batch 0"| S0L1
        S0L2 -->|"Send/Receive"| S1L3
        S1L4 -->|"Send/Receive"| S2L5
        S2L6 --> Output["Output"]
    end
```

The `PipelineTransformer` class handles:
1. Graph coloring to identify stages
2. Graph cutting to separate stages
3. Send/Receive operator insertion for cross-stage communication
4. Micro-batch insertion for pipeline execution

Sources:
- [mindspore/ccsrc/frontend/parallel/pipeline_transformer/pipeline_transformer.cc:176-475]()
- [mindspore/ccsrc/frontend/parallel/pipeline_transformer/pipeline_transformer.h:42-67]()
- [mindspore/ccsrc/frontend/parallel/graph_util/pipeline_split_utils.cc:58-163]()

## Step Parallel Process

The main parallel execution process in MindSpore is implemented in the `StepParallel` function, which transforms the computation graph for distributed execution.

```mermaid
flowchart TB
    subgraph "StepParallel Process"
        direction TB
        Input["Input Graph"] --> MarkForward["Mark Forward Nodes"]
        MarkForward --> ExtractInfo["Extract Operator Information"]
        ExtractInfo --> ParallelCC["Parallel CNode Creator"]
        ParallelCC --> InsertComm["Insert Communication Operators"]
        InsertComm --> Redistribution["Insert Redistribution Operators"]
        Redistribution --> Output["Parallel Execution Graph"]
    end
```

Key steps in this process include:
1. Marking forward-computation nodes
2. Extracting operator information
3. Creating parallel computation nodes
4. Inserting communication operators for gradient synchronization
5. Inserting redistribution operators for tensor layout transformation

Sources:
- [mindspore/ccsrc/frontend/parallel/step_parallel.cc:1-243]()
- [mindspore/ccsrc/frontend/parallel/step_parallel_utils.cc:72-83]()

## Cost Models for Strategy Selection

MindSpore uses various cost models to evaluate and select parallelization strategies.

```mermaid
classDiagram
    class CostModel {
        +double communication_cost
        +double computation_cost
        +double communication_without_para_cost
        +double communication_with_para_cost
        +double memory_cost
        +CalculateCommunicationCost()
        +CalculateComputationCost()
        +CalculateMemoryCost()
    }

    class OperatorCost {
        +Slog()
        +PReduce()
        +PCommunicationOutput()
        +PCommunicationBiasAdd()
        +PCommunicationIn2Out()
    }

    class GraphCostModel {
        -std::vector<std::shared_ptr<Edge>> edges_
        -std::vector<std::shared_ptr<OperatorInfo>> ops_
        +Init()
        +CalculateEdgeCost()
        +CalculateOpsAndEdgesCost()
    }

    class EdgeCostModel {
        -std::vector<std::shared_ptr<Edge>> edges_
        +CalculateEdgesCost()
    }

    CostModel <|-- OperatorCost
    CostModel <|-- GraphCostModel
    CostModel <|-- EdgeCostModel
```

These cost models consider:
1. Computation costs - execution time for operators
2. Communication costs - data exchange between devices
3. Memory costs - memory usage of intermediate results

Sources:
- [mindspore/ccsrc/frontend/parallel/auto_parallel/graph_costmodel.cc:1-14]()
- [mindspore/ccsrc/frontend/parallel/auto_parallel/edge_costmodel.cc:1-5]()
- [mindspore/ccsrc/frontend/parallel/auto_parallel/operator_costmodel.h:1-13]()

## Data Parallelism Implementation

Data parallelism is the simplest and most commonly used form of parallelism in MindSpore.

```mermaid
flowchart TB
    subgraph "Data Parallelism"
        direction TB
        DataSet["Dataset"] --> Split["Data Split"]
        
        Split -->|"Batch 1"| GPU1["Device 1"]
        Split -->|"Batch 2"| GPU2["Device 2"]
        Split -->|"Batch 3"| GPU3["Device 3"]
        Split -->|"Batch 4"| GPU4["Device 4"]
        
        GPU1 --> GradSync["Gradient Synchronization (AllReduce)"]
        GPU2 --> GradSync
        GPU3 --> GradSync
        GPU4 --> GradSync
        
        GradSync --> ParamUpdate["Parameter Update"]
    end
```

In data parallelism:
1. Each device has a complete copy of the model
2. Data is split among devices, with each processing different batches
3. After forward and backward passes, gradients are synchronized using AllReduce operations
4. Parameters are updated identically on all devices

Sources:
- [mindspore/ccsrc/frontend/parallel/step_parallel.cc:50-63]()
- [mindspore/ccsrc/frontend/parallel/parameter_manager.cc:58-106]()

## Model Parallelism Implementation

Model parallelism splits the model itself across devices, with each device handling a portion of the model.

```mermaid
flowchart TB
    subgraph "Model Parallelism"
        direction TB
        Input["Input Data"] --> Device1["Device 1: Layers 1-3"]
        Device1 -->|"Intermediate Results"| Device2["Device 2: Layers 4-6"]
        Device2 -->|"Intermediate Results"| Device3["Device 3: Layers 7-9"]
        Device3 --> Output["Output"]
        
        Device1 -->|"Parameter Gradients"| Device1Update["Update Parameters"]
        Device2 -->|"Parameter Gradients"| Device2Update["Update Parameters"]
        Device3 -->|"Parameter Gradients"| Device3Update["Update Parameters"]
    end
```

Key aspects of model parallelism:
1. Each device contains a portion of the model's layers or operators
2. Communication between devices occurs for intermediate activations
3. Synchronization happens only for connected layers across devices
4. Each device updates only its portion of parameters

Sources:
- [mindspore/ccsrc/frontend/parallel/step_auto_parallel.cc:216-243]()
- [mindspore/ccsrc/frontend/parallel/ops_info/matmul_info.cc:38-127]()

## Micro-Batch Processing in Pipeline Parallelism

Pipeline parallelism uses micro-batches to improve device utilization and throughput.

```mermaid
flowchart TB
    subgraph "Micro-Batch Processing"
        direction TB
        Batch["Original Batch"] --> MicroBatches["Split into Micro-Batches"]
        
        subgraph "Timeline"
            direction LR
            T1["Time 1"] --- T2["Time 2"] --- T3["Time 3"] --- T4["Time 4"] --- T5["Time 5"] --- T6["Time 6"]
            
            subgraph "Stage 0"
                S0T1["MB1"] --- S0T2["MB2"] --- S0T3["MB3"] --- S0T4["MB4"] --- S0T5["Idle"] --- S0T6["Idle"]
            end
            
            subgraph "Stage 1"
                S1T1["Idle"] --- S1T2["MB1"] --- S1T3["MB2"] --- S1T4["MB3"] --- S1T5["MB4"] --- S1T6["Idle"]
            end
            
            subgraph "Stage 2"
                S2T1["Idle"] --- S2T2["Idle"] --- S2T3["MB1"] --- S2T4["MB2"] --- S2T5["MB3"] --- S2T6["MB4"]
            end
        end
    end
```

The micro-batch mechanism:
1. Splits input batches into smaller micro-batches
2. Processes micro-batches in a pipeline manner
3. Enables better utilization of all pipeline stages
4. Reduces pipeline bubble overheads

Sources:
- [mindspore/ccsrc/frontend/parallel/pipeline_transformer/pipeline_transformer.cc:237-395]()
- [mindspore/ccsrc/frontend/parallel/graph_util/pipeline_split_utils.cc:123-163]()

## Auto-Parallel Strategy Generation

Auto-parallel mode automatically determines the best parallelization strategy based on cost models and constraints.

```mermaid
flowchart TB
    subgraph "Auto-Parallel Strategy Generation"
        direction TB
        Input["Computation Graph"] --> ExtractInfo["Extract Operator Information"]
        ExtractInfo --> GenCandidates["Generate Strategy Candidates"]
        GenCandidates --> CostEval["Cost Evaluation"]
        CostEval --> StrategySelect["Strategy Selection"]
        StrategySelect --> Apply["Apply Selected Strategy"]
        Apply --> Output["Parallelized Graph"]
    end
```

Key steps in auto-parallel strategy generation:
1. Extract operator information from the computation graph
2. Generate valid parallelization strategy candidates for each operator
3. Evaluate costs for each strategy using cost models
4. Select the optimal strategy for each operator, considering the entire graph
5. Apply the selected strategies by transforming the graph

Sources:
- [mindspore/ccsrc/frontend/parallel/step_auto_parallel.cc:65-88]()
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_generate_strategy.cc:222-238]()
- [mindspore/ccsrc/frontend/parallel/ops_info/operator_info.cc:191-201]()

## Communication Operations

MindSpore inserts various communication operations to support parallel execution.

| Operation | Purpose | Usage Scenario |
|-----------|---------|----------------|
| AllReduce | Sum tensors across devices and distribute results to all devices | Gradient synchronization in data parallelism |
| AllGather | Collect tensors from all devices | Model parallelism, tensor redistribution |
| ReduceScatter | Reduce tensors across devices and scatter results | Efficient communication for large models |
| Broadcast | Send tensor from one device to all others | Parameter sharing |
| Send/Receive | Point-to-point communication | Pipeline parallelism between stages |
| AllToAll | Exchange different portions of tensors between devices | Tensor redistribution |

```mermaid
flowchart LR
    subgraph "Communication Operations"
        direction TB
        G1D1["Device 1 in Group 1"] <-->|"AllReduce"| G1D2["Device 2 in Group 1"]
        G1D1 <-->|"AllGather"| G1D2
        
        G2D1["Device 1 in Group 2"] <-->|"AllReduce"| G2D2["Device 2 in Group 2"]
        G2D1 <-->|"AllGather"| G2D2
        
        G1D2 -->|"Send/Receive"| G2D1
        G2D2 -->|"Send/Receive"| G1D1
    end
```

Sources:
- [mindspore/ccsrc/frontend/parallel/step_parallel.cc:189-243]()
- [mindspore/ccsrc/frontend/parallel/ops_info/ops_utils.h:366-391]()

## Integration with Neural Network Framework

MindSpore's parallel execution system integrates seamlessly with the neural network framework.

```mermaid
flowchart TB
    subgraph "Integration with NN Framework"
        direction TB
        NNModel["Neural Network Model (nn.Cell)"] --> Compile["Graph Compilation"]
        Compile --> ParallelizeGraph["Parallelize Graph"]
        ParallelizeGraph --> StepParallel["Step Parallel"]
        ParallelizeGraph --> AutoParallel["Auto Parallel"]
        StepParallel --> ParallelExecution["Parallel Execution"]
        AutoParallel --> ParallelExecution
        ParallelExecution --> Execution["Device Execution"]
    end
```

Key integration points:
1. Models are defined using the `nn.Cell` abstraction
2. During the compilation phase, parallel transformations are applied
3. Device assignments and communication operations are added
4. The transformed graph is then executed on multiple devices

Sources:
- [mindspore/ccsrc/frontend/parallel/step_parallel.cc:56-67]()
- [mindspore/ccsrc/frontend/parallel/step_auto_parallel.cc:128-166]()

## Checkpointing and Saving Strategies

MindSpore supports saving and loading parallel strategies for reuse.

```mermaid
flowchart TB
    subgraph "Strategy Checkpointing"
        direction TB
        Train["Training"] --> GenStrat["Generate Strategy"]
        GenStrat --> SaveStrat["Save Strategy to File"]
        SaveStrat --> LoadStrat["Load Strategy in Future Runs"]
        LoadStrat --> SkipSearch["Skip Strategy Search"]
        SkipSearch --> Apply["Apply Loaded Strategy"]
    end
```

Strategy checkpoint features:
1. Generated strategies can be saved to files
2. Previously saved strategies can be loaded to skip search phase
3. Improves compilation efficiency for repeated runs

Sources:
- [mindspore/ccsrc/frontend/parallel/step_auto_parallel.cc:65-88]()
- [mindspore/ccsrc/frontend/parallel/strategy_checkpoint/parallel_strategy_checkpoint.h:1-15]() (referenced in the imports)

## Conclusion

MindSpore's parallel execution framework provides a comprehensive solution for distributed training of neural networks. It supports various parallelism strategies (data, model, pipeline, hybrid) and offers automatic strategy search to optimize performance. The framework handles the necessary graph transformations, tensor redistributions, and communication operations required for efficient parallel execution.

By abstracting away the complexities of parallel execution, MindSpore enables users to scale their training to large clusters with minimal modifications to their model definitions.

---

