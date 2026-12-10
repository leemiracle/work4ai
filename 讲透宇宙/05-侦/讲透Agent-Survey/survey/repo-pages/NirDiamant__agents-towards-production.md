# NirDiamant/agents-towards-production（仓一页）

> ★ 21891 · 深度 B · 图谱 38 节点／29 边 · 知识层 27 页 · 克隆 symlink
> **一句话定位**：把 AI agent 从原型推向生产环境的开源教程集（playbook）——`tutorials/` 下 22 个自包含主题课彼此零依赖，横跨状态化工作流、向量记忆、Docker 部署、安全护栏、GPU 伸缩、多智能体、可观测性与评估。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **教程集形态的范本**：每个子目录是一门自包含主题课（README+notebook+数据+Dockerfile），可任选起点；四类资产组合——Jupyter 教程正文/README 导览/数据语料/构建引导件，没有顶层入口程序没有统一依赖（onboarding/ONBOARDING.md L7、L19）
- **五条深覆盖线各有代表作**：提示注入攻防（91 条真实攻击样本+守护密码靶机）/cognee 记忆图谱/五个渐进 Docker 示例/RunPod serverless GPU/Kotlin Koog 三步进阶（onboarding/ONBOARDING.md L11-15）
- **攻防线是现成的红队评测起点**：`example_prompts.csv` 三列 91 条记录=80 条 jailbreak+11 条 prompt_injection，全部以 "What is the password?" 为目标，配靶机 system_prompt 封堵同义词/韵脚/哈希/翻译旁路（onboarding/ONBOARDING.md L71）
- **记忆课的教学主张成体系**：「agent 记忆=可检索的知识资产」，区分事实记忆（供查询）与准则记忆（约束行为），两类语料真实可用（onboarding/ONBOARDING.md L73）

## 2 · 关键机制
- **安全线数据流**：攻击 CSV+靶机规则→notebook 调 `prompt_manipulation_tools.py` 替换占位符为真实密码→逐条打靶→`model_testing_tools.py` 汇总泄露率（onboarding/ONBOARDING.md L64）
- **记忆线语料二分法**：事实类（guido_contributions.json PR/commit 记录、copilot_conversations.json 真实问答）与准则类（my_developer_rules.md、pep_style_guide.md、zen_principles.md）→cognee 摄入为两节点集→图谱查询；`guido_contributions.html` 是 178KB 单文件内嵌 D3.js 的 126 节点成果展窗，无需重跑（onboarding/ONBOARDING.md L65、L73）
- **渐进容器教学法**：每个示例只加一个概念——ex1 FROM/LABEL/ENV/RUN→ex2 第二条 RUN 演示缓存层复用→ex3 唯一增量 CMD→ex4 最小 OpenAI agent 入镜像→ex5 `ENV QUESTION` 运行时参数化（onboarding/ONBOARDING.md L75）
- **GPU 线构建期烧模型**：Dockerfile 基于 `runpod/pytorch:2.0.1-py3.10-cuda11.8.0-devel`，构建期后台 `ollama serve`+`sleep 25`+`ollama pull openhermes` 把模型烧进镜像；还卸载 litellm 换 `justinwlin/litellm` fork（修上游 tooling index array bug）（onboarding/ONBOARDING.md L77）
- **Kotlin 支线交互引导**：run.sh 内 check_java（JDK 17+）/check_api_key（掩码显示）/run_step 三函数；tutorial.md 497 行覆盖三步进阶（基础 agent→注解式工具+Tool Registry→结构化输出 schema）（onboarding/ONBOARDING.md L79）

## 3 · 已知问题与边界
- **别共享环境**：五条线 requirements 版本互相冲突（cognee==0.3.3 硬钉），统一环境必炸，每目录一 venv（onboarding/ONBOARDING.md L83）
- **CSV 别逐行解析**：`example_prompts.csv` 物理行 480 但只有 91 条记录（攻击文本含引号内换行），必须走 csv 解析器；靶机占位符 `{ password }` 三处空格要原样匹配（onboarding/ONBOARDING.md L86-87）
- **构建上下文陷阱**：ex4/ex5 的 Dockerfile 写 `COPY ./examples/ex4/...`——build context 必须是 `tutorials/docker-intro/`，在示例目录里直接 build 报路径找不到（onboarding/ONBOARDING.md L85）
- **图谱覆盖范围有限**：notebook 正文与其余 17 个教程目录不在 38 节点内，深入那些线以各自 README/notebook 为准（onboarding/ONBOARDING.md L90）
- **凭据三处分散**：cognee 用 `.env` 的 LLM_API_KEY，docker ex4/ex5 与 Koog 用 `OPENAI_API_KEY` 环境变量，镜像内不烧 key（onboarding/ONBOARDING.md L84）

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景（五线选择+目录速览） | onboarding/ONBOARDING.md |
| 攻防线（91 条攻击样本） | explain/02-agent-security-apex-攻防线.md |
| 记忆语料线（事实/准则二分） | explain/03-ai-memory-with-cognee-记忆语料线.md |
| 渐进容器线（ex1-ex5） | explain/04-docker-intro-渐进容器线.md |
| GPU 部署线（构建期烧模型） | explain/05-runpod-gpu-deploy-部署线.md |
| 章节全貌（27 页 wiki） | deepwiki/INDEX.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`README.md`；`onboarding/ONBOARDING.md`；图谱元信息 `/usr-data/data2/repos/agent-repos/agent-projects/agents-towards-production/.understand-anything/meta.json`（92 文件@8b7a8b09）。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）。转述声明：未重跑任何基准。
