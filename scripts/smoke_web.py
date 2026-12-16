#!/usr/bin/env python3
"""Flask smoke：使用临时 SQLite 验证首页与主要 API。"""
import os
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP_DIR = tempfile.mkdtemp(prefix="bijia-web-smoke-")
os.environ["BIJIA_DB_PATH"] = os.path.join(TMP_DIR, "smoke.db")
sys.path.insert(0, ROOT)

from app import create_app  # noqa: E402


def main():
    failures = 0

    def check(name, condition, detail=""):
        nonlocal failures
        if condition:
            print(f"PASS  {name}")
        else:
            failures += 1
            print(f"FAIL  {name}{' — ' + detail if detail else ''}")

    app = create_app()
    app.config.update(TESTING=True)
    client = app.test_client()

    home = client.get("/")
    check("首页返回 200", home.status_code == 200)
    check("首页包含 HTML 页面结构", b"<!DOCTYPE html>" in home.data)

    platforms = client.get("/api/platforms")
    check("平台接口返回 200", platforms.status_code == 200)
    check("平台接口返回三个平台", len(platforms.get_json().get("platforms", [])) == 3)

    products = client.get("/api/products?keyword=iPhone%2015%20Pro&limit=3")
    body = products.get_json()
    check("商品接口返回 200", products.status_code == 200)
    check("商品接口返回商品与统计", bool(body.get("products")) and bool(body.get("stats")))

    stats = client.get("/api/stats?keyword=iPhone%2015%20Pro")
    check("统计接口返回均价", stats.status_code == 200 and stats.get_json().get("avg_price", 0) > 0)

    trends = client.get("/api/trends?keyword=iPhone%2015%20Pro")
    check("趋势接口返回数据", trends.status_code == 200 and bool(trends.get_json().get("trends")))

    history = client.get("/api/history")
    check("历史接口返回记录", history.status_code == 200 and "records" in history.get_json())

    started = client.post("/api/search", json={"keyword": "AirPods Pro 2", "limit": 2})
    check("异步采集接口返回任务 ID", started.status_code == 200 and started.get_json().get("record_id"))
    record_id = started.get_json().get("record_id")
    completed = False
    for _ in range(150):
        status = client.get(f"/api/search/{record_id}").get_json()
        if status.get("status") == "completed" or "products" in status:
            completed = True
            break
        time.sleep(0.1)
    check("异步采集任务完成", completed)

    print("\nWEB SMOKE PASS" if failures == 0 else f"\nWEB SMOKE FAIL ({failures})")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    finally:
        shutil.rmtree(TMP_DIR, ignore_errors=True)
