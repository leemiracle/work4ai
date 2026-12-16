# 03 · hf-cloud-sagemaker-production-defaults：SageMaker 部署脚本族

## 角色定位
`skills/hf-cloud-sagemaker-production-defaults/` 是 hf-cloud 技能群（L05，22 节点）的落点：上游四技能（上下文发现→环境→IAM 预检→镜像选型）铺好路之后，由它真正把模型变成带自动扩缩、告警、标签的生产端点。SKILL.md 419 行是 hf-cloud 系最重的文档，`references/deployment-template.md` 为每项默认值给 What/Why 表格——"能运行的 demo"与"能过运维审查的生产部署"的差距就补在这里。

## 内部结构
scripts/ 六文件两世界：`_common.py` 是共享助手层——docstring（L1-7）写明"实时与异步部署之间应当长得一样的部分都放这里"：标签 schema、命名格式、环境变量解析、建模型、等端点；L27 `CREATED_BY_TAG_VALUE = "agentic-deploy-skills"` 是全族资源指纹。三个部署器各管一种端点：`deploy.py` 实时端点（建模型→端点配置含数据捕获→端点→目标追踪自动扩缩→CloudWatch 告警）；`deploy_async.py` 异步端点（AsyncInferenceConfig 配 S3 输出/失败路径+SNS 通知，支持缩零）；`deploy_ic.py` 走 Inference Components——端点本身不挂模型，组件携带模型、副本可缩到零。`invoke_endpoint.py` 支持实时/异步两种调用；`teardown.py`（246 行）按创建逆序拆栈：自动扩缩/告警→端点→端点配置→IC→模型，与 deploy 严格对称。

## 外部连接
上游接力由 `hf-cloud-sagemaker-deployment-planner/SKILL.md:14-17` 明文编排（context→env→IAM→image→deploy 五步）。技术依赖 boto3/botocore（imports 边：deploy.py/deploy_async.py/deploy_ic.py 全部指向 _common.py）。资源侧连接 AWS 三件套：SageMaker 端点族、CloudWatch（告警+目标追踪）、ECR（镜像经 serving-image-selection 的 mirror_image.py 可先搬进用户自己的仓）。

## 数据流
部署流：解析 env/参数→_common 统一打标（CreatedBy=agentic-deploy-skills）→建 model→endpoint config→endpoint→注册扩缩策略→建告警，全程 stderr 流式日志（_common.log）。调用流：invoke_endpoint 构造 payload 打实时或异步入口。卸载流：teardown 逆序删除。planner SKILL.md:50 给出选型规则——单请求 >30s 的突发负载（文生图/视频）选异步，embedding 类小模型选 CPU 实例（L48：别条件反射推 GPU）。

## 设计决策
①"默认值即产品"：autoscaling Min=1/Max=4、告警、标签全部默认开启，运维合规不是可选项；②共享层与模式层分离：跨端点共通的进 _common，端点形态特有的（async 的 S3/SNS、IC 的组件模型）留在各自脚本；③可发现性靠标签不靠账本：所有产物资源打同一 CreatedBy 值，`aws resourcegroupstaggingapi get-resources` 一条命令反查全部（_common.py 注释原文）；④teardown 与 deploy 对称——agent 世界里"会删"与"会建"同等重要，否则云资源泄漏无人兜底。

## 关键锚速查
- `_common.py:1-7` docstring 定共享层契约；`_common.py:27` `CREATED_BY_TAG_VALUE = "agentic-deploy-skills"`；log() 统一写 stderr 带前缀
- `SKILL.md`（419 行）覆盖三种端点路径；`references/deployment-template.md` 每项默认配 What/Why 表——自动扩缩 Min=1/Max=4 目标追踪、CloudWatch 告警、标签三件套默认开启
- `hf-cloud-sagemaker-deployment-planner/SKILL.md:14-17` 五步接力编排原文；`:48` embedding 选 CPU 实例建议；`:50` >30s 突发负载选异步并指向 deploy_async.py
- imports 边：deploy.py/deploy_async.py/deploy_ic.py → _common.py（图谱 allEdges 实证三条）

## 新人提示
勘误一条：_common.py docstring 只列 deploy.py/deploy_async.py，但 deploy_ic.py 同样 import 它——读 docstring 建立依赖图会漏一条边，以 imports 边为准。测试部署先用 invoke_endpoint.py 打通再上量（它同时支持实时与异步两种调用形态，构造 payload/处理响应一套代码）；收尾务必 teardown，标签反查是最后防线。三个部署器的选择顺序：默认实时 deploy.py →长推理(>30s)突发流量 deploy_async.py →追求缩零省钱 deploy_ic.py，由 planner 技能按负载画像代答。
