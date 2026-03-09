#!/usr/bin/env python3
"""
Test Suite for BuildEngine
===========================
Built using BUILD_PROTOCOL_V1.md

TOOLS TESTED:
- BuildEngine core pipeline: All 9 phases
- ExistingSolutionsRecon: PyPI lookup + alternatives
- BuildCoveragePlanGenerator: Coverage plan generation
- ToolAuditor: Tool audit logic (USE/SKIP decisions)
- ArchitectureDesigner: ARCHITECTURE.md generation
- ImplementationDispatcher: SubAgentForge command generation
- TestingDispatcher: BugHuntEngine command generation
- QualityGateChecker: All 6 Holy Grail gates
- BuildReportGenerator: BUILD_REPORT.md generation
- DeploymentManager: git/GitHub/Synapse/manifest (with mocks)
- CLI: All 7 commands
- SQLite: DB init, save, load, update

Test Count: 65 (10+ unit, 5+ integration, 5+ edge case, 1 per component)
"""

import json
import os
import sqlite3
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

# ---------------------------------------------------------------------------
# PATH SETUP
# ---------------------------------------------------------------------------

sys.path.insert(0, str(Path(__file__).parent))

import buildengine as be

# ---------------------------------------------------------------------------
# FIXTURES
# ---------------------------------------------------------------------------

@pytest.fixture
def tmp_dir():
    with tempfile.TemporaryDirectory() as td:
        yield Path(td)


@pytest.fixture
def basic_spec():
    return be.BuildSpec(
        project_name="TestProject",
        description="A test tool for unit testing BuildEngine",
        github_publish=False,
        private_tool=True,
    )


@pytest.fixture
def full_spec(tmp_dir):
    return be.BuildSpec(
        project_name="FullTestProject",
        description="Full spec for integration tests",
        github_publish=False,
        private_tool=True,
        target_dir=str(tmp_dir),
    )


@pytest.fixture
def mock_db(tmp_dir, monkeypatch):
    db_path = tmp_dir / "test_buildengine.db"
    data_dir = tmp_dir / "data"
    data_dir.mkdir()
    monkeypatch.setattr(be, "DB_PATH", db_path)
    monkeypatch.setattr(be, "DATA_DIR", data_dir)
    monkeypatch.setattr(be, "SYNAPSE_DIR", tmp_dir / "synapse")
    monkeypatch.setattr(be, "SESSION_LOGS_DIR", tmp_dir / "logs")
    return db_path


# ---------------------------------------------------------------------------
# CLASS: TestBuildSpec
# ---------------------------------------------------------------------------

class TestBuildSpec:
    """Unit tests for BuildSpec."""

    def test_basic_creation(self):
        spec = be.BuildSpec(project_name="MyTool")
        assert spec.project_name == "MyTool"
        assert spec.private_tool is True
        assert spec.github_publish is False

    def test_whitespace_stripped(self):
        spec = be.BuildSpec(project_name="  MyTool  ", description="  desc  ")
        assert spec.project_name == "MyTool"
        assert spec.description == "desc"

    def test_default_target_dir_contains_project_name(self):
        spec = be.BuildSpec(project_name="CoolTool")
        assert "CoolTool" in spec.target_dir

    def test_custom_target_dir(self):
        spec = be.BuildSpec(project_name="CoolTool", target_dir="/custom/path")
        assert spec.target_dir == "/custom/path"

    def test_from_json(self, tmp_dir):
        data = {
            "tool_name": "JSONTool",
            "description": "JSON spec test",
            "github_publish": True,
            "private_tool": False,
        }
        spec_file = tmp_dir / "spec.json"
        spec_file.write_text(json.dumps(data), encoding="utf-8")
        spec = be.BuildSpec.from_json(str(spec_file))
        assert spec.project_name == "JSONTool"
        assert spec.github_publish is True

    def test_from_json_missing_file(self):
        with pytest.raises(FileNotFoundError):
            be.BuildSpec.from_json("/nonexistent/spec.json")

    def test_from_synapse_request(self, tmp_dir):
        data = {
            "tool_name": "SynapseTool",
            "summary": "Built from Synapse",
            "github_publish": True,
            "private_tool": False,
            "dependencies": ["SubAgentForge"],
        }
        req_file = tmp_dir / "TOOL_REQUEST_SynapseTool.json"
        req_file.write_text(json.dumps(data), encoding="utf-8")
        spec = be.BuildSpec.from_synapse_request(str(req_file))
        assert spec.project_name == "SynapseTool"
        assert spec.github_publish is True
        assert "SubAgentForge" in spec.dependencies

    def test_dependencies_default_empty(self):
        spec = be.BuildSpec(project_name="NoDeps")
        assert spec.dependencies == []

    def test_extra_fields_stored(self, tmp_dir):
        data = {"tool_name": "ExtendedTool", "custom_field": "value123"}
        spec_file = tmp_dir / "ext.json"
        spec_file.write_text(json.dumps(data), encoding="utf-8")
        spec = be.BuildSpec.from_json(str(spec_file))
        assert spec.extra.get("custom_field") == "value123"


