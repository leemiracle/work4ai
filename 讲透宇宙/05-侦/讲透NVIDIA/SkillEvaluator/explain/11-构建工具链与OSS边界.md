# 11 · 构建工具链与 OSS 边界防护：白名单机制

## 角色定位

这条线有两件事：**构建工具链**（Makefile + pyproject extras + uv + Dockerfile + GitHub Actions 四 workflow）与 **OSS 边界防护**（`scripts/check_oss_boundary.py` 1084 行扫描器 + `config/oss_boundary_allowlist.json` 白名单）。后者的存在前提是：SkillEvaluator 是从 NVIDIA 内部工程剥出来的开源仓，源码、测试、文档乃至构建出的 wheel 里都不允许残留私有集成（内部 GitLab、私服、退役产品名、内部凭据名）。模块 docstring（check_oss_boundary.py:4）一句话定调："Fail closed when OSS source or distributions contain private integrations"。

## 内部结构（带行号）

**工具链四层**：Makefile 五目标——install/test/lint/build/clean（Makefile:3，test :8-9 走 `python -m pytest`，build :14-15 走 `python -m build`）；依赖分层在 pyproject optional-dependencies（pyproject.toml:50-90）——`llm`（anthropic/boto3/litellm/openai，:52-57）→ `tier2`/`tier3` 递归引用 llm（:59-74），`tier3` 钉死 `harbor[gke]==0.24.0`（pyproject.toml:65）并给四条 **CVE 修复地板**：`mcp>=1.28.1`（pyproject.toml:66-67 注释 CVE-2026-59950/52870/52869）、`pyjwt[crypto]>=2.13.0`（pyproject.toml:68-69，CVE-2026-48522~48526）、`oauthlib>=4.0.0`（pyproject.toml:70-71，两条 GHSA）、`python-dotenv>=1.2.0`（pyproject.toml:72-73，PYTHON_DOTENV_DISABLED 需要）；`dashboard` 只有 streamlit（:81-84）；`all` 是 tier2+tier3+security 聚合（:86-88）。锁文件用 uv（ci.yml:60-62 装 uv 0.11.27，`uv sync --all-extras --locked` :65 双版本 3.12/3.13 各跑一遍）。Dockerfile 是公共运行时镜像：python:3.12-slim 基底（Dockerfile:7），装 `.[all]` 后立刻冒烟 `skillevaluator --help >/dev/null`（Dockerfile:14-16），专用非 root 用户 uid 10001 + nologin（Dockerfile:18-23），ENTRYPOINT 即 CLI（Dockerfile:25-26）。

**边界扫描器**：DENY_RULES 共 11 条（check_oss_boundary.py:122-201）——`private-repository-host` 抓 `gitlab*.nvidia.com/net`（check_oss_boundary.py:124-127）、`private-package-host` 抓 urm/artifactory/nv-shared-pypi（check_oss_boundary.py:128-136）、`internal-nvidia-credential` 抓退役凭据名 `nvidia_inference_key`（check_oss_boundary.py:137-141）、`inference-service-integration`（check_oss_boundary.py:142-151）、`execution-service-integration` 抓 `ASTRA_*` 系（check_oss_boundary.py:152-161）、`deployment-integration` 抓 openshift 集群变量（check_oss_boundary.py:162-171）、`active-internal-token`（check_oss_boundary.py:172-176）、`internal-observability`（check_oss_boundary.py:177-181）、`internal-runtime-dependency` 抓 milvus/sandbox-k8s（check_oss_boundary.py:182-186）、`internal-product-name` 抓 nv-carps/ippbot（check_oss_boundary.py:187-191）、`harbor-upload-integration`（check_oss_boundary.py:192-200）。外加凭据模式三件：`_SECRET_ASSIGNMENT_RE`（:203）、`_URL_CREDENTIAL_RE`（:209）、`_AUTHORIZATION_RE`（:213）。

**反混淆双引擎**：Python 侧用 AST 重构静态字符串（`_static_string` :290、`_python_reconstructions` :376），拼接/格式化都还原后再匹配；shell 侧解码 ANSI-C 字面量（`_decode_bash_ansi_c_literals` :475、`_shell_reconstruction` :516）——`$'\x67itlab'` 这类写法逃不掉。资源限额设卡：单成员 10 MiB（:27）、归档成员 1 万（:28）、归档总 256 MiB（:29），防扫描器被巨型文件打死。

