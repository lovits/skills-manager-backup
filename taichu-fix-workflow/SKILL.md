---
name: taichu-fix-workflow
description: Use when fixing bugs, cutting branches, writing tests, integrating fixes into dev, deploying via Jenkins, or troubleshooting services in Zidong Taichu (紫东太初 / wair-ac) repositories such as taichu-studio, taichu-web, taichuyun-web, or taichu-infra-api.
---

# 紫东太初代码修复与发布规范

## 概述与核心原则

**Violating the letter of the rules is violating the spirit of the rules.**

本技能落地紫东太初研发入职规范与 `wair-ac` 仓库工程纪律：

1. **仓内规范优先**：通用步骤遵循《新同学入职指引（研发）》，进入具体仓库后，根目录 `README.md` 与 `AGENTS.md` 覆盖一切通用经验；不得把其他仓库做法照搬到本仓。
2. **按任务范围验收**：代码提交以远端 `dev` 包含修复为准。需要发布和关票时，以目标环境镜像、Pod 和真实业务冒烟结果为准。
3. **契约与配置唯一真源**：受契约覆盖的接口先改契约再改实现；环境配置统一走 Nacos，**严禁在代码、文档、脚本或 PR 中写入任何密码、Secret 或 Access Key**。

## 何时使用与技能协作

- **适用**：在 `wair-ac` 组织仓库（`taichu-studio`、`taichu-web`、`taichuyun-web`、`taichu-infra-api`、`taichu-model-service` 等）执行缺陷修复、单测、合入 `dev`、Jenkins 发布、数据库迁移或线上排障。
- **不适用**：纯学习调研、非 `wair-ac` 个人项目。
- **协作技能（按名称调用，勿用 `@` 预加载）**：
  - 需在本机连 `ktctl` 隧道启动后端与门户 HMR 联调时，加载仓库内 `local-dev-validation`。
  - 通用根因排查与先测后写，分别参考 `systematic-debugging` 与 `test-driven-development`。

## 环境与集群隔离红线（动手前必核对）

**推 `dev` / 发 `ai-dx` 不会自动更新银川或生产环境。**动手前必须先对齐目标环境与发布链路：

| 集群 / 环境 | 用途与入口 | 分支与发布口径 | 严禁事项 |
|---|---|---|---|
| **`ai-dx`**（电信测试/开发） | 日常联调与测试验证（`ai-dx.wair.ac.cn/taichu/#/`） | Jenkins `maas` 视图固定构建 `dev`，更新 `infra/kubeflow-dashboard` 等 | 严禁把 `dev` 合回 `feature/*`、`fix/*` 或 `master` |
| **`ai-yc-test-a100`**（银川 A100 测试） | 银川算力与适配测试环境（前端 `220.200.151.154:15496`） | **独立于 `ai-dx`**；动手前必须向同事确认修复基线分支、PR 目标分支与银川发布负责人 | 严禁假设“合进 `dev` 就会自动更新银川” |
| **`local`**（生产集群） | 对外生产服务（`ai-cds.wair.ac.cn/taichu`） | 仅走正式发布流程；发版后必看线上 Grafana 至少 5 分钟 | **严禁练手、手工删 Pod、手工改生产 Nacos 或配置、跳版本发布** |

---

## 代码修复流程

主流程：**从仓库基线切修复分支 → 修复并在本地检查、测试 → 经临时分支合入 `dev`，复验集成结果 → 在 Jenkins 选择仓库对应的应用和代码分支，按任务范围编译或部署**。测试环境联调使用 `dev`。Gitee 负责托管分支，流程不包含 Gitee 构建、主干 PR 或主干合并。任务只要求推 `dev` 时，核验远端后结束。

### 阶段 0：进仓先读与边界确认