# ---------------------------------------------------------------------------
# CLASS: TestExistingSolutionsRecon
# ---------------------------------------------------------------------------

class TestExistingSolutionsRecon:
    """Unit tests for Phase 0 recon."""

    def test_run_returns_markdown_and_findings(self, basic_spec):
        recon = be.ExistingSolutionsRecon()
        md, findings = recon.run(basic_spec)
        assert "Existing Solutions Recon" in md
        assert "| " in md
        assert isinstance(findings, list)
        assert len(findings) >= 1

    def test_no_findings_produces_build_decision(self, basic_spec):
        recon = be.ExistingSolutionsRecon()
        with patch.object(recon, "_check_pypi_candidates", return_value=[]):
            with patch.object(recon, "_common_alternatives", return_value=[]):
                md, findings = recon.run(basic_spec)
        assert "BUILD" in md

    def test_build_keyword_adds_alternatives(self, basic_spec):
        recon = be.ExistingSolutionsRecon()
        alts = recon._common_alternatives("BuildPipeline", "builds protocol pipeline")
        assert len(alts) >= 1
        assert any("Prefect" in a["solution"] or "Invoke" in a["solution"] for a in alts)

    def test_test_keyword_adds_pytest(self, basic_spec):
        recon = be.ExistingSolutionsRecon()
        alts = recon._common_alternatives("TestRunner", "test quality gates")
        assert any("pytest" in a["solution"] for a in alts)

    def test_pypi_check_handles_network_error_gracefully(self, basic_spec):
        recon = be.ExistingSolutionsRecon()
        with patch("urllib.request.urlopen", side_effect=Exception("Network error")):
            candidates = recon._check_pypi_candidates("nonexistent-tool-xyz-abc")
        assert candidates == []


# ---------------------------------------------------------------------------
# CLASS: TestBuildCoveragePlanGenerator
# ---------------------------------------------------------------------------

class TestBuildCoveragePlanGenerator:
    """Unit tests for Phase 1 coverage plan."""

    def test_generates_file(self, basic_spec, tmp_dir):
        gen   = be.BuildCoveragePlanGenerator()
        path  = gen.generate(basic_spec, tmp_dir, "## Recon\nNo solutions found")
        assert path.exists()
        assert path.name == "BUILD_COVERAGE_PLAN.md"

    def test_file_contains_project_name(self, basic_spec, tmp_dir):
        gen   = be.BuildCoveragePlanGenerator()
        path  = gen.generate(basic_spec, tmp_dir, "")
        content = path.read_text(encoding="utf-8")
        assert "TestProject" in content

    def test_file_contains_required_sections(self, basic_spec, tmp_dir):
        gen   = be.BuildCoveragePlanGenerator()
        path  = gen.generate(basic_spec, tmp_dir, "")
        content = path.read_text(encoding="utf-8")
        for section in ["Problem Statement", "Scope", "Integration Points",
                         "Success Criteria", "Risk Assessment"]:
            assert section in content, f"Missing section: {section}"

    def test_recon_markdown_embedded(self, basic_spec, tmp_dir):
        recon_md = "## Existing Solutions Recon\n| Prefect | DAG runner | NO | SKIP |"
        gen  = be.BuildCoveragePlanGenerator()
        path = gen.generate(basic_spec, tmp_dir, recon_md)
        content = path.read_text(encoding="utf-8")
        assert "Prefect" in content


# ---------------------------------------------------------------------------
# CLASS: TestToolAuditor
# ---------------------------------------------------------------------------

