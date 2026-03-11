"""
Multi-Agent System
==================
Main entry point for the multi-agent system.
Currently supports LinkedIn content writing with extensible architecture.

Non-interactive usage:
  python main.py --topic "AI agents" --source all --output outputs/
  python main.py --daily --output outputs/
  python main.py --trending --source openai --format md
"""

import argparse
import os
import sys
from pathlib import Path

# Add project root to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from openai import RateLimitError

from config import get_settings
from orchestrator import get_orchestrator
from agents import LinkedInWriterAgent, MasterAgent, AgentRegistry
from utils.helpers import print_header, print_separator, safe_input, save_result_to_file, save_post_to_file


def setup_api_key() -> bool:
    """
    Ensure API key is available.
    
    Returns:
        True if API key is set
    """
    if os.getenv("OPENROUTER_API_KEY"):
        return True
    
    print("[!] Warning: OPENROUTER_API_KEY not found in environment variables.")
    print("Please add it to a .env file in this directory.\n")
    api_key = input("Enter your OpenRouter API key (or press Enter to skip): ").strip()
    
    if api_key:
        os.environ["OPENROUTER_API_KEY"] = api_key
        return True
    
    print("No API key provided. Exiting.")
    return False


def select_agent(orchestrator) -> str:
    """
    Display agent selection menu.
    
    Args:
        orchestrator: The orchestrator instance
        
    Returns:
        Selected agent name
    """
    agents = orchestrator.list_agents()
    
    if not agents:
        print("[!] No agents available.")
        return ""
    
    print("\n[i] Available agents:")
    for i, agent_info in enumerate(agents, 1):
        default_marker = " (default)" if agent_info.get("is_default") else ""
        print(f"{i}. {agent_info['name']}: {agent_info['description']}{default_marker}")
    
    choice = safe_input(f"\nSelect agent (1-{len(agents)}, default 1): ", "1")
    
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(agents):
            return agents[idx]["name"]
    except ValueError:
        pass
    
    return agents[0]["name"]


