import socket
import subprocess
import sys
import time
from urllib.request import urlopen


def main():
    with socket.socket() as candidate:
        candidate.bind(("127.0.0.1", 0))
        port = candidate.getsockname()[1]
    command = [sys.executable, "-m", "debugpy", "--listen", "127.0.0.1:0", "-m", "streamlit", "run", "app.py", "--server.headless", "true", "--server.address", "127.0.0.1", "--server.port", str(port)]
    process = subprocess.Popen(command)
    url = f"http://127.0.0.1:{port}"
    try:
        for _ in range(60):
            if process.poll() is not None:
                raise RuntimeError(f"Launcher exited with {process.returncode}")
            try:
                with urlopen(url + "/_stcore/health", timeout=1) as response:
                    if response.read() != b"ok":
                        raise RuntimeError("Unexpected health response")
                with urlopen(url, timeout=1) as response:
                    if response.status != 200 or b"streamlit" not in response.read().lower():
                        raise RuntimeError("Unexpected app document")
                print(f"VERIFIED_URL={url}", flush=True)
                break
            except OSError:
                time.sleep(0.5)
        else:
            raise TimeoutError("Streamlit did not become ready")
        input("Press Enter to stop the verified server.\n")
    finally:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
        print("Launcher process stopped", flush=True)


if __name__ == "__main__":
    main()
