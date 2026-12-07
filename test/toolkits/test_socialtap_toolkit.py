# ========= Copyright 2023-2026 @ CAMEL-AI.org. All Rights Reserved. =========
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
# ========= Copyright 2023-2026 @ CAMEL-AI.org. All Rights Reserved. =========

from unittest.mock import MagicMock, patch

import httpx
import pytest

from camel.toolkits import SocialTapToolkit


@pytest.fixture
def socialtap_toolkit():
    return SocialTapToolkit(api_key="test-api-key")


def _response(status_code, body):
    response = MagicMock()
    response.status_code = status_code
    response.json.return_value = body
    return response


def test_init_missing_api_key(monkeypatch):
    monkeypatch.delenv("SOCIALTAP_API_KEY", raising=False)

    with pytest.raises(ValueError):
        SocialTapToolkit()


def test_init_reads_api_key_from_env(monkeypatch):
    monkeypatch.setenv("SOCIALTAP_API_KEY", "env-api-key")

    assert SocialTapToolkit().api_key == "env-api-key"


@pytest.mark.parametrize(
    ("method", "kwargs", "path", "params"),
    [
        (
            "socialtap_get_profile",
            {"platform": "tiktok", "handle": "@khaby.lame"},
            "tiktok/profile",
            {"handle": "@khaby.lame"},
        ),
        (
            "socialtap_list_posts",
            {"platform": "instagram", "handle": "natgeo", "cursor": "c1.abc"},
            "instagram/posts",
            {"handle": "natgeo", "cursor": "c1.abc"},
        ),
        (
            "socialtap_get_post",
            {"platform": "x", "url": "https://x.com/nasa/status/1"},
            "x/post",
            {"url": "https://x.com/nasa/status/1"},
        ),
        (
            "socialtap_list_comments",
            {"platform": "youtube", "url": "https://youtu.be/dQw4w9WgXcQ"},
            "youtube/comments",
            {"url": "https://youtu.be/dQw4w9WgXcQ"},
        ),
        (
            "socialtap_get_transcript",
            {
                "platform": "YouTube",
                "url": "https://youtu.be/dQw4w9WgXcQ",
                "language": "en",
            },
            "youtube/transcript",
            {"url": "https://youtu.be/dQw4w9WgXcQ", "lang": "en"},
        ),
        (
            "socialtap_search_posts",
            {"platform": "reddit", "query": "multi-agent systems"},
            "reddit/search_posts",
            {"query": "multi-agent systems"},
        ),
    ],
)
def test_methods_call_their_endpoint(
    socialtap_toolkit, method, kwargs, path, params
):
    body = {"data": {"id": "1"}, "meta": {"request_id": "req_1"}}

    with patch("httpx.get", return_value=_response(200, body)) as mock_get:
        result = getattr(socialtap_toolkit, method)(**kwargs)

    assert result == body
    args, call_kwargs = mock_get.call_args
    assert args[0] == f"https://socialtap.dev/v1/{path}"
    assert call_kwargs["params"] == params
    assert call_kwargs["headers"]["x-api-key"] == "test-api-key"
    assert call_kwargs["headers"]["User-Agent"].startswith("camel-ai/")


def test_api_error_is_returned(socialtap_toolkit):
    body = {
        "error": {
            "code": "not_found",
            "message": "No profile with this handle.",
            "retryable": False,
        }
    }

    with patch("httpx.get", return_value=_response(404, body)):
        result = socialtap_toolkit.socialtap_get_profile("tiktok", "nobody")

    assert result == body


def test_request_failure(socialtap_toolkit):
    with patch("httpx.get", side_effect=httpx.ConnectError("refused")):
        result = socialtap_toolkit.socialtap_get_profile("tiktok", "nasa")

    assert result == {"error": "SocialTap request failed: refused"}


def test_non_json_response(socialtap_toolkit):
    response = _response(502, None)
    response.json.side_effect = ValueError("not JSON")

    with patch("httpx.get", return_value=response):
        result = socialtap_toolkit.socialtap_get_profile("tiktok", "nasa")

    assert result == {
        "error": "SocialTap returned HTTP 502 without a JSON body"
    }


def test_get_tools(socialtap_toolkit):
    names = [
        tool.get_function_name() for tool in socialtap_toolkit.get_tools()
    ]

    assert names == [
        "socialtap_get_profile",
        "socialtap_list_posts",
        "socialtap_get_post",
        "socialtap_list_comments",
        "socialtap_get_transcript",
        "socialtap_search_posts",
    ]
