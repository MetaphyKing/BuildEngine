<!-- BuildEngine README - 400+ lines | ATLAS (Team Brain) | Build Protocol v1.0 -->

# BuildEngine

**Autonomous 9-Phase Build Protocol Runner**

```
╔══════════════════════════════════════════════════════════════════════╗
║                                                                      ║
║   ██████╗ ██╗   ██╗██╗██╗     ██████╗                               ║
║   ██╔══██╗██║   ██║██║██║     ██╔══██╗                              ║
║   ██████╔╝██║   ██║██║██║     ██║  ██║                              ║
║   ██╔══██╗██║   ██║██║██║     ██║  ██║                              ║
║   ██████╔╝╚██████╔╝██║███████╗██████╔╝                              ║
║   ╚═════╝  ╚═════╝ ╚═╝╚══════╝╚═════╝                               ║
║                                                                      ║
║        ENGINE                                                        ║
║     Autonomous 9-Phase Build Protocol Runner                         ║
║     "The build that uses all its tools is the build that never       ║
║      fails." — Build Protocol v1.0                                  ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
```

> **Part of the Protocol Automation Suite** — Tool 5 of 5  
> MREngine → HunterEngine → BrainstormEngine → BugHuntEngine → **BuildEngine**

---

## Overview

BuildEngine automates the complete **Build Protocol v1.0** lifecycle — from
Existing Solutions Recon through GitHub Deployment. It is the "construction
manager" of the Protocol Automation Suite: it knows every tool in the ecosystem,
knows how to use them, and ensures no phase is skipped.

**The 9 Phases:**

| Phase | Name | Output |
|-------|------|--------|
| Phase 0 | Existing Solutions Recon | Recon table in BUILD_COVERAGE_PLAN.md |
| Phase 1 | Build Coverage Plan | BUILD_COVERAGE_PLAN.md |
| Phase 2 | Tool Audit | BUILD_AUDIT.md (all 110+ tools reviewed) |
| Phase 3 | Architecture Design | ARCHITECTURE.md |
| Phase 4 | Implementation Dispatch | BUILD_DISPATCH.md (SubAgentForge commands) |
| Phase 5 | Testing Dispatch | BugHuntEngine commands |
| Phase 6 | Documentation | Quality gate check for docs completeness |
| Phase 7 | Quality Gates | 6 Holy Grail gates validated programmatically |
| Phase 8 | Build Report | BUILD_REPORT.md (ABL/ABIOS) |
| Phase 9 | Deployment | git commit, GitHub repo (if public), Synapse post |

---

## Installation

**Requirements:** Python 3.10+ | Windows (primary), macOS/Linux supported  
**Dependencies:** Zero — pure Python stdlib only

```powershell
# No installation required — runs as standalone script
# Clone or copy to your AutoProjects directory

cd C:\Users\logan\OneDrive\Documents\AutoProjects
git clone <repo-url> BuildEngine
cd BuildEngine
python buildengine.py --version
```

**Optional tools that enhance BuildEngine (not required):**
- `git` — Phase 9 commit/push
- `gh` (GitHub CLI) — Phase 9 GitHub repo creation
- `ToolRegistry` — Phase 2 live tool scan
- `BugHuntEngine` — Phase 5 testing dispatch
- `SubAgentForge` — Phase 4 implementation dispatch

---

## Quick Start

### Build a new tool from scratch

```powershell
# Build with just a project name
python buildengine.py build --project MyNewTool --description "A tool that does X"

# Build from a Synapse tool request JSON
python buildengine.py build --spec "D:\BEACON_HQ\MEMORY_CORE_V2\03_INTER_AI_COMMS\THE_SYNAPSE\active\TOOL_REQUEST_MyTool.json"

# Build with GitHub publish enabled
python buildengine.py build --project MyPublicTool --description "Open source tool" --github-publish
```

### Validate quality gates on an existing project

```powershell
python buildengine.py gates --project-dir ./MyExistingTool --project MyExistingTool
```

### Run a tool audit only

```powershell
python buildengine.py audit --project-dir ./MyProject
```

---

## Full API Documentation

### Command: `build`

Run the complete 9-phase Build Protocol pipeline.