def run_linkedin_menu(master_agent: MasterAgent, linkedin_agent: LinkedInWriterAgent):
    """
    Run the LinkedIn agent interactive menu with Master agent review.
    
    Args:
        master_agent: Master agent for review
        linkedin_agent: LinkedIn writer agent instance
    """
    while True:
        print_separator()
        print("LinkedIn Writer Options (with Master Review):")
        print("")
        print("[TRENDING TOPICS - Auto-generated from AI news]")
        print("1. Generate from AI trends (auto-picks topic)")
        print("2. Generate today's post (daily AI topic)")
        print("3. Browse trending topics")
        print("")
        print("[MANUAL TOPIC]")
        print("4. Generate post on custom topic")
        print("5. Improve a draft")
        print("6. Generate multiple variations")
        print("")
        print("[OTHER]")
        print("7. Quick generate (no review)")
        print("8. Chat with agent")
        print("9. Back to main menu")
        print_separator()
        
        choice = safe_input("\nYour choice (1-9): ")
        
        if choice == "1":
            # Generate from trending AI topics
            print("\n[i] Available sources: openai, anthropic, nvidia, google_deepmind, meta_ai, microsoft, huggingface, all")
            company = safe_input("Select source (default 'all'): ", "all")
            
            print(f"\n[...] Fetching AI trends from {company} and generating post...\n")
            try:
                result = master_agent.generate_from_trending_and_review(company)
                
                print("\n" + "=" * 50)
                print(f"TRENDING AI POST (Approved: {result['approved']}, Iterations: {result['iterations']})")
                print(f"Source: {result.get('source', 'AI Trends')}")
                print("=" * 50)
                print(result["final_content"])
                print("=" * 50)
                
                if result["history"]:
                    print("\nFINAL REVIEW:")
                    print("-" * 40)
                    print(result["history"][-1]["review"])
                
                # Save to file
                filepath = save_result_to_file(result, topic=f"trending_{company}")
                print(f"\n[SAVED] Post saved to: {filepath}\n")
                
            except RateLimitError:
                print("[ERROR] All models rate limited. Please try again later.\n")
            except Exception as e:
                print(f"[ERROR] {e}\n")
        
        elif choice == "2":
            # Generate today's daily post
            print("\n[...] Getting today's AI topic and generating post...\n")
            try:
                result = master_agent.generate_daily_post_and_review()
                
                print("\n" + "=" * 50)
                print(f"TODAY'S POST (Approved: {result['approved']}, Iterations: {result['iterations']})")
                print("=" * 50)
                print(result["final_content"])
                print("=" * 50)
                
                if result["history"]:
                    print("\nFINAL REVIEW:")
                    print("-" * 40)
                    print(result["history"][-1]["review"])
                
                # Save to file
                filepath = save_result_to_file(result, topic="daily_ai_post")
                print(f"\n[SAVED] Post saved to: {filepath}\n")
                
            except RateLimitError:
                print("[ERROR] All models rate limited. Please try again later.\n")
            except Exception as e:
                print(f"[ERROR] {e}\n")
        
        elif choice == "3":
            # Browse trending topics
            print("\n[...] Fetching trending AI topics...\n")
            try:
                result = linkedin_agent.get_trending_topics()
                print("\n" + "=" * 50)
                print("TRENDING AI TOPICS FOR LINKEDIN:")
                print("=" * 50)
                print(result)
                print("=" * 50 + "\n")
            except RateLimitError:
                print("[ERROR] Rate limited. Please try again later.\n")
            except Exception as e:
                print(f"[ERROR] {e}\n")
                
        elif choice == "4":
            # Manual topic entry
            topic = input("\nEnter the topic for your post: ").strip()
            context = input("Any additional context? (press Enter to skip): ").strip()
            
            print("\n[...] Generating and reviewing post...\n")
            try:
                result = master_agent.generate_and_review_post(topic, context)
                
                print("\n" + "=" * 50)
                print(f"FINAL POST (Approved: {result['approved']}, Iterations: {result['iterations']})")
                print("=" * 50)
                print(result["final_content"])
                print("=" * 50)
                
                if result["history"]:
                    print("\nFINAL REVIEW:")
                    print("-" * 40)
                    print(result["history"][-1]["review"])
                
                # Save to file
                filepath = save_result_to_file(result, topic=topic)
                print(f"\n[SAVED] Post saved to: {filepath}\n")
                
            except RateLimitError:
                print("[ERROR] All models rate limited. Please try again later.\n")
            except Exception as e:
                print(f"[ERROR] {e}\n")
                
        elif choice == "5":
            print("\nPaste your draft (enter 'END' on a new line when done):")
            lines = []
            while True:
                line = input()
                if line.strip().upper() == "END":
                    break
                lines.append(line)
            draft = "\n".join(lines)
            
            print("\n[...] Improving and reviewing draft...\n")
            try:
                result = master_agent.improve_and_review_draft(draft)
                
                print("\n" + "=" * 50)
                print(f"IMPROVED POST (Approved: {result['approved']}, Iterations: {result['iterations']})")
                print("=" * 50)
                print(result["final_content"])
                print("=" * 50)
                
                if result["history"]:
                    print("\nFINAL REVIEW:")
                    print("-" * 40)
                    print(result["history"][-1]["review"])
                
                # Save to file
                filepath = save_result_to_file(result, topic="improved_draft")
                print(f"\n[SAVED] Post saved to: {filepath}\n")
                
            except RateLimitError:
                print("[ERROR] All models rate limited. Please try again later.\n")
            except Exception as e:
                print(f"[ERROR] {e}\n")
                
        elif choice == "6":
            topic = input("\nEnter the topic: ").strip()
            count_str = safe_input("How many variations? (default 3): ", "3")
            count = int(count_str) if count_str.isdigit() else 3
            
            print("\n[...] Generating and reviewing variations...\n")
            try:
                result = master_agent.generate_and_review_variations(topic, count)
                
                print("\n" + "=" * 50)
                print(f"VARIATIONS (Approved: {result['approved']})")
                print("=" * 50)
                print(result["variations"])
                print("=" * 50)
                print("\nREVIEW:")
                print("-" * 40)
                print(result["review"])
                
                # Save variations to file
                filepath = save_post_to_file(
                    content=result["variations"],
                    topic=f"variations_{topic}",
                    approved=result["approved"],
                    review=result["review"],
                    source="Variations",
                    iterations=1,
                )
                print(f"\n[SAVED] Variations saved to: {filepath}\n")
                
            except RateLimitError:
                print("[ERROR] All models rate limited. Please try again later.\n")
            except Exception as e:
                print(f"[ERROR] {e}\n")
        
        elif choice == "7":
            # Quick generate without review
            print("\n[i] Quick generate options:")
            print("1. From trending topics")
            print("2. From custom topic")
            quick_choice = safe_input("Your choice (1-2): ", "1")
            
            if quick_choice == "1":
                print("\n[...] Quick generating from trending topics (no review)...\n")
                try:
                    result = linkedin_agent.generate_from_trending()
                    print("\n" + "=" * 40)
                    print("GENERATED POST (unreviewed):")
                    print("=" * 40)
                    print(result)
                    print("=" * 40 + "\n")
                except RateLimitError:
                    print("[ERROR] Rate limited. Please try again later.\n")
                except Exception as e:
                    print(f"[ERROR] {e}\n")
            else:
                topic = input("\nEnter the topic for your post: ").strip()
                context = input("Any additional context? (press Enter to skip): ").strip()
                
                print("\n[...] Quick generating post (no review)...\n")
                try:
                    result = linkedin_agent.generate_post(topic, context)
                    print("\n" + "=" * 40)
                    print("GENERATED POST (unreviewed):")
                    print("=" * 40)
                    print(result)
                    print("=" * 40 + "\n")
                except RateLimitError:
                    print("[ERROR] Rate limited. Please try again later.\n")
                except Exception as e:
                    print(f"[ERROR] {e}\n")
                
        elif choice == "8":
            print("\nChat mode - type 'back' to return to menu")
            while True:
                user_input = input("\nYou: ").strip()
                if user_input.lower() == "back":
                    break
                try:
                    result = linkedin_agent.chat(user_input)
                    print(f"\nAgent: {result}")
                except RateLimitError:
                    print("[ERROR] Rate limited. Please wait a moment.")
                except Exception as e:
                    print(f"[ERROR] {e}")
                    
        elif choice == "9":
            break
        else:
            print("\n[!] Invalid choice. Please enter 1-9.")


