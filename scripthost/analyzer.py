import sys
import os
import importlib.util
from pathlib import Path
import inspect
from typing import get_type_hints, Literal, Union, get_args, get_origin, Dict, Any, List, Tuple

def load_module_from_path(script_path: str):
    """Dynamically imports a Python script from its filepath."""
    path = Path(script_path).resolve()
    if not path.exists():
        raise FileNotFoundError(f"Script file not found: {script_path}")
    
    # Add script parent folder to path to make local imports work
    parent_dir = str(path.parent)
    if parent_dir not in sys.path:
        sys.path.insert(0, parent_dir)
        
    module_name = path.stem
    spec = importlib.util.spec_from_file_location(module_name, str(path))
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load spec for {script_path}")
        
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module

def is_file_type(annotation: Any, param_name: str) -> bool:
    """Detects if a parameter or return type represents a file/path."""
    if annotation is None:
        return False
    
    # Standard string annotation comparison
    annot_str = str(annotation).lower()
    if "path" in annot_str or "binaryio" in annot_str or "io" in annot_str:
        return True
        
    # Check if name resembles a file parameter
    name_lower = param_name.lower()
    if any(suffix in name_lower for suffix in ["file", "img", "image", "photo", "pic"]):
        return True
        
    return False

def parse_type(annotation: Any, param_name: str) -> Tuple[str, List[Any]]:
    """Maps python annotations to frontend-friendly widget types."""
    if is_file_type(annotation, param_name):
        return "file", []
        
    # Handle Literals
    origin = get_origin(annotation)
    if origin is Literal:
        return "select", list(get_args(annotation))
        
    # Handle Optional/Union types
    if origin is Union:
        args = get_args(annotation)
        # Filter out NoneType (from Optional)
        non_none_args = [arg for arg in args if arg is not type(None)]
        if len(non_none_args) == 1:
            return parse_type(non_none_args[0], param_name)
        elif non_none_args:
            annotation = non_none_args[0]
            
    # Basic standard mappings
    if annotation is int:
        return "int", []
    elif annotation is float:
        return "float", []
    elif annotation is bool:
        return "bool", []
    elif annotation is str:
        return "str", []
    elif annotation is list:
        return "list", []
    elif annotation is dict:
        return "dict", []
        
    # Fallback to string representations (useful for from __future__ import annotations)
    annot_str = str(annotation)
    if annot_str == "int":
        return "int", []
    elif annot_str == "float":
        return "float", []
    elif annot_str == "bool":
        return "bool", []
    elif annot_str == "str":
        return "str", []
    elif annot_str == "list":
        return "list", []
    elif annot_str == "dict":
        return "dict", []
        
    return "str", []

def parse_docstring(docstring: str) -> Tuple[str, Dict[str, str]]:
    """Lightweight, self-contained parser for Google/Sphinx style docstrings."""
    if not docstring:
        return "", {}
        
    lines = [line.strip() for line in docstring.strip().split("\n")]
    description_lines = []
    param_descriptions = {}
    
    in_args_section = False
    
    for line in lines:
        if not line:
            continue
            
        # Sphinx format: :param name: description
        if line.startswith(":param "):
            parts = line[7:].split(":", 1)
            if len(parts) == 2:
                p_name = parts[0].strip()
                p_desc = parts[1].strip()
                param_descriptions[p_name] = p_desc
            continue
        elif line.startswith(":return:"):
            continue
            
        # Google/NumPy section headers
        if line.lower() in ("args:", "parameters:", "params:"):
            in_args_section = True
            continue
        elif line.lower() in ("returns:", "raises:", "yields:"):
            in_args_section = False
            continue
            
        if in_args_section:
            if ":" in line:
                name_part, desc_part = line.split(":", 1)
                p_name = name_part.split("(")[0].strip()
                p_desc = desc_part.strip()
                param_descriptions[p_name] = p_desc
            continue
            
        description_lines.append(line)
        
    description = " ".join(description_lines).strip()
    return description, param_descriptions

def inspect_function(func) -> Dict[str, Any]:
    """Extracts metadata from a function callable."""
    name = func.__name__
    doc = func.__doc__ or ""
    description, param_descriptions = parse_docstring(doc)
    
    sig = inspect.signature(func)
    try:
        type_hints = get_type_hints(func)
    except Exception:
        type_hints = {}
        
    parameters = []
    for param_name, param in sig.parameters.items():
        if param.kind in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD):
            continue
            
        annotation = type_hints.get(param_name, param.annotation)
        default = param.default
        if default is inspect.Parameter.empty:
            default = None
            required = True
        else:
            required = False
            
        param_type, options = parse_type(annotation, param_name)
        
        # Format the default value nicely for serialization
        serializable_default = default
        if default is not None and not isinstance(default, (int, float, str, bool, list, dict)):
            serializable_default = str(default)
            
        parameters.append({
            "name": param_name,
            "type": param_type,
            "required": required,
            "default": serializable_default,
            "description": param_descriptions.get(param_name, ""),
            "options": options,
        })
        
    return_annotation = type_hints.get("return", sig.return_annotation)
    return_type = "file" if is_file_type(return_annotation, "return") else "any"
    
    return {
        "name": name,
        "description": description,
        "parameters": parameters,
        "return_type": return_type,
    }

def analyze_script(script_path: str) -> List[Dict[str, Any]]:
    """Analyzes a Python script, returning metadata for all valid public functions."""
    module = load_module_from_path(script_path)
    functions_metadata = []
    
    for attr_name in dir(module):
        if attr_name.startswith("_"):
            continue
            
        attr = getattr(module, attr_name)
        if inspect.isfunction(attr):
            # Ensure it is defined in the script, not imported
            # Allow fallback if getmodule fails or returns None
            func_module = inspect.getmodule(attr)
            if func_module is not None and func_module.__name__ != module.__name__:
                continue
                
            functions_metadata.append(inspect_function(attr))
            
    return functions_metadata
