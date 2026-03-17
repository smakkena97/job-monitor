import re
from abc import ABC, abstractmethod
from typing import Optional, Tuple


class BaseScraper(ABC):
    def __init__(self, page):
        self.page = page

    @abstractmethod
    def get_jobs(self) -> list[dict]:
        """Return list of dicts: {id, title, url, location, description}"""
        raise NotImplementedError

    def extract_experience(self, text: str) -> Optional[Tuple[int, int]]:
        """
        Scan text for experience requirements.
        Returns (min_years, max_years) or None if not found.
        """
        if not text:
            return None

        text_lower = text.lower()

        # "2-4 years", "2–4 years", "2 to 4 years"
        m = re.search(r'(\d+)\s*[-–to]+\s*(\d+)\s*years?', text_lower)
        if m:
            return int(m.group(1)), int(m.group(2))

        # "minimum of 3 years", "at least 3 years"
        m = re.search(r'(?:minimum\s+of|at\s+least)\s+(\d+)\s*years?', text_lower)
        if m:
            n = int(m.group(1))
            return n, 99

        # "3+ years", "3 years"
        m = re.search(r'(\d+)\+?\s*years?', text_lower)
        if m:
            n = int(m.group(1))
            return n, 99

        return None

    def passes_experience_filter(self, exp: Optional[Tuple[int, int]], min_years: int, max_years: int) -> bool:
        """Return True if job should be included given experience filter."""
        if exp is None:
            return True  # no experience mentioned → include by default
        job_min, job_max = exp
        # Include if ranges overlap
        return job_min <= max_years and job_max >= min_years
