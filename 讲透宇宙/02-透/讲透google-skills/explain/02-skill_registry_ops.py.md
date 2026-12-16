# 02 · skill_registry_ops.py——全仓最重可执行资产与技能自举

## 角色定位

`skills/cloud/agent-platform-skill-registry/scripts/skill_registry_ops.py`（372 行）是 google/skills 仓里体量最大的可执行代码，也是整个 skill-registry 技能的发动机：一个十命令 CLI，直连 Skill Registry 的 v1beta1 REST API，让 agent 能搜索、上传、更新、删除、监控"技能"这一资源本身。它的存在让本仓具备了自举性质——用 agent skill 管理 agent skill 的生产与分发生态，GenerateSkill 脚手架（references/generate-skill.md）产出的新技能包正是经它上传进 Registry。

## 内部结构

按函数切：`get_access_token()`（L16）用 google.auth.default 取凭据，是所有请求的统一出口；`upload()`（L26）最重——支持 `--zip-file` 或 `--folder` 二选一（互斥参数），目录形态时现场 zipfile 打包再 base64 编码塞进 `zippedFilesystem` 字段（L61）；`search()`（L75）走 `skills:retrieve` 端点做语义搜索（L80 的 URL 带 query+topK）；`get_skill()`（L98）/`list_skills()`（L119）只读；`delete_skill()`（L140）对应 Tier D 危险操作；`update_skill()`（L161）自动拼 updateMask（L193 附近逐字段追加）；`get_skill_revision()`/`list_skill_revision()` 查修订历史；`monitor()` 轮询长运行操作（LRO）；`main()`（L289）用 argparse 装配十个子命令。URL 模式统一是 `https://{endpoint}/v1beta1/projects/{project}/locations/{location}/skills...`（L34/L80/L102/L123/L144）。

## 外部连接

同目录 `validate_env.py`（18 行）是 SKILL.md 规定的强制前置闸：校验 `GCP_PROJECT_ID` 与 `GCP_LOCATION`（L9），缺失即 `sys.exit(1)`（L13）。`requirements.txt` 只锁 google-auth+requests 两包，与 import 清单（L3-13：argparse/base64/io/json/os/sys/urllib.parse/zipfile + google.auth + requests）严格对应——除 google-auth/requests 外全 stdlib，零第三方重依赖，这是"技能脚本要能在任意环境快速跑起来"的克制选择。文档面四篇 references（query-skills/manage-skills/monitor-operations/generate-skill.md）就是这十个命令的分组用法手册。

## 数据流

上传流：validate_env 预检 → upload 读目录/zip → 内存中 zipfile+base64 → POST zippedFilesystem → 返回 OPERATION_ID → monitor 按 ID 轮询 LRO 直到完成。检索流：search（语义 query+top_k）→ get/list 取详情 → list-revision 看演进。更新流：update 局部字段 → 自动 updateMask → 同样走 LRO。删除流：delete_skill 全资源名直删（Tier D，须用户打字确认）。所有命令共享 google.auth 令牌与同一 endpoint 变量（从 GCP_LOCATION 推导，如 `us-central1-aiplatform.sandbox.googleapis.com` 类区域端点）。

## 设计决策

三个可圈可点：其一，**目录现场打包**——用户不必预先 zip，CLI 在内存完成打包+编码+上传一体，把"打包"这个易错步骤从用户侧拿走；其二，**updateMask 自动拼装**，REST PATCH 的 mask 是易错细节，代码替用户枚举变更字段；其三，**LRO 显式建模**——上传/更新/删除都不是同步操作，专门的 monitor 子命令+配套文档把"操作 ID→轮询"变成标准动作，而非让 agent 自创 sleep 循环。环境变量缺失 fail-fast 而非半路报错，与 validate_env 的前置闸双保险。

## 新人提示

读代码先看 main()（L289）的子命令表再按需下钻单函数；每个函数都是"构造 URL→组 payload→requests 调用→打印结果"同构模板，读通一个就读通全部。跑之前必设 GCP_PROJECT_ID/GCP_LOCATION。注意 `--zip-file` 与 `--folder` 互斥，manage-skills.md 有参数表。本脚本与仓内其他 7 个脚本零相互 import（技能包独立性约束），别去找跨包调用。上传目录结构必须符合 GenerateSkill 规范：SKILL.md 必选，references/scripts/assets 可选——产出的只是起点，投产前须人工评审。
