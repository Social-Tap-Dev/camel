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

import os
from typing import Any, Dict, List, Optional

import httpx

from camel.toolkits.base import BaseToolkit
from camel.toolkits.function_tool import FunctionTool
from camel.utils import MCPServer, api_keys_required


@MCPServer()
class SocialTapToolkit(BaseToolkit):
    r"""A toolkit for reading public social media data with the SocialTap
    API.

    It fetches profiles, posts, comments, transcripts and post searches from
    platforms such as TikTok, Instagram, YouTube, Reddit and X. Every platform
    returns the same fields for the same kind of data. Each method takes the
    platform's name as it appears in the API path (``/v1/<platform>/...``),
    for example ``tiktok`` or ``youtube``.

    Notes:
        Set the SOCIALTAP_API_KEY environment variable, or pass ``api_key``
        to the constructor. Get a key at
        https://socialtap.dev/signup/?ref=oss-camel.
    """

    @api_keys_required([("api_key", "SOCIALTAP_API_KEY")])
    def __init__(
        self,
        api_key: Optional[str] = None,
        timeout: Optional[float] = None,
    ):
        r"""Initializes the SocialTapToolkit.

        Args:
            api_key (Optional[str]): The SocialTap API key. If not provided,
                it is read from the SOCIALTAP_API_KEY environment variable.
                (default: :obj:`None`)
            timeout (Optional[float]): The timeout for API requests, in
                seconds. (default: :obj:`None`)
        """
        super().__init__(timeout=timeout)
        self.api_key = api_key or os.environ.get("SOCIALTAP_API_KEY")
        self.base_url = "https://socialtap.dev/v1"

    def _get(
        self, platform: str, endpoint: str, params: Dict[str, Any]
    ) -> Dict[str, Any]:
        r"""Sends a GET request to one SocialTap endpoint and returns the
        decoded JSON body, which carries an ``error`` object on failure.
        """
        from camel import __version__ as camel_version

        try:
            response = httpx.get(
                f"{self.base_url}/{platform.strip().lower()}/{endpoint}",
                params={k: v for k, v in params.items() if v is not None},
                headers={
                    "x-api-key": str(self.api_key),
                    "User-Agent": f"camel-ai/{camel_version}",
                },
                timeout=self.timeout,
            )
        except httpx.HTTPError as e:
            return {"error": f"SocialTap request failed: {e!s}"}
        try:
            return response.json()
        except ValueError:
            return {
                "error": f"SocialTap returned HTTP {response.status_code} "
                "without a JSON body"
            }

    def socialtap_get_profile(
        self, platform: str, handle: str
    ) -> Dict[str, Any]:
        r"""Gets a public profile: name, bio, links and follower counts.

        Args:
            platform (str): The platform, e.g. ``tiktok``, ``instagram``,
                ``youtube`` or ``x``.
            handle (str): The username, with or without the @, or a link to
                the profile.

        Returns:
            Dict[str, Any]: The profile under ``data``, or an ``error``
                object with a ``code``, a ``message`` and a ``remediation``.
        """
        return self._get(platform, "profile", {"handle": handle})

    def socialtap_list_posts(
        self, platform: str, handle: str, cursor: Optional[str] = None
    ) -> Dict[str, Any]:
        r"""Lists the recent public posts of a profile, one page at a time.

        Args:
            platform (str): The platform, e.g. ``tiktok``, ``instagram``,
                ``youtube`` or ``x``.
            handle (str): The username, with or without the @, or a link to
                the profile.
            cursor (Optional[str]): ``page.next_cursor`` from the previous
                page, to get the next one. (default: :obj:`None`)

        Returns:
            Dict[str, Any]: The posts under ``data`` and the paging state
                under ``page``, or an ``error`` object.
        """
        return self._get(
            platform, "posts", {"handle": handle, "cursor": cursor}
        )

    def socialtap_get_post(self, platform: str, url: str) -> Dict[str, Any]:
        r"""Gets one public post (a video, reel, tweet or thread) with its
        text, media, author and engagement counts.

        Args:
            platform (str): The platform, e.g. ``tiktok``, ``instagram``,
                ``youtube`` or ``reddit``.
            url (str): The link to the post, as shared.

        Returns:
            Dict[str, Any]: The post under ``data``, or an ``error`` object.
        """
        return self._get(platform, "post", {"url": url})

    def socialtap_list_comments(
        self, platform: str, url: str, cursor: Optional[str] = None
    ) -> Dict[str, Any]:
        r"""Lists the public comments on a post, one page at a time.

        Args:
            platform (str): The platform, e.g. ``tiktok``, ``instagram``,
                ``youtube`` or ``reddit``.
            url (str): The link to the post.
            cursor (Optional[str]): ``page.next_cursor`` from the previous
                page, to get the next one. (default: :obj:`None`)

        Returns:
            Dict[str, Any]: The comments under ``data`` and the paging state
                under ``page``, or an ``error`` object.
        """
        return self._get(platform, "comments", {"url": url, "cursor": cursor})

    def socialtap_get_transcript(
        self, platform: str, url: str, language: Optional[str] = None
    ) -> Dict[str, Any]:
        r"""Gets the transcript of a video or audio post, with timed
        segments.

        Args:
            platform (str): The platform, e.g. ``youtube``, ``tiktok``,
                ``instagram`` or ``x``.
            url (str): The link to the video or audio.
            language (Optional[str]): A preferred language as a BCP-47 tag,
                such as ``en`` or ``pt-BR``. Defaults to the original
                language. (default: :obj:`None`)

        Returns:
            Dict[str, Any]: The transcript under ``data``, or an ``error``
                object.
        """
        return self._get(
            platform, "transcript", {"url": url, "lang": language}
        )

    def socialtap_search_posts(
        self, platform: str, query: str, cursor: Optional[str] = None
    ) -> Dict[str, Any]:
        r"""Searches a platform's public posts by keywords, one page at a
        time.

        Args:
            platform (str): The platform, e.g. ``tiktok``, ``youtube``,
                ``reddit`` or ``x``.
            query (str): The words to search for.
            cursor (Optional[str]): ``page.next_cursor`` from the previous
                page, to get the next one. (default: :obj:`None`)

        Returns:
            Dict[str, Any]: The matching posts under ``data`` and the paging
                state under ``page``, or an ``error`` object.
        """
        return self._get(
            platform, "search_posts", {"query": query, "cursor": cursor}
        )

    def get_tools(self) -> List[FunctionTool]:
        r"""Returns a list of FunctionTool objects representing the
        functions in the toolkit.

        Returns:
            List[FunctionTool]: A list of FunctionTool objects for the
                toolkit methods.
        """
        return [
            FunctionTool(self.socialtap_get_profile),
            FunctionTool(self.socialtap_list_posts),
            FunctionTool(self.socialtap_get_post),
            FunctionTool(self.socialtap_list_comments),
            FunctionTool(self.socialtap_get_transcript),
            FunctionTool(self.socialtap_search_posts),
        ]
