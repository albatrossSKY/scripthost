from scripthost.runner import execute_function, TempFileMapper, is_returned_file
from pathlib import Path

def test_execute_function_success():
    def dummy_func(x: int, y: int = 5):
        print(f"Adding {x} + {y}")
        return x + y
        
    res, logs, duration, is_error = execute_function(dummy_func, {"x": 10})
    assert res == 15
    assert "Adding 10 + 5" in logs
    assert duration >= 0
    assert is_error is False

def test_execute_function_exception():
    def failing_func():
        print("Starting task...")
        raise RuntimeError("Severe execution crash!")
        
    res, logs, duration, is_error = execute_function(failing_func, {})
    assert "Severe execution crash!" in res
    assert "RuntimeError" in logs
    assert "Starting task..." in logs
    assert is_error is True

def test_temp_file_mapper():
    mapper = TempFileMapper()
    temp_path = mapper.map_file(b"sample file bytes", "dummy_document.pdf")
    
    assert temp_path.exists()
    assert temp_path.suffix == ".pdf"
    assert temp_path.read_bytes() == b"sample file bytes"
    
    mapper.cleanup()
    assert not temp_path.exists()

def test_is_returned_file(tmp_path):
    assert is_returned_file(tmp_path) is False
    
    # Create file
    test_file = tmp_path / "output.txt"
    test_file.write_text("success")
    
    assert is_returned_file(test_file) is True
    assert is_returned_file(str(test_file)) is True
    assert is_returned_file("nonexistent_file_path_12345.txt") is False
