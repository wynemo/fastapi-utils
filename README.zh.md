# FastAPI Toolbox

中文文档 | [English](README.md)

这是一个Python库，提供FastAPI开发时的常用工具和功能，包括静态文件缓存控制和高级日志系统。

## 安装

```bash
uv add fastapi-toolbox
```

```bash
pip install fastapi-toolbox
```

或者直接从 GitHub 安装：

```bash
uv add git+https://github.com/wynemo/fastapi-utils.git
```

```bash
pip install git+https://github.com/wynemo/fastapi-utils.git
```

## 功能特性

### 运行服务器

`fastapi-toolbox` 提供了基于 loguru 的高级日志系统，支持多进程环境下的日志配置。

#### 基本用法

```python
from fastapi import FastAPI
from fastapi_toolbox import logger, run_server
import uvicorn
import logging

app = FastAPI()

@app.get("/")
async def read_root():
    logger.info("Hello World访问")
    return {"Hello": "World"}

if __name__ == "__main__":

    def filter_sqlalchemy(record):
        if record.name.startswith("sqlalchemy"):
            if record.levelno < logging.ERROR:
                return True

    run_server(
        "main:app",
        host="127.0.0.1",
        port=8000,
        workers=1,
        log_file="logs/app.log", # 日志轮转
        filter_callbacks=[filter_sqlalchemy],
        reload=True  # 启用热重载（仅开发环境）
    )
```


#### 热重载模式

`reload` 参数可以在检测到代码变更时自动重启服务器。这在开发过程中非常有用：

```python
run_server(
    "main:app",
    host="127.0.0.1",
    port=8000,
    reload=True,  # 启用热重载
    reload_dirs=["src"],  # 可选：指定要监视的目录
)
```

**注意**：
- 热重载模式内部使用 `fork`，这与多进程模式（`workers >= 2`）使用 `spawn` 不同
- 文件日志在重载模式下的行为有所不同，以避免多个进程写入同一文件
- **请勿在生产环境使用 `reload=True`**

#### 环境变量配置

- `LOG_LEVEL`: 设置日志级别（DEBUG, INFO, WARNING, ERROR），默认INFO
- `JSON_LOGS`: 设置为"1"启用JSON格式日志，默认为标准格式

#### 主要特性

- **多进程支持**：`UvicornConfig` 确保多进程环境下日志正常工作
- **自动轮转**：支持按文件大小和时间进行日志轮转
- **统一拦截**：自动拦截标准库logging并转发到loguru
- **灵活配置**：支持环境变量和代码配置

### StaticFilesCache

`StaticFilesCache` 是 FastAPI StaticFiles 的增强版本，为静态文件提供可配置的缓存控制功能。

#### 基本用法

```python
from fastapi import FastAPI
from fastapi_toolbox import StaticFilesCache
import os

app = FastAPI()

# 示例1：使用默认缓存策略（禁用缓存）
front_folder = os.path.join(os.path.dirname(__file__), "frontend/dist")
app.mount("/", StaticFilesCache(directory=front_folder), name="static")

# 示例2：使用自定义缓存策略
app.mount("/static", StaticFilesCache(
    directory="static_files",
    cachecontrol="max-age=3600",  # 缓存1小时
    cache_extensions=[".html", ".txt", ".json"]
), name="static")
```

#### 主要特性

- **自动缓存控制**：自动为配置的后缀添加 Cache-Control 响应头（默认 `.html` 和 `.txt`）
- **可配置策略**：通过 `cachecontrol` 参数自定义缓存行为
- **完全兼容**：继承自 FastAPI StaticFiles，保留所有原有功能

#### 参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `directory` | 静态文件目录路径 | 必填 |
| `cachecontrol` | Cache-Control 头的值 | `"no-cache, no-store, must-revalidate"` |
| `cache_extensions` | 单个后缀字符串（如 `".html"`）或后缀序列；传入空字符串或空序列可禁用自定义缓存控制 | `(".html", ".txt")` |
| 其他参数 | 与标准 StaticFiles 相同 | - |

#### 常用缓存策略

```python
# 禁用缓存（适合开发环境）
cachecontrol="no-cache, no-store, must-revalidate"

# 短期缓存（适合经常更新的资源）
cachecontrol="max-age=3600"  # 1小时

# 长期缓存（适合不常变动的资源）
cachecontrol="public, max-age=86400"  # 1天

# 私有缓存，必须重新验证
cachecontrol="private, must-revalidate"
```

#### 实际应用场景

适用于需要为前端SPA应用提供静态文件服务的场景：

```python
# 访问 http://127.0.0.1:8000/index.html 即可访问前端页面
front_folder = os.path.join(os.path.dirname(__file__), "frontend/dist")
app.mount("/", StaticFilesCache(directory=front_folder), name="static")
```

这样配置后，HTML文件将不会被浏览器缓存，确保用户总是获取最新版本的前端应用。

### NextJSRouteMiddleware

`NextJSRouteMiddleware` 是一个处理 Next.js 静态导出路由的中间件。当请求返回 404 时，它会尝试查找对应的 `.html` 文件。

#### 基本用法