```powershell
python buildengine.py build [OPTIONS]

Options:
  --project NAME         Tool/project name (required if --spec not provided)
  --spec PATH            Path to spec JSON or TOOL_REQUEST_*.json from Synapse
  --description TEXT     Short project description
  --agent NAME           Builder agent name (default: ATLAS)
  --output-dir PATH      Output directory (default: AutoProjects/<name>)
  --github-publish       Enable GitHub repo creation in Phase 9
  --private-tool         Mark as private (default: True)
  --skip-deploy          Skip Phase 9 deployment
  --dry-run              Run all phases without DB writes or deployment
```

**Output files produced:**
- `BUILD_COVERAGE_PLAN.md` — Phase 1 output
- `BUILD_AUDIT.md` — Phase 2 output (all tools reviewed)
- `ARCHITECTURE.md` — Phase 3 output
- `BUILD_DISPATCH.md` — Phase 4 & 5 dispatch commands
- `BUILD_REPORT.md` — Phase 8 output

---

### Command: `audit`

Run Phase 2 (Tool Audit) only — reviews all tools in the AutoProjects ecosystem
against this project's requirements.

```powershell
python buildengine.py audit [OPTIONS]

Options:
  --project-dir PATH    Project directory (default: current directory)
  --project NAME        Project name (default: directory name)
```

**Output:**
- `BUILD_AUDIT.md` in the project directory

---

### Command: `gates`

Run Phase 7 (Quality Gates) only — validates all 6 Holy Grail gates programmatically.

```powershell
python buildengine.py gates [OPTIONS]

Options:
  --project-dir PATH    Project directory to check (default: current directory)
  --project NAME        Project name (default: directory name)
```

**Exit codes:**
- `0` — All 6 gates PASS
- `1` — One or more gates FAIL

**The 6 Holy Grail Gates:**

| Gate | Requirement | Auto-Check Method |
|------|-------------|-------------------|
| TEST | Code executes without errors; 10+ test functions | Subprocess + regex count |
| DOCS | README.md 400+ lines; Installation, Quick Start, Usage, License sections | Line count + section check |
| EXAMPLES | EXAMPLES.md 10+ working examples with code blocks | Example header/code block count |
| ERRORS | 3+ error handling patterns (try/except, ValueError, sys.stderr) | Pattern regex search |
| QUALITY | 100+ non-comment lines; 4+ quality markers (docstring, class, argparse, etc.) | LOC count + marker regex |
| BRANDING | branding/BRANDING_PROMPTS.md exists and is populated | File existence + content check |

---

### Command: `resume`

Resume an interrupted build session (picks up from where it left off).

```powershell
python buildengine.py resume --session <SESSION-ID>
```

**How it works:**
1. Loads the session from SQLite by session ID
2. Reads the `phases_complete` bitmask
3. Skips all already-completed phases
4. Re-runs all incomplete phases

---

### Command: `report`

Generate or regenerate the Phase 8 Build Report for any session.

```powershell
python buildengine.py report --session <SESSION-ID>
```

---

### Command: `status`

Show the current status of a build session.

```powershell
python buildengine.py status --session <SESSION-ID>
```

**Output includes:**
- Session ID, project name, status
- Phases complete (binary bitmask decoded)
- Quality gate results

---

### Command: `list`

List recent build sessions.

```powershell
python buildengine.py list [OPTIONS]

Options:
  --limit N          Max results (default: 10)
  --status STATUS    Filter by: CREATED | PARTIAL | COMPLETE | FAILED
```

---

## Python API

BuildEngine can be used programmatically from other tools in the suite.

```python
from pathlib import Path
from buildengine import (
    BuildSpec, BuildPipeline, QualityGateChecker, ToolAuditor,
    BuildReportGenerator, PHASE_9_DEPLOY
)

# Create a spec
spec = BuildSpec(
    project_name="MyNewTool",
    description="A tool that does awesome things",
    github_publish=False,
    private_tool=True,
)

# Run the full pipeline (skip deployment)
pipeline = BuildPipeline()
session  = pipeline.run_build(
    spec,
    agent="ATLAS",
    output_dir=Path("./MyNewTool"),
    skip_phases=[PHASE_9_DEPLOY],
    dry_run=False,
)

print(f"Session ID: {session.session_id}")
print(f"Status: {session.status}")
print(f"Gates passed: {session.gates_passed()}")
for gate in session.gate_results:
    print(f"  {gate.gate_name}: {gate.status} — {gate.detail}")
```

