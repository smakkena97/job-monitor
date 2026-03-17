import hashlib
from .base import BaseScraper

# AT&T uses Phenom People ATS
SEARCH_URLS = [
    "https://www.att.jobs/search-jobs/data analyst",
    "https://www.att.jobs/search-jobs/business analyst",
    # Alternate search format
    "https://www.att.jobs/search-jobs?keywords=data+analyst",
    "https://www.att.jobs/search-jobs?keywords=business+analyst",
]


class ATTScraper(BaseScraper):

    def get_jobs(self) -> list[dict]:
        jobs = []
        seen = set()

        for url in SEARCH_URLS:
            try:
                self.page.goto(url, wait_until="networkidle", timeout=30000)
                self.page.wait_for_timeout(4000)

                # Phenom People / AT&T selectors
                cards = self.page.query_selector_all(
                    ".job-title a, [class*='job-title'] a, "
                    "a[href*='/job/'], a[href*='/jobs/'], "
                    "h2 a, h3 a, h4 a"
                )

                for card in cards:
                    title = (card.inner_text() or "").strip()
                    href = card.get_attribute("href") or ""
                    if not title or len(title) < 4 or href in seen:
                        continue
                    seen.add(href)

                    job_id = hashlib.md5((href or title).encode()).hexdigest()[:12]
                    full_url = href if href.startswith("http") else f"https://www.att.jobs{href}"

                    location = ""
                    try:
                        parent = card.evaluate_handle(
                            "el => el.closest('li, article, .job-card, [class*=\"result\"]')"
                        )
                        loc_el = parent.query_selector(
                            ".location, [class*='location'], [class*='city']"
                        )
                        if loc_el:
                            location = (loc_el.inner_text() or "").strip()
                    except Exception:
                        pass

                    jobs.append({
                        "id": job_id,
                        "title": title,
                        "url": full_url,
                        "location": location,
                        "description": title,
                    })
            except Exception as e:
                print(f"[AT&T] Error on {url}: {e}")

        return jobs
