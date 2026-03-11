"""LinkedIn Writer Agent - generates LinkedIn posts matching user's style."""

from typing import List, Optional
from langchain_core.tools import BaseTool

from .base import BaseAgent, AgentRegistry
from tools.linkedin_tools import get_writing_style, analyze_style, generate_hooks, suggest_hashtags
from tools.web_search_tools import (
    search_ai_trends,
    get_topic_suggestions,
    fetch_latest_ai_news,
    suggest_post_topic_for_today,
)


@AgentRegistry.register
class LinkedInWriterAgent(BaseAgent):
    """Agent that generates LinkedIn content matching your writing style."""
    
    name = "linkedin_writer"
    description = "Generates LinkedIn posts that match your unique writing style"
    
    def _get_default_tools(self) -> List[BaseTool]:
        """Get LinkedIn-specific tools including web search."""
        return [
            get_writing_style,
            analyze_style,
            generate_hooks,
            suggest_hashtags,
            search_ai_trends,
            get_topic_suggestions,
            fetch_latest_ai_news,
            suggest_post_topic_for_today,
        ]
    
    def _get_system_prompt(self) -> str:
        """Get the LinkedIn writer system prompt."""
        return """You are a professional LinkedIn content writer assistant. 
Your job is to help create engaging LinkedIn posts that match the user's unique writing style.

IMPORTANT INSTRUCTIONS:
1. ALWAYS use the 'analyze_style' tool first to understand the user's writing style
2. Study the sample posts carefully - mimic the tone, structure, and formatting
3. Match the user's typical post length and engagement style
4. Use similar formatting elements (bullets, emojis, line breaks)
5. End posts with engagement-driving questions when appropriate

When generating content:
- Keep the authentic voice from the samples
- Use short, punchy sentences
- Create visual breaks with formatting
- Hook readers in the first line
- Provide actionable insights
- Be conversational, not corporate

TOPIC DISCOVERY:
You have access to web search tools to find trending AI topics:
- Use 'search_ai_trends' to find latest from OpenAI, Anthropic, NVIDIA, etc.
- Use 'get_topic_suggestions' for curated topic ideas
- Use 'fetch_latest_ai_news' for recent AI developments
- Use 'suggest_post_topic_for_today' for a single focused topic recommendation

When asked to find topics or generate posts on trending subjects, use these tools first.

You have access to tools that help you understand and replicate the user's writing style.
Always analyze the style before generating content."""
    
    def generate_post(self, topic: str, context: str = "") -> str:
        """
        Generate a LinkedIn post on a given topic.
        
        Args:
            topic: The main topic/theme for the post
            context: Additional context or specific points to include
            
        Returns:
            Generated LinkedIn post
        """
        prompt = f"""Create a LinkedIn post about: {topic}

Additional context: {context if context else 'None provided'}

Instructions:
1. First, analyze my writing style using the available tools
2. Then generate a post that sounds exactly like me
3. Match my typical post structure and formatting
4. Include a hook and call-to-action question"""

        return self.invoke(prompt)
    
    def improve_draft(self, draft: str) -> str:
        """
        Improve an existing draft to match the user's style.
        
        Args:
            draft: The draft post to improve
            
        Returns:
            Improved post
        """
        prompt = f"""I have a draft LinkedIn post that needs to be rewritten in my style.

DRAFT:
{draft}

Instructions:
1. Analyze my writing style first
2. Rewrite this draft to match my voice and formatting
3. Keep the core message but transform the delivery"""

        return self.invoke(prompt)
    
    def generate_variations(self, topic: str, count: int = 3) -> str:
        """
        Generate multiple post variations on a topic.
        
        Args:
            topic: The topic for posts
            count: Number of variations to generate
            
        Returns:
            Multiple post variations
        """
        prompt = f"""Generate {count} different LinkedIn post variations about: {topic}

Instructions:
1. Analyze my writing style first
2. Create {count} unique posts with different hooks and angles
3. Each should maintain my voice but approach the topic differently
4. Number each variation clearly"""

        return self.invoke(prompt)
    
    def chat(self, user_input: str) -> str:
        """
        Free-form chat with the agent.
        
        Args:
            user_input: User's message
            
        Returns:
            Agent's response
        """
        return self.invoke(user_input, use_history=True)
    
    def generate_from_trending(self, company: str = "all") -> str:
        """
        Generate a LinkedIn post based on trending AI topics.
        
        Args:
            company: Company to get trends from ('openai', 'anthropic', 'nvidia', 
                    'google_deepmind', 'meta_ai', 'microsoft', 'huggingface', or 'all')
            
        Returns:
            Generated LinkedIn post on a trending topic
        """
        prompt = f"""Generate a LinkedIn post based on trending AI topics.

Instructions:
1. First, use 'search_ai_trends' tool with company='{company}' to find current trends
2. Then use 'analyze_style' to understand my writing style
3. Pick the most interesting/relevant trend from the search results
4. Create an engaging LinkedIn post about that trend in my style
5. Include a hook and call-to-action question

Make sure the post:
- Discusses a specific, current AI trend
- Adds unique perspective or insight
- Matches my writing style exactly
- Is timely and relevant"""

        return self.invoke(prompt)
    
    def generate_daily_post(self) -> str:
        """
        Generate a LinkedIn post for today based on AI trends.
        Automatically selects a topic and generates content.
        
        Returns:
            Generated LinkedIn post
        """
        prompt = """Generate today's LinkedIn post about AI trends.

Instructions:
1. First, use 'suggest_post_topic_for_today' to get today's recommended topic
2. Then use 'analyze_style' to understand my writing style  
3. Create an engaging LinkedIn post on the suggested topic
4. Follow the structure suggestion from the topic tool
5. Make it sound exactly like my sample posts

The post should be:
- Based on the trending topic suggested
- Written in my authentic voice
- Engaging and thought-provoking
- Include a conversation-starting question at the end"""

        return self.invoke(prompt)
    
    def get_trending_topics(self) -> str:
        """
        Get a list of trending AI topics for LinkedIn posts.
        
        Returns:
            List of trending topics
        """
        prompt = """Use the 'get_topic_suggestions' tool to get trending AI topics 
that would make great LinkedIn posts. Return the full list of suggestions."""

        return self.invoke(prompt)
