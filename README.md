# 🦉 Mnemosyne

> *Named after the Greek goddess of memory and the mother of the Muses.*

**Mnemosyne** is a robust **ETL (Extract, Transform, Load) pipeline** designed to archive, structure, and preserve shared conversation histories from Large Language Models (Gemini/ChatGPT).

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Playwright](https://img.shields.io/badge/Playwright-Automation-green)
![Rich](https://img.shields.io/badge/CLI-Rich-purple)
![License](https://img.shields.io/badge/License-MIT-grey)

## 🚀 Why I Built This
As an AI Engineer, I generate valuable insights, prompts, and code snippets during my interactions with LLMs. However, browser-based history is ephemeral, hard to search, and locked inside a proprietary platform.

I engineered **Mnemosyne** to solve the "Data Ownership" problem:
1.  **Pipeline Automation:** Replaces manual copy-pasting with an automated Headless Browser pipeline.
2.  **Resilience:** Implements retry logic and anti-detection mechanisms (randomized delays) to handle network flakes and bot protections.
3.  **Knowledge Base Ready:** Exports unstructured HTML into clean **JSON** (for machines) and **Markdown** (for Obsidian/Notion).

## ⚡ Key Features (v2.1)
* **🛡️ Resilient Extraction:** Uses `Tenacity` to implement smart retry backoff strategies for network stability.
* **🎨 Rich CLI Dashboard:** Features beautiful progress bars, spinners, and summary tables using the `Rich` library.
* **🕵️‍♂️ Anti-Detection:** Uses randomized scrolling delays and User-Agent spoofing to mimic human behavior.
* **📊 Token Analytics:** Integrated `TikToken` estimation to track the "cost" and size of archived knowledge.

## 🛠️ Technical Stack
* **Playwright:** For reliable DOM navigation and handling dynamic JavaScript rendering (Infinite Scroll).
* **BeautifulSoup4:** For high-speed HTML parsing and text extraction.
* **Rich:** For terminal UI/UX.
* **Tenacity:** For error handling and retry logic.
* **TikToken:** For tokenizer analysis.

## ⚙️ Installation

1.  Clone the repository:
    ```bash
    git clone [https://github.com/sakarshiekhi/mnemosyne.git](https://github.com/sakarshiekhi/mnemosyne.git)
    cd mnemosyne
    ```

2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

3.  Install browser binaries:
    ```bash
    playwright install chromium
    ```

## 💻 Usage

### Basic Usage
Run the script and paste the shared chat URL when prompted:
```bash
python main.py