class TestToolAuditor:
    """Unit tests for Phase 2 tool audit."""

    def test_always_relevant_tools_get_USE(self, basic_spec, tmp_dir):
        auditor = be.ToolAuditor()
        with patch.object(auditor, "_get_live_tool_list", return_value=[]):
            _, entries = auditor.run(basic_spec, tmp_dir)
        use_names = {e.tool_name for e in entries if e.decision == "USE"}
        for tool in be.ToolAuditor._ALWAYS_RELEVANT:
            assert tool in use_names, f"Expected {tool} to be USE"

    def test_generates_audit_file(self, basic_spec, tmp_dir):
        auditor = be.ToolAuditor()
        with patch.object(auditor, "_get_live_tool_list", return_value=[]):
            path, _ = auditor.run(basic_spec, tmp_dir)
        assert path.exists()
        assert path.name == "BUILD_AUDIT.md"

    def test_audit_covers_all_static_tools(self, basic_spec, tmp_dir):
        auditor = be.ToolAuditor()
        with patch.object(auditor, "_get_live_tool_list", return_value=[]):
            _, entries = auditor.run(basic_spec, tmp_dir)
        # Dedup: tool names may appear in multiple categories (e.g., AgentHealth, AgentHeartbeat)
        # but the auditor deduplicates by tool name — so count unique tool names in registry
        unique_tools = {t for tools in be.TOOL_CATEGORIES.values() for t in tools}
        assert len(entries) >= len(unique_tools)

    def test_live_tool_added_to_new_category(self, basic_spec, tmp_dir):
        auditor = be.ToolAuditor()
        with patch.object(auditor, "_get_live_tool_list",
                          return_value=["BrandNewTool_XYZ"]):
            _, entries = auditor.run(basic_spec, tmp_dir)
        names = {e.tool_name for e in entries}
        assert "BrandNewTool_XYZ" in names

    def test_conditional_tool_use_when_keyword_matches(self, basic_spec, tmp_dir):
        spec = be.BuildSpec(project_name="BatchPipeline",
                            description="batch parallel concurrent execution")
        auditor = be.ToolAuditor()
        with patch.object(auditor, "_get_live_tool_list", return_value=[]):
            _, entries = auditor.run(spec, tmp_dir)
        batch_entry = next((e for e in entries if e.tool_name == "BatchRunner"), None)
        assert batch_entry is not None
        assert batch_entry.decision == "USE"

    def test_conditional_tool_skip_when_no_keyword(self, tmp_dir):
        spec = be.BuildSpec(project_name="SimpleTool",
                            description="a simple compliance checker")
        auditor = be.ToolAuditor()
        with patch.object(auditor, "_get_live_tool_list", return_value=[]):
            _, entries = auditor.run(spec, tmp_dir)
        batch_entry = next((e for e in entries if e.tool_name == "BatchRunner"), None)
        assert batch_entry is not None
        assert batch_entry.decision == "SKIP"

    def test_audit_file_contains_summary(self, basic_spec, tmp_dir):
        auditor = be.ToolAuditor()
        with patch.object(auditor, "_get_live_tool_list", return_value=[]):
            path, _ = auditor.run(basic_spec, tmp_dir)
        content = path.read_text(encoding="utf-8")
        assert "Audit Summary" in content
        assert "Total tools reviewed" in content


# ---------------------------------------------------------------------------
# CLASS: TestArchitectureDesigner
# ---------------------------------------------------------------------------

class TestArchitectureDesigner:
    """Unit tests for Phase 3 architecture."""

    def test_generates_file(self, basic_spec, tmp_dir):
        designer = be.ArchitectureDesigner()
        path = designer.generate(basic_spec, [], tmp_dir)
        assert path.exists()
        assert path.name == "ARCHITECTURE.md"

    def test_file_contains_required_sections(self, basic_spec, tmp_dir):
        designer = be.ArchitectureDesigner()
        path = designer.generate(basic_spec, [], tmp_dir)
        content = path.read_text(encoding="utf-8")
        for section in ["Core Components", "Data Model", "CLI Design",
                         "Error Handling Strategy", "Windows Compatibility"]:
            assert section in content, f"Missing section: {section}"

    def test_selected_tools_appear_in_integration_table(self, basic_spec, tmp_dir):
        entries = [
            be.ToolAuditEntry("SubAgentForge", "Agent", True, "dispatch commands", "USE"),
        ]
        designer = be.ArchitectureDesigner()
        path = designer.generate(basic_spec, entries, tmp_dir)
        content = path.read_text(encoding="utf-8")
        assert "SubAgentForge" in content


# ---------------------------------------------------------------------------
# CLASS: TestImplementationDispatcher
# ---------------------------------------------------------------------------

class TestImplementationDispatcher:
    """Unit tests for Phase 4 dispatch commands."""

    def test_generates_forge_commands(self, basic_spec, tmp_dir):
        dispatcher = be.ImplementationDispatcher()
        md = dispatcher.generate(basic_spec, tmp_dir / "ARCHITECTURE.md",
                                  tmp_dir / "BUILD_AUDIT.md")
        assert "forge forge" in md or "forge" in md.lower()
        assert "BUILD_AGENT" in md

    def test_output_contains_all_steps(self, basic_spec, tmp_dir):
        dispatcher = be.ImplementationDispatcher()
        md = dispatcher.generate(basic_spec, tmp_dir / "ARCHITECTURE.md",
                                  tmp_dir / "BUILD_AUDIT.md")
        assert "Step 4.1" in md
        assert "Step 4.2" in md
        assert "Step 4.3" in md

    def test_project_files_listed(self, basic_spec, tmp_dir):
        dispatcher = be.ImplementationDispatcher()
        md = dispatcher.generate(basic_spec, tmp_dir / "arch.md", tmp_dir / "audit.md")
        assert "README.md" in md
        assert "EXAMPLES.md" in md


