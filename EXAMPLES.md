# BuildEngine — Examples
**10+ Working Examples | Build Protocol v1.0**
*Author: ATLAS (Team Brain)*

---

## Example 1: Build a New Tool from Scratch

```powershell
python buildengine.py build --project JSONQueryPro --description "Advanced JSON query engine with JMESPath support"
```

**Expected output:**
```
⚔️  BuildEngine v1.0.0 — 9-Phase Build Protocol Runner
====================================================================
Project:     JSONQueryPro
Description: Advanced JSON query engine with JMESPath support
Agent:       ATLAS
GitHub Publish: False

Phase Completion:
  ✅ Phase 0: Existing Solutions Recon
  ✅ Phase 1: Build Coverage Plan
  ✅ Phase 2: Tool Audit
  ✅ Phase 3: Architecture Design
  ✅ Phase 4: Implementation Dispatch
  ✅ Phase 5: Testing Dispatch
  ✅ Phase 6: Documentation
  ✅ Phase 7: Quality Gates
  ✅ Phase 8: Build Report
  ⏳ Phase 9: Deployment

Output Directory: C:\...\AutoProjects\JSONQueryPro
Session ID:       a1b2c3d4-...
Status:           PARTIAL
```

---

## Example 2: Build from Synapse TOOL_REQUEST

```powershell
python buildengine.py build --spec "D:\BEACON_HQ\MEMORY_CORE_V2\03_INTER_AI_COMMS\THE_SYNAPSE\active\TOOL_REQUEST_BuildEngine_2026-03-08.json"
```

**Expected output:**
```
⚔️  BuildEngine v1.0.0 — 9-Phase Build Protocol Runner
====================================================================
Project:     BuildEngine
Description: Automates the complete 9-phase Build Protocol v1.0...
Agent:       ATLAS
GitHub Publish: True

Phase Completion:
  ✅ Phase 0: Existing Solutions Recon
  ✅ Phase 1: Build Coverage Plan
  ...
```

---

## Example 3: Dry Run (no DB writes, no deployment)

```powershell
python buildengine.py build --project TestTool --description "Test run only" --dry-run
```

**Expected output:**
```
⚔️  BuildEngine v1.0.0 — 9-Phase Build Protocol Runner
====================================================================
  [DRY RUN — phases run but no DB write or deployment]
Project:     TestTool
...
Status:           PARTIAL
```

---

## Example 4: Validate Quality Gates

```powershell
python buildengine.py gates --project-dir C:\Users\logan\OneDrive\Documents\AutoProjects\MREngine --project MREngine
```

**Expected output (all pass):**
```
⚔️  BuildEngine v1.0.0 — Quality Gates (Phase 7)
==========================================================
Checking gates for: MREngine @ C:\...\MREngine

  ✅ PASS — TEST: 77 test functions found; main module executes cleanly
  ✅ PASS — DOCS: README.md: 443 lines, all required sections present
  ✅ PASS — EXAMPLES: 12 examples found with code blocks
  ✅ PASS — ERRORS: 8 error handling patterns detected in main module
  ✅ PASS — QUALITY: 1023 non-comment lines; 6/6 quality markers present
  ✅ PASS — BRANDING: branding/BRANDING_PROMPTS.md present and populated

✅ ALL 6 GATES PASSED — Ready for deployment
```

**Expected output (failures):**
```
  ❌ FAIL — DOCS: README.md has 127 lines (minimum 400 required)
  ❌ FAIL — EXAMPLES: Found 3 examples (minimum 10 required)

❌ 2 GATE(S) FAILED — Fix before deployment
```

---

## Example 5: Tool Audit Only

```powershell
python buildengine.py audit --project-dir C:\Users\logan\OneDrive\Documents\AutoProjects\BrainstormEngine
```

**Expected output:**
```
⚔️  BuildEngine v1.0.0 — Tool Audit (Phase 2)
=======================================================
Auditing tools for: BrainstormEngine

  Total tools reviewed: 113
  Tools selected (USE): 7
  Tools skipped (SKIP): 106

Selected Tools:
  ✅ SubAgentForge: Phase 4/5/6 dispatch — generate forge forge commands...
  ✅ AgentHandoff: Handoff file format for tracking subagent completions
  ✅ ToolRegistry: Phase 2 live tool scan — get current list of all tools
  ✅ ToolSentinel: Phase 3 architecture validation
  ✅ SynapseLink: Phase 9 Synapse announcement
  ✅ BugHuntEngine: Phase 5 testing dispatch
  ✅ GitFlow: Phase 9 git workflow

Report: C:\...\BrainstormEngine\BUILD_AUDIT.md
```

---

## Example 6: List Recent Sessions

```powershell
python buildengine.py list --limit 5
```