def main():
    """Main entry point."""
    settings = get_settings()
    
    print_header("Multi-Agent System (OpenRouter)")
    print("\nThis system supports multiple AI agents for various tasks.")
    print("Currently available: LinkedIn Content Writer")
    print("Powered by OpenRouter API.\n")
    
    # Setup API key
    if not setup_api_key():
        return
    
    # Initialize orchestrator
    orchestrator = get_orchestrator()
    
    # Create agents with default free model
    print(f"[+] Initializing agents with model: {settings.default_model}")
    print(f"    (Falls back to {settings.fallback_model} if rate limited)")
    try:
        # Create LinkedIn agent first
        linkedin_agent = orchestrator.create_agent("linkedin_writer")
        
        # Create Master agent and connect it to LinkedIn agent
        master_agent = orchestrator.create_agent("master", set_default=True)
        master_agent.set_linkedin_agent(linkedin_agent)
        
        print("[OK] Agents ready!")
        print(f"    - Master Agent (controls and reviews)")
        print(f"    - LinkedIn Writer Agent (generates content)\n")
    except Exception as e:
        print(f"[ERROR] Failed to initialize agents: {e}")
        return
    
    # Main menu loop
    while True:
        print_separator("=", 50)
        print("MAIN MENU")
        print_separator("=", 50)
        print("1. LinkedIn Content Writer (with Master Review)")
        print("2. List all agents")
        print("3. Exit")
        print_separator()
        
        choice = safe_input("\nYour choice (1-3): ")
        
        if choice == "1":
            linkedin = orchestrator.get_agent("linkedin_writer")
            master = orchestrator.get_agent("master")
            if linkedin and master:
                run_linkedin_menu(master, linkedin)
            else:
                print("[ERROR] Required agents not available.")
                
        elif choice == "2":
            agents = orchestrator.list_agents()
            print("\n[i] Registered Agents:")
            for info in agents:
                default = " [DEFAULT]" if info.get("is_default") else ""
                print(f"  - {info['name']}: {info['description']}{default}")
                print(f"    Model: {info['model']}")
                print(f"    Tools: {', '.join(info['tools'])}")
            print()
            
        elif choice == "3":
            print("\n[*] Goodbye!")
            break
        else:
            print("\n[!] Invalid choice. Please enter 1-3.")


