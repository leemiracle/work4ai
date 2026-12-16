<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Gym · page 10 Orchestration and Deployment · fetched 2026-12-07 -->

# Orchestration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/slurm_vllm_ray_multi_instance_multi_node.yaml](examples/slurm_vllm_ray_multi_instance_multi_node.yaml)
- [fern/versions/latest/pages/observability/eval-submit-collector.mdx](fern/versions/latest/pages/observability/eval-submit-collector.mdx)
- [fern/versions/latest/pages/orchestration/configuration.mdx](fern/versions/latest/pages/orchestration/configuration.mdx)
- [fern/versions/latest/pages/orchestration/how-to/index.mdx](fern/versions/latest/pages/orchestration/how-to/index.mdx)
- [fern/versions/latest/pages/orchestration/job-management.mdx](fern/versions/latest/pages/orchestration/job-management.mdx)
- [fern/versions/latest/pages/orchestration/job-records.mdx](fern/versions/latest/pages/orchestration/job-records.mdx)
- [fern/versions/latest/pages/orchestration/slurm-executor.mdx](fern/versions/latest/pages/orchestration/slurm-executor.mdx)
- [fern/versions/latest/pages/orchestration/troubleshooting.mdx](fern/versions/latest/pages/orchestration/troubleshooting.mdx)
- [fern/versions/latest/pages/reference/task-folder-storage.mdx](fern/versions/latest/pages/reference/task-folder-storage.mdx)
- [nemo_gym/artifacts/exporters/wandb.py](nemo_gym/artifacts/exporters/wandb.py)
- [nemo_gym/artifacts/run_files.py](nemo_gym/artifacts/run_files.py)
- [nemo_gym/cli/utils.py](nemo_gym/cli/utils.py)
- [nemo_gym/data/tasks/harbor/prepare.py](nemo_gym/data/tasks/harbor/prepare.py)
- [nemo_gym/orchestration/api.py](nemo_gym/orchestration/api.py)
- [nemo_gym/orchestration/executors/base.py](nemo_gym/orchestration/executors/base.py)
- [nemo_gym/orchestration/executors/capabilities.py](nemo_gym/orchestration/executors/capabilities.py)
- [nemo_gym/orchestration/executors/kubernetes/script.py](nemo_gym/orchestration/executors/kubernetes/script.py)
- [nemo_gym/orchestration/executors/otel.py](nemo_gym/orchestration/executors/otel.py)
- [nemo_gym/orchestration/executors/script_templates.py](nemo_gym/orchestration/executors/script_templates.py)
- [nemo_gym/orchestration/executors/slurm/executor.py](nemo_gym/orchestration/executors/slurm/executor.py)
- [nemo_gym/orchestration/executors/slurm/script.py](nemo_gym/orchestration/executors/slurm/script.py)
- [nemo_gym/orchestration/executors/slurm_status.py](nemo_gym/orchestration/executors/slurm_status.py)
- [nemo_gym/orchestration/executors/utils.py](nemo_gym/orchestration/executors/utils.py)
- [nemo_gym/orchestration/exports.py](nemo_gym/orchestration/exports.py)
- [nemo_gym/orchestration/job_commands.py](nemo_gym/orchestration/job_commands.py)
- [nemo_gym/orchestration/job_render.py](nemo_gym/orchestration/job_render.py)
- [nemo_gym/orchestration/jobs.py](nemo_gym/orchestration/jobs.py)
- [nemo_gym/orchestration/operations.py](nemo_gym/orchestration/operations.py)
- [nemo_gym/orchestration/ray_serve_gateway.py](nemo_gym/orchestration/ray_serve_gateway.py)
- [nemo_gym/orchestration/submit.py](nemo_gym/orchestration/submit.py)
- [tests/unit_tests/artifacts/test_exporters.py](tests/unit_tests/artifacts/test_exporters.py)
- [tests/unit_tests/artifacts/test_record_exporters.py](tests/unit_tests/artifacts/test_record_exporters.py)
- [tests/unit_tests/cli/test_eval_harbor_benchmark.py](tests/unit_tests/cli/test_eval_harbor_benchmark.py)
- [tests/unit_tests/orchestration/fixtures/pd_swebench_pro_data_parallel.sh](tests/unit_tests/orchestration/fixtures/pd_swebench_pro_data_parallel.sh)
- [tests/unit_tests/orchestration/fixtures/pd_swebench_pro_server_per_node.sh](tests/unit_tests/orchestration/fixtures/pd_swebench_pro_server_per_node.sh)
- [tests/unit_tests/orchestration/test_eval_resubmit.py](tests/unit_tests/orchestration/test_eval_resubmit.py)
- [tests/unit_tests/orchestration/test_kubernetes_executor.py](tests/unit_tests/orchestration/test_kubernetes_executor.py)
- [tests/unit_tests/orchestration/test_orchestration_jobs.py](tests/unit_tests/orchestration/test_orchestration_jobs.py)
- [tests/unit_tests/orchestration/test_orchestration_otel.py](tests/unit_tests/orchestration/test_orchestration_otel.py)
- [tests/unit_tests/orchestration/test_orchestration_reverify_steps.py](tests/unit_tests/orchestration/test_orchestration_reverify_steps.py)
- [tests/unit_tests/orchestration/test_reader_srun.py](tests/unit_tests/orchestration/test_reader_srun.py)
- [tests/unit_tests/orchestration/test_resubmit_repin.py](tests/unit_tests/orchestration/test_resubmit_repin.py)
- [tests/unit_tests/orchestration/test_slurm_script.py](tests/unit_tests/orchestration/test_slurm_script.py)
- [tests/unit_tests/test_cli_job.py](tests/unit_tests/test_cli_job.py)
- [tests/unit_tests/test_orchestration_operations.py](tests/unit_tests/test_orchestration_operations.py)

