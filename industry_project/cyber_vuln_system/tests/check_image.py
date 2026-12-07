"""Verify the built image's runtime user and packaging boundaries."""

import os
from pathlib import Path


def main():
    root = Path("/app")
    if os.geteuid() == 0:
        raise SystemExit("The image runs as root.")

    excluded_patterns = ("**/.env*", "*.db*", "*.log", "**/__pycache__", "tests")
    for pattern in excluded_patterns:
        included = list(root.glob(pattern))
        if included:
            raise SystemExit(f"Unexpected files in the image: {included}")

    for directory in ("reports", "sample_code"):
        path = root / directory
        if not path.is_dir() or any(path.iterdir()):
            raise SystemExit(f"Expected an empty runtime directory: {path}")

    print("Image runs as non-root and excludes local secrets and runtime data.")


if __name__ == "__main__":
    main()
