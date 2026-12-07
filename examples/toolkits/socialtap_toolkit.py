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

from camel.agents import ChatAgent
from camel.models import ModelFactory
from camel.toolkits import SocialTapToolkit
from camel.types import ModelPlatformType, ModelType


def main():
    # Requires SOCIALTAP_API_KEY in the environment.
    socialtap_toolkit = SocialTapToolkit()

    # Example 1: Call the toolkit directly
    profile = socialtap_toolkit.socialtap_get_profile("tiktok", "@khaby.lame")
    print(profile["data"]["display_name"], profile["data"]["metrics"])

    posts = socialtap_toolkit.socialtap_list_posts("tiktok", "@khaby.lame")
    print(len(posts["data"]), "posts, more:", posts["page"]["has_more"])

    transcript = socialtap_toolkit.socialtap_get_transcript(
        "youtube", "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    )
    print(transcript["data"]["language"], len(transcript["data"]["segments"]))
    '''
    ===========================================================================
    Khabane lame {'follower_count': 163040663, 'following_count': 82,
    'post_count': 1363, 'total_like_count': 2704669541, 'total_view_count':
    None}
    15 posts, more: True
    en 60
    ===========================================================================
    '''

    # Example 2: Give the tools to an agent
    model = ModelFactory.create(
        model_platform=ModelPlatformType.DEFAULT,
        model_type=ModelType.DEFAULT,
    )

    agent = ChatAgent(
        system_message="You are a social media research assistant. Use the "
        "SocialTap tools to read public profiles, posts, comments and "
        "transcripts.",
        model=model,
        tools=socialtap_toolkit.get_tools(),
    )

    response = agent.step(
        "Search Reddit for posts about multi-agent frameworks and summarize "
        "what people are discussing."
    )
    print(response.msgs[0].content)


if __name__ == "__main__":
    main()
