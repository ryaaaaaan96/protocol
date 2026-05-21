# protocolManager

基于 [Reflex](https://reflex.dev/) + `uv` 管理依赖的 Python Web 项目。

## 项目目录说明

```text
protocolManager/
├── protocolManager/                # 业务代码包
│   ├── __init__.py
│   ├── protocolManager.py          # 当前应用入口页面与 App 定义
│   ├── db.py                       # 数据库基础设施（连接、引擎、Session）
│   ├── models.py                   # 数据模型定义（等待你的表设计方案）
│   └── services/
│       ├── __init__.py
│       └── protocol_service.py     # 服务层骨架（后续放 CRUD）
├── data/                           # 本地数据库文件目录（SQLite）
│   └── app.db                      # 运行后自动创建
├── assets/                         # 静态资源目录（图片、图标等）
│   └── favicon.ico
├── .web/                           # Reflex 自动生成的前端工程目录（一般不手改）
├── .venv/                          # uv 创建的虚拟环境目录
├── .states/                        # Reflex 本地状态缓存
├── main.py                         # 预留/自定义 Python 入口文件（当前未作为 Reflex 主入口）
├── rxconfig.py                     # Reflex 配置文件（应用名、插件等）
├── pyproject.toml                  # Python 项目元信息与依赖配置
├── uv.lock                         # uv 锁定依赖版本文件
└── README.md                       # 项目说明文档
```

## 当前数据库规划状态

- 已完成：SQLite 基础设施与目录规划。
- 已完成：`db.py/models.py/services` 骨架落地。
- 待完成：你提供最终表结构后，再实现具体模型与 CRUD。

## 你现在最常改的文件

- `protocolManager/protocolManager.py`：写页面 UI 和交互逻辑。
- `protocolManager/models.py`：按你的设计定义表模型。
- `protocolManager/services/protocol_service.py`：写业务查询与增删改查。
- `rxconfig.py`：配置 Reflex 插件与应用参数。

## 常用命令

```bash
# 同步依赖
uv sync

# 启动开发服务
uv run reflex run
```

启动后通常访问：`http://localhost:3000`。