def run_non_interactive(args, master_agent: MasterAgent, output_dir: Path, fmt: str):
    """Run a single generation task from CLI args."""
    try:
        if args.daily:
            result = master_agent.generate_daily_post_and_review()
            topic = "daily_ai_post"
        elif args.trending:
            source = args.source or "all"
            result = master_agent.generate_from_trending_and_review(company=source)
            topic = f"trending_{source}"
        elif args.topic:
            result = master_agent.generate_and_review_post(
                topic=args.topic,
                context=args.context or "",
            )
            topic = args.topic
        else:
            print("[ERROR] Specify --topic, --daily, or --trending")
            return 1

        print("\n" + "=" * 50)
        print(f"RESULT (Approved: {result['approved']}, Iterations: {result['iterations']})")
        print("=" * 50)
        print(result["final_content"])
        print("=" * 50)

        out_path = Path(output_dir) if output_dir else None
        filepath = save_result_to_file(result, topic=topic, format=fmt, output_dir=out_path)
        print(f"\n[SAVED] Post saved to: {filepath}\n")
        return 0
    except RateLimitError:
        print("[ERROR] All models rate limited. Please try again later.")
        return 1
    except Exception as e:
        print(f"[ERROR] {e}")
        return 1


def parse_args():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Multi-Agent LinkedIn Content Writer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --topic "AI in healthcare"
  python main.py --daily --output ./outputs
  python main.py --trending --source openai --format md
  python main.py                    # Interactive menu
        """,
    )
    parser.add_argument("--topic", "-t", help="Topic for post (non-interactive)")
    parser.add_argument("--context", "-c", help="Additional context for the post")
    parser.add_argument("--daily", "-d", action="store_true", help="Generate today's AI topic post")
    parser.add_argument("--trending", action="store_true", help="Generate from trending AI topics")
    parser.add_argument(
        "--source", "-s",
        default="all",
        help="Trend source: openai, anthropic, nvidia, google_deepmind, meta_ai, microsoft, huggingface, all",
    )
    parser.add_argument("--output", "-o", help="Output directory (default: outputs/)")
    parser.add_argument("--format", "-f", choices=["txt", "md"], default="txt", help="Output format")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    if args.topic or args.daily or args.trending:
        if not setup_api_key():
            sys.exit(1)
        orchestrator = get_orchestrator()
        linkedin_agent = orchestrator.create_agent("linkedin_writer")
        master_agent = orchestrator.create_agent("master", set_default=True)
        master_agent.set_linkedin_agent(linkedin_agent)
        sys.exit(run_non_interactive(args, master_agent, args.output, args.format))
    else:
        main()
