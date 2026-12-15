"""Entry point. Locally: `python app.py`. On Databricks Apps this is run via app.yaml."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from cyberdash.app_factory import create_app  # noqa: E402

app = create_app()
server = app.server  # for gunicorn: `gunicorn app:server`

if __name__ == "__main__":
    # Databricks Apps provides the port via DATABRICKS_APP_PORT.
    port = int(os.environ.get("DATABRICKS_APP_PORT", os.environ.get("PORT", 8050)))
    debug = os.environ.get("DASH_DEBUG", "").lower() in {"1", "true"}
    app.run(host="0.0.0.0", port=port, debug=debug)
