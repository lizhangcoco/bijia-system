# price-compare 电商商品价格采集对比系统

## 用途

多平台电商商品价格采集、清洗、对比与趋势分析工具，提供 CLI 与 Flask Web 两个入口。采集器当前为 mock 实现，数据落 SQLite。

## 目录结构

```
bijia-system/
├── cli.py                  # CLI 入口
├── app.py                  # Flask Web 入口
├── requirements.txt        # Python 依赖
├── core/                   # 采集引擎、清洗、对比分析、趋势
├── collectors/             # 采集器适配器（mock 实现）
├── storage/                # SQLite 访问与数据模型
├── web/                    # Flask 模板与静态资源
├── utils/                  # 导出等工具
├── scripts/
│   ├── smoke_cli.py        # CLI smoke（临时 SQLite）
│   └── smoke_web.py        # Flask smoke（临时 SQLite）
├── docs/design-spec.md     # 设计文档
└── README.md
```

## 启动方式

要求 Python 3.8+。

```bash
pip install -r requirements.txt

# CLI
python cli.py search "iPhone 15 Pro"
python cli.py search "AirPods Pro" --platforms jd,taobao --limit 20
python cli.py search "戴森吹风机" --export result.json
python cli.py history "iPhone 15 Pro"

# Web
python app.py            # http://localhost:5000
```

`cli.py` 依赖 `tabulate`，已列入 `requirements.txt`。

Smoke 检查：

```bash
python scripts/smoke_cli.py
python scripts/smoke_web.py
```

两个脚本均使用临时 SQLite，不会污染本地 `data/price_compare.db`。

## 数据维护

- 默认数据库：`data/price_compare.db`，首次启动自动建表；Web 首次启动会预置 3 个关键词的演示数据。
- 可用环境变量 `BIJIA_DB_PATH` 指定数据库路径（smoke 脚本即用此方式隔离）。
- 重置数据：停止服务后删除 `data/price_compare.db`，重新启动即可重建。
- 导出文件默认写入命令行 `--export` 指定路径，`data/exports/` 已被 `.gitignore` 忽略。
- 采集器当前为 mock 数据；接入真实平台时只在 `collectors/` 增加实现，不在 `core/` 写平台判断。

## 发布 / 回滚

- 发布前执行 `pip install -r requirements.txt` 和两个 smoke 脚本。
- 生产环境建议用 WSGI 服务器运行 `app.py` 的 `create_app()`，不要使用 Flask 开发服务器。
- 回滚：回退代码与 `requirements.txt`；数据库结构变更需先备份 `data/price_compare.db`。
- 多实例部署时不要共享同一个 SQLite 文件。

## 已知限制

- 采集器为 mock 实现，未接入真实电商平台，采集结果为模拟数据。
- SQLite 适合单机/演示，多实例并发写入需改用服务型数据库。
- Web 页面为演示级原生 JS，未做鉴权与多用户隔离。
- 设计文档中的部分采集器（京东/淘宝/拼多多真实抓取）仍为预留接口。