1. 进仓先读根目录 `README.md`、`AGENTS.md`（如 `taichu-studio` 还要读 `ARCHITECTURE.md`、`docs/CODING_STANDARDS.md` 与 `docs/notes/deploy-and-branch-runbook.md`）。
2. 核对三件事后再切分支：
   - **目标主干**：`taichu-studio` 主干是 **`origin/master`**（不是 `origin/main`）；`taichu-infra-api` 主干是 `origin/main`。若目标环境为银川或特定 release，先找负责同事确认基线分支。
   - **是否涉及契约路径**：检查修改的 HTTP 路径是否被 `wair-ac/taichu-infra-api` 覆盖（当前为 `/finetune/v2/*` 与 `/dataset/v2/*`）。
   - **配置归属**：环境差异、网关、路由与开关一律走 Nacos，按测试/生产 namespace 隔离。

### 阶段 1：分支纪律（单向 `dev` 铁律）

- **切分支**：从团队确认的正式主干（`taichu-studio` 默认 `origin/master`）切出短生命周期分支：
  - 修复问题：`fix/<问题简述>`（如 `fix/k8s-username`）
  - 新增需求：`feat/<需求简述>`
- **`dev` 单向只进不出**：`dev` 是多人共用的**临时集成测试分支**（可随时从 `master` 重建），**严禁执行 `git merge origin/dev` 合进你的 `fix/*` / `feature/*` / `master` / `release/*`**。
- **本地测试通过并提交后，按阶段 4 把修复合入 `dev`**：

```bash
git fetch origin
git checkout -b tmp/deploy-<YYYYMMDD> origin/dev   # 每次从 dev 现建临时分支
git merge --no-ff fix/<问题简述>                 # 若有冲突，只在此临时分支解决（解决后可先跑 assert-feature-branch.sh 确认处于 MERGE_HEAD 再提交）
git diff --check origin/dev..HEAD               # 检查合并结果，复跑受影响的测试后再推送
git push origin tmp/deploy-<YYYYMMDD>:dev         # 快进推送 dev
git fetch origin dev
git merge-base --is-ancestor fix/<问题简述> origin/dev  # 核验远端已包含修复
git checkout fix/<问题简述>                       # 推送完立刻切回，勿在 tmp/deploy-* 写业务提交
bash scripts/dev/assert-feature-branch.sh         # 提交前自检：确保当前不在 tmp/deploy-* 写开发提交
```

- 合入前检查修复分支从基线开始的历史，确认没有反向合入 `dev`。推送前检查临时分支相对 `origin/dev` 的实际差异。如果因远端 `dev` 已前进而推送失败，从最新 `origin/dev` 重新集成并验证。

### 阶段 2：契约先行与最小修改

1. **接口契约规则**：
   - 修改 `/finetune/v2/*` 或 `/dataset/v2/*` 的响应字段、枚举或语义时，**必须先改 `wair-ac/taichu-infra-api`**，严禁先改 `taichu-studio` / `taichu-web` 再补契约，也不得在未覆盖路径顺手新造契约域。
   - 契约仓固定流程：从 `origin/main` 切分支改 `protos/<svc>/v1/*.proto` → `make gen` 生成 `*.pb.go` 与 `openapi.yaml` 并与 proto 一并提交 → `make lint && make build` → 提 Gitee PR 并**由人合并** → 打带模块前缀 tag 并推送（`make tag MODULE=<svc> VERSION=vX.Y.Z && git push origin <svc>/vX.Y.Z`）→ 再在 `taichu-studio` / `taichu-web` 实现并在 PR 中引用该契约版本。
   - 其他未契约化接口：改动时同步更新 **ApiFox** 文档，跨服务 proto/接口共享维护，不私自复制。
2. **最小修改与代码分层**：
   - **只改需求/缺陷所需行**，严禁在修复分支顺手格式化、重命名或重构整个存量文件。
   - `taichu-studio` 分层：新 API 放 `myapp/apis/`，复杂业务放 `myapp/biz/`，ORM 与迁移放 `myapp/models/`；`myapp/views/` 已废弃除修历史 bug 外不新增；勿随意改动 `cicd/`、`install/`、`images/`。
   - 遵守 [参考资料：编码标准](references/taichu-env-and-standards.md)（唯一真源读写同口径、更新子域保留相邻 JSON 键、中文注释解释 WHY、业务失败用 `BizError` + 稳定错误码等）。

