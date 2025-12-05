import json
import time
import sys
import argparse
import os
import re
import random  # Added for randomized delays
from datetime import datetime
from urllib.parse import urlparse
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

# Professional UI & Resilience Libraries
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint
from tenacity import retry, stop_after_attempt, wait_fixed, retry_if_exception_type

# Optional AI Tokenizer
try:
    import tiktoken
except ImportError:
    tiktoken = None

# --- Global Config ---
console = Console()
OUTPUT_DIR = 'downloads'

def setup_directories():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

def sanitize_filename(filename: str) -> str:
    """Clean filename for file system safety."""
    invalid_chars = r'[<>:"/\\|?*]'
    sanitized = re.sub(invalid_chars, '', filename)
    sanitized = sanitized.strip('. ')
    return sanitized[:100]

def count_tokens(text: str, model: str = "gpt-3.5-turbo") -> int:
    """Estimate token count."""
    if tiktoken is None:
        return len(text) // 4
    try:
        encoding = tiktoken.encoding_for_model(model)
        return len(encoding.encode(text))
    except Exception:
        return len(text) // 4

def save_as_markdown(data: dict, filename: str):
    """Export the chat as a readable Markdown file."""
    md_content = f"# {data['title']}\n\n"
    md_content += f"**URL:** {data['url']}\n"
    md_content += f"**Date:** {data['timestamp']}\n"
    md_content += f"**Tokens:** {data['token_count']:,}\n"
    md_content += "---\n\n"
    md_content += data['full_text']
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(md_content)

@retry(stop=stop_after_attempt(3), wait=wait_fixed(5))  # Increased wait time on retry to 5s
def extract_content(url: str, headless: bool = True) -> dict:
    """
    Extracts content using Playwright with HUMAN-LIKE DELAYS.
    """
    start_time = datetime.now()
    
    with sync_playwright() as p:
        # Add arguments to make the browser look more like a real user agent
        browser = p.chromium.launch(headless=headless, args=["--disable-blink-features=AutomationControlled"])
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        
        try:
            # 1. Navigation
            console.log(f"[dim]Navigating to URL...[/dim]")
            page.goto(url, wait_until='domcontentloaded', timeout=60000)
            
            # Initial human wait (2 to 4 seconds)
            time.sleep(random.uniform(2.0, 4.0))

            # 2. Handle Popups (Consent)
            try:
                accept_btn = page.query_selector('button:has-text("Accept all"), [aria-label="Accept all"]')
                if accept_btn:
                    accept_btn.click()
                    time.sleep(1.0) # Short wait after clicking
            except Exception:
                pass

            # 3. Dynamic Scrolling with Rich Progress Bar
            last_height = 0
            no_change_count = 0
            max_scrolls = 50
            
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TaskProgressColumn(),
                console=console
            ) as progress:
                task = progress.add_task("[cyan]Scrolling safely...", total=max_scrolls)
                
                for i in range(max_scrolls):
                    # Scroll down by a random amount (simulating mouse wheel)
                    scroll_amount = random.randint(1500, 2500)
                    page.evaluate(f"window.scrollBy(0, {scroll_amount})")
                    
                    # RANDOM DELAY: Wait between 1.5 and 3.5 seconds
                    # This prevents the "Machine-Gun" scrolling that triggers DDoS protection
                    sleep_time = random.uniform(1.5, 3.5)
                    time.sleep(sleep_time)
                    
                    current_len = len(page.evaluate("document.body.innerText"))
                    
                    if current_len > last_height:
                        last_height = current_len
                        no_change_count = 0
                        progress.update(task, advance=1, description=f"[green]Loaded {current_len:,} chars...")
                    else:
                        no_change_count += 1
                        progress.update(task, advance=1, description="[yellow]Waiting for content...")
                    
                    if no_change_count >= 5:
                        progress.update(task, completed=max_scrolls, description="[bold green]Scroll Complete")
                        break
            
            # 4. Parsing
            html = page.content()
            soup = BeautifulSoup(html, 'html.parser')
            
            title = soup.title.string if soup.title else 'Unknown Chat'
            text_content = soup.get_text(separator='\n', strip=True)
            
            # Metadata
            token_count = count_tokens(text_content)
            total_time = (datetime.now() - start_time).total_seconds()
            
            return {
                'url': url,
                'title': title,
                'full_text': text_content,
                'token_count': token_count,
                'extraction_time': total_time,
                'timestamp': datetime.now().isoformat()
            }

        except Exception as e:
            console.print(f"[bold red]Error:[/bold red] {e}")
            raise e # Trigger retry
        finally:
            browser.close()

def main():
    parser = argparse.ArgumentParser(description="Professional Gemini Chat Archiver")
    parser.add_argument("--url", help="Shared Chat URL")
    parser.add_argument("--visible", action="store_true", help="Show browser window (debug mode)")
    parser.add_argument("--markdown", action="store_true", default=True, help="Save as Markdown (Default: True)")
    args = parser.parse_args()

    setup_directories()

    # Banner
    console.print(Panel.fit("[bold cyan]Gemini Archiver v2.1 (Safe Mode)[/bold cyan]\n[dim]Automated Knowledge Extraction Pipeline[/dim]"))

    target_url = args.url
    if not target_url:
        target_url = console.input("[bold yellow]Enter URL:[/bold yellow] ").strip()

    # Extraction
    try:
        data = extract_content(target_url, headless=not args.visible)
    except Exception:
        console.print("[bold red]Failed after 3 retries. Check URL or Internet.[/bold red]")
        sys.exit(1)
    
    # Saving
    safe_title = sanitize_filename(data['title'])
    json_path = os.path.join(OUTPUT_DIR, f"{safe_title}.json")
    md_path = os.path.join(OUTPUT_DIR, f"{safe_title}.md")
    
    # Save JSON
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        
    # Save Markdown
    if args.markdown:
        save_as_markdown(data, md_path)

    # Summary Table
    table = Table(title="Extraction Summary", show_header=True, header_style="bold magenta")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    
    table.add_row("Title", data['title'])
    table.add_row("Tokens (Est.)", f"{data['token_count']:,}")
    table.add_row("Time Taken", f"{data['extraction_time']:.2f}s")
    table.add_row("JSON File", json_path)
    if args.markdown:
        table.add_row("Markdown File", md_path)

    console.print("\n")
    console.print(table)
    console.print(f"\n[bold green]✓ Done.[/bold green]")

if __name__ == "__main__":
    main()