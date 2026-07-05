import os
import uuid
import json
from pathlib import Path
from typing import Dict, Any, List
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from scripthost.analyzer import analyze_script
from scripthost.runner import execute_function, TempFileMapper, is_returned_file

# Global cache for returned files to support download endpoints
output_file_cache: Dict[str, Path] = {}

def create_app(script_path: str) -> FastAPI:
    app = FastAPI(
        title="ScriptHost Server",
        description="Dynamic web backend for running Python scripts.",
        version="0.1.0"
    )
    
    # Enable CORS for local testing
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Resolve script path
    resolved_path = Path(script_path).resolve()
    if not resolved_path.exists():
        raise FileNotFoundError(f"Script file not found: {script_path}")
        
    # Analyze the script
    metadata = analyze_script(str(resolved_path))
    
    # Import the target module
    from scripthost.analyzer import load_module_from_path
    module = load_module_from_path(str(resolved_path))
    
    @app.get("/api/schema")
    def get_schema():
        """Returns the analyzed function signatures of the target script."""
        return {
            "script_name": resolved_path.name,
            "functions": metadata
        }
        
    @app.post("/api/run/{func_name}")
    async def run_function(func_name: str, request: Request):
        """Runs a function dynamically based on metadata rules."""
        if not hasattr(module, func_name):
            raise HTTPException(status_code=404, detail=f"Function '{func_name}' not found in script.")
            
        func = getattr(module, func_name)
        func_meta = next((f for f in metadata if f["name"] == func_name), None)
        if not func_meta:
            raise HTTPException(status_code=404, detail=f"Metadata for function '{func_name}' not found.")
            
        args = {}
        temp_mapper = TempFileMapper()
        
        try:
            content_type = request.headers.get("content-type", "")
            if "multipart/form-data" in content_type:
                form_data = await request.form()
                for param in func_meta["parameters"]:
                    name = param["name"]
                    param_type = param["type"]
                    
                    if name in form_data:
                        val = form_data[name]
                        if param_type == "file":
                            if isinstance(val, UploadFile) and val.filename:
                                bytes_content = await val.read()
                                args[name] = temp_mapper.map_file(bytes_content, val.filename)
                            else:
                                args[name] = None
                        elif param_type == "bool":
                            # Standard boolean parsing from form checkboxes/strings
                            args[name] = str(val).lower() in ("true", "1", "yes", "on", "checked")
                        elif param_type == "int":
                            args[name] = int(val) if val != "" else param["default"]
                        elif param_type == "float":
                            args[name] = float(val) if val != "" else param["default"]
                        elif param_type in ("list", "dict"):
                            args[name] = json.loads(val) if val != "" else param["default"]
                        else:
                            args[name] = val
                    else:
                        if param["required"]:
                            raise HTTPException(status_code=400, detail=f"Missing required parameter: {name}")
                        else:
                            args[name] = param["default"]
            else:
                # Expect JSON body for pure data
                body = await request.json() if request.method == "POST" else {}
                for param in func_meta["parameters"]:
                    name = param["name"]
                    param_type = param["type"]
                    
                    if name in body:
                        val = body[name]
                        if param_type == "file":
                            # Support local file path string if sent in JSON
                            args[name] = Path(val) if val else None
                        elif param_type == "int" and val is not None:
                            args[name] = int(val)
                        elif param_type == "float" and val is not None:
                            args[name] = float(val)
                        else:
                            args[name] = val
                    else:
                        if param["required"]:
                            raise HTTPException(status_code=400, detail=f"Missing required parameter: {name}")
                        else:
                            args[name] = param["default"]
                            
            # Run the function
            result, logs, duration, is_error = execute_function(func, args)
            
        except Exception as e:
            return JSONResponse(status_code=400, content={
                "success": False,
                "error": f"Failed to parse arguments: {str(e)}",
                "logs": "",
                "duration": 0
            })
        finally:
            # Temp files used as inputs are cleared immediately after execution
            temp_mapper.cleanup()
            
        if is_error:
            return JSONResponse(status_code=500, content={
                "success": False,
                "error": str(result),
                "logs": logs,
                "duration": duration
            })
            
        # Format the return value
        response_result = result
        if is_returned_file(result):
            file_path = Path(result).resolve()
            token = str(uuid.uuid4())
            output_file_cache[token] = file_path
            
            response_result = {
                "type": "file",
                "url": f"/api/download/{token}",
                "name": file_path.name,
                "is_image": file_path.suffix.lower() in [".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"]
            }
        elif isinstance(result, (Path, uuid.UUID)):
            response_result = str(result)
            
        return {
            "success": True,
            "result": response_result,
            "logs": logs,
            "duration": duration
        }
        
    @app.get("/api/download/{token}")
    def download_file(token: str):
        """Serves files returned by functions."""
        if token not in output_file_cache:
            raise HTTPException(status_code=404, detail="File token expired or invalid.")
        path = output_file_cache[token]
        if not path.exists():
            raise HTTPException(status_code=404, detail="File does not exist on disk.")
        return FileResponse(path, filename=path.name)
        
    @app.post("/api/slack/events")
    async def slack_webhook(request: Request):
        """Slack Slash Command event webhook."""
        # Slack command requests are application/x-www-form-urlencoded
        form_data = await request.form()
        command = form_data.get("command", "")
        text = form_data.get("text", "").strip()
        
        if not text:
            # Send list of functions
            func_list = ", ".join([f"`{f['name']}`" for f in metadata])
            return {
                "response_type": "ephemeral",
                "text": f"⚡ *ScriptHost Slack Bot* ⚡\nAvailable functions: {func_list}\nUse `/scripthost <function_name> arg1=val1 arg2=val2`"
            }
            
        # Parse text into function name and args
        parts = text.split()
        func_name = parts[0]
        
        # Match function
        if not hasattr(module, func_name):
            return {
                "response_type": "ephemeral",
                "text": f"❌ Function `{func_name}` not found in this script."
            }
            
        func = getattr(module, func_name)
        func_meta = next((f for f in metadata if f["name"] == func_name), None)
        if not func_meta:
            return {
                "response_type": "ephemeral",
                "text": f"❌ Function `{func_name}` has no metadata."
            }
            
        # Parse inputs like key=value
        args = {}
        for arg_str in parts[1:]:
            if "=" in arg_str:
                k, v = arg_str.split("=", 1)
                args[k.strip()] = v.strip()
                
        # Fill missing values with defaults if possible
        run_args = {}
        for param in func_meta["parameters"]:
            name = param["name"]
            param_type = param["type"]
            
            if name in args:
                val = args[name]
                try:
                    if param_type == "int":
                        run_args[name] = int(val)
                    elif param_type == "float":
                        run_args[name] = float(val)
                    elif param_type == "bool":
                        run_args[name] = val.lower() in ("true", "1", "yes", "on")
                    else:
                        run_args[name] = val
                except ValueError:
                    return {
                        "response_type": "ephemeral",
                        "text": f"❌ Invalid type for parameter `{name}` (expected {param_type})."
                    }
            else:
                if param["required"]:
                    return {
                        "response_type": "ephemeral",
                        "text": f"❌ Missing required parameter: `{name}`"
                    }
                else:
                    run_args[name] = param["default"]
                    
        # Run function
        result, logs, duration, is_error = execute_function(func, run_args)
        
        status_emoji = "❌" if is_error else "✅"
        status_text = "Error" if is_error else "Success"
        
        response_blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"⚡ ScriptHost execution: {func_name}",
                    "emoji": True
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*Status:* {status_emoji} {status_text}\n*Duration:* {duration:.3f} seconds"
                }
            }
        ]
        
        if logs:
            response_blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*Console Logs:*\n```\n{logs[:1000]}\n```"
                }
            })
            
        # Format result block
        if is_returned_file(result):
            # Slack cannot directly access files on localhost, so we report the name
            result_str = f"📁 [File Output] {Path(result).name}"
        else:
            result_str = str(result)
            
        response_blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*Result Output:*\n```\n{result_str[:1000]}\n```"
            }
        })
        
        return {
            "response_type": "in_channel",
            "blocks": response_blocks
        }
        
    # Serve index.html and assets dynamically
    # Check if the static files exist, otherwise mount can throw an error
    static_dir = Path(__file__).parent / "static"
    if static_dir.exists():
        app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")
        
    return app
