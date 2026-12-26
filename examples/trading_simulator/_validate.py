from __future__ import annotations

import app


def main() -> None:
    assert hasattr(app, "demo"), "app.py must define a Gradio Blocks object named demo"
    assert app.demo is not None, "demo must be instantiated"
    print("Validation passed: app.demo imported and instantiated successfully.")


if __name__ == "__main__":
    main()
