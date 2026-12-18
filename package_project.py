import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "dist" / "epam-module5-weather-news.zip"
FILES = [
    "app.py", "requirements.txt", "README.md", "video_link.txt", ".gitignore", ".dockerignore",
    ".verdentc.json", "Dockerfile", "package_project.py", "live_workflow.py",
    ".vscode/launch.json", ".vscode/settings.json", ".vscode/extensions.json",
    "agents/__init__.py", "agents/router.py", "agents/orchestrator.py", "agents/weather.py", "agents/news.py",
    "mcp_config/__init__.py", "mcp_config/client.py", "mcp_config/weather_server.py", "mcp_config/news_server.py",
    "tests/test_router.py", "tests/test_orchestration.py", "tests/test_ui.py", "tests/live_mcp.py",
    "tests/serve_smoke.py", "tests/validate_project.py",
]


def main():
    OUTPUT.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(OUTPUT, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in FILES:
            archive.write(ROOT / name, name)
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    main()
