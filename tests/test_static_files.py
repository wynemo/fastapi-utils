import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from fastapi_toolbox import StaticFilesCache


@pytest.mark.parametrize("method", ["GET", "HEAD"])
@pytest.mark.parametrize(
    "filename, options, cached",
    [
        ("index.html", {}, True),
        ("notes.txt", {}, True),
        ("app.js", {"cache_extensions": (".js",)}, True),
        ("index.html", {"cache_extensions": (".js",)}, False),
        ("index.html", {"cache_extensions": ()}, False),
        ("index.html", {"cache_extensions": ".html"}, True),
        ("notes.t", {"cache_extensions": ".html"}, False),
        ("notes.h", {"cache_extensions": ".html"}, False),
        ("notes.m", {"cache_extensions": ".html"}, False),
        ("notes.l", {"cache_extensions": ".html"}, False),
        ("index.html", {"cache_extensions": ""}, False),
        ("index.html", {"cache_extensions": [".html", ".txt"]}, True),
    ],
)
@pytest.mark.parametrize("cachecontrol", [None, "public, max-age=3600"])
def test_conditional_static_file_response(tmp_path, method, filename, options, cached, cachecontrol):
    content = b"static content"
    (tmp_path / filename).write_bytes(content)
    if cachecontrol is not None:
        options = dict(options, cachecontrol=cachecontrol)
    app = FastAPI()
    app.mount("/", StaticFilesCache(directory=str(tmp_path), **options))

    with TestClient(app) as client:
        initial = client.request(method, f"/{filename}")
        matched = client.request(
            method, f"/{filename}", headers={"If-None-Match": initial.headers["etag"]}
        )
        unmatched = client.request(
            method, f"/{filename}", headers={"If-None-Match": '"different"'}
        )
        unmodified = client.request(
            method, f"/{filename}", headers={"If-Modified-Since": initial.headers["last-modified"]}
        )

    assert initial.status_code == unmatched.status_code == 200
    assert initial.content == unmatched.content == (b"" if method == "HEAD" else content)
    for response in (matched, unmodified):
        assert response.status_code == 304
        assert response.content == b""
        assert response.headers["etag"] == initial.headers["etag"]
        assert "content-length" not in response.headers
    for response in (initial, matched, unmatched, unmodified):
        if cached:
            assert response.headers["cache-control"] == (
                cachecontrol or "no-cache, no-store, must-revalidate"
            )
        else:
            assert "cache-control" not in response.headers