# ---------------------------------------------------------------------------
# CLASS: TestTestingDispatcher
# ---------------------------------------------------------------------------

class TestTestingDispatcher:
    """Unit tests for Phase 5 testing dispatch."""

    def test_generates_bughuntengine_commands(self, basic_spec, tmp_dir):
        dispatcher = be.TestingDispatcher()
        md = dispatcher.generate(basic_spec, tmp_dir)
        assert "bughuntengine" in md.lower() or "BugHuntEngine" in md

    def test_minimum_requirements_listed(self, basic_spec, tmp_dir):
        dispatcher = be.TestingDispatcher()
        md = dispatcher.generate(basic_spec, tmp_dir)
        assert "10" in md    # unit tests minimum
        assert "MANDATORY" in md

    def test_pytest_command_included(self, basic_spec, tmp_dir):
        dispatcher = be.TestingDispatcher()
        md = dispatcher.generate(basic_spec, tmp_dir)
        assert "pytest" in md


# ---------------------------------------------------------------------------
# CLASS: TestQualityGateChecker
# ---------------------------------------------------------------------------

class TestQualityGateChecker:
    """Unit tests for Phase 7 quality gates."""

    def test_missing_main_file_fails_test_gate(self, tmp_dir):
        checker = be.QualityGateChecker()
        spec    = be.BuildSpec(project_name="MissingTool", target_dir=str(tmp_dir))
        result  = checker._check_test(tmp_dir, spec)
        assert result.status == "FAIL"
        assert "not found" in result.detail

    def test_missing_readme_fails_docs_gate(self, tmp_dir):
        checker = be.QualityGateChecker()
        result  = checker._check_docs(tmp_dir)
        assert result.status == "FAIL"
        assert "README" in result.detail

    def test_short_readme_fails_docs_gate(self, tmp_dir):
        readme = tmp_dir / "README.md"
        readme.write_text("# Short\nOnly a few lines.\n", encoding="utf-8")
        checker = be.QualityGateChecker()
        result  = checker._check_docs(tmp_dir)
        assert result.status == "FAIL"
        assert "400" in result.detail

    def test_adequate_readme_passes_docs_gate(self, tmp_dir):
        readme = tmp_dir / "README.md"
        content = "\n".join([
            "# FullTool - A Complete Tool",
            "",
            "## Installation",
            "pip install fulltool",
            "",
            "## Quick Start",
            "```python",
            "import fulltool",
            "```",
            "",
            "## Usage",
            "See examples below.",
            "",
            "## License",
            "MIT",
        ] + ["Detailed line " + str(i) for i in range(400)])
        readme.write_text(content, encoding="utf-8")
        checker = be.QualityGateChecker()
        result  = checker._check_docs(tmp_dir)
        assert result.status == "PASS"

    def test_missing_examples_fails_gate(self, tmp_dir):
        checker = be.QualityGateChecker()
        result  = checker._check_examples(tmp_dir)
        assert result.status == "FAIL"
        assert "EXAMPLES.md" in result.detail

    def test_few_examples_fails_gate(self, tmp_dir):
        examples = tmp_dir / "EXAMPLES.md"
        examples.write_text("# Examples\n```\nex 1\n```\n", encoding="utf-8")
        checker = be.QualityGateChecker()
        result  = checker._check_examples(tmp_dir)
        assert result.status == "FAIL"

    def test_ten_examples_passes_gate(self, tmp_dir):
        lines = ["# Examples\n"]
        for i in range(10):
            lines.append(f"### Example {i+1}\n```bash\ncommand {i}\n```\n")
        examples = tmp_dir / "EXAMPLES.md"
        examples.write_text("\n".join(lines), encoding="utf-8")
        checker = be.QualityGateChecker()
        result  = checker._check_examples(tmp_dir)
        assert result.status == "PASS"

    def test_missing_branding_fails_gate(self, tmp_dir):
        checker = be.QualityGateChecker()
        result  = checker._check_branding(tmp_dir)
        assert result.status == "FAIL"

    def test_branding_file_passes_gate(self, tmp_dir):
        branding_dir = tmp_dir / "branding"
        branding_dir.mkdir()
        (branding_dir / "BRANDING_PROMPTS.md").write_text(
            "# Branding\nPrompt: A professional tool icon...\n" * 5, encoding="utf-8"
        )
        checker = be.QualityGateChecker()
        result  = checker._check_branding(tmp_dir)
        assert result.status == "PASS"

    def test_insufficient_error_handling_fails_errors_gate(self, tmp_dir):
        spec = be.BuildSpec(project_name="MinimalTool", target_dir=str(tmp_dir))
        main_file = tmp_dir / "minimaltool.py"
        main_file.write_text("def main():\n    pass\n", encoding="utf-8")
        checker = be.QualityGateChecker()
        result  = checker._check_errors(tmp_dir, spec)
        assert result.status == "FAIL"

    def test_robust_error_handling_passes_errors_gate(self, tmp_dir):
        spec = be.BuildSpec(project_name="RobustTool", target_dir=str(tmp_dir))
        main_file = tmp_dir / "robusttool.py"
        main_file.write_text(
            """
def main():
    try:
        pass
    except ValueError:
        raise
    except FileNotFoundError as e:
        import sys
        print(e, file=sys.stderr)
""",
            encoding="utf-8",
        )
        checker = be.QualityGateChecker()
        result  = checker._check_errors(tmp_dir, spec)
        assert result.status == "PASS"


