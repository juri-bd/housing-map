import subprocess
import webbrowser
import time

print("Exporting municipalities...")
subprocess.run(
    ["python", "-m", "scripts.export_municipalities"],
    check=True
)

print("Starting web server...")

server = subprocess.Popen(
    ["python", "-m", "http.server", "8000"],
    cwd="frontend"
)

time.sleep(2)

webbrowser.open("http://localhost:8000")

print("Housing Map running on http://localhost:8000")

try:
    server.wait()
except KeyboardInterrupt:
    server.kill()