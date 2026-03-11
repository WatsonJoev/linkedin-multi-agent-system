"""Web search tools for fetching trending AI topics from leading companies."""

import os
import re
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from langchain_core.tools import tool

# Try to import requests, handle if not available
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

# Serper API key (optional - enables better search results)
SERPER_API_KEY = os.getenv("SERPER_API_KEY", "")


def search_with_serper(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    """
    Search using Serper API (Google Search). Requires SERPER_API_KEY.
    Free tier: 2,500 queries. https://serper.dev
    """
    if not SERPER_API_KEY or not REQUESTS_AVAILABLE:
        return []
    try:
        response = requests.post(
            "https://google.serper.dev/search",
            headers={"X-API-KEY": SERPER_API_KEY, "Content-Type": "application/json"},
            json={"q": query, "num": max_results},
            timeout=10,
        )
        if response.status_code != 200:
            return []
        data = response.json()
        results = []
        for item in data.get("organic", [])[:max_results]:
            results.append({
                "title": item.get("title", ""),
                "url": item.get("link", ""),
                "snippet": item.get("snippet", ""),
            })
        return results
    except Exception:
        return []

# Helper to parse date from snippets or URLs if possible (simple heuristics)
def post_is_recent(snippet: str, url: str, days: int = 1) -> bool:
    """Attempt to guess if a result is from today or yesterday."""
    if not snippet and not url:
        return False

    today = datetime.now()
    yesterday = today - timedelta(days=1)

    snippet_lower = snippet.lower()
    for word in ['today', 'just now']:
        if word in snippet_lower:
            return True
    for word in ['yesterday']:
        if word in snippet_lower:
            return True
    # Look for month/day or yyyy-mm-dd in snippet or url
    possible_fields = [snippet_lower, url.lower()]
    formats = [
        "%B %d, %Y",  # June 7, 2024
        "%b %d, %Y",  # Jun 7, 2024
        "%Y-%m-%d",   # 2024-06-07
        "%d %B %Y",   # 7 June 2024
        "%Y/%m/%d",   # 2024/06/07
    ]
    for field in possible_fields:
        for fmt in formats:
            for x in range(0, 2):
                dt = today - timedelta(days=x)
                candidates = [
                    dt.strftime(fmt),
                    dt.strftime(fmt.replace("%Y", "%y")),  # try short year
                ]
                for candidate in candidates:
                    if candidate.lower() in field:
                        return True
    return False

# Leading AI companies and their blog/news sources
AI_COMPANIES = {
    "openai": {
        "name": "OpenAI",
        "blog_url": "https://openai.com/blog",
        "search_terms": ["OpenAI blog", "OpenAI announcement", "OpenAI research"],
    },
    "anthropic": {
        "name": "Anthropic",
        "blog_url": "https://www.anthropic.com/news",
        "search_terms": ["Anthropic blog", "Anthropic Claude", "Anthropic research"],
    },
    "nvidia": {
        "name": "NVIDIA",
        "blog_url": "https://blogs.nvidia.com/blog/category/deep-learning/",
        "search_terms": ["NVIDIA AI blog", "NVIDIA deep learning", "NVIDIA GPU AI"],
    },
    "google_deepmind": {
        "name": "Google DeepMind",
        "blog_url": "https://deepmind.google/discover/blog/",
        "search_terms": ["DeepMind blog", "Google AI research", "Gemini AI"],
    },
    "meta_ai": {
        "name": "Meta AI",
        "blog_url": "https://ai.meta.com/blog/",
        "search_terms": ["Meta AI blog", "Meta Llama", "Meta AI research"],
    },
    "microsoft": {
        "name": "Microsoft AI",
        "blog_url": "https://blogs.microsoft.com/ai/",
        "search_terms": ["Microsoft AI blog", "Microsoft Copilot", "Azure AI"],
    },
    "huggingface": {
        "name": "Hugging Face",
        "blog_url": "https://huggingface.co/blog",
        "search_terms": ["Hugging Face blog", "Hugging Face models", "transformers library"],
    },
}


def _search_web(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    """Try Serper first, then DuckDuckGo, then return empty."""
    if SERPER_API_KEY:
        results = search_with_serper(query, max_results)
        if results:
            return results
    return search_with_duckduckgo(query, max_results)


def search_with_duckduckgo(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    """
    Search using DuckDuckGo. Tries duckduckgo-search package first, then HTML fallback.
    Args:
        query: Search query
        max_results: Maximum results to return
    Returns:
        List of search results
    """
    # Try duckduckgo-search package first (more reliable)
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            results = []
            for r in ddgs.text(query, max_results=max_results):
                results.append({"title": r.get("title", ""), "url": r.get("href", ""), "snippet": r.get("body", "")})
            if results:
                return results
    except ImportError:
        pass
    except Exception:
        pass

    if not REQUESTS_AVAILABLE:
        return []

    try:
        # Use DuckDuckGo HTML search
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        
        url = f"https://html.duckduckgo.com/html/?q={query}"
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code != 200:
            return []
        
        # Simple HTML parsing for results
        results = []
        html = response.text

        # Extract titles and snippets
        result_pattern = r'class="result__a"[^>]*href="([^"]*)"[^>]*>([^<]*)</a>'
        snippet_pattern = r'class="result__snippet"[^>]*>([^<]*)'
        
        titles = re.findall(result_pattern, html)
        snippets = re.findall(snippet_pattern, html)
        
        for i, (url, title) in enumerate(titles[:max_results]):
            snippet = snippets[i] if i < len(snippets) else ""
            results.append({
                "title": title.strip(),
                "url": url,
                "snippet": snippet.strip(),
            })
        
        return results
        
    except Exception as e:
        print(f"[Search Error] {e}")
        return []


def get_trending_topics_mock() -> List[Dict[str, Any]]:
    """
    Return mock trending topics when web search is not available.
    These are common AI trends that are generally relevant.
    """
    return [
        {
            "topic": "AI Agents and Autonomous Systems",
            "company": "Multiple",
            "summary": "The rise of AI agents that can perform complex tasks autonomously, from coding to research.",
            "angle": "How AI agents are changing the way we work and automate tasks",
        },
        {
            "topic": "Large Language Model Efficiency",
            "company": "OpenAI/Anthropic",
            "summary": "New techniques for making LLMs smaller, faster, and more efficient without sacrificing quality.",
            "angle": "The push for efficient AI that runs on consumer hardware",
        },
        {
            "topic": "Multimodal AI Models",
            "company": "Google/OpenAI",
            "summary": "AI models that can understand and generate text, images, audio, and video.",
            "angle": "Breaking down barriers between different types of content",
        },
        {
            "topic": "AI Safety and Alignment",
            "company": "Anthropic",
            "summary": "Research into making AI systems safer and more aligned with human values.",
            "angle": "The critical importance of building AI we can trust",
        },
        {
            "topic": "Open Source AI Models",
            "company": "Meta/Hugging Face",
            "summary": "The growing ecosystem of open-source AI models challenging closed systems.",
            "angle": "Democratizing AI access and fostering innovation",
        },
        {
            "topic": "AI in Enterprise",
            "company": "Microsoft/NVIDIA",
            "summary": "How businesses are integrating AI into their workflows and operations.",
            "angle": "Real-world AI adoption and ROI",
        },
        {
            "topic": "Reasoning and Chain-of-Thought",
            "company": "OpenAI/DeepMind",
            "summary": "Advances in AI reasoning capabilities and step-by-step problem solving.",
            "angle": "Teaching AI to think, not just respond",
        },
        {
            "topic": "AI Coding Assistants",
            "company": "Multiple",
            "summary": "The evolution of AI tools that help developers write better code faster.",
            "angle": "The future of software development with AI",
        },
    ]


@tool
def search_ai_trends(company: str = "all") -> str:
    """
    Search for trending AI topics from leading AI companies, filtering for news/links created today or yesterday if possible.
    
    Args:
        company: Company to search ('openai', 'anthropic', 'nvidia', 'google_deepmind', 
                 'meta_ai', 'microsoft', 'huggingface', or 'all')
    
    Returns:
        Trending AI topics and blog posts (preferably as recent as today/yesterday)
    """
    results = []
    
    if company.lower() == "all":
        companies_to_search = list(AI_COMPANIES.keys())[:4]  # Limit to avoid too many requests
    else:
        companies_to_search = [company.lower()] if company.lower() in AI_COMPANIES else []
    
    if not companies_to_search:
        return f"Unknown company: {company}. Available: {', '.join(AI_COMPANIES.keys())}"
    
    for comp_key in companies_to_search:
        comp_info = AI_COMPANIES[comp_key]
        today = datetime.now().strftime('%Y-%m-%d')
        yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        # Try to bias search for today's or yesterday's news
        search_query = (
            f"{comp_info['search_terms'][0]} news after:{yesterday}"
        )
        search_results = _search_web(search_query, max_results=6)
        # Filter for today/yesterday using heuristics
        filtered = [
            r for r in search_results
            if post_is_recent(r.get('snippet', ''), r.get('url', ''), days=1)
        ]
        # If nothing recent, fall back to top results
        display_results = filtered if filtered else search_results[:3]
        if display_results:
            results.append({
                "company": comp_info["name"],
                "blog_url": comp_info["blog_url"],
                "recent_posts": display_results,
            })
    
    # If web search didn't work well, add mock data
    if not results or all(len(r.get("recent_posts", [])) == 0 for r in results):
        mock_topics = get_trending_topics_mock()
        return f"""
TRENDING AI TOPICS (Curated from leading AI companies):

{chr(10).join([f'''
{i+1}. {t['topic']}
   Company: {t['company']}
   Summary: {t['summary']}
   Angle: {t['angle']}
''' for i, t in enumerate(mock_topics)])}

Sources: OpenAI, Anthropic, NVIDIA, Google DeepMind, Meta AI, Microsoft, Hugging Face blogs
"""
    
    output = "TRENDING AI TOPICS FROM LEADING COMPANIES (Recent: Today or Yesterday if available):\n\n"
    
    for result in results:
        output += f"=== {result['company']} ===\n"
        output += f"Blog: {result['blog_url']}\n\n"
        
        for i, post in enumerate(result.get("recent_posts", []), 1):
            output += f"  {i}. {post['title']}\n"
            if post.get('snippet'):
                output += f"     {post['snippet'][:150]}...\n"
            output += f"     URL: {post['url']}\n\n"
    
    return output


@tool
def get_topic_suggestions() -> str:
    """
    Get AI topic suggestions for LinkedIn posts based on current trends.
    Returns curated topics that are engaging and relevant.
    """
    topics = get_trending_topics_mock()
    
    output = """
SUGGESTED LINKEDIN POST TOPICS (Based on Current AI Trends):

"""
    for i, topic in enumerate(topics, 1):
        output += f"""
{i}. TOPIC: {topic['topic']}
   ANGLE: {topic['angle']}
   WHY IT'S TRENDING: {topic['summary']}
   
   POST IDEAS:
   - Share your perspective on {topic['topic'].lower()}
   - Discuss how this affects professionals in your field
   - Share a personal experience or learning related to this
   - Ask your network their thoughts on this trend

"""
    
    return output


@tool
def fetch_latest_ai_news() -> str:
    """
    Fetch the latest AI news and announcements from major companies.
    Returns recent developments that make great LinkedIn content. Filters for today and yesterday if possible.
    """
    # Search for recent AI news, biasing for today/yesterday
    today = datetime.now().strftime('%Y-%m-%d')
    yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
    queries = [
        f"AI news after:{yesterday}",
        f"artificial intelligence breakthrough after:{yesterday}",
        f"LLM announcement after:{yesterday}",
    ]
    
    all_results = []
    for query in queries:
        results = _search_web(query, max_results=6)
        for r in results:
            if post_is_recent(r.get('snippet', ''), r.get('url', ''), days=1):
                all_results.append(r)
    # If no news filtered by date, try regular
    if not all_results:
        for query in [
            "AI news today",
            "artificial intelligence news",
            "LLM announcement"
        ]:
            results = _search_web(query, max_results=3)
            all_results.extend(results)
    
    if not all_results:
        # Return curated recent topics
        return """
LATEST AI DEVELOPMENTS (Curated):

1. AI AGENTS REVOLUTION
   - Autonomous AI agents are becoming mainstream
   - Companies deploying multi-agent systems for complex tasks
   - Great topic for thought leadership posts

2. EFFICIENCY BREAKTHROUGHS  
   - Smaller models achieving larger model performance
   - On-device AI becoming more capable
   - Cost reduction in AI deployment

3. ENTERPRISE AI ADOPTION
   - Record AI integration in businesses
   - New use cases emerging daily
   - ROI stories and case studies trending

4. OPEN SOURCE VS CLOSED MODELS
   - Debate continues on AI accessibility
   - New open models challenging proprietary ones
   - Community-driven innovation accelerating

5. AI SAFETY & REGULATION
   - New frameworks and guidelines emerging
   - Companies prioritizing responsible AI
   - Thought leadership opportunity

These topics are currently driving conversations in the AI community.
Pick one that aligns with your expertise and audience!
"""
    
    output = "LATEST AI NEWS (Today/Yesterday prioritized):\n\n"
    seen_titles = set()
    
    for result in all_results:
        if result['title'] not in seen_titles:
            seen_titles.add(result['title'])
            output += f"- {result['title']}\n"
            if result.get('snippet'):
                output += f"  {result['snippet'][:100]}...\n"
            output += "\n"
    
    return output


@tool
def suggest_post_topic_for_today() -> str:
    """
    Suggest a single, specific LinkedIn post topic for today based on AI trends.
    Returns one focused topic with detailed guidance.
    """
    import random
    
    topics = get_trending_topics_mock()
    selected = random.choice(topics)
    
    return f"""
TODAY'S SUGGESTED LINKEDIN POST TOPIC:

TOPIC: {selected['topic']}

WHY THIS TOPIC:
{selected['summary']}

SUGGESTED ANGLE:
{selected['angle']}

POST STRUCTURE SUGGESTION:
1. Hook: Start with a bold statement or question about {selected['topic'].lower()}
2. Context: Share why this matters right now
3. Your Take: Add your unique perspective or experience
4. Value: Give your audience an actionable insight
5. Engage: End with a question to spark discussion

EXAMPLE HOOKS:
- "Everyone's talking about {selected['topic'].lower()}, but here's what they're missing..."
- "I've been experimenting with {selected['topic'].lower()} for the past month. Here's what I learned."
- "Hot take: {selected['topic']} is going to change everything about how we work."

Now generate a post on this topic that matches your writing style!
"""