# ---------------------------------------------------------------------------
# CLASS: TestBuildReportGenerator
# ---------------------------------------------------------------------------

class TestBuildReportGenerator:
    """Unit tests for Phase 8 build report."""

    def _make_session(self, tmp_dir):
        spec = be.BuildSpec(project_name="ReportTool", target_dir=str(tmp_dir))
        session = be.BuildSession(str(uuid.uuid4()), spec, "ATLAS",
                                   be.ALL_PHASES, "COMPLETE")
        session.gate_results = [
            be.GateResult("TEST",     "PASS", "77 tests"),
            be.GateResult("DOCS",     "PASS", "443 lines"),
            be.GateResult("EXAMPLES", "PASS", "12 examples"),
            be.GateResult("ERRORS",   "PASS", "8 patterns"),
            be.GateResult("QUALITY",  "PASS", "clean code"),
            be.GateResult("BRANDING", "PASS", "branding file present"),
        ]
        return session

    def test_generates_build_report(self, tmp_dir):
        session = self._make_session(tmp_dir)
        gen = be.BuildReportGenerator()
        path = gen.generate(session, session.gate_results, [], tmp_dir,
                             datetime.now(timezone.utc))
        assert path.exists()
        assert path.name == "BUILD_REPORT.md"

    def test_report_contains_all_gates(self, tmp_dir):
        session = self._make_session(tmp_dir)
        gen = be.BuildReportGenerator()
        path = gen.generate(session, session.gate_results, [], tmp_dir,
                             datetime.now(timezone.utc))
        content = path.read_text(encoding="utf-8")
        for gate_name, _ in be.GATES:
            assert gate_name in content

    def test_report_shows_abl_and_abios(self, tmp_dir):
        session = self._make_session(tmp_dir)
        gen = be.BuildReportGenerator()
        path = gen.generate(session, session.gate_results, [], tmp_dir,
                             datetime.now(timezone.utc))
        content = path.read_text(encoding="utf-8")
        assert "ABL" in content
        assert "ABIOS" in content

    def test_failed_gates_show_fail_icon(self, tmp_dir):
        session = self._make_session(tmp_dir)
        session.gate_results[0] = be.GateResult("TEST", "FAIL", "tests missing")
        gen = be.BuildReportGenerator()
        path = gen.generate(session, session.gate_results, [], tmp_dir,
                             datetime.now(timezone.utc))
        content = path.read_text(encoding="utf-8")
        assert "❌" in content


# ---------------------------------------------------------------------------
# CLASS: TestDeploymentManager
# ---------------------------------------------------------------------------

class TestDeploymentManager:
    """Unit tests for Phase 9 deployment."""

    def _make_session(self, tmp_dir):
        spec = be.BuildSpec(project_name="DeployTool", target_dir=str(tmp_dir))
        return be.BuildSession(str(uuid.uuid4()), spec, "ATLAS", be.ALL_PHASES, "COMPLETE")

    def test_blocked_by_failed_gates(self, tmp_dir):
        session = self._make_session(tmp_dir)
        deployer = be.DeploymentManager()
        failed_gates = [be.GateResult("TEST", "FAIL", "test failed")]
        results = deployer.run(session, tmp_dir, failed_gates)
        assert len(results["errors"]) > 0
        assert "BLOCKED" in results["errors"][0]

    def test_synapse_post_skipped_when_dir_missing(self, tmp_dir, monkeypatch):
        monkeypatch.setattr(be, "SYNAPSE_DIR", tmp_dir / "nonexistent_synapse")
        session  = self._make_session(tmp_dir)
        deployer = be.DeploymentManager()
        gates    = [be.GateResult(g, "PASS", "ok") for g, _ in be.GATES]
        with patch.object(deployer, "_git_init_and_commit", return_value=True):
            results = deployer.run(session, tmp_dir, gates)
        assert results["synapse_posted"] is False

    def test_synapse_post_succeeds_when_dir_exists(self, tmp_dir, monkeypatch):
        synapse_dir = tmp_dir / "synapse"
        synapse_dir.mkdir()
        monkeypatch.setattr(be, "SYNAPSE_DIR", synapse_dir)
        monkeypatch.setattr(be, "PROJECT_MANIFEST", tmp_dir / "PROJECT_MANIFEST.md")
        (tmp_dir / "PROJECT_MANIFEST.md").write_text("# Manifest\n", encoding="utf-8")
        session  = self._make_session(tmp_dir)
        deployer = be.DeploymentManager()
        gates    = [be.GateResult(g, "PASS", "ok") for g, _ in be.GATES]
        with patch.object(deployer, "_git_init_and_commit", return_value=True):
            results = deployer.run(session, tmp_dir, gates)
        assert results["synapse_posted"] is True
        posted_files = list(synapse_dir.iterdir())
        assert len(posted_files) == 1
        payload = json.loads(posted_files[0].read_text(encoding="utf-8"))
        assert payload["tool_name"] == "DeployTool"


