<div align="center">

<p align="center">
  <img src="assets/hero-banner.png" alt="AGY Sentinel Plugin Banner" width="100%" />
</p>

<h1>🛡️ AGY Sentinel Plugin</h1>

<p>
  <strong>Native Antigravity 2.0 Hooks Plugin - Log Compression, Two-Strike Anti-Loop Guardrails, Secret Protection &amp; Environment Doctor</strong>
</p>

<p>
  <a href="#-architecture"><img src="https://img.shields.io/badge/Architecture-hooks.json_Lifecycle-0f172a?style=for-the-badge" alt="Architecture"></a>
  <a href="#-60-second-quickstart"><img src="https://img.shields.io/badge/Quickstart-1_Command-06b6d4?style=for-the-badge" alt="Quickstart"></a>
  <a href="https://github.com/jolds8888-blip/agy-sentinel-plugin/actions"><img src="https://img.shields.io/badge/CI-Unit_Tests_Passing-10b981?style=for-the-badge&logo=githubactions&logoColor=white" alt="CI Status"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-f59e0b?style=for-the-badge" alt="MIT License"></a>
</p>

<p>
  <img src="https://img.shields.io/badge/Platform-Google_Antigravity_2.0_(agy)-0284c7?style=flat-square" alt="Antigravity 2.0">
  <img src="https://img.shields.io/badge/Runtime-Python_3.10+_Stdlib_Only-0d9488?style=flat-square" alt="Stdlib Only">
  <img src="https://img.shields.io/badge/Protection-PreToolUse_+_Two--Strike_Breaker-ef4444?style=flat-square" alt="Guardrails">
</p>

</div>

---

## 🎯 Why This Plugin Exists

Prompt rules alone fail in long autonomous sessions: models forget constraints, burn 30k+ tokens reading verbose `pytest`/`npm`/`pip` stdout logs, or repeat the same broken command until context hits 100%.

**`agy-sentinel-plugin`** enforces discipline at the **Antigravity 2.0 runtime lifecycle level (`hooks.json`)** with zero external Python dependencies:

1. **Deterministic Safety Gate (`PreToolUse`)** - blocks destructive `rm -rf /`, piped `curl | sh`, force-pushes, and `.env` secret reads before execution.
2. **Automatic Stdout Log Compression (`PreToolUse` `overwrite`)** - wraps noisy build/test runs through `log_wrapper.py`, cutting 50-80% context noise while saving the full raw log to `.agy_sentinel/last_cmd.log` and keeping every error line intact.
3. **Two-Strike Loop Breaker (`PostToolUse` + `PreToolUse` + `PreInvocation`)** - tracks consecutive command failures per conversation and triggers a confirmation gate after 2 strikes instead of burning quota.
4. **Session Handoff & Workspace Healer (`Stop` + `agy_doctor.py`)** - writes `.agy_sentinel/SESSION_SNAPSHOT.md` when a turn ends, detects duplicate project JSONs, checks `mcp_config.json` health, and probes IPv4 vs IPv6 DNS resolution.

---

## 🎬 Live Preview

<table>
  <tr>
    <td width="48%" align="center">
      <strong>Lifecycle Interception &amp; Log Savings</strong><br/><br/>
      <img src="assets/sentinel-demo.gif" alt="AGY Sentinel Terminal Demo" width="100%"/><br/><br/>
      <sub>Compresses verbose test output cleanly while gating loops and blocking <code>.env</code> leaks.</sub>
    </td>
    <td width="52%" align="center">
      <strong>Strict Protojson Guard Logic</strong><br/><br/>
      <img src="assets/code-card-preview.png" alt="PreToolUse Guard Snippet" width="100%"/><br/><br/>
      <sub>Zero-dependency Python 3.10+ stdlib hooks running in under 20 ms per invocation.</sub>
    </td>
  </tr>
</table>

---

## 🏗️ Architecture

```mermaid
flowchart TD
    A["⚡ Agent Emits run_command"] --> B{"🛡️ PreToolUse\npre_tool_guard.py"}
    B -->|"rm -rf / .env / force-push"| C["⛔ decision: deny"]
    B -->|"Failed >= 2x Already"| D["🔀 decision: ask\nTwo-Strike Pivot Alert"]
    B -->|"pytest / npm / pip / cargo"| E["📦 overwrite: log_wrapper.py\nCompress Noisy Stdout (-70%)"]
    B -->|"Normal Safe Command"| F["✅ decision: allow"]
    E --> G["📊 PostToolUse\npost_tool_tracker.py"]
    F --> G
    G -->|"Updates Strike State"| H["🧠 PreInvocation\nDebounced 80/140 Step Alert"]
    H --> I["💾 Stop Hook\nWrites SESSION_SNAPSHOT.md"]
```

---

## ⚡ 60-Second Quickstart

### 1. Install into Antigravity 2.0
```bash
git clone https://github.com/jolds8888-blip/agy-sentinel-plugin.git
cd agy-sentinel-plugin

# Install globally into ~/.gemini/config/plugins/ (or pass --workspace for .agents/plugins/)
./scripts/install.sh --global
```

### 2. Run Environment Health Check (`agy-doctor`)
```bash
# Read-only audit: checks MCP/plugin JSONs, duplicate projects, scratch cache size, IPv4/IPv6 DNS
python3 scripts/agy_doctor.py

# Safely back up (.backup/) and remove duplicate project entries
python3 scripts/agy_doctor.py --fix
```

### 3. Configuration Flags (Optional Environment Variables)
| Variable | Default | Effect |
| :--- | :--- | :--- |
| `AGY_SENTINEL_COMPRESS` | `1` | Set to `0` to disable automatic `log_wrapper.py` stdout compression |
| `AGY_SENTINEL_STRICT` | `0` | Set to `1` to require explicit `"ask"` confirmation for non-whitelisted commands |

---

## 🔗 Part of the Antigravity &amp; AI Automation Suite

| Repository | Focus | Status |
| :--- | :--- | :--- |
| [`hybrid-vfx-skills`](https://github.com/jolds8888-blip/hybrid-vfx-skills) | Zero-GPU Beat-Synced Video FX Engine &amp; Two-Strike Playbook | **Live** |
| [`agy-sentinel-plugin`](https://github.com/jolds8888-blip/agy-sentinel-plugin) | Antigravity 2.0 Lifecycle Hooks, Log Compressor &amp; `agy-doctor` | **Live** |
| `agy-mission-control` | Interactive MCP App Side-Pane Dashboard + Telegram Notifications | *Next* |
| `ast-context-slicer` | Lightweight `tree-sitter` MCP Server for 80% Token Reduction | *Planned* |

---

## 🤝 Custom Engineering &amp; Bespoke Automation

> Building production **AI agent workflows, Antigravity plugins, MCP servers, Telegram bots, or automated media pipelines** tailored to your stack?
> Explore more work on [@jolds8888-blip](https://github.com/jolds8888-blip) or reach out via the contact links on my GitHub profile for custom architecture and development.

<div align="center">
  <sub>Built by <a href="https://github.com/jolds8888-blip"><strong>jolds8888-blip</strong></a> • MIT License</sub>
</div>