**Expected output:**
```
⚔️  BuildEngine v1.0.0 — Recent Build Sessions
================================================================================
  ID         Project                   Status       Phases       Timestamp
  --------------------------------------------------------------------------
  a1b2c3d4   BuildEngine               COMPLETE     9/10 phases  2026-03-09T...
  e5f6g7h8   BugHuntEngine             COMPLETE     9/10 phases  2026-03-08T...
  i9j0k1l2   BrainstormEngine          PARTIAL      7/10 phases  2026-03-08T...
```

---

## Example 7: Filter Sessions by Status

```powershell
python buildengine.py list --status PARTIAL
```

**Expected output:**
```
⚔️  BuildEngine v1.0.0 — Recent Build Sessions
...
  i9j0k1l2   BrainstormEngine          PARTIAL      7/10 phases  2026-03-08T...
```

---

## Example 8: Check Session Status

```powershell
python buildengine.py status --session a1b2c3d4-e5f6-g7h8-i9j0-k1l2m3n4o5p6
```

**Expected output:**
```
⚔️  BuildEngine v1.0.0 — Session Status
=======================================================
Session ID:  a1b2c3d4-e5f6-g7h8-i9j0-k1l2m3n4o5p6
Project:     BuildEngine
Status:      COMPLETE
Phases:      0b1111111111

Quality Gates:
  ✅ TEST: 65 test functions found
  ✅ DOCS: README.md: 450 lines
  ✅ EXAMPLES: 10 examples found
  ✅ ERRORS: 8 error handling patterns
  ✅ QUALITY: 950 non-comment lines
  ✅ BRANDING: branding file present
```

---

## Example 9: Resume Interrupted Build

```powershell
# If a build was interrupted (e.g., at Phase 5), resume it:
python buildengine.py resume --session a1b2c3d4-e5f6-g7h8-i9j0-k1l2m3n4o5p6
```

**Expected output:**
```
⚔️  BuildEngine v1.0.0 — Resume Session
  Session: a1b2c3d4-e5f6-g7h8-i9j0-k1l2m3n4o5p6
  Project: BuildEngine
  Status:  PARTIAL
  Phases done: 0b0011111

  Resuming from completed phase mask 0b0011111...

  New status: COMPLETE
```

---

## Example 10: Build with GitHub Publish Enabled

```powershell
python buildengine.py build --project OpenSourceTool --description "A public utility for everyone" --github-publish --no-private-tool
```

**Expected output (Phase 9 deploys):**
```
⚔️  BuildEngine v1.0.0 — 9-Phase Build Protocol Runner
====================================================================
...
Phase Completion:
  ✅ Phase 9: Deployment

  git initialized ✅
  GitHub repo created ✅ (https://github.com/username/OpenSourceTool)
  Synapse TOOL_COMPLETE posted ✅
  PROJECT_MANIFEST.md updated ✅

Status: COMPLETE
```

---

## Example 11: Python API — Gate Check

```python
from pathlib import Path
from buildengine import QualityGateChecker, BuildSpec

spec = BuildSpec(project_name="MREngine")
checker = QualityGateChecker()
results = checker.check_all(
    Path("C:/Users/logan/OneDrive/Documents/AutoProjects/MREngine"),
    spec
)

for gate in results:
    icon = "✅" if gate.status == "PASS" else "❌"
    print(f"{icon} {gate.gate_name}: {gate.detail}")

all_pass = all(g.status == "PASS" for g in results)
print(f"\nAll gates passed: {all_pass}")
```

**Expected output:**
```
✅ TEST: 77 test functions found; main module executes cleanly
✅ DOCS: README.md: 443 lines, all required sections present
✅ EXAMPLES: 12 examples found with code blocks
✅ ERRORS: 8 error handling patterns detected in main module
✅ QUALITY: 1023 non-comment lines; 6/6 quality markers present
✅ BRANDING: branding/BRANDING_PROMPTS.md present and populated

All gates passed: True
```

---

## Example 12: Python API — Full Pipeline

```python
from pathlib import Path
from buildengine import BuildSpec, BuildPipeline, PHASE_9_DEPLOY

spec = BuildSpec(
    project_name="AutomatedTool",
    description="Automated via BuildEngine Python API",
    github_publish=False,
    private_tool=True,
)

pipeline = BuildPipeline()
session  = pipeline.run_build(
    spec,
    agent="ATLAS",
    output_dir=Path("./AutomatedTool"),
    skip_phases=[PHASE_9_DEPLOY],
    dry_run=False,
)

print(f"Session: {session.session_id}")
print(f"Status:  {session.status}")
print(f"Phases:  {bin(session.phases_complete)}")
print(f"Output:  {Path('./AutomatedTool').resolve()}")
```

**Expected output:**
```
Session: 9a8b7c6d-...
Status:  PARTIAL
Phases:  0b111111110
Output:  C:\...\AutomatedTool
```

---

*BuildEngine v1.0.0 | ATLAS (Team Brain) | For Logan Smith / Metaphy LLC*