# ---------------------------------------------------------------------------
# CLASS: TestBuildPipelineIntegration
# ---------------------------------------------------------------------------

class TestBuildPipelineIntegration:
    """Integration tests for the full Build Pipeline."""

    def _make_pipeline_env(self, tmp_dir, monkeypatch):
        monkeypatch.setattr(be, "DB_PATH", tmp_dir / "test.db")
        monkeypatch.setattr(be, "DATA_DIR", tmp_dir)
        monkeypatch.setattr(be, "SYNAPSE_DIR", tmp_dir / "synapse")
        monkeypatch.setattr(be, "SESSION_LOGS_DIR", tmp_dir / "logs")
        (tmp_dir / "synapse").mkdir(exist_ok=True)
        (tmp_dir / "logs").mkdir(exist_ok=True)

    def test_dry_run_produces_coverage_plan(self, tmp_dir, monkeypatch):
        self._make_pipeline_env(tmp_dir, monkeypatch)
        spec = be.BuildSpec(project_name="DryRunTool", description="dry run test",
                            target_dir=str(tmp_dir))
        pipeline = be.BuildPipeline()
        with patch.object(pipeline.auditor, "_get_live_tool_list", return_value=[]):
            session = pipeline.run_build(spec, "ATLAS", tmp_dir, [], dry_run=True)

        assert (tmp_dir / "BUILD_COVERAGE_PLAN.md").exists()
        assert session.phase_done(be.PHASE_1_PLAN)

    def test_dry_run_produces_audit_file(self, tmp_dir, monkeypatch):
        self._make_pipeline_env(tmp_dir, monkeypatch)
        spec = be.BuildSpec(project_name="AuditTool", description="audit integration",
                            target_dir=str(tmp_dir))
        pipeline = be.BuildPipeline()
        with patch.object(pipeline.auditor, "_get_live_tool_list", return_value=[]):
            session = pipeline.run_build(spec, "ATLAS", tmp_dir, [], dry_run=True)

        assert (tmp_dir / "BUILD_AUDIT.md").exists()
        assert session.phase_done(be.PHASE_2_AUDIT)

    def test_dry_run_produces_architecture(self, tmp_dir, monkeypatch):
        self._make_pipeline_env(tmp_dir, monkeypatch)
        spec = be.BuildSpec(project_name="ArchTool", description="arch integration",
                            target_dir=str(tmp_dir))
        pipeline = be.BuildPipeline()
        with patch.object(pipeline.auditor, "_get_live_tool_list", return_value=[]):
            session = pipeline.run_build(spec, "ATLAS", tmp_dir, [], dry_run=True)

        assert (tmp_dir / "ARCHITECTURE.md").exists()
        assert session.phase_done(be.PHASE_3_ARCH)

    def test_dry_run_produces_dispatch_guide(self, tmp_dir, monkeypatch):
        self._make_pipeline_env(tmp_dir, monkeypatch)
        spec = be.BuildSpec(project_name="DispatchTool", description="dispatch integration",
                            target_dir=str(tmp_dir))
        pipeline = be.BuildPipeline()
        with patch.object(pipeline.auditor, "_get_live_tool_list", return_value=[]):
            session = pipeline.run_build(spec, "ATLAS", tmp_dir, [], dry_run=True)

        assert (tmp_dir / "BUILD_DISPATCH.md").exists()

    def test_dry_run_produces_build_report(self, tmp_dir, monkeypatch):
        self._make_pipeline_env(tmp_dir, monkeypatch)
        spec = be.BuildSpec(project_name="ReportTool2", description="report integration",
                            target_dir=str(tmp_dir))
        pipeline = be.BuildPipeline()
        with patch.object(pipeline.auditor, "_get_live_tool_list", return_value=[]):
            session = pipeline.run_build(spec, "ATLAS", tmp_dir, [], dry_run=True)

        assert (tmp_dir / "BUILD_REPORT.md").exists()
        assert session.phase_done(be.PHASE_8_REPORT)

    def test_phases_0_through_8_complete_in_dry_run(self, tmp_dir, monkeypatch):
        self._make_pipeline_env(tmp_dir, monkeypatch)
        spec = be.BuildSpec(project_name="FullDryTool", description="full dry run",
                            target_dir=str(tmp_dir))
        pipeline = be.BuildPipeline()
        with patch.object(pipeline.auditor, "_get_live_tool_list", return_value=[]):
            session = pipeline.run_build(spec, "ATLAS", tmp_dir,
                                          [be.PHASE_9_DEPLOY], dry_run=True)

        for phase_bit in [be.PHASE_0_RECON, be.PHASE_1_PLAN, be.PHASE_2_AUDIT,
                           be.PHASE_3_ARCH, be.PHASE_4_IMPL, be.PHASE_5_TEST,
                           be.PHASE_6_DOCS, be.PHASE_7_GATES, be.PHASE_8_REPORT]:
            assert session.phase_done(phase_bit), f"Phase {phase_bit} not completed"


