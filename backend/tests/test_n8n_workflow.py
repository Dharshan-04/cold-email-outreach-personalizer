import json
from pathlib import Path


def test_error_workflow_has_trigger_and_safe_summary():
    path = Path(__file__).resolve().parents[2] / "automation/n8n/error-workflow.json"
    workflow = json.loads(path.read_text(encoding="utf-8"))
    assert workflow["nodes"][0]["type"] == "n8n-nodes-base.errorTrigger"
    code = workflow["nodes"][1]["parameters"]["jsCode"]
    assert "execution_id" in code and "workflow_id" in code
    assert "execution.error" not in code
