"""Tools module - contains reusable tools for agents."""

from .linkedin_tools import (
    get_writing_style,
    analyze_style,
    generate_hooks,
    load_writing_samples,
)

from .review_tools import (
    get_style_samples,
    review_post_quality,
    calculate_style_match_score,
)

from .web_search_tools import (
    search_ai_trends,
    get_topic_suggestions,
    fetch_latest_ai_news,
    suggest_post_topic_for_today,
)

__all__ = [
    # LinkedIn tools
    "get_writing_style",
    "analyze_style", 
    "generate_hooks",
    "load_writing_samples",
    # Review tools
    "get_style_samples",
    "review_post_quality",
    "calculate_style_match_score",
    # Web search tools
    "search_ai_trends",
    "get_topic_suggestions",
    "fetch_latest_ai_news",
    "suggest_post_topic_for_today",
]
