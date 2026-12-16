# kstack

面向多 Agent 协作的个人工程开发 Skill 库（脱胎于 `pstack`，去除 Cursor 插件耦合与低频冗余项，保留高普适工程流程与严格验收纪律）。

核心思路：**主会话控目标、路由剧本与验收，独立子 Agent 隔离执行，真实运行产物作为唯一完成证据。**

---

## 在 Codex 中安装

整套工具以一个插件安装。Codex 的 Skill 列表只显示 `kstack:k-mode`，其余 37 个 Skill 由入口按需读取。请避免再把 `skills/` 复制或链接到全局 Skill 目录，否则可能出现重复入口。

### 从 GitHub 安装

在支持 `codex plugin` 的终端中运行以下两条命令。第一条注册插件源，第二条安装 kstack。

```sh
codex plugin marketplace add Liuzkai/kstack --ref main
codex plugin add kstack@kind-local
```

新开一个 Codex 会话，输入 `$` 选择 `kstack:k-mode`。例如可用下面的提示检查内部 Skill 是否可读。

```text
$kstack:k-mode 读取内置 architect，列出它要求的设计步骤，先不要修改代码。
```

如果宿主没有注册 `k-agent`，k-mode 会让普通子 Agent 读取包内的 `agents/k-agent.md`。宿主不支持委派时，由主会话继续处理并标明未完成的独立评审。

### 更新或卸载

从 GitHub 更新时，先刷新插件源，再安装最新快照。

```sh
codex plugin marketplace upgrade kind-local
codex plugin add kstack@kind-local
```

卸载整个插件只需运行 `codex plugin remove kstack@kind-local`。如需同时移除插件源，再运行 `codex plugin marketplace remove kind-local`。

### 本地开发

本地源与 GitHub 源共用 `kind-local`，两种方式任选一种。在仓库根目录执行以下命令，以已提交的文件生成干净的本地安装源，避免把工作区的 `.git`、依赖目录和未跟踪文件复制进插件缓存。

```powershell
git archive --format=zip --output=../kstack-local.zip HEAD
Expand-Archive -LiteralPath ../kstack-local.zip -DestinationPath ../kstack-local
codex plugin marketplace add ../kstack-local
codex plugin add kstack@kind-local
```

请使用空的解压目录并保留它作为插件源。更新时用新快照替换该目录的内容，再运行 `codex plugin add kstack@kind-local`。安装后可通过 `/skills` 检查 kstack 是否仅有一个入口。

## 目录结构

```text
kstack/
├── .agents/plugins/marketplace.json    # Codex 插件源
├── .codex-plugin/plugin.json           # 只暴露 skills/k-mode/
├── agents/
│   └── k-agent.md                      # 通用执行子 Agent 包装器（加载 k-mode）
├── skills/
│   ├── k-mode/                         # 主控路由、非妥协规则、原则索引与 13 套剧本
│   │   ├── SKILL.md
│   │   ├── worker.md                   # 所有派生子 Agent 首行必读底线
│   │   └── playbooks/                  # 13 个场景剧本
│   ├── doctor/                         # Skill 库健康检查（含无头校验脚本与语言白名单）
│   ├── principle-*/                    # 12 条核心工程原则（按需懒加载）
│   └── <skill>/                        # 24 个专项能力 Skill
├── PRUNE_CHECKLIST.md                  # 初始精简决策记录
└── README.md                           # 本说明（面向用户，使用中文）
```

---

## 核心能力清单

### 1. 主控与剧本（`skills/k-mode/`）
- **入口**：Codex 插件使用 `$kstack:k-mode`，支持斜杠命令的独立安装可使用 `/k-mode`。根据任务匹配以下 13 个剧本并展开待办：
  - 调研与诊断：`investigation`、`runtime-forensics`
  - 开发与重构：`feature`、`bug-fix`、`refactoring`、`prototype`、`visual-parity`、`multi-phase-plan`
  - 性能与评测：`perf-issue`、`hillclimb`、`eval`
  - 断点续接：`pause-safely`、`session-pickup`

### 2. 专项 Skill（25 个，含 `doctor`）
- **需求与澄清**：`in-your-own-words`、`sharpen`、`reframe`
- **代码理解与同步**：`how`、`why`、`teach`、`recall`、`ketchup`
- **设计与并行**：`architect`、`arena`、`swarm`、`figure-it-out`
- **验证与评审**：`interrogate`、`blast-radius`、`benchmark-checklist`、`create-verification-skill`、`statechart`、`show-me-your-work`
- **规范与演进**：`correct`、`reflect`、`no-prose`、`unslop`、`technical-writing`、`typescript-best-practices`
- **库健康检查**：`doctor`

### 3. 12 条核心工程原则（`skills/principle-*/`）
- **核心**：`laziness-protocol`、`foundational-thinking`、`attack-the-premise`、`subtract-before-you-add`、`exhaust-the-design-space`、`build-the-lever`
- **架构**：`model-the-domain`、`boundary-discipline`
- **验证**：`prove-it-works`、`fix-root-causes`
- **委派与元规则**：`guard-the-context-window`、`encode-lessons-in-structure`

---

## 语言规范与健康检查

除面向用户的文档（如 `README.md`、`CHANGELOG.md`、`docs/**`）外，**所有 Skill、Playbook、Principle 与 Agent 定义一律使用英文撰写**。

### 运行健康检查

```bash
python skills/doctor/scripts/doctor.py
# 需要机器可读输出时：
python skills/doctor/scripts/doctor.py --json
```

检查项包括：
1. Skill / Agent 的 YAML frontmatter 与目录/文件名一致性；
2. `skills/k-mode/SKILL.md` 与 `playbooks/*.md`、`skills/principle-*/` 的双向索引同步；
3. 相对 Markdown 链接、剧本引用与原则引用的有效性；
4. 是否残留 `pstack` / `poteto-mode` / Cursor 专属路径或已删 Skill 引用；
5. 非英文文本检测（遵循白名单机制）。

### 配置非英文白名单

如果某些 Skill 明确需要中文规则或示例（例如中文技术文档写作 Skill），在 `skills/doctor/config.json` 的 `non_english_whitelist` 中按精确路径加入 glob 即可：

```json
{
  "non_english_whitelist": [
    "skills/chinese-writing/**"
  ]
}
```
