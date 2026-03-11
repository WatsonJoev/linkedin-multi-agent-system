"""Helper utilities for the multi-agent system."""

import os
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any

# Get outputs directory
OUTPUTS_DIR = Path(__file__).parent.parent / "outputs"


def save_post_to_file(
    content: str,
    topic: str = "post",
    approved: bool = True,
    review: str = "",
    source: str = "",
    iterations: int = 1,
    format: str = "txt",
    output_dir: Optional[Path] = None,
) -> str:
    """
    Save a generated post to the outputs folder as a .txt file.
    
    Args:
        content: The post content to save
        topic: Topic or type of the post (used in filename)
        approved: Whether the post was approved
        review: The final review text
        source: Source of the topic (e.g., 'trending', 'daily', 'manual')
        iterations: Number of revision iterations
        
    Returns:
        Path to the saved file
    """
    if format == "md":
        return save_post_to_markdown(
            content, topic, approved, review, source, iterations, output_dir or None
        )
    # Ensure outputs directory exists
    out_dir = output_dir or OUTPUTS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    
    # Create filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Clean topic for filename (remove special chars, limit length)
    clean_topic = "".join(c if c.isalnum() or c in " -_" else "" for c in topic)
    clean_topic = clean_topic.replace(" ", "_")[:30]
    
    status = "approved" if approved else "draft"
    filename = f"{timestamp}_{clean_topic}_{status}.txt"
    filepath = (output_dir or OUTPUTS_DIR) / filename
    
    # Build file content
    file_content = f"""================================================================================
LINKEDIN POST - Generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
================================================================================

STATUS: {"APPROVED" if approved else "NEEDS REVIEW"}
SOURCE: {source if source else "Manual topic"}
TOPIC: {topic}
ITERATIONS: {iterations}

================================================================================
POST CONTENT
================================================================================

{content}

"""
    
    if review:
        file_content += f"""================================================================================
REVIEW NOTES
================================================================================

{review}
"""
    
    # Write to file
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(file_content)
    
    return str(filepath)


def save_result_to_file(
    result: Dict[str, Any],
    topic: str = "post",
    format: str = "txt",
    output_dir: Optional[Path] = None,
) -> str:
    """
    Save a result dictionary from master agent to file.

    Args:
        result: Result dict with 'final_content', 'approved', 'history', etc.
        topic: Topic description
        format: Output format - 'txt' or 'md'

    Returns:
        Path to saved file
    """
    content = result.get("final_content", "")
    approved = result.get("approved", False)
    iterations = result.get("iterations", 1)
    source = result.get("source", "")

    # Get last review from history
    review = ""
    if result.get("history"):
        review = result["history"][-1].get("review", "")

    out_dir = Path(output_dir) if output_dir else None
    if format == "md":
        return save_post_to_markdown(
            content=content,
            topic=topic,
            approved=approved,
            review=review,
            source=source,
            iterations=iterations,
            output_dir=out_dir,
        )
    return save_post_to_file(
        content=content,
        topic=topic,
        approved=approved,
        review=review,
        source=source,
        iterations=iterations,
        output_dir=out_dir,
    )


def print_header(title: str, width: int = 60):
    """Print a formatted header."""
    print("=" * width)
    print(f"[*] {title}")
    print("=" * width)


def print_separator(char: str = "-", width: int = 40):
    """Print a separator line."""
    print(char * width)


def safe_input(prompt: str, default: Optional[str] = None) -> str:
    """
    Get user input with optional default value.
    
    Args:
        prompt: Input prompt
        default: Default value if empty
        
    Returns:
        User input or default
    """
    result = input(prompt).strip()
    if not result and default is not None:
        return default
    return result


def save_post_to_markdown(
    content: str,
    topic: str = "post",
    approved: bool = True,
    review: str = "",
    source: str = "",
    iterations: int = 1,
    output_dir: Optional[Path] = None,
) -> str:
    """
    Save a generated post to the outputs folder as a .md file with YAML frontmatter.

    Args:
        content: The post content to save
        topic: Topic or type of the post
        approved: Whether the post was approved
        review: The final review text
        source: Source of the topic
        iterations: Number of revision iterations

    Returns:
        Path to the saved file
    """
    out_dir = output_dir or OUTPUTS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    clean_topic = "".join(c if c.isalnum() or c in " -_" else "" for c in topic)
    clean_topic = clean_topic.replace(" ", "_")[:30]
    status = "approved" if approved else "draft"
    filename = f"{timestamp}_{clean_topic}_{status}.md"
    filepath = out_dir / filename

    frontmatter = f"""---
title: LinkedIn Post - {topic}
date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
status: {"APPROVED" if approved else "NEEDS_REVIEW"}
source: {source or "Manual topic"}
iterations: {iterations}
---

"""
    body = f"# {topic}\n\n{content}"
    if review:
        body += f"\n\n---\n\n## Review Notes\n\n{review}"

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(frontmatter + body)

    return str(filepath)


def multiline_input(prompt: str, end_marker: str = "END") -> str:
    """
    Get multiline input from user.
    
    Args:
        prompt: Initial prompt
        end_marker: String to end input
        
    Returns:
        Combined multiline input
    """
    print(prompt)
    lines = []
    while True:
        line = input()
        if line.strip().upper() == end_marker.upper():
            break
        lines.append(line)
    return "\n".join(lines)