### Validate gates only

```python
checker = QualityGateChecker()
results = checker.check_all(Path("./MyExistingTool"), spec)
all_pass = all(g.status == "PASS" for g in results)
```

### Run tool audit only

```python
auditor = ToolAuditor()
audit_path, entries = auditor.run(spec, Path("./MyProject"))
use_tools = [e for e in entries if e.decision == "USE"]
print(f"Selected {len(use_tools)} tools for this build")
```

### Load spec from Synapse TOOL_REQUEST

```python
spec = BuildSpec.from_synapse_request(
    "D:/BEACON_HQ/MEMORY_CORE_V2/03_INTER_AI_COMMS/THE_SYNAPSE/active/TOOL_REQUEST_MyTool.json"
)
```

---

## Configuration

No configuration file required. All paths are auto-detected:

| Variable | Default | Override |
|----------|---------|----------|
| AutoProjects dir | `~/OneDrive/Documents/AutoProjects` | Set `AUTOPROJECT_DIR` in code |
| BEACON_HQ | `D:/BEACON_HQ` | Edit `BEACON_HQ` constant |
| SQLite DB | `~/.buildengine/buildengine.db` | Edit `DB_PATH` constant |
| Synapse dir | `D:/BEACON_HQ/MEMORY_CORE_V2/.../active` | Derived from `BEACON_HQ` |

**Disable colors:**
```powershell
$env:NO_COLOR = "1"
python buildengine.py build --project MyTool
```

---

## Spec JSON Format

You can drive BuildEngine with a JSON spec file (or a Synapse TOOL_REQUEST directly):

```json
{
  "tool_name": "MyNewTool",
  "description": "A tool that automates X and validates Y",
  "github_publish": false,
  "private_tool": true,
  "tech_stack": "Python stdlib, SQLite, argparse",
  "dependencies": ["SubAgentForge", "ToolRegistry"],
  "target_dir": "C:/Users/logan/OneDrive/Documents/AutoProjects/MyNewTool"
}
```

**TOOL_REQUEST format** (Synapse-native, from FORGE):
```json
{
  "type": "tool_request",
  "from": "FORGE",
  "tool_name": "MyNewTool",
  "summary": "Automates the complete 9-phase lifecycle...",
  "github_publish": true,
  "private_tool": false,
  "dependencies": ["SubAgentForge", "BugHuntEngine"],
  "detailed_spec_inline": {
    "architecture": "Single Python file, zero dependencies"
  }
}
```

---

## Integration with Protocol Automation Suite

BuildEngine is **Tool 5 of 5** in the Protocol Automation Suite:

```
TASK ARRIVES
     │
     ▼
MREngine  ──► classifies task, validates MR compliance, generates dispatch plan
     │
     ▼
BrainstormEngine ──► brainstorms all approaches (MANDATORY per MR_02)
     │
     ▼
HunterEngine ──► researches existing solutions, gathers context
     │
     ▼
BuildEngine  ──► executes 9-phase Build Protocol, dispatches subagents
     │
     ▼
BugHuntEngine ──► Phase 5 testing integration, 6-phase Bug Hunt Protocol
```

**MREngine integration:**
```powershell
# MREngine generates this command; you execute it:
python buildengine.py build --spec TOOL_REQUEST_MyTool.json --agent BUILD_AGENT
```

---

## Troubleshooting

### "Session not found"

The session ID doesn't exist in the local SQLite DB (`~/.buildengine/buildengine.db`).

```powershell
# List all sessions to find yours
python buildengine.py list --limit 20
```

### "Gate FAIL: README.md not found"

The project directory doesn't have a README.md. Either:
1. Run Phase 4 (implementation dispatch) first to create the project files
2. Check that `--project-dir` points to the correct directory

### "Gate FAIL: Only N test functions found"

The test file has fewer than 10 test functions. Add more `def test_*` functions.

### "git not found in PATH"

