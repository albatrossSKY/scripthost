import io
import sys
import time
import contextlib
import traceback
import tempfile
import shutil
from pathlib import Path
from typing import Callable, Dict, Any, Tuple, List

class TempFileMapper:
    """Manages temporary files created during file uploads for argument mapping."""
    def __init__(self):
        self.temp_files: List[Path] = []
        
    def map_file(self, file_bytes: bytes, filename: str) -> Path:
        suffix = Path(filename).suffix
        # Create temp file with the same suffix to preserve format compatibility
        temp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
        temp.write(file_bytes)
        temp.close()
        path = Path(temp.name)
        self.temp_files.append(path)
        return path
        
    def cleanup(self):
        for path in self.temp_files:
            try:
                if path.exists():
                    path.unlink()
            except Exception as e:
                # Log or ignore cleanup errors to avoid crashing execution completion
                print(f"Error cleaning up temp file {path}: {e}", file=sys.stderr)

def execute_function(func: Callable, args: Dict[str, Any]) -> Tuple[Any, str, float, bool]:
    """
    Executes a python callable with the provided args.
    Intercepts stdout and stderr and returns execution logs, time, and errors.
    """
    stdout_buf = io.StringIO()
    stderr_buf = io.StringIO()
    
    start_time = time.perf_counter()
    is_error = False
    result = None
    
    # Capture all stdout and stderr during execution
    with contextlib.redirect_stdout(stdout_buf), contextlib.redirect_stderr(stderr_buf):
        try:
            result = func(**args)
        except Exception as e:
            is_error = True
            # Write traceback to our stderr buffer
            traceback.print_exc(file=sys.stderr)
            result = str(e)
            
    end_time = time.perf_counter()
    duration = end_time - start_time
    
    logs = stdout_buf.getvalue() + stderr_buf.getvalue()
    return result, logs, duration, is_error

def is_returned_file(result: Any) -> bool:
    """Helper to detect if the return value of a function points to a valid file on disk."""
    if isinstance(result, Path):
        return result.is_file()
    if isinstance(result, str):
        try:
            # Avoid long strings being checked as paths
            if len(result) < 1000:
                p = Path(result)
                # Ensure it's absolute or exists in the execution path
                return p.is_file()
        except Exception:
            return False
    return False
