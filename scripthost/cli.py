import sys
import argparse
import socket
import webbrowser
import threading
import time
from pathlib import Path

def is_port_in_use(port: int, host: str = "127.0.0.1") -> bool:
    """Checks if a local TCP port is already bound."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex((host, port)) == 0

def find_available_port(start_port: int, host: str = "127.0.0.1") -> int:
    """Finds the first available TCP port starting from start_port."""
    port = start_port
    while is_port_in_use(port, host):
        port += 1
    return port

def main():
    parser = argparse.ArgumentParser(
        description="ScriptHost: Instant Web API, UI, and Chatbots from a Single Python Script."
    )
    parser.add_argument(
        "script",
        help="Path to the target Python script."
    )
    parser.add_argument(
        "-p", "--port",
        type=int,
        default=8000,
        help="Port to run the server on (default: 8000). Will auto-increment if in use."
    )
    parser.add_argument(
        "-H", "--host",
        default="127.0.0.1",
        help="Host address to bind to (default: 127.0.0.1)."
    )
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Do not automatically open the web browser."
    )

    args = parser.parse_args()
    
    script_path = Path(args.script).resolve()
    if not script_path.exists():
        print(f"Error: Script file '{args.script}' does not exist.", file=sys.stderr)
        sys.exit(1)
        
    if script_path.suffix != ".py":
        print(f"Error: Script file '{args.script}' must be a python (.py) file.", file=sys.stderr)
        sys.exit(1)

    # Automatically find an available port to guarantee seamless startup
    port = args.port
    if is_port_in_use(port, args.host):
        print(f"Warning: Port {port} is in use. Searching for an available port...")
        port = find_available_port(port, args.host)
        
    url = f"http://{args.host}:{port}"
    
    # Print a premium, developer-friendly ASCII splash
    print("=" * 60)
    print(f" [ScriptHost] v0.1.0 running on {url}")
    print("=" * 60)
    print(f" * Script target : {script_path.name}")
    print(f" * Web Interface : {url}/")
    print(f" * Swagger API   : {url}/docs")
    print(f" * Slack Webhook : {url}/api/slack/events")
    print("=" * 60)
    print("Starting server... Press Ctrl+C to terminate.")

    # Lazy-load server imports to make CLI parser start up instantly
    import uvicorn
    from scripthost.server import create_app

    try:
        app = create_app(str(script_path))
    except Exception as e:
        print(f"Error: Failed to load target script: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

    # Open the browser in a parallel thread after a slight delay
    if not args.no_browser:
        def launch_browser():
            time.sleep(0.8)
            try:
                webbrowser.open(url)
            except Exception as e:
                print(f"Warning: Failed to launch browser: {e}", file=sys.stderr)
        
        browser_thread = threading.Thread(target=launch_browser, daemon=True)
        browser_thread.start()

    # Launch uvicorn
    try:
        uvicorn.run(app, host=args.host, port=port, log_level="warning")
    except KeyboardInterrupt:
        print("\nScriptHost stopped.")
        sys.exit(0)

if __name__ == "__main__":
    main()