### 阶段 3：本地静态检查与单元测试

1. **静态检查与格式化（针对本次改动文件）**：
   - `taichu-studio` 使用 `pre-commit` + `ruff`（版本固定 `0.17.6`）：

```bash
pre-commit run --files <本次改动的文件路径...>
```

   - 其他未接 `pre-commit` 的仓库执行仓内 `make lint`。
   - **仅当存量基线错误阻断提交**时才允许 `--no-verify`：用后必须立刻重跑 `pre-commit run --files <改动文件>` 确认本文件无新报错，并在 commit message 标注 `存量基线错误`。
2. **单元测试（禁止用 `py_compile` 代替测试，禁止因存量失败跳过）**：
   - 无 `ktctl` 隧道跑 `taichu-studio` 纯单测，必须带 `--env=local --run-local-unit --no-db`（使用主 checkout 的 `.venv`）：

```bash
mise exec -- .venv/bin/python -m pytest <目标测试文件或目录> --env=local --run-local-unit --no-db -v
```

   - 若跑后端全量单测套件：当前已知 `myapp/tests/unit/test_resource_billing.py` 存在环境收集问题且全量有约 140 条存量红，**正确做法是改前改后各跑一次做失败清单 diff**（`git stash` → 跑 → `pop`），以“零新增失败”为通过标准，绝不以此为由跳过测试：

```bash
mise exec -- .venv/bin/python -m pytest myapp/tests/unit --ignore=myapp/tests/unit/test_resource_billing.py --env=local --run-local-unit --no-db -q
```

   - 列表筛选类接口必须用真 SQLite 表覆盖三种组合用例：**仅传筛选参数**、**默认范围 + 筛选**、**显式放宽范围 + 筛选**，并将期望语义写进用例名。

### 阶段 4：提交修复并合入 dev

- 将通过本地检查的修复提交到 `fix/*`。用户要求保留远端修复分支时，推送同名分支。
- 按阶段 1 从最新 `origin/dev` 建临时分支，在临时分支合入修复、处理冲突并复跑相关测试，再快进推送远端 `dev`。
- 核验远端 `dev` 已包含修复提交，切回修复分支，汇报修复提交、`dev` 提交和验证结果。

### 阶段 5：在 Jenkins 选择应用和分支进行构建与部署

1. **优先使用 Jenkins CLI**：本机 `jenkins-cli` 指向 `https://d.wair.ac.cn/`，通过 `-auth "@$HOME/.config/jenkins-cli/auth"` 读取本机凭据。令牌只存放在权限受限的本机认证文件中。先确认目标环境的 Job，再用 `app_name` 选择仓库对应的应用、`GITEE_BRANCH` 选择分支。
   - 只读核对 Job 和已有构建日志。将示例中的 `6063` 换成实际构建号。

```bash
jenkins-cli -auth "@$HOME/.config/jenkins-cli/auth" list-jobs ai
jenkins-cli -auth "@$HOME/.config/jenkins-cli/auth" console ai-dx 6063 -n 80
```

   - 用户要求仅编译时，显式传 `deploy=false`。例如，获准构建 `ai-dx` 的 `taichu-studio/dev` 时：

