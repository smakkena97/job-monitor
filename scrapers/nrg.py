import hashlib
from .base import BaseScraper

# NRG Energy uses Taleo ATS — search via q= parameter
SEARCH_URLS = [
    "https://careers.nrgenergy.com/nrg/search/?q=data+analyst",
    "https://careers.nrgenergy.com/nrg/search/?q=business+analyst",
]


class NRGScraper(BaseScraper):

    def get_jobs(self) -> list[dict]:
        jobs = []
        seen = set()

        for url in SEARCH_URLS:
            try:
                self.page.goto(url, wait_until="networkidle", timeout=30000)
                self.page.wait_for_timeout(3000)

                # Taleo selectors
                cards = self.page.query_selector_all(
                    ".oraclejet-pane a, .oj-listview-item a, "
                    "span[id*='requisitionTitle'] a, "
                    "a[href*='requisition'], a[href*='/job/']"
                )

                if not cards:
                    cards = self.page.query_selector_all("a[href*='nrg']")

                for card in cards:
                    title = (card.inner_text() or "").strip()
                    href = card.get_attribute("href") or ""
                    if not title or len(title) < 4 or href in seen:
                        continue
                    seen.add(href)

                    job_id = hashlib.md5((href or title).encode()).hexdigest()[:12]
                    full_url = href if href.startswith("http") else f"https://careers.nrgenergy.com{href}"

                    location = ""
                    try:
                        parent = card.evaluate_handle(
                            "el => el.closest('li, tr, .oj-listview-item')"
                        )
                        loc_el = parent.query_selector(
                            ".location, [class*='location'], td:nth-child(2)"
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
                print(f"[NRG] Error on {url}: {e}")

        return jobs
