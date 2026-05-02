from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request


def main() -> None:
    parser = argparse.ArgumentParser(description="Probe a Roboflow Universe dataset version without downloading it.")
    parser.add_argument("dataset", help="workspace/project or workspace/project/version")
    parser.add_argument("--timeout", type=int, default=30)
    args = parser.parse_args()

    parts = [part for part in args.dataset.strip("/").split("/") if part]
    if len(parts) not in {2, 3} or (len(parts) == 3 and not parts[2].isdigit()):
        print(json.dumps({"ok": False, "error": "dataset must be workspace/project or workspace/project/version"}, ensure_ascii=False))
        raise SystemExit(2)

    api_key = os.environ.get("ROBOFLOW_API_KEY", "")
    if not api_key:
        print(json.dumps({"ok": False, "error": "ROBOFLOW_API_KEY is not set"}, ensure_ascii=False))
        raise SystemExit(2)

    workspace, project = parts[:2]
    version = parts[2] if len(parts) == 3 else None
    version_path = f"/{version}" if version else ""
    url = f"https://api.roboflow.com/{workspace}/{project}{version_path}?api_key={api_key}"
    request = urllib.request.Request(url, headers={"User-Agent": "xingmu-model-data-probe/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=args.timeout) as response:
            payload = json.load(response)
    except urllib.error.HTTPError as exc:
        print(json.dumps({"ok": False, "error": f"http_{exc.code}", "dataset": args.dataset}, ensure_ascii=False))
        raise SystemExit(1)
    except Exception as exc:
        print(json.dumps({"ok": False, "error": type(exc).__name__, "dataset": args.dataset}, ensure_ascii=False))
        raise SystemExit(1)

    project_info = payload.get("project") or {}
    workspace_info = payload.get("workspace") or {}
    if version is None:
        versions = project_info.get("versions") or payload.get("versions") or []
        if isinstance(versions, dict):
            versions = list(versions.values())
        result = {
            "ok": True,
            "dataset": args.dataset,
            "workspace": workspace_info.get("url") or workspace_info.get("id") or workspace,
            "project": project_info.get("name") or project_info.get("id") or project,
            "versions": versions,
        }
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return

    version_info = payload.get("version") or {}
    exports = version_info.get("exports") or {}
    result = {
        "ok": True,
        "dataset": args.dataset,
        "workspace": workspace_info.get("url") or workspace_info.get("id") or workspace,
        "project": project_info.get("name") or project_info.get("id") or project,
        "version": version_info.get("version") or version_info.get("id") or version,
        "images": version_info.get("images"),
        "classes": sorted((version_info.get("classes") or {}).keys())
        if isinstance(version_info.get("classes"), dict)
        else version_info.get("classes"),
        "exports": sorted(exports.keys()) if isinstance(exports, dict) else exports,
    }
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
