# 03 service core 认证服务：auth_service 与 PROJ-148 改造

## 角色定位

`src/service/core/auth/auth_service.py`（928 行，FastAPI `APIRouter(tags=['Auth API'])`，`auth_service.py:33`）是 OSMO RBAC 体系的服务端主体，管三件事：**JWT 双通道签发**（refresh token / access token 换 JWT）、**PAT 个人访问令牌 CRUD**（含管理员代理接口）、**用户与角色管理**（SCIM 风格 API）。它落在 projects/PROJ-148-auth-rework 工程的改造线上——五份设计文档（`projects/PROJ-148-auth-rework/`）钉版五块拼图：Go 版授权 sidecar（替代 Python AccessControlMiddleware，走 Envoy External Authorization gRPC）、直连 IdP、oauth2-proxy sidecar、resource-action 模型、用户管理（users/user_roles/access_token_roles 三表 + migration/6_0_2.sql，文档明言"已实现，见 auth_service.py"）。本篇聚焦 Python 侧三件：`auth_service.py`（API 面）、`backend_secret_auth.py`（K8s 投影 Secret 引导凭据）、`objects.py`（角色资格模型），旁及 `src/service/core/config/secret_snapshot.py` 的凭据轮换防护。

## 内部结构

**JWT 签发通道一：refresh token（任务级）**。`POST /api/auth/jwt/refresh_token`（`auth_service.py:70`）→ `_create_jwt_from_refresh_token()`（81）：先按 `task_lib.VALID_TOKEN_LENGTHS` 校验长度（83），再 JOIN tasks 与 workflows 拿 `submitted_by`（91-97）；三道闸——任务不存在报错（103）、PENDING 返回 400（107）、已 finished 返回 400（113）；库里 `task.refresh_token` 哈希比对（`auth.hash_access_token`，123-124），通过则以提交者身份、`ctrl_roles` 角色签 5 分钟 JWT（`ACCESS_TOKEN_TIMEOUT = 300`，`src/lib/utils/common.py:120`）。这条通道服务容器内 ctrl sidecar：任务活着才能换 JWT，终态即断供。

**JWT 签发通道二：access token（人/CI 级），先密钥后数据库**。`_create_jwt_from_access_token()`（159）先试 `backend_secret_auth.authenticate()`（166）——PROJ-148 的后端操作员引导凭据路径：K8s 把 Secret 原子投影（symlink 切换 `..data`）挂进容器，`BackendSecretAuthenticator`（`backend_secret_auth.py:89`）解析当前与上一代 token（键 `token`/`previous-token`，22-23），监听 `..data` 的 mtime/size 变化触发重载（155-170），比对用 `hmac.compare_digest` 防时序侧信道（109）。命中则签"bootstrap 来源" JWT，过期取 `min(令牌超时, 凭据自身过期)` 钳制（`auth_service.py:179-181`），距过期不足 `EXPIRE_WINDOW=3` 秒直接拒（182-184，`src/lib/utils/login.py:43`）。投影异常降级不失败：`BackendTokenConfigurationError` 只 warning、保留数据库通道（169-175）。数据库路径：验 PAT（196）、过期校验（200）、`access_token_roles` 取角色（204，无角色直接拒）、签 token_source='database' 的 JWT（212-215）。

**PAT 管理**：`create_access_token`（221）用 `secrets.token_urlsafe(REFRESH_TOKEN_LENGTH)` 生成（237），角色缺省继承用户全部角色、显式指定则要求全部已分配（239-244），过期日受 `max_token_duration` 钳制（246-250）；配套 delete（259）、列角色（269）、列令牌（328）与三个 admin 代理接口（342/398/421）。

**用户与角色**：`list_users`（525）支持分页（count 上限 1000，550）、id 前缀 LIKE、按角色 ANY 过滤；`create_user`（630）走 `USERNAME_REGEX` 校验（645）；`delete_user`（719）靠 `ON DELETE CASCADE` 级联清角色（733）；`assign_role_to_user`（767）与 `bulk_assign_role`（865）都过 `_insert_user_role`（493）——它拒绝保留名 `idp-sync` 作 assigned_by（496-498），批量接口还会把 IdP 同步行"升格"为手工指派并保留 UUID 与 PAT 引用（911-917）。角色资格的门闩是 `current_role_eligibility()`（`objects.py:32`）：从 ConfigMap 快照读 roles（34），返回"当前定义的角色"与"sync_mode 为 import/force 的 IdP 可指派角色"两个列表——所有角色查询 SQL 都用它过滤（如 `auth_service.py:301-313`），ConfigMap 删掉的角色即刻从 API 视野消失，IdP 强灌的角色不能伪装手工指派。

