import os
import subprocess
from pathlib import Path


plugin = Path(os.environ["VERDENT_SITES_PLUGIN_ROOT"].strip('"'))
script = plugin / "scripts" / "validate-project.mjs"
raise SystemExit(subprocess.call(["node", str(script), "."]))
