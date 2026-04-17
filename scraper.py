#!/usr/bin/env python3
"""
=============================================================================
 Possession Certificate Form Field Scraper
=============================================================================
 Scrapes all input fields (text, select, radio, checkbox, textarea, etc.)
 from any government portal page — works with both static HTML and
 JavaScript-rendered pages.

 Usage:
   python3 scraper.py --url "https://your-govt-portal.gov.in/form-page"

 Optional flags:
   --output   : Output file path (default: form_fields.json)
   --csv      : Also save results as CSV
   --js       : Force Playwright (headless browser) for JS-heavy pages
   --headless : Run browser in headless mode (default True; use --no-headless to see browser)
=============================================================================
"""

import argparse
import json
import csv
import sys
import time
from urllib.parse import urljoin
import warnings
warnings.filterwarnings("ignore")

# ── Static scraping (requests + BeautifulSoup) ───────────────────────────────
def scrape_static(url: str) -> list[dict]:
    """Fetch page with requests and parse with BeautifulSoup."""
    import requests
    from bs4 import BeautifulSoup

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "en-IN,en;q=0.9",
    }

    print(f"[*] Fetching (static): {url}")
    resp = requests.get(url, headers=headers, timeout=30, verify=False)
    resp.raise_for_status()
    print(f"[✓] Status {resp.status_code} — {len(resp.text)} bytes received")

    soup = BeautifulSoup(resp.text, "lxml")
    return extract_fields(soup, url)