# ---------------------------------------------------------------------------
# CLASS: TestDatabaseLayer
# ---------------------------------------------------------------------------

class TestDatabaseLayer:
    """Integration tests for SQLite persistence."""

    def test_db_init_creates_tables(self, tmp_dir, monkeypatch):
        monkeypatch.setattr(be, "DB_PATH", tmp_dir / "test.db")
        monkeypatch.setattr(be, "DATA_DIR", tmp_dir)
        conn = be._init_db()
        tables = {row[0] for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()}
        for tbl in ["build_sessions", "phase_results", "gate_results", "tool_audit_entries"]:
            assert tbl in tables
        conn.close()

    def test_save_and_load_session(self, tmp_dir, monkeypatch):
        monkeypatch.setattr(be, "DB_PATH", tmp_dir / "test.db")
        monkeypatch.setattr(be, "DATA_DIR", tmp_dir)
        spec    = be.BuildSpec(project_name="DBTestTool", target_dir=str(tmp_dir))
        session = be.BuildSession(str(uuid.uuid4()), spec, "ATLAS", 0, "CREATED")
        conn    = be._get_db()
        be._save_session(conn, session)
        loaded = be._load_session_db(conn, session.session_id)
        conn.close()
        assert loaded is not None
        assert loaded["project_name"] == "DBTestTool"

    def test_update_session_phases(self, tmp_dir, monkeypatch):
        monkeypatch.setattr(be, "DB_PATH", tmp_dir / "test.db")
        monkeypatch.setattr(be, "DATA_DIR", tmp_dir)
        spec    = be.BuildSpec(project_name="UpdateTool", target_dir=str(tmp_dir))
        session = be.BuildSession(str(uuid.uuid4()), spec, "ATLAS", 0, "CREATED")
        conn    = be._get_db()
        be._save_session(conn, session)
        session.phases_complete = be.PHASE_0_RECON | be.PHASE_1_PLAN
        session.status = "PARTIAL"
        be._update_session(conn, session)
        loaded = be._load_session_db(conn, session.session_id)
        conn.close()
        assert loaded["phases_complete"] == (be.PHASE_0_RECON | be.PHASE_1_PLAN)
        assert loaded["status"] == "PARTIAL"

    def test_nonexistent_session_returns_none(self, tmp_dir, monkeypatch):
        monkeypatch.setattr(be, "DB_PATH", tmp_dir / "test.db")
        monkeypatch.setattr(be, "DATA_DIR", tmp_dir)
        conn   = be._get_db()
        result = be._load_session_db(conn, "nonexistent-id-12345")
        conn.close()
        assert result is None


# ---------------------------------------------------------------------------
# CLASS: TestCLI
# ---------------------------------------------------------------------------

