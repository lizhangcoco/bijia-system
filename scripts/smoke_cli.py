#!/usr/bin/env python3
"""CLI smoke：使用临时 SQLite 验证 search / history / 导出。"""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_cli(args, env):
    result = subprocess.run(
        [sys.executable, "cli.py", *args],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    return result


def main():
    failures = 0
    tmp_dir = tempfile.mkdtemp(prefix="bijia-cli-smoke-")
    export_path = os.path.join(tmp_dir, "result.json")
    env = dict(os.environ)
    env["BIJIA_DB_PATH"] = os.path.join(tmp_dir, "smoke.db")

    def check(name, condition, detail=""):
        nonlocal failures
        if condition:
            print(f"PASS  {name}")
        else:
            failures += 1
            print(f"FAIL  {name}{' — ' + detail if detail else ''}")

    result = run_cli(["search", "iPhone 15 Pro", "--limit", "2", "--export", export_path], env)
    check("search 命令退出码为 0", result.returncode == 0, result.stderr[-300:])
    check("search 输出包含搜索结果", "搜索结果" in result.stdout)
    check("search 输出包含性价比推荐", "性价比推荐" in result.stdout)
    check("导出 JSON 文件已生成", os.path.exists(export_path))
    if os.path.exists(export_path):
        try:
            with open(export_path, encoding="utf-8") as fp:
                exported = json.load(fp)
            check("导出 JSON 可解析且非空", bool(exported))
        except (OSError, json.JSONDecodeError) as exc:
            check("导出 JSON 可解析且非空", False, str(exc))

    result = run_cli(["history", "iPhone 15 Pro"], env)
    check("history 命令退出码为 0", result.returncode == 0, result.stderr[-300:])
    check("history 输出包含趋势分析", "价格趋势分析" in result.stdout)

    print("\nCLI SMOKE PASS" if failures == 0 else f"\nCLI SMOKE FAIL ({failures})")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    finally:
        import shutil
        for name in os.listdir(tempfile.gettempdir()):
            if name.startswith("bijia-cli-smoke-"):
                shutil.rmtree(os.path.join(tempfile.gettempdir(), name), ignore_errors=True)
