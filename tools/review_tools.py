"""Tools for the Master/Review Agent."""

from langchain_core.tools import tool

from .linkedin_tools import load_writing_samples


@tool
def get_style_samples() -> str:
    """Get the user's writing samples for comparison during review."""
    samples = load_writing_samples()
    return f"USER'S ORIGINAL WRITING SAMPLES:\n\n{samples}"


@tool
def review_post_quality(post: str) -> str:
    """
    Review a generated post against quality criteria.
    
    Args:
        post: The generated post to review
        
    Returns:
        Quality assessment
    """
    criteria = """
    REVIEW CRITERIA:
    
    1. STRUCTURE CHECK:
       - Does it use short paragraphs?
       - Are there single-line statements for impact?
       - Is there visual spacing/breaks?
    
    2. FORMATTING CHECK:
       - Are bullet points used appropriately (→, •, numbers)?
       - Is the formatting consistent?
       - Is the length appropriate (100-200 words)?
    
    3. TONE CHECK:
       - Is it conversational, not corporate?
       - Is it direct and punchy?
       - Does it feel authentic?
    
    4. ENGAGEMENT CHECK:
       - Is there a strong hook in the first line?
       - Does it end with a question or call-to-action?
       - Would this encourage comments?
    
    5. VOICE MATCH:
       - Does it sound like the original samples?
       - Is the vocabulary similar?
       - Is the energy/attitude consistent?
    """
    
    return f"POST TO REVIEW:\n{post}\n\n{criteria}"


@tool 
def calculate_style_match_score(original_samples: str, generated_post: str) -> str:
    """
    Provide a framework for calculating how well the generated post matches the original style.
    
    Args:
        original_samples: The user's original writing samples
        generated_post: The AI-generated post
        
    Returns:
        Scoring framework
    """
    return f"""
STYLE MATCH SCORING FRAMEWORK:

ORIGINAL SAMPLES:
{original_samples[:500]}...

GENERATED POST:
{generated_post}

SCORING CRITERIA (Rate 1-10 for each):

1. STRUCTURAL SIMILARITY: ___/10
   - Paragraph length match
   - Line break patterns
   - Overall post length

2. FORMATTING MATCH: ___/10
   - Bullet style consistency
   - Emoji usage (if any)
   - Visual element placement

3. VOCABULARY ALIGNMENT: ___/10
   - Word choice similarity
   - Sentence complexity
   - Jargon/terminology use

4. TONE CONSISTENCY: ___/10
   - Energy level match
   - Formality level
   - Emotional undertones

5. ENGAGEMENT STYLE: ___/10
   - Hook style match
   - CTA style match
   - Question phrasing

TOTAL: ___/50
PASS THRESHOLD: 35/50 (70%)
"""