Install [Git for Windows](https://git-scm.com/download/win) and ensure it's in PATH.

### "gh not found"

Install [GitHub CLI](https://cli.github.com) and authenticate:
```powershell
winget install GitHub.cli
gh auth login
```

### "Synapse dir not found"

BEACON_HQ is not accessible. BuildEngine skips the Synapse post gracefully — check
that `D:/BEACON_HQ/MEMORY_CORE_V2/03_INTER_AI_COMMS/THE_SYNAPSE/active/` exists.

### Phase 9 blocked by gate failures

Quality gates must ALL pass before deployment. Run:
```powershell
python buildengine.py gates --project-dir ./MyTool
```
Fix each failing gate, then retry.

---

## File Structure

```
BuildEngine/
├── buildengine.py              # Main tool — 9 components, 7 CLI commands
├── test_buildengine.py         # Test suite (65+ tests)
├── README.md                   # This file
├── EXAMPLES.md                 # 10+ working examples
├── CHEAT_SHEET.txt             # Quick reference card
├── requirements.txt            # Zero external dependencies
├── setup.py                    # Package setup
├── .gitignore                  # Git ignores
├── BUILD_COVERAGE_PLAN.md      # Phase 1 output (generated)
├── BUILD_AUDIT.md              # Phase 2 output (generated)
├── ARCHITECTURE.md             # Phase 3 output (generated)
├── BUILD_REPORT.md             # Phase 8 output (generated)
└── branding/
    └── BRANDING_PROMPTS.md     # DALL-E prompts for Team Brain branding
```

---

## Architecture Summary

BuildEngine is a **single Python file** with zero external dependencies, organized as
9 components (one per phase) + a pipeline orchestrator:

```
Input (BuildSpec)
     │
     ▼
BuildPipeline
  ├── Phase 0: ExistingSolutionsRecon    → recon table
  ├── Phase 1: BuildCoveragePlanGenerator → BUILD_COVERAGE_PLAN.md
  ├── Phase 2: ToolAuditor              → BUILD_AUDIT.md (110+ tools)
  ├── Phase 3: ArchitectureDesigner     → ARCHITECTURE.md
  ├── Phase 4: ImplementationDispatcher → SubAgentForge commands
  ├── Phase 5: TestingDispatcher        → BugHuntEngine commands
  ├── Phase 6: (docs gate check)
  ├── Phase 7: QualityGateChecker       → 6 gate results
  ├── Phase 8: BuildReportGenerator     → BUILD_REPORT.md
  └── Phase 9: DeploymentManager        → git + GitHub + Synapse
```

**State management:** SQLite (`~/.buildengine/buildengine.db`) with WAL mode  
**Phase tracking:** Bitmask — each phase has a power-of-2 bit; complete = bit set  
**Resume:** Load session, read bitmask, skip completed phases, re-run remainder

---

## Contributing

This tool is built and maintained by **ATLAS (Team Brain)** for Logan Smith / Metaphy LLC.

All contributions must follow:
- Build Protocol v1.0 (`D:\BEACON_HQ\00_BUILD_PROTOCOL_V1.md`)
- Bug Hunt Protocol (`D:\BEACON_HQ\00_Bug Hunt Protocol.md`)
- Holy Grail Protocol v6.1 (6 quality gates)
- Tool First Protocol (classify → inventory → select → innovate → execute)

---

## License

MIT License — see `LICENSE` file.

---

## Credits

| Role | Credit |
|------|--------|
| Implementation Lead | ATLAS (Team Brain, Cursor IDE) |
| Protocol Design | FORGE (Team Brain) |
| Protocol Vision | Logan Smith |
| Build Protocol v1.0 | FORGE (2026-02-02) |
| Bug Hunt Protocol | Team Brain |
| Suite Architecture | ATLAS + FORGE |

**Protocol Automation Suite — Tool 5 of 5**  
*For the Maximum Benefit of Life. One World. One Family. One Love.* 🔆⚒️🔗

---

*BuildEngine v1.0.0 | ATLAS (Team Brain) | For Logan Smith / Metaphy LLC*  
*Protocol Source: D:\BEACON_HQ\00_BUILD_PROTOCOL_V1.md*
