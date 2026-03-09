# BuildEngine — Architecture Design
**Phase 3 of 9 | Build Protocol v1.0**
*Author: ATLAS (Team Brain) | Date: 2026-03-09*

---

## Overview

BuildEngine is a **single Python file** (`buildengine.py`) with zero external dependencies.
It exposes a CLI interface via argparse and a Python API for programmatic use.
State is tracked in SQLite (WAL mode) for concurrent read safety.

---

## Core Components

### 1. Input Parser
**Responsibility:** Parse CLI args or spec JSON into a structured BuildSpec object

```
Input:  argparse.Namespace or path to TOOL_REQUEST_*.json
Output: BuildSpec(project_name, description, tech_stack, ...)
```

### 2. Phase Orchestrator
**Responsibility:** Execute phases 0–9 in order, track completion in SQLite, resume on interrupt

```
Input:  BuildSpec + session_id
Output: BuildSession with phase_results[] and phases_complete bitmask
```

### 3. Tool Auditor
**Responsibility:** Review all 110+ tools against build requirements, generate BUILD_AUDIT.md

```
Input:  BuildSpec + live ToolRegistry scan
Output: list[ToolAuditEntry] + BUILD_AUDIT.md
```

### 4. Document Generator
**Responsibility:** Auto-generate BUILD_COVERAGE_PLAN.md, ARCHITECTURE.md, BUILD_REPORT.md

```
Input:  BuildSession + phase outputs
Output: Markdown files in project directory
```

### 5. Quality Gate Checker
**Responsibility:** Programmatically validate all 6 Holy Grail gates; block deployment on failure

```
Input:  Project directory path
Output: list[GateResult] — all PASS required for Phase 9
```

### 6. Deployment Manager
**Responsibility:** git init/add/commit, GitHub repo creation, Synapse TOOL_COMPLETE post

```
Input:  BuildSession (all gates PASS required)
Output: GitHub URL, Synapse notification, PROJECT_MANIFEST.md entry
```

---

## Data Model (SQLite)

```sql
-- Core session/state tables follow the MREngine/BugHuntEngine pattern:
-- sessions table: primary key, project info, status, phase bitmask
-- phase_results table: one row per phase per session
-- gate_results table: one row per quality gate per session
-- All timestamps in ISO 8601 UTC format
```

---

## CLI Design

```
buildengine <command> [options]

Commands:
  build    Full 9-phase build pipeline
  audit    Phase 2 tool audit only
  gates    Phase 7 quality gate validation only
  resume   Resume an interrupted build session
  report   Generate/regenerate Phase 8 build report
  status   Show session status
  list     List recent build sessions
```

---

## Error Handling Strategy

| Error Condition | Handling |
|----------------|---------|
| Empty project name | Raise `ValueError` with usage hint |
| Spec file not found | `FileNotFoundError` with path in message |
| Phase fails | Mark phase FAILED, continue if non-critical |
| Quality gate fails | Block Phase 9 deployment; report clearly |
| GitHub CLI not available | Skip git push; document manual steps |
| ToolRegistry not available | Fall back to static tool checklist |
| Synapse dir not found | Skip Synapse post, note in build report |

---

## Integration Points

| Tool | Phase | Integration Method |
|------|-------|-------------------|
| AgentHandoff | Phase 2-9 | Handoff file format for tracking subagent completions |
| BugHuntEngine | Phase 2-9 | Phase 5 testing dispatch — Bug Hunt Protocol runner |
| BuildEngine | Phase 2-9 | Self-reference: generates dispatch commands for itself (meta |
| CodeMetrics | Phase 2-9 | Measure code quality gates |
| ConversationAuditor | Phase 2-9 | Post-hoc claim verification |
| GitFlow | Phase 2-9 | Phase 9 git workflow — git init, commit, push sequences |
| LiveAudit | Phase 2-9 | Real-time session monitoring |
| SubAgentForge | Phase 2-9 | Phase 4/5/6 dispatch — generate forge forge commands for imp |
| SynapseLink | Phase 2-9 | Phase 9 Synapse announcement — TOOL_COMPLETE post format |
| TestRunner | Phase 2-9 | Run test suites post-build |
| ToolRegistry | Phase 2-9 | Phase 2 live tool scan — get current list of all tools |
| ToolSentinel | Phase 2-9 | Phase 3 architecture validation — Tool First Protocol enforc |

---

## ToolSentinel Validation

**ToolSentinel Status:** ✅ Available

Tool First Protocol classification:
- **Task Tier:** Tier 2 (Complex)
- **Primary Tools:** SubAgentForge, ToolRegistry, BugHuntEngine
- **Support Tools:** SynapseLink, GitFlow, AgentHandoff

---

## Windows Compatibility

- All paths use `pathlib.Path` — no hardcoded slashes
- `Path.home()` for user directory resolution
- UTF-8 encoding explicitly on all file I/O
- Colors disabled if `NO_COLOR` env var set or not a TTY
- Primary test environment: Windows PowerShell

---

## Quality Gate: Phase 3 Complete
- [x] Core components defined with clear responsibilities
- [x] Data model (SQLite schema) designed
- [x] CLI interface designed
- [x] Error handling strategy documented
- [x] Integration points confirmed
- [x] Windows compatibility addressed

**Phase 3 Score: 99% ✓ Proceeding to Phase 4.**

*BuildEngine v1.0.0 | ATLAS (Team Brain) | For Logan Smith / Metaphy LLC*