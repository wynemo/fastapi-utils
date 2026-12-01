import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from fastapi_toolbox import NextJSRouteMiddleware, StaticFilesCache


@pytest.mark.parametrize("method", ["GET", "HEAD"])
@pytest.mark.parametrize("cachecontrol", [None, "public, max-age=3600"])
def test_html_fallback_cache_control_matches_static_file(tmp_path, method, cachecontrol):
    html = "<html><body>Groups</body></html>"
    (tmp_path / "groups.html").write_text(html, encoding="utf-8")
    options = {} if cachecontrol is None else {"cachecontrol": cachecontrol}
    app = FastAPI()
    app.add_middleware(NextJSRouteMiddleware, static_dir=str(tmp_path), **options)
    app.mount("/", StaticFilesCache(directory=str(tmp_path), **options))

    with TestClient(app) as client:
        fallback = client.request(method, "/groups")
        direct = client.request(method, "/groups.html")

    assert fallback.status_code == direct.status_code == 200
    assert fallback.headers["cache-control"] == direct.headers["cache-control"] == (
        cachecontrol or "no-cache, no-store, must-revalidate"
    )
    assert fallback.headers["etag"] == direct.headers["etag"]
    assert fallback.headers["content-length"] == direct.headers["content-length"] == str(
        len(html.encode("utf-8"))
    )
    assert fallback.content == direct.content == (b"" if method == "HEAD" else html.encode("utf-8"))
