import hashlib
from .base import BaseScraper

# DaVita uses SmartRecruiters ATS
SEARCH_URLS = [
    "https://careers.davita.com/jobs?search=data+analyst",
    "https://careers.davita.com/jobs?search=business+analyst",
    # SmartRecruiters hosted variant
    "https://jobs.smartrecruiters.com/DaVita/?search=data+analyst",
    "https://jobs.smartrecruiters.com/DaVita/?search=business+analyst",
]


class DaVitaScraper(BaseScraper):

    def get_jobs(self) -> list[dict]:
        jobs = []
        seen = set()

        for url in SEARCH_URLS:
            try:
                self.page.goto(url, wait_until="networkidle", timeout=30000)
                self.page.wait_for_timeout(4000)

                # SmartRecruiters selectors
                cards = self.page.query_selector_all(
                    "[data-qa='job-link'], .job-title a, "
                    "a[href*='/job/'], a[href*='smartrecruiters'], "
                    "h4 a, h3 a"
                )

                for card in cards:
                    title = (card.inner_text() or "").strip()
                    href = card.get_attribute("href") or ""
                    if not title or len(title) < 4 or href in seen:
                        continue
                    seen.add(href)

                    job_id = hashlib.md5((href or title).encode()).hexdigest()[:12]
                    full_url = href if href.startswith("http") else f"https://careers.davita.com{href}"

                    location = ""
                    try:
                        parent = card.evaluate_handle(
                            "el => el.closest('li, article, .job-listing, [class*=\"card\"]')"
                        )
                        loc_el = parent.query_selector(
                            "[data-qa='job-location'], .location, [class*='location']"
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
                print(f"[DaVita] Error on {url}: {e}")

        return jobs
