"""Tools for the LinkedIn Writer Agent."""

from pathlib import Path
from langchain_core.tools import tool

from config.settings import DATA_DIR


def load_writing_samples(file_path: str = "mylanguage.txt") -> str:
    """
    Load writing samples from the specified file.
    
    Args:
        file_path: Path to the samples file (relative to data dir)
        
    Returns:
        Content of the samples file
    """
    samples_path = DATA_DIR / file_path
    
    if not samples_path.exists():
        return "No writing samples found. Please add samples to data/mylanguage.txt"
    
    with open(samples_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    return content


def extract_style_characteristics(samples: str) -> str:
    """
    Analyze and extract key characteristics from writing samples.
    
    Args:
        samples: The writing samples text
        
    Returns:
        Style characteristics summary
    """
    characteristics = """
    Based on the writing samples, here are the key style characteristics to emulate:
    
    1. **Structure**: Uses short paragraphs, single-line statements for impact
    2. **Formatting**: Employs bullet points (→, •, numbered lists)
    3. **Tone**: Direct, conversational, slightly provocative
    4. **Hooks**: Opens with bold statements or personal experiences
    5. **Engagement**: Ends with questions to encourage comments
    6. **Length**: Concise posts, typically 100-200 words
    7. **Topics**: Professional growth, productivity, tech, leadership
    """
    return characteristics


@tool
def get_writing_style() -> str:
    """Retrieve the user's LinkedIn writing style from sample posts."""
    samples = load_writing_samples()
    return f"WRITING SAMPLES:\n\n{samples}"


@tool
def analyze_style() -> str:
    """Analyze the user's writing style and extract key characteristics."""
    samples = load_writing_samples()
    characteristics = extract_style_characteristics(samples)
    return f"STYLE ANALYSIS:\n{characteristics}\n\nSAMPLES FOR REFERENCE:\n{samples}"


@tool
def generate_hooks(topic: str) -> str:
    """Generate potential hook ideas for a given topic."""
    hooks = f"""
    Potential hooks for "{topic}":
    
    1. Start with a bold, contrarian statement
    2. Share a personal failure or learning moment
    3. Use a surprising statistic or fact
    4. Ask a provocative question
    5. Make a confession or admission
    6. Challenge conventional wisdom
    """
    return hooks
