# BuildEngine — Build Dispatch Guide

## Phase 4: Implementation Dispatch

**SubAgentForge Status:** ✅ Available

Run the following command to dispatch the implementation subagent:

```bash
# Step 4.1 — Dispatch BUILD_AGENT via SubAgentForge
python "C:\Users\logan\OneDrive\Documents\AutoProjects\SubAgentForge\subagentforge.py" forge --agent BUILD_AGENT --task "Build BuildEngine following Build Protocol v1.0. Description: Autonomous 9-phase Build Protocol v1.0 runner — automates coverage plan, tool audit, architecture, implementation dispatch, testing dispatch, quality gates, build report, and deployment. Tech stack: Python. Architecture spec: C:\Users\logan\OneDrive\Documents\AutoProjects\BuildEngine\ARCHITECTURE.md. Tool audit: C:\Users\logan\OneDrive\Documents\AutoProjects\BuildEngine\BUILD_AUDIT.md." --domain python

# Step 4.2 — Pick up completed work (replace <handoff_id> with actual ID)
python "C:\Users\logan\OneDrive\Documents\AutoProjects\SubAgentForge\subagentforge.py" pickup <handoff_id> --gates TEST DOCS EXAMPLES ERRORS QUALITY BRANDING

# Step 4.3 — Reset agent after pickup
python "C:\Users\logan\OneDrive\Documents\AutoProjects\SubAgentForge\subagentforge.py" reset --agent BUILD_AGENT
```

### Implementation Requirements

The BUILD_AGENT must produce these files:
```
BuildEngine/
├── buildengine.py         # Main tool (pass all 6 quality gates)
├── test_buildengine.py    # 10+ unit, 5+ integration, 5+ edge case tests
├── README.md                             # 400+ lines
├── EXAMPLES.md                           # 10+ examples with expected output
├── CHEAT_SHEET.txt                       # Quick reference
├── requirements.txt                      # Dependencies (stdlib only preferred)
├── setup.py                              # Package setup
├── .gitignore                            # Git ignores
└── branding/BRANDING_PROMPTS.md          # DALL-E prompts
```


## Phase 5: Testing Dispatch

**BugHuntEngine Status:** ✅ Available

### Minimum Test Requirements

| Test Type | Minimum | Required |
|-----------|---------|----------|
| Unit Tests | 10+ | ✅ MANDATORY |
| Integration Tests | 5+ | ✅ MANDATORY |
| Edge Case Tests | 5+ | ✅ MANDATORY |
| Tool Integration Tests | 1 per tool | ✅ MANDATORY |

### BugHuntEngine Dispatch

```bash
# Step 5.1 — Start BugHunt session for BuildEngine
python "C:\Users\logan\OneDrive\Documents\AutoProjects\BugHuntEngine\bughuntengine.py" hunt --target "BuildEngine" --symptom "Post-build validation"

# Step 5.2 — Run test suite directly
cd "C:\Users\logan\OneDrive\Documents\AutoProjects\BuildEngine"
python -m pytest test_buildengine.py -v --tb=short

# Step 5.3 — Generate BugHunt report
python "C:\Users\logan\OneDrive\Documents\AutoProjects\BugHuntEngine\bughuntengine.py" report --session-id <session-id>
```

