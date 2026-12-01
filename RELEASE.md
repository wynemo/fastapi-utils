# Release Notes

## v0.7.3

### 发布流程

- 通过 GitHub Actions Trusted Publishing 发布，不再依赖长期 PyPI 令牌。
- 自动为 wheel 和源码包生成并上传来源证明（Attestations）。
- 包含 v0.7.2 的 HTML 回退响应缓存头修复，库代码未变更。

## v0.7.2

### 修复

- 为 `NextJSRouteMiddleware` 的 HTML 回退响应添加 `Cache-Control`，默认值为 `no-cache, no-store, must-revalidate`，并支持通过 `cachecontrol` 参数自定义。
- 增加 GET、HEAD 回归测试，验证无扩展名路由与 `.html` 路由的缓存策略、ETag 和 Content-Length 一致。

## v0.6.8

### 改进

- **日志格式优化**: 更新 `run_server` 函数的日志格式，增加毫秒精度和额外的上下文信息
- **日志配置增强**: 在 `UvicornConfig` 中添加日志配置选项，支持 reload 模式下的文件日志处理
- **热重载重构**: 重构 `server.py` 使用 `ChangeReload` 处理服务器重载，提升代码变更时的服务器响应性能

### 文件变更

- `fastapi_toolbox/config.py`: 新增日志配置选项
- `fastapi_toolbox/server.py`: 日志格式更新、文件日志处理、ChangeReload 重构