class TestCLI:
    """CLI command tests."""

    def test_parser_build_command(self):
        parser = be.build_parser()
        args = parser.parse_args(["build", "--project", "CLITool"])
        assert args.command == "build"
        assert args.project == "CLITool"

    def test_parser_audit_command(self):
        parser = be.build_parser()
        args = parser.parse_args(["audit", "--project-dir", "."])
        assert args.command == "audit"

    def test_parser_gates_command(self):
        parser = be.build_parser()
        args = parser.parse_args(["gates", "--project-dir", "."])
        assert args.command == "gates"

    def test_parser_list_command(self):
        parser = be.build_parser()
        args = parser.parse_args(["list", "--limit", "5"])
        assert args.command == "list"
        assert args.limit == 5

    def test_parser_status_command(self):
        parser = be.build_parser()
        args = parser.parse_args(["status", "--session", "abc123"])
        assert args.command == "status"
        assert args.session == "abc123"

    def test_version_flag(self, capsys):
        parser = be.build_parser()
        with pytest.raises(SystemExit):
            parser.parse_args(["--version"])
        out = capsys.readouterr().out
        assert "BuildEngine" in out or be.VERSION in out

    def test_no_command_returns_0(self, monkeypatch, capsys):
        monkeypatch.setattr(sys, "argv", ["buildengine"])
        ret = be.main()
        assert ret == 0

    def test_cmd_gates_exit_1_on_empty_dir(self, tmp_dir, capsys):
        parser = be.build_parser()
        args = parser.parse_args(["gates", "--project-dir", str(tmp_dir), "--project", "Empty"])
        ret = be.cmd_gates(args)
        assert ret == 1    # gates fail on empty dir

    def test_cmd_list_empty_db(self, tmp_dir, monkeypatch, capsys):
        monkeypatch.setattr(be, "DB_PATH", tmp_dir / "test.db")
        monkeypatch.setattr(be, "DATA_DIR", tmp_dir)
        parser = be.build_parser()
        args   = parser.parse_args(["list"])
        ret    = be.cmd_list(args)
        assert ret == 0


# ---------------------------------------------------------------------------
# CLASS: TestEdgeCases
# ---------------------------------------------------------------------------

class TestEdgeCases:
    """Edge case and robustness tests."""

    def test_build_spec_empty_description(self):
        spec = be.BuildSpec(project_name="NoDesc")
        assert spec.description == ""

    def test_phase_bitmask_all_phases_complete(self):
        spec    = be.BuildSpec(project_name="BitmaskTest")
        session = be.BuildSession("sess1", spec, "ATLAS", be.ALL_PHASES, "COMPLETE")
        assert session.all_phases_done()

    def test_phase_bitmask_partial(self):
        spec    = be.BuildSpec(project_name="PartialTest")
        session = be.BuildSession("sess2", spec, "ATLAS", be.PHASE_0_RECON | be.PHASE_1_PLAN, "PARTIAL")
        assert not session.all_phases_done()

    def test_gates_passed_true_when_all_pass(self):
        spec    = be.BuildSpec(project_name="GatesTest")
        session = be.BuildSession("sess3", spec)
        session.gate_results = [be.GateResult(g, "PASS") for g, _ in be.GATES]
        assert session.gates_passed()

    def test_gates_passed_false_when_any_fail(self):
        spec    = be.BuildSpec(project_name="GatesFailTest")
        session = be.BuildSession("sess4", spec)
        session.gate_results = [
            be.GateResult("TEST", "FAIL"),
            *[be.GateResult(g, "PASS") for g, _ in be.GATES[1:]]
        ]
        assert not session.gates_passed()

    def test_tool_audit_entry_defaults(self):
        entry = be.ToolAuditEntry("TestTool", "Testing")
        assert entry.can_help is False
        assert entry.decision == "SKIP"

    def test_gate_result_defaults(self):
        gate = be.GateResult("TEST")
        assert gate.status == "PENDING"
        assert gate.detail == ""
        assert gate.checked_at != ""

    def test_quality_gate_small_file_fails(self, tmp_dir):
        spec     = be.BuildSpec(project_name="SmallTool")
        main_file = tmp_dir / "smalltool.py"
        main_file.write_text("x = 1\n", encoding="utf-8")
        checker  = be.QualityGateChecker()
        result   = checker._check_quality(tmp_dir, spec)
        assert result.status == "FAIL"

    def test_build_spec_from_json_missing_name_uses_project_name(self, tmp_dir):
        data = {"project_name": "FallbackName", "description": "test"}
        spec_file = tmp_dir / "spec.json"
        spec_file.write_text(json.dumps(data), encoding="utf-8")
        spec = be.BuildSpec.from_json(str(spec_file))
        assert spec.project_name == "FallbackName"

    def test_all_phase_names_defined(self):
        for phase_bit in [
            be.PHASE_0_RECON, be.PHASE_1_PLAN, be.PHASE_2_AUDIT, be.PHASE_3_ARCH,
            be.PHASE_4_IMPL, be.PHASE_5_TEST, be.PHASE_6_DOCS, be.PHASE_7_GATES,
            be.PHASE_8_REPORT, be.PHASE_9_DEPLOY,
        ]:
            assert phase_bit in be.PHASE_NAMES

    def test_synapse_post_compliance_skipped_gracefully_when_no_dir(self, tmp_dir, monkeypatch):
        monkeypatch.setattr(be, "SYNAPSE_DIR", tmp_dir / "missing_synapse")
        spec    = be.BuildSpec(project_name="NoSynapseTool")
        session = be.BuildSession(str(uuid.uuid4()), spec, "ATLAS", 0, "CREATED")
        # Should not raise
        be._post_synapse_compliance(session, tmp_dir)