```python
from fastapi import FastAPI
from fastapi_toolbox import NextJSRouteMiddleware

app = FastAPI()

# 添加中间件
app.add_middleware(
    NextJSRouteMiddleware,
    static_dir="frontend/dist",
    skip_prefixes=["/api", "/static", "/docs", "/openapi.json", "/redoc"],
)
```

#### 参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `static_dir` | 静态文件目录路径 | 必填 |
| `skip_prefixes` | 要跳过处理的路径前缀列表 | `[]` |
| `index_file` | 根路径的默认文件名（不带扩展名） | `"index"` |
| `cachecontrol` | HTML 回退响应的 Cache-Control 头的值 | `"no-cache, no-store, must-revalidate"` |

#### 工作原理

1. 匹配 `skip_prefixes` 的请求直接通过
2. 其他请求正常处理
3. 如果返回 404 且路径不以 `/_next` 开头，则查找对应的 `.html` 文件
4. 例如：`/about` → 查找 `frontend/dist/about.html`
5. 根路径 `/` → 查找 `frontend/dist/index.html`

#### 实际应用示例

```python
from fastapi import FastAPI
from fastapi_toolbox import NextJSRouteMiddleware, StaticFilesCache
import os

app = FastAPI()

front_folder = os.path.join(os.path.dirname(__file__), "frontend/dist")

# 添加 Next.js 路由中间件
app.add_middleware(
    NextJSRouteMiddleware,
    static_dir=front_folder,
    skip_prefixes=[
        "/api",
        "/static",
        "/_next",
        "/docs",
        "/openapi.json",
        "/redoc",
        "/favicon.ico",
    ],
)

# 挂载静态文件
app.mount("/", StaticFilesCache(directory=front_folder), name="static")
```

### Settings（配置管理）

`Settings` 是基于 pydantic-settings 的配置类，支持从环境变量或 `.env` 文件加载配置。

#### 基本用法

```python
from fastapi_toolbox import Settings, settings

# 使用默认的 settings 实例（自动从环境变量或 .env 加载）
print(settings.DATABASE_URL)

# 或者创建自定义的 Settings 类
class MySettings(Settings):
    DATABASE_URL: str = "postgresql://user:pass@localhost:5432/mydb"
    API_KEY: str = "default-key"

my_settings = MySettings()
```

#### 主要特性

- **环境变量支持**：自动从环境变量加载配置
- **.env 文件支持**：自动读取 `.env` 文件
- **便于继承**：轻松扩展自定义配置字段
- **类型安全**：完整的 Pydantic 验证和类型检查

### Database（数据库）

`fastapi-toolbox` 提供了一套基于 SQLModel 的数据库工具，便于在 FastAPI 应用中集成数据库。

#### 基本用法

```python
from fastapi import FastAPI, Depends
from fastapi_toolbox import init_database, get_session, create_db_and_tables
from sqlmodel import Session, SQLModel, Field

app = FastAPI()

# 定义模型
class User(SQLModel, table=True):
    id: int = Field(primary_key=True)
    name: str
    email: str

# 应用启动时初始化数据库
@app.on_event("startup")
def on_startup():
    init_database(database_url="sqlite:///./test.db")
    create_db_and_tables()

# 使用依赖注入获取数据库会话
@app.get("/users")
def get_users(session: Session = Depends(get_session)):
    return session.exec(select(User)).all()

@app.post("/users")
def create_user(user: User, session: Session = Depends(get_session)):
    session.add(user)
    session.commit()
    session.refresh(user)
    return user
```

#### 配置方式

`init_database` 支持三种配置方式（按优先级从高到低）：

```python
from fastapi_toolbox import Settings, init_database

# 方式 1：直接传入 database_url
init_database(
    database_url="postgresql://user:pass@localhost:5432/mydb",
    echo=True,  # 启用 SQL 日志
    pool_size=10
)

# 方式 2：使用自定义 Settings 实例
class MySettings(Settings):
    DATABASE_URL: str = "postgresql://user:pass@prod:5432/prod_db"

my_settings = MySettings()
init_database(settings_instance=my_settings)

# 方式 3：使用默认配置（从 .env 或环境变量读取）
# 在 .env 或环境变量中设置 DATABASE_URL
init_database()
```

#### 可用函数

| 函数 | 说明 |
|------|------|
| `init_database()` | 初始化数据库引擎，支持灵活的配置选项 |
| `get_engine()` | 获取数据库引擎实例（如需要会自动初始化） |
| `get_session()` | 用于依赖注入的数据库会话函数 |
| `create_db_and_tables()` | 根据 SQLModel 模型创建所有表 |

## 构建

uv build

## 发布

通过 GitHub Actions 的 Trusted Publishing 发布，并自动上传 PyPI 来源证明。

首次配置：在 PyPI 项目的 Publishing 设置中添加 GitHub Trusted Publisher，
所有者填 `wynemo`，仓库填 `fastapi-utils`，工作流填 `publish.yml`，环境填 `pypi`。
在 GitHub 中创建同名的 `pypi` 环境。

每次发布时，更新 `pyproject.toml` 和 `uv.lock` 中的版本号并推送到 `main`，
然后在 `main` 分支手动运行 **Publish to PyPI** 工作流，确认字段填 `publish`。
发布后检查 PyPI 新版本的 **Security** 页，确认 wheel 和源码包均有来源证明。
该流程不需要 `PYPI_TOKEN` Secret。

## License

MIT
