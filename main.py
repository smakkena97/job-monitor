#!/usr/bin/env python3
"""
Job Monitor — scrapes company careers pages for Data/Business Analyst postings.
Appends new jobs to job_log.txt and tracks seen jobs in state.json.
"""

import json
import os
from datetime import datetime
from pathlib import Path

from playwright.sync_api import sync_playwright

import config
from scrapers.exelon import ExelonScraper
from scrapers.osf import OSFScraper
from scrapers.nrg import NRGScraper
from scrapers.davita import DaVitaScraper
from scrapers.att import ATTScraper

BASE_DIR = Path(__file__).parent
STATE_FILE = BASE_DIR / "state.json"
LOG_FILE = BASE_DIR / "job_log.txt"

SCRAPER_MAP = {
    "Exelon": ExelonScraper,
    "OSF":    OSFScraper,
    "NRG":    NRGScraper,
    "DaVita": DaVitaScraper,
    "AT&T":   ATTScraper,
}


def load_state() -> dict:
    if STATE_FILE.exists():
        with open(STATE_FILE) as f:
            return json.load(f)
    return {c["name"]: [] for c in config.COMPANIES}


def save_state(state: dict):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)


def title_matches(title: str) -> bool:
    title_lower = title.lower()
    return any(jt.lower() in title_lower for jt in config.JOB_TITLES)


def location_ok(location: str) -> bool:
    """Return True if location passes the LOCATIONS filter."""
    if not config.LOCATIONS:
        return True  # no filter — accept all
    loc_lower = location.lower()
    return any(allowed.lower() in loc_lower for allowed in config.LOCATIONS)


def format_experience(exp) -> str:
    if exp is None:
        return "not specified"
    min_y, max_y = exp
    if max_y >= 99:
        return f"{min_y}+ years"
    return f"{min_y}-{max_y} years"


def append_log(run_time: str, new_jobs: list[dict]):
    with open(LOG_FILE, "a") as f:
        f.write(f"\n=== Run: {run_time} ===\n")
        if not new_jobs:
            f.write("No new jobs found.\n")
            return
        for job in new_jobs:
            exp_str = format_experience(job.get("experience"))
            f.write(f"[NEW] {job['company']} — {job['title']}")
            if job.get("location"):
                f.write(f" ({job['location']})")
            f.write("\n")
            f.write(f"  Experience required: {exp_str}\n")
            f.write(f"  Link: {job['url']}\n\n")


def run_scraper(scraper_cls, page, company_name: str) -> list[dict]:
    scraper = scraper_cls(page)
    try:
        return scraper.get_jobs()
    except Exception as e:
        print(f"[{company_name}] Fatal scraper error: {e}")
        return []


def main():
    state = load_state()
    run_time = datetime.now().strftime("%Y-%m-%d %H:%M")
    all_new_jobs = []

    print(f"Job Monitor starting — {run_time}")
    print(f"Filtering titles: {config.JOB_TITLES}")
    print(f"Experience range: {config.MIN_YEARS}–{config.MAX_YEARS} years")

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)

        for company in config.COMPANIES:
            name = company["name"]
            scraper_cls = SCRAPER_MAP.get(name)
            if not scraper_cls:
                print(f"[{name}] No scraper found, skipping.")
                continue

            print(f"\n[{name}] Scraping {company['url']} ...")
            context = browser.new_context(
                user_agent=(
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                )
            )
            page = context.new_page()

            raw_jobs = run_scraper(scraper_cls, page, name)
            context.close()

            print(f"[{name}] Raw jobs fetched: {len(raw_jobs)}")

            # Filter by title
            title_filtered = [j for j in raw_jobs if title_matches(j["title"])]
            print(f"[{name}] After title filter: {len(title_filtered)}")

            # Create a BaseScraper instance just for extract_experience
            from scrapers.base import BaseScraper

            class _TempScraper(BaseScraper):
                def get_jobs(self): return []

            _helper = _TempScraper.__new__(_TempScraper)

            # Filter by experience and location
            filtered = []
            for job in title_filtered:
                exp = _helper.extract_experience(job.get("description", "") + " " + job.get("title", ""))
                job["experience"] = exp
                if not _helper.passes_experience_filter(exp, config.MIN_YEARS, config.MAX_YEARS):
                    continue
                if not location_ok(job.get("location", "")):
                    continue
                filtered.append(job)

            print(f"[{name}] After experience+location filter: {len(filtered)}")

            # Diff against seen state
            seen_ids = set(state.get(name, []))
            new_jobs = [j for j in filtered if j["id"] not in seen_ids]
            print(f"[{name}] New jobs (not seen before): {len(new_jobs)}")

            for job in new_jobs:
                job["company"] = name
                all_new_jobs.append(job)

            # Update state: merge current IDs with previously seen ones
            current_ids = [j["id"] for j in raw_jobs]
            state[name] = list(seen_ids | set(current_ids))

        browser.close()

    # Log results
    append_log(run_time, all_new_jobs)
    save_state(state)

    print(f"\nDone. {len(all_new_jobs)} new job(s) logged to {LOG_FILE}")
    if all_new_jobs:
        for job in all_new_jobs:
            print(f"  • {job['company']} — {job['title']} | {job.get('location', 'N/A')} | {job['url']}")


if __name__ == "__main__":
    main()
