import hashlib
from .base import BaseScraper

# OSF HealthCare uses Workday ATS
SEARCH_URLS = [
    "https://www.osfcareers.org/jobs?q=data+analyst",
    "https://www.osfcareers.org/jobs?q=business+analyst",
]


class OSFScraper(BaseScraper):

    def get_jobs(self) -> list[dict]:
        jobs = []
        seen = set()

        for url in SEARCH_URLS:
            try:
                self.page.goto(url, wait_until="networkidle", timeout=30000)
                self.page.wait_for_timeout(4000)

                # Workday selectors
                cards = self.page.query_selector_all(
                    "[data-automation-id='jobTitle'], "
                    "a[data-automation-id='jobTitle'], "
                    "li[class*='job'] a, .job-posting a, "
                    "a[href*='/job/'], a[href*='d=']"
                )

                for card in cards:
                    title = (card.inner_text() or "").strip()
                    href = card.get_attribute("href") or ""
                    if not title or len(title) < 4 or href in seen:
                        continue
                    seen.add(href)

                    job_id = hashlib.md5((href or title).encode()).hexdigest()[:12]
                    full_url = href if href.startswith("http") else f"https://www.osfcareers.org{href}"

                    location = ""
                    try:
                        parent = card.evaluate_handle(
                            "el => el.closest('li, article, [data-automation-id=\"jobItem\"]')"
                        )
                        loc_el = parent.query_selector(
                            "[data-automation-id='location'], .location, [class*='location']"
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
                print(f"[OSF] Error on {url}: {e}")

        return jobs
