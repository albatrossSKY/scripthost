from pathlib import Path
from scripthost.analyzer import analyze_script, parse_docstring, parse_type

def test_parse_docstring():
    doc = """
    This is a description.
    
    Args:
        a: Argument A.
        b: Argument B.
    """
    desc, params = parse_docstring(doc)
    assert desc == "This is a description."
    assert params["a"] == "Argument A."
    assert params["b"] == "Argument B."

def test_parse_docstring_sphinx():
    doc = """
    Another docstring.
    :param a: Argument A.
    :param b: Argument B.
    """
    desc, params = parse_docstring(doc)
    assert desc == "Another docstring."
    assert params["a"] == "Argument A."
    assert params["b"] == "Argument B."

def test_analyze_script():
    # Target path relative to tests directory
    examples_dir = Path(__file__).parent.parent / "examples"
    math_script = examples_dir / "basic_math.py"
    
    metadata = analyze_script(str(math_script))
    assert len(metadata) >= 3
    
    # Inspect add_numbers
    add_meta = next((f for f in metadata if f["name"] == "add_numbers"), None)
    assert add_meta is not None
    assert add_meta["description"] == "Adds two integers together."
    
    # Assert parameters
    params = add_meta["parameters"]
    assert len(params) == 2
    
    assert params[0]["name"] == "a"
    assert params[0]["type"] == "int"
    assert params[0]["required"] is True
    
    assert params[1]["name"] == "b"
    assert params[1]["type"] == "int"
    assert params[1]["required"] is False
    assert params[1]["default"] == 10
