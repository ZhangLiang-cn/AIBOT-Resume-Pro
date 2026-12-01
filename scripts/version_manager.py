#!/usr/bin/env python3
"""Local resume version history with safe names and no silent overwrites."""
from __future__ import annotations
import argparse
import difflib
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path

STORE = Path(".resume-versions")
INDEX = STORE / "index.json"
RESERVED = {"CON","PRN","AUX","NUL",*(f"COM{i}" for i in range(1,10)),*(f"LPT{i}" for i in range(1,10))}


def safe_name(value: str) -> str:
    if not re.fullmatch(r"[\w-]{1,80}", value, re.UNICODE) or value.upper() in RESERVED:
        raise ValueError("版本名仅允许字母、数字、中文、下划线、连字符，且不能为系统保留名")
    return value


def load_index() -> dict:
    if not INDEX.exists():
        return {"versions": []}
    data = json.loads(INDEX.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("versions"), list):
        raise ValueError("版本索引格式损坏")
    return data


def save_index(data: dict) -> None:
    STORE.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=".index-", suffix=".tmp", dir=STORE)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        os.replace(temp_name, INDEX)
    except Exception:
        try: os.unlink(temp_name)
        except OSError: pass
        raise


def version_path(name: str) -> Path:
    return STORE / (safe_name(name) + ".json")


def load_version(name: str) -> dict:
    path = version_path(name)
    if not path.is_file():
        raise FileNotFoundError(f"版本不存在：{name}")
    return json.loads(path.read_text(encoding="utf-8"))


def save_version(name: str, source: Path) -> None:
    safe_name(name)
    data = json.loads(source.read_text(encoding="utf-8-sig"))
    STORE.mkdir(parents=True, exist_ok=True)
    dest = version_path(name)
    if dest.exists():
        raise FileExistsError(f"版本已存在，不覆盖：{name}")
    fd, temp_name = tempfile.mkstemp(prefix=".resume-", suffix=".tmp", dir=STORE)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        if dest.exists():
            raise FileExistsError(f"版本已存在，不覆盖：{name}")
        os.replace(temp_name, dest)
    except Exception:
        try: os.unlink(temp_name)
        except OSError: pass
        raise
    index = load_index()
    index["versions"].append({"name": name, "timestamp": datetime.now(timezone.utc).isoformat(), "file": dest.name})
    index["versions"].sort(key=lambda item: item.get("timestamp", ""), reverse=True)
    save_index(index)


def list_versions() -> None:
    versions = load_index()["versions"]
    if not versions:
        print("当前没有保存的版本")
        return
    for item in versions:
        print(f"{item.get('name','')}\t{item.get('timestamp','')}")


def compare_versions(left: str, right: str) -> None:
    a = json.dumps(load_version(left), ensure_ascii=False, indent=2, sort_keys=True).splitlines()
    b = json.dumps(load_version(right), ensure_ascii=False, indent=2, sort_keys=True).splitlines()
    diff = difflib.unified_diff(a, b, fromfile=left, tofile=right, lineterm="")
    print("\n".join(diff) or "无差异")


def rollback(name: str, output: Path) -> None:
    data = load_version(name)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print(f"已恢复到 {name}: {output}")


def delete_version(name: str) -> None:
    path = version_path(name)
    if not path.is_file():
        raise FileNotFoundError(f"版本不存在：{name}")
    index = load_index()
    path.unlink()
    index["versions"] = [item for item in index["versions"] if item.get("name") != name]
    save_index(index)
    print(f"已删除版本：{name}")


def main() -> int:
    parser = argparse.ArgumentParser(description="简历版本保存、比较、回滚与删除")
    sub = parser.add_subparsers(dest="command", required=True)
    save = sub.add_parser("save"); save.add_argument("--version-name", required=True); save.add_argument("--resume-ir", required=True, type=Path)
    sub.add_parser("list")
    compare = sub.add_parser("compare"); compare.add_argument("--version1", required=True); compare.add_argument("--version2", required=True)
    restore = sub.add_parser("rollback"); restore.add_argument("--version-name", required=True); restore.add_argument("--output", required=True, type=Path)
    delete = sub.add_parser("delete"); delete.add_argument("--version-name", required=True)
    args = parser.parse_args()
    try:
        if args.command == "save": save_version(args.version_name, args.resume_ir)
        elif args.command == "list": list_versions()
        elif args.command == "compare": compare_versions(args.version1, args.version2)
        elif args.command == "rollback": rollback(args.version_name, args.output)
        elif args.command == "delete": delete_version(args.version_name)
        return 0
    except Exception as exc:
        parser.exit(1, f"错误：{exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