</details>



## Purpose and Scope

This page provides a high-level overview of running NeMo Gym evaluations and training pipelines at scale. It covers job orchestration, compute executors, deployment topologies, containerized execution, vLLM and Ray-based serving strategies, and model recipes. 

As a parent page, this document summarizes architectural concepts and routes to dedicated child pages for deep technical dives. For detailed information on specific subsystems, refer to:
- [Orchestration API and Executors](#10.1)
- [Job Management and Resumable Runs](#10.2)
- [Containers, vLLM Serving and Model Recipes](#10.3)

---

## 10.1 Orchestration API and Executors

NeMo Gym provides a unified orchestration interface for translating declarative submission configs (`SubmitConfig`) into scheduled cluster jobs [`nemo_gym/orchestration/api.py:1-46`, `nemo_gym/orchestration/submit.py:80-93`]. The orchestration engine supports multiple compute backends via the `BaseExecutor` abstraction, implementing concrete runners for Slurm (`SlurmExecutor`) and Kubernetes (`KubernetesExecutor`) [`nemo_gym/orchestration/executors/base.py:58-80`, `nemo_gym/orchestration/submit.py:72-75`].

Executors are responsible for rendering batch scripts, managing node pools (`NodePool`), configuring Pyxis/Enroot container runtimes, and injecting observability sidecars such as the OpenTelemetry collector (`otel_active`, `driver_telemetry_env`) [`nemo_gym/orchestration/executors/otel.py:68-124`, `nemo_gym/orchestration/executors/slurm/script.py:111-170`]. Advanced routing topologies, including multi-node Ray clusters and Ray Serve gateways, are automatically constructed when model footprints exceed single-node GPU capacities [`nemo_gym/orchestration/ray_serve_gateway.py:16-26`].

```mermaid
graph TD
    subgraph Natural Language Space
        NC["User Submit Configuration"] --> SA["Job Orchestration API"]
        SA --> SE["Slurm / Kubernetes Executor"]
    end

    subgraph Code Entity Space
        NC --> SC["SubmitConfig\nnemo_gym/orchestration/api.py"]
        SC --> SB["submit()\nnemo_gym/orchestration/submit.py"]
        SB --> EX["SlurmExecutor / KubernetesExecutor\nnemo_gym/orchestration/executors/base.py"]
        EX --> SS["build_sbatch_script()\nnemo_gym/orchestration/executors/slurm/script.py"]
        EX --> OT["otel_active()\nnemo_gym/orchestration/executors/otel.py"]
    end
```

For comprehensive details on API submission flows, Slurm script generation, Kubernetes manifests, Ray Serve gateway routing, and OpenTelemetry instrumentation, see [Orchestration API and Executors](#10.1).

Sources: `nemo_gym/orchestration/api.py`, `nemo_gym/orchestration/submit.py`, `nemo_gym/orchestration/executors/base.py`, `nemo_gym/orchestration/executors/otel.py`, `nemo_gym/orchestration/executors/slurm/script.py`

---

## 10.2 Job Management and Resumable Runs

Submitted jobs generate persistent execution records that outlive the submission shell [`nemo_gym/orchestration/jobs.py:32-42`]. Each job directory contains a manifest (`gym-job.json`) and a fully resolved configuration (`resolved-config.yaml`) that preserve provenance without exposing unmasked secrets [`nemo_gym/orchestration/jobs.py:65-77`].

The orchestration layer supports operational workflows including status inspection (`status()`), log streaming (`logs()`), job cancellation (`cancel()`), and in-place resubmission (`resubmit()`) [`nemo_gym/orchestration/submit.py:104-163`]. Resumable runs track attempt states and handle partial-rollout recoveries, enabling automated checkpoint resumption and the run-and-babysit-eval operational model [`nemo_gym/orchestration/executors/base.py:66-70`].

```mermaid
graph TD
    subgraph Natural Language Space
        JM["Job Status & Management"] --> RR["Resumable Runs & Recovery"]
        RR --> OP["Operational Workflows"]
    end

    subgraph Code Entity Space
        JM --> JR["SubmissionRecord / BenchmarkJob\nnemo_gym/orchestration/jobs.py"]
        JR --> ST["status() / info() / cancel()\nnemo_gym/orchestration/submit.py"]
        RR --> RS["resubmit()\nnemo_gym/orchestration/submit.py"]
        OP --> BE["BaseExecutor.recovery_decision()\nnemo_gym/orchestration/executors/base.py"]
    end
```

For details on job record schemas, status polling, resubmission policies, failure diagnosis, and operational run-and-babysit workflows, see [Job Management and Resumable Runs](#10.2).

Sources: `nemo_gym/orchestration/jobs.py`, `nemo_gym/orchestration/submit.py`, `nemo_gym/orchestration/executors/base.py`

---

## 10.3 Containers, vLLM Serving and Model Recipes

Scaling LLM evaluation and reinforcement learning requires robust containerization and high-throughput inference serving. NeMo Gym defines multi-stage container images under `docker/` (base, hermetic, release, and offline) with isolated dependency sets and evaluation container configurations [`fern/versions/latest/pages/orchestration/configuration.mdx:38-45`].

For model inference, NeMo Gym supports standard vLLM instances as well as advanced distributed serving patterns like Prefill/Decode disaggregation (`vllm_pd`), Mooncake KV-transfer connectors, and Ray-backed SGLang/vLLM deployments [`fern/versions/latest/pages/orchestration/configuration.mdx:65-82`, `nemo_gym/orchestration/ray_serve_gateway.py:16-26`]. Large-scale training and evaluation recipes—such as the `nemotron_3.5_super` batch launchers and configurations under `nemotron_recipes/`—integrate these serving layers with on-policy rollout collection pipelines.

For details on container image layers, disaggregated serving topologies, KV-transfer configurations, and model training recipes, see [Containers, vLLM Serving and Model Recipes](#10.3).

Sources: `fern/versions/latest/pages/orchestration/configuration.mdx`, `nemo_gym/orchestration/ray_serve_gateway.py`

---

