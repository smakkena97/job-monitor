import hashlib
from .base import BaseScraper

# Exelon uses iCIMS ATS — search URL accepts q= parameter
SEARCH_URLS = [
    "https://jobs.exeloncorp.com/careers-home/search-results?query=data+analyst",
    "https://jobs.exeloncorp.com/careers-home/search-results?query=business+analyst",
]


class ExelonScraper(BaseScraper):

    def get_jobs(self) -> list[dict]:
        jobs = []
        seen = set()

        for url in SEARCH_URLS:
            try:
                self.page.goto(url, wait_until="networkidle", timeout=30000)
                self.page.wait_for_timeout(3000)

                # iCIMS job listing selectors
                cards = self.page.query_selector_all(
                    "a.iCIMS_Anchor, [class*='iCIMS'] a, .job-tile a, "
                    "li.result a, .results-list a, a[data-job-id], "
                    "a[href*='/job/'], a[href*='/jobs/']"
                )

                for card in cards:
                    title = (card.inner_text() or "").strip()
                    href = card.get_attribute("href") or ""
                    if not title or len(title) < 4 or href in seen:
                        continue
                    seen.add(href)

                    job_id = hashlib.md5((href or title).encode()).hexdigest()[:12]
                    full_url = href if href.startswith("http") else f"https://jobs.exeloncorp.com{href}"

                    location = ""
                    try:
                        parent = card.evaluate_handle(
                            "el => el.closest('li, article, .job-tile, [class*=\"result\"]')"
                        )
                        loc_el = parent.as_element() and parent.query_selector(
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
                print(f"[Exelon] Error on {url}: {e}")

        return jobs
