#!/usr/bin/env python3
"""Check stmproject/stm binaries branch for new releases and update PKGBUILD."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

GITLAB_PROJECT = "stmproject%2Fstm"
COMMIT_API_URL = f"https://gitlab.com/api/v4/projects/{GITLAB_PROJECT}/repository/commits/binaries"
RAW_BASE_URL = "https://gitlab.com/stmproject/stm/-/raw"
BINARY_NAME = "stm-linux-amd64"
USER_AGENT = "steam-tool-manager-bin-aur-updater/1.0"


def http_get_text(url: str, timeout: int = 30) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8")


def parse_version_from_title(title: str) -> str | None:
    match = re.search(r"\bv?(\d+\.\d+\.\d+)\b", title)
    return match.group(1) if match else None


def fetch_manifest_version() -> str | None:
    data = json.loads(http_get_text(f"{RAW_BASE_URL}/master/manifest.json"))
    raw = str(data.get("latest_stm_version", "")).strip()
    match = re.fullmatch(r"v?(\d+\.\d+\.\d+)", raw)
    return match.group(1) if match else None


def parse_sha256sums(content: str, target: str) -> str:
    for line in content.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        digest = parts[0].lower()
        name = parts[-1].lstrip("*").removeprefix("./").removeprefix("binaries/")
        if name == target and re.fullmatch(r"[0-9a-f]{64}", digest):
            return digest
    raise ValueError(f"Could not find valid SHA256 for {target} in SHA256SUMS")


def read_field(text: str, key: str) -> str:
    match = re.search(rf"^{re.escape(key)}=([^\n]+)$", text, flags=re.MULTILINE)
    if not match:
        raise ValueError(f"Field '{key}' not found in PKGBUILD")
    return match.group(1).strip().strip("'\"")


def replace_field(text: str, key: str, value: str) -> str:
    updated, count = re.subn(
        rf"^({re.escape(key)}=).*$",
        rf"\g<1>{value}",
        text,
        count=1,
        flags=re.MULTILINE,
    )
    if count != 1:
        raise ValueError(f"Failed to replace field '{key}' in PKGBUILD")
    return updated


def write_github_output(outputs: dict[str, str]) -> None:
    output_path = os.environ.get("GITHUB_OUTPUT")
    if not output_path:
        return
    with open(output_path, "a", encoding="utf-8") as fh:
        for k, v in outputs.items():
            fh.write(f"{k}={v}\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--pkgbuild",
        type=Path,
        default=Path("PKGBUILD"),
        help="Path to PKGBUILD (default: ./PKGBUILD)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Check upstream without modifying PKGBUILD",
    )
    args = parser.parse_args()

    pkgbuild_text = args.pkgbuild.read_text(encoding="utf-8")
    current_pkgver = read_field(pkgbuild_text, "pkgver")
    current_pkgrel = int(read_field(pkgbuild_text, "pkgrel"))
    current_commit = read_field(pkgbuild_text, "_bincommit")

    commit_info = json.loads(http_get_text(COMMIT_API_URL))
    latest_commit = str(commit_info["id"]).strip()
    commit_title = str(commit_info.get("title", "")).strip()

    if not re.fullmatch(r"[0-9a-f]{40}", latest_commit):
        raise ValueError(f"Unexpected commit SHA from GitLab API: {latest_commit!r}")

    if latest_commit == current_commit:
        print(f"Already up to date: v{current_pkgver}-{current_pkgrel} ({current_commit[:8]})")
        write_github_output(
            {
                "updated": "false",
                "pkgver": current_pkgver,
                "pkgrel": str(current_pkgrel),
                "bincommit": current_commit,
            }
        )
        return 0

    latest_ver = parse_version_from_title(commit_title) or fetch_manifest_version()
    if not latest_ver:
        raise ValueError(f"Unable to determine version from commit title {commit_title!r} or manifest.json")

    sums_url = f"{RAW_BASE_URL}/{latest_commit}/SHA256SUMS"
    latest_sha256 = parse_sha256sums(http_get_text(sums_url), BINARY_NAME)

    new_pkgrel = current_pkgrel + 1 if latest_ver == current_pkgver else 1

    print(
        f"Update detected: v{current_pkgver}-{current_pkgrel} ({current_commit[:8]}) "
        f"-> v{latest_ver}-{new_pkgrel} ({latest_commit[:8]})"
    )
    print(f"Commit title: {commit_title}")
    print(f"SHA256: {latest_sha256}")

    if not args.dry_run:
        new_text = pkgbuild_text
        new_text = replace_field(new_text, "pkgver", latest_ver)
        new_text = replace_field(new_text, "pkgrel", str(new_pkgrel))
        new_text = replace_field(new_text, "_bincommit", latest_commit)
        new_text = replace_field(new_text, "sha256sums", f"('{latest_sha256}')")
        args.pkgbuild.write_text(new_text, encoding="utf-8")
        print(f"Updated {args.pkgbuild}")

    write_github_output(
        {
            "updated": "true",
            "pkgver": latest_ver,
            "pkgrel": str(new_pkgrel),
            "bincommit": latest_commit,
        }
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (urllib.error.URLError, ValueError, KeyError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