```bash
jenkins-cli -auth "@$HOME/.config/jenkins-cli/auth" build ai-dx -w \
  -p app_name=taichu-studio -p GITEE_BRANCH=dev -p deploy=false
```

   - 记下本次构建号，用 `console` 查看该次日志，核对实际检出的提交和构建结果。构建开始后核对保存的参数，完成后核对部署阶段是否跳过。只有任务明确要求部署到已确认的测试集群时才传 `deploy=true`。对应 Deployment 为 `infra/kubeflow-dashboard` 或 `infra/taichu-web-new`。
   - CLI 不可用时，可在 [Jenkins maas 视图](https://d.wair.ac.cn/view/maas/) 操作。提交前用页面视觉状态核对部署选框，辅助功能树缺少选中值不足以判定开关关闭。若仍无法确认开关，暂停触发。
   - 若发现实际参数与授权不符，立即报告构建号与实参。有发布迹象时只读核对集群实际状态，任何涉及共享环境的回滚先按应急回滚流程确认授权。
   - 从 Jenkins 构建尾部日志（搜 `pushing manifest` / `exporting to image`）或集群现值获取实际镜像 tag，勿手拼；查看集群当前镜像：

```bash
kubectl -n infra get deploy kubeflow-dashboard -o jsonpath='{.spec.template.spec.containers[0].image}'
```

2. **数据库迁移门禁（目标镜像或环境存在待迁移版本时）**：
   - 结合目标镜像和实际部署入口确认是否在启动时迁移，检查目标环境待执行的 Alembic revision。共享 `dev` 镜像可能包含其他需求的迁移，需检查完整镜像提交范围。新增列应优先可空或带 `server_default` 以保证滚动兼容。
   - 固定发布顺序：**构建新镜像（先不滚 web）→ 执行 migrate-only Job → 校验迁移指针 → 滚动 web Deployment →（如需要）执行幂等回填脚本**：

```bash
bash scripts/dev/acceptance/run_migration_job.sh <完整镜像地址> [namespace]
# 滚动 web 后核对 Pod 内迁移指针（current 必须等于 heads），或运行仓库专项校验 check_db_migration.sh：
kubectl -n infra exec -i deploy/kubeflow-dashboard -- bash -lc 'cd /home/myapp && FLASK_APP=myapp.app:app myapp db current'
```

   - 涉及旧数据迁移须遵守 **双写 → 回填 → 删读侧 fallback → 删列** 节奏；回填脚本默认 dry-run，`--apply` 后必须自动复跑自检并确认剩余为 0。

### 阶段 6：发布后确定性验证与关票

1. **`taichu-studio` 部署后硬门槛（`ai-dx` 必须先跑且返回 0 才算新版本就绪）**：

```bash
# 后端：校验 rollout 完成、恰好 1 个 Running+Ready Pod、镜像含期望 tag
bash scripts/dev/backend/verify_deploy_ready.sh infra kubeflow-dashboard <期望镜像tag子串>

# 用户门户：额外校验 Pod 内 bundle 包含本次修复文案/标识
bash scripts/dev/backend/verify_deploy_ready.sh infra taichu-web-new <期望镜像tag子串> <期望文案>
```

2. **通用 K8s 滚动与日志检查**：

```bash
kubectl -n <namespace> rollout status deploy/<name>
kubectl -n <namespace> get pods -l app=<name> -o wide
kubectl -n <namespace> logs deploy/<name> --tail=100
```

3. **真实业务冒烟与监控（不能只看 `Running`）**：
   - 验证用户实际访问入口对应的集群，用 Service 的 EndpointSlice 确认接流量的 Ready Pod，再核对其镜像提交。滚动更新期间 Deployment 的目标镜像可能尚未接流量。遇到失败，用请求时间或 Audit ID 定位处理请求的 Pod，必要时查新 Pod 的 `kubectl logs --previous`。
   - 运行 `python3 scripts/dev/acceptance/dev_login.py` 获取测试管理员 token（自动 port-forward `svc/casdoor`），对变更接口做至少一条正常路径与一条异常路径冒烟；注意 **`/finetune/v2/task/get` 为 `POST` JSON 请求，且 `task_id` 是 `auto_learning.id`（即 `finetune_task.task_id`），不是 `finetune_task.id`**。
   - 门户 UI 验收必须先通过 `verify_deploy_ready.sh` 的 bundle grep，再新开无痕浏览器上下文并硬刷新验收。
   - **生产发布后必须在 `platform.wair.ac.cn/grafana` 盯监控大盘至少 5 分钟**。
4. **关票门槛**：只有在目标环境部署并完成上述验证后，才可执行 `gitee issue close`。未发目标环境或未验证时保持票据开启，仅在评论写明当前进度与阻塞点。

### 阶段 7：应急回滚与线上排障规范

**生产环境（`local` 集群 / `ai-cds.wair.ac.cn`）硬禁令：**
- **严禁**手工修改生产配置（含直接手改生产 Nacos 热补丁）
- **严禁**手工删除生产 Pod
- **严禁**跳过中间版本发布
- 任何线上应急操作必须**先在群里同步并联系运维（刘城）共同确认**。

**故障处理原则：先回滚恢复业务，再排查根因。**
- 应用/镜像故障：通过 Jenkins / Rancher 或 `kubectl -n <namespace> rollout undo deploy/<name>` 回滚到上一已知稳定版本，并立即 `rollout status` 确认恢复。
- 配置变更故障：通过 Nacos 历史版本回滚功能恢复上一版快照（不靠人工盲改），必要时配合滚动重启。
- 若应急操作造成集群与 Git 不一致，恢复后立即在仓库补齐修复与回归验证。

**固定排障顺序（自外向内）：**
1. **Higress 网关**：先看网关是否有 5xx（开发 `172.16.10.55:21919`，生产 `10.100.100.103:6501`）。
2. **Pod 状态与崩溃日志**：通过 `k9s` 或 `kubectl describe pod` / `kubectl logs <pod> --previous --tail=200` 看是否重启、OOM 或被驱逐（**不要先删 Pod 毁坏现场日志**）。
3. **日志平台与监控**：查 `platform.wair.ac.cn/logging`（按服务名 + 关键字缩小时间窗）与 Grafana / Prometheus 告警指标。
4. **Nacos 变更历史**：核对目标环境 namespace 与 dataId 的变更记录，确认是否有人误改或未生效。

---

## 常见借口与红旗清单（自查表）

| 常见借口（想绕过流程时） | 真实规则与后果 |
|---|---|
| “急着演示，先把 `origin/dev` 合进 `fix/*` 解冲突” | **严禁**。`dev` 只进不出，合回会把他人未上线改动污染进 `master` PR；冲突只在 `tmp/deploy-<日期>` 解。 |
| “全量单测本来就红 140 条，跑个 `py_compile` 跳过算了” | `py_compile` 抓不到 ORM/逻辑/序列化错误；用 `--no-db` 跑目标单测或改前/改后 diff。 |
| “先把代码上线，周一再补 `taichu-infra-api` 契约” | `/finetune/v2/*` 与 `/dataset/v2/*` 必须契约先行、同批次引用 tag 落地，否则前后端/网关失配。 |
| “顺便把整个旧文件格式化一下，看着舒服” | 违反最小修改，制造大量 `dev` 冲突且淹没核心改动；存量格式化另票处理。 |
| “推到 `dev` / 发完 `ai-dx` 就等于银川/线上也修了” | `ai-dx`、银川 `ai-yc-test-a100`、`local` 生产彼此独立，未按目标环境发布与验证不算修复。 |
| “`kubectl get pods` 显示 `Running` 了，直接关 Gitee 票” | `Running` 不代表就绪、迁移成功或接口无 500；必须过 `verify_deploy_ready.sh` + 迁移指针 + 真实冒烟再关票。 |
| “线上报 500 了，直接删 Pod 并手改生产 Nacos 救急” | **生产红线**。禁止手删 Pod 或手改生产 Nacos；先在群内同步运维（刘城）并回滚恢复，再按 4 步排障。 |
| “合进 `dev` 后在 Gitee 构建或顺手合主干” | 构建和部署通过 Jenkins，按任务范围操作。 |

### 红旗警报 — 出现任意一条立即停下纠正

- 准备执行 `git merge origin/dev` 到业务/修复分支，或在 `tmp/deploy-*` 上写业务 commit
- 准备在常规 `dev` 流程中发起 Gitee 构建或主干 PR
- 准备跳过 `--no-db` 单测只用 `py_compile` 交差，或在未运行 migrate-only Job 前滚 web
- 准备在生产 `local` 集群直接删 Pod 或手改生产 Nacos 配置
- 准备在未跑 `verify_deploy_ready.sh` 和真实冒烟前关闭 Gitee Issue

## 参考资料

环境地址表、平台负责人通讯录、9 条判断类编码标准、仓库脚本索引与第一周常见卡点见：[taichu-env-and-standards.md](references/taichu-env-and-standards.md)。