## 外部连接

- **上游**：service app（`src/service/core/service.py`）挂载本 router；所有写接口经 `connectors.parse_username` 依赖注入当前用户（如 226）——即 JWT 已被鉴权层解开。
- **鉴权执行层**：Envoy ext_authz 的 Go 版 `src/service/authz_sidecar/`（server/ 下 authz_interface.go、authz_server.go），PROJ-148 设计文档给了性能动机（低负载 2-3×、高负载 8-10×）与 5 分钟策略缓存；Python 中间件被其取代。
- **ConfigMap 状态**：`configmap_state.require_snapshot()`（`objects.py:34`）背后是 `src/service/core/config/configmap_loader.py`——启动快照 `_startup_snapshot`（130）+ 周期对账 `_last_reconciled_snapshot`（122），凭据轮换期间用 `secret_snapshot.DependencySnapshot`（`secret_snapshot.py:37`）追踪依赖文件签名、`_pin()`（49）把文件钉住防 TOCTOU，校验中发现签名漂移抛 `DependencyChangedError`（16）保住旧快照（`configmap_loader.py:228-241`）。
- **任务面**：refresh token 存于 tasks 表行内（哈希），与 workflow 的 submitted_by 强绑定——认证与调度域在数据层交汇。

## 数据流

以一次"CI 用 PAT 调 API"为例：PAT → `POST /api/auth/jwt/access_token`（150）→ 引导 Secret 未命中 → 数据库验 PAT（196）→ 取经 ConfigMap 资格过滤的角色（204）→ 签 5 分钟 JWT（token_source='database'）→ 后续请求带 JWT 过 Envoy → authz_sidecar 查角色策略（5 分钟缓存）放行 → service 内 `parse_username` 还原身份。容器侧：operator 投影 Secret → ctrl sidecar 启动持 bootstrap token → 换 JWT（166 命中，token_source='bootstrap'）→ Secret 轮换时 `..data` 切换 → authenticator 重载、新旧 token 双收（`backend_secret_auth.py:171`）→ 无缝续期。

## 设计决策

1. **双来源优先级即安全边界**：引导凭据先于数据库（166），且数据库 PAT 永远无法冒充 backend 身份（角色集由投影内容决定）；投影不可用时"降级保通"（174）而非全断——可用性优先于彻底封死，这是文档写明的取舍。
2. **任务级 refresh token 把凭据生命周期钉在任务生命周期上**：PENDING/FINISHED 双闸（107/113）意味着任务外泄 token 也换不到 JWT。
3. **角色资格每次实时读快照**（`objects.py:34`）而非缓存权限表：ConfigMap 是角色定义的唯一事实源，删角色即时生效，代价是每次多一次内存快照读取——快照本身由 loader 守护一致性。
4. **`idp-sync` 保留名**（`objects.py:29`）把"IdP 同步"与"管理员指派"建模为同一张表里的两种 assigned_by，升格语义（911-917）让两者可平滑转换而不破坏 PAT 外键。
5. **密钥比较全部走常数时间**（`backend_secret_auth.py:109`）与**过期窗口前置拒绝**（182）是仅有的两处密码学敏感代码，集中在 bootstrap 分支，审计面收敛。

## 新人提示

- 读代码先分清三个 token 概念：refresh token（任务行内哈希存储）、access token/PAT（access_token 表，明文只在创建响应里出现一次）、JWT（5 分钟短命签发物）——日志与文档里混称是常事。
- 排查"角色没生效"：先看 `current_role_eligibility()`（`objects.py:32`）返回的两个列表——ConfigMap 删掉的角色在所有 SQL 里都被过滤，DB 里残留行不是证据。
- bootstrap 分支的过期钳制有三层：令牌超时、凭据过期、EXPIRE_WINDOW=3s（`login.py:43`），报"about to expire"时先查投影 Secret 的过期注解。
- Secret 轮换期看到 `Backend token projection unavailable` warning 是设计内行为（174），持续出现才是故障。
- admin 接口与用户接口是两套路由（`/api/auth/access_token/*` vs `/api/auth/user/*/access_token/*`），鉴权靠 authz_sidecar 的角色策略，本文件内不做权限判断——别在这里找 admin 校验逻辑。