# ── JS-rendered scraping (Playwright) ─────────────────────────────────────────
def scrape_js(url: str, headless: bool = True, interactive: bool = False) -> list[dict]:
    """Fetch JS-rendered page using Playwright headless browser."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("[!] Playwright not available. Run: pip3 install playwright && python3 -m playwright install chromium")
        sys.exit(1)

    print(f"[*] Fetching (Playwright / {'headless' if headless else 'visible'}): {url}")

    with sync_playwright() as p:
        # Force visible browser if interactive
        if interactive:
            headless = False
        browser = p.chromium.launch(headless=headless)
        context = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            )
        )
        page = context.new_page()
        page.goto(url, wait_until="domcontentloaded")
        
        if interactive:
            print("\n" + "="*60)
            print("🛑 INTERACTIVE MODE 🛑")
            print("1. A browser window has opened.")
            print("2. Please log in and navigate to the Application Form.")
            print("3. Return to this terminal and press ENTER to start scraping.")
            print("="*60 + "\n")
            input(">>> Press ENTER when the form is fully loaded: ")
            html = page.content()
            final_url = page.url
        else:
            page.wait_for_timeout(2000)  # extra wait for lazy-loaded fields
            html = page.content()
            final_url = url
            
        browser.close()

    print(f"[✓] Page loaded — {len(html)} bytes received")

    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "lxml")
    return extract_fields(soup, final_url)


# ── Core field extractor ──────────────────────────────────────────────────────
def extract_fields(soup, base_url: str) -> list[dict]:
    """
    Walk the BeautifulSoup tree and extract every interactive form element.
    Returns a list of dicts, one per field.
    """
    fields = []

    # ── Find all <form> blocks (or treat whole page as one form) ──────────
    forms = soup.find_all("form")
    if not forms:
        print("[!] No <form> tags found — scanning entire page for inputs.")
        forms = [soup]          # treat whole page

    for form_idx, form in enumerate(forms):
        form_id   = form.get("id", f"form_{form_idx}")
        form_name = form.get("name", "")
        form_action = form.get("action", "")
        form_method = form.get("method", "GET").upper()

        print(f"\n  Form [{form_idx}]: id={form_id!r}  name={form_name!r}  "
              f"action={form_action!r}  method={form_method}")

        # ── <input> ──────────────────────────────────────────────────────
        for el in form.find_all("input"):
            field = _base(el, form_id, form_name)
            field["tag"]         = "input"
            field["input_type"]  = el.get("type", "text").lower()
            field["placeholder"] = el.get("placeholder", "")
            field["value"]       = el.get("value", "")
            field["required"]    = el.has_attr("required")
            field["readonly"]    = el.has_attr("readonly")
            field["disabled"]    = el.has_attr("disabled")
            field["pattern"]     = el.get("pattern", "")
            field["maxlength"]   = el.get("maxlength", "")
            field["label"]       = _label(soup, el)
            fields.append(field)

        # ── <select> ─────────────────────────────────────────────────────
        for el in form.find_all("select"):
            field = _base(el, form_id, form_name)
            field["tag"]      = "select"
            field["required"] = el.has_attr("required")
            field["disabled"] = el.has_attr("disabled")
            field["label"]    = _label(soup, el)
            field["options"]  = [
                {"value": o.get("value", ""), "text": o.get_text(strip=True)}
                for o in el.find_all("option")
            ]
            fields.append(field)

        # ── <textarea> ───────────────────────────────────────────────────
        for el in form.find_all("textarea"):
            field = _base(el, form_id, form_name)
            field["tag"]         = "textarea"
            field["placeholder"] = el.get("placeholder", "")
            field["required"]    = el.has_attr("required")
            field["disabled"]    = el.has_attr("disabled")
            field["rows"]        = el.get("rows", "")
            field["label"]       = _label(soup, el)
            fields.append(field)

        # ── <button> (submit buttons) ────────────────────────────────────
        for el in form.find_all("button"):
            field = _base(el, form_id, form_name)
            field["tag"]        = "button"
            field["input_type"] = el.get("type", "submit").lower()
            field["text"]       = el.get_text(strip=True)
            fields.append(field)

    # ── De-duplicate (same id+name can appear in nested forms) ───────────
    seen = set()
    unique = []
    for f in fields:
        key = (f.get("id"), f.get("name"), f.get("form_id"), f.get("tag"))
        if key not in seen:
            seen.add(key)
            unique.append(f)

    print(f"\n[✓] Total unique fields found: {len(unique)}")
    return unique


# ── Helpers ───────────────────────────────────────────────────────────────────
def _base(el, form_id: str, form_name: str) -> dict:
    """Build the common field dict from a BS4 element."""
    return {
        "form_id":   form_id,
        "form_name": form_name,
        "id":        el.get("id", ""),
        "name":      el.get("name", ""),
        "class":     " ".join(el.get("class", [])),
    }


def _label(soup, el) -> str:
    """
    Try to find the associated <label> for a given element.
    Checks: for= attribute, aria-label, aria-labelledby, title, placeholder.
    """
    el_id = el.get("id")
    if el_id:
        label_tag = soup.find("label", {"for": el_id})
        if label_tag:
            return label_tag.get_text(strip=True)

    # aria-label
    if el.get("aria-label"):
        return el["aria-label"]

    # aria-labelledby
    labelledby = el.get("aria-labelledby")
    if labelledby:
        ref = soup.find(id=labelledby)
        if ref:
            return ref.get_text(strip=True)

    # title attribute
    if el.get("title"):
        return el["title"]

    # Walk up to find a wrapping <label>
    for parent in el.parents:
        if parent.name == "label":
            return parent.get_text(strip=True)
        if parent.name in ("form", "body", "html"):
            break

    return ""


# ── Output helpers ─────────────────────────────────────────────────────────────
def save_json(fields: list[dict], path: str):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(fields, f, ensure_ascii=False, indent=2)
    print(f"[✓] JSON saved → {path}")


def save_csv(fields: list[dict], path: str):
    if not fields:
        return
    # Collect ALL possible keys across all field dicts (some have 'options', some have 'rows', etc.)
    all_keys: list[str] = []
    seen_keys: set[str] = set()
    for f in fields:
        for k in f.keys():
            if k not in seen_keys:
                all_keys.append(k)
                seen_keys.add(k)

    flat_rows = []
    for f in fields:
        row = dict(f)
        # Flatten options list
        if "options" in row and isinstance(row["options"], list):
            row["options"] = " | ".join(
                f"{o['value']}:{o['text']}" for o in row["options"]
            )
        # Ensure all keys present
        for k in all_keys:
            row.setdefault(k, "")
        flat_rows.append(row)

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=all_keys, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(flat_rows)
    print(f"[✓] CSV saved  → {path}")


def print_summary(fields: list[dict]):
    """Print a human-readable table to stdout."""
    print("\n" + "=" * 80)
    print(f"{'#':<4} {'Tag':<10} {'Type':<12} {'Name':<30} {'Label'}")
    print("=" * 80)
    for i, f in enumerate(fields, 1):
        tag   = f.get("tag", "")
        itype = f.get("input_type", "")
        name  = f.get("name", "") or f.get("id", "")
        label = f.get("label", "") or f.get("text", "")
        print(f"{i:<4} {tag:<10} {itype:<12} {name:<30} {label[:50]}")
    print("=" * 80)


# ── CLI entry point ────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="Scrape form input fields from a government portal page."
    )
    parser.add_argument(
        "--url", required=True,
        help="Full URL of the form page to scrape"
    )
    parser.add_argument(
        "--output", default="form_fields.json",
        help="Output JSON file path (default: form_fields.json)"
    )
    parser.add_argument(
        "--csv", action="store_true",
        help="Also export results as CSV"
    )
    parser.add_argument(
        "--js", action="store_true",
        help="Use Playwright (headless browser) for JavaScript-rendered pages"
    )
    parser.add_argument(
        "--no-headless", dest="headless", action="store_false", default=True,
        help="Show the browser window (only relevant with --js)"
    )
    parser.add_argument(
        "--interactive", action="store_true",
        help="Open browser and wait for user to log in/navigate before scraping"
    )
    args = parser.parse_args()

    print("\n" + "=" * 60)
    print("  Possession Certificate Form Field Scraper")
    print("=" * 60)

    if args.js or args.interactive:
        fields = scrape_js(args.url, headless=args.headless, interactive=args.interactive)
    else:
        try:
            fields = scrape_static(args.url)
        except Exception as e:
            print(f"[!] Static fetch failed: {e}")
            print("[*] Retrying with Playwright (JS mode)...")
            fields = scrape_js(args.url, headless=args.headless)

    if not fields:
        print("[✗] No form fields were found. Try --js flag for JS-rendered pages.")
        sys.exit(1)

    print_summary(fields)
    save_json(fields, args.output)

    if args.csv:
        csv_path = args.output.replace(".json", ".csv")
        save_csv(fields, csv_path)

    print(f"\n[✓] Done. {len(fields)} fields extracted.")


if __name__ == "__main__":
    main()