**白名单机制**：`config/oss_boundary_allowlist.json` 是 version 2 schema，每条豁免五字段齐全——`path`/`rule`/`anchor`/`reason`/`expires`/`review_owner`。现有 10 条全部指向**测试文件里的否定断言**（test_oss_packaging.py 占 8 条、test_provider_config.py 与 tests/validators/test_security.py 各 1 条）：测试里出现 `milvus`、`nvidia_inference_key` 这些词正是为了断言它们**不在**发布物里。豁免靠源码内的锚注释 `# oss-boundary-anchor: <id>`（正则 :69，`_boundary_anchors` :735 解析）精确定位到行，而非整文件放行；`load_allowlist`（:656）负责载入并校验；所有条目 `expires: "2027-07-08"`、`review_owner: "oss-release-reviewers"`——豁免有保质期、有责任人。

## 外部连接

CI 两次调用扫描器：源扫描在 ci.yml:68（`--root . --allowlist config/oss_boundary_allowlist.json`），发布物扫描在 ci.yml:205 对 `dist/*.whl` 与 `dist/*.tar.gz` 加 `--archive`——**wheel 与 sdist 同样受检**。配套防线还有根目录 `.gitleaks.toml` + security.yml workflow、sonar-project.properties、dco.yml 签署检查。测试侧 test_oss_boundary.py（1404 行）给扫描器自身做行为测试，test_oss_packaging.py 做依赖/产品名否定断言，test_ci_workflows.py 与 test_ci_change_classifier.py 锁 CI 结构。PR 路由由 scripts/classify_ci_changes.py 处理：`is_docs_only`（classify_ci_changes.py:24-26）判定纯文档变更，`parse_name_status_z`（:29 起）解析 git diff --name-status -z 且遇异常记录直接 ValueError——分类器自己也是 fail-closed。

## 数据流

提交 → CI classify job 给路径分类（ci.yml:18-34）→ Tests job 先跑边界扫描（:66-68）再 lint/pytest → 发布 job 构建发行物后用 `--archive` 二次扫描（ci.yml:205）→ 全绿才可发布。扫描器内部：git ls-files 取跟踪文件（`_tracked_paths` :779）→ 逐文件 `scan_text`（:598，AST/shell 重构 + 11 规则 + 凭据模式）→ 命中后对照 allowlist 锚点（`_without_allowances` :821、`is_allowed` :882）→ 未豁免的 finding 即退出非零。

## 设计决策

1. **豁免最小化三原则**：行级锚（非文件级）、强制过期日、指定 review_owner——白名单不会腐化成"永久豁免垃圾场"。
2. **扫描发行物而非只扫源**：私货最可能藏进打包产物（ci.yml:205），源干净 ≠ wheel 干净。
3. **反混淆前置**：攻击面假设是"作者无意或有意把私名藏进拼接字符串/ANSI-C 转义"，扫描器先还原再匹配，规则因此可以保持简单字面量。
4. **依赖地板写 CVE 编号注释**（pyproject.toml:66-73）：升地板的理由可追溯，未来审计能对号入座。
5. **Docker 非 root + 冒烟**（Dockerfile:16-23）：装完即验证 CLI 可用，镜像默认身份是低权用户。
6. **deny 规则编入退役产品名**（:187-191）：防"代码删了、名词忘了"这类残留，比只扫主机名更细。

## 新人提示

- 提交里若确实需要引用一个命中 deny 规则的词（写否定测试），在对应行加 `# oss-boundary-anchor: <kebab-id>` 并在 allowlist 登记五字段，过期日别超过一年。
- 本地发布前自检：`python scripts/check_oss_boundary.py --root . --allowlist config/oss_boundary_allowlist.json`，再对 dist 产物加 `--archive` 跑一遍。
- 改依赖版本先看 pyproject 注释里的 CVE 编号是否仍然成立，地板只能升不能降。
- `uv.lock` 是锁真相，pyproject 是意图——CI 用 `--locked`，两者漂移会直接失败。
- test_ci_workflows.py 会校验 workflow 文件结构，改 ci.yml 后记得全量跑测试。
