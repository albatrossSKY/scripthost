from fastapi.testclient import TestClient
from pathlib import Path
from scripthost.server import create_app

def test_server_routes():
    # Load basic math script
    examples_dir = Path(__file__).parent.parent / "examples"
    math_script = examples_dir / "basic_math.py"
    
    app = create_app(str(math_script))
    client = TestClient(app)
    
    # Test GET /api/schema
    res = client.get("/api/schema")
    assert res.status_code == 200
    schema = res.json()
    assert schema["script_name"] == "basic_math.py"
    assert len(schema["functions"]) >= 3
    
    # Test POST /api/run/{func_name} (JSON body)
    run_res = client.post("/api/run/add_numbers", json={"a": 12, "b": 28})
    assert run_res.status_code == 200
    run_data = run_res.json()
    assert run_data["success"] is True
    assert run_data["result"] == 40
    assert "Adding numbers: 12 and 28" in run_data["logs"]
    
    # Test POST /api/run/{func_name} (Missing parameter)
    run_res = client.post("/api/run/add_numbers", json={})
    assert run_res.status_code == 400
    run_data = run_res.json()
    assert run_data["success"] is False
    assert "Missing required parameter" in run_data["error"]
    
    # Test POST /api/slack/events command parse
    slack_res = client.post("/api/slack/events", data={
        "command": "/scripthost",
        "text": "calculate_power base=3 exponent=4"
    })
    assert slack_res.status_code == 200
    slack_data = slack_res.json()
    assert slack_data["response_type"] == "in_channel"
    
    # Find result blocks
    blocks_text = [b["text"]["text"] for b in slack_data["blocks"] if "text" in b]
    assert any("81" in text for text in blocks_text)
