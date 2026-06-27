from __future__ import annotations

from typing import Dict
from urllib.parse import quote_plus


def _enc(value: str) -> str:
    # quote_plus encodes spaces as '+', matching common job board query formats
    return quote_plus((value or "").strip())


def generate_job_links(role: str, location: str) -> Dict[str, str]:
    """
    Generate direct job search URLs for major job platforms.
    """
    role_q = _enc(role)
    loc_q = _enc(location)

    # LinkedIn uses `keywords` and `location`
    linkedin = f"https://www.linkedin.com/jobs/search/?keywords={role_q}&location={loc_q}"

    # Indeed commonly supports `q` and `l`
    indeed = f"https://www.indeed.com/jobs?q={role_q}&l={loc_q}"

    # Naukri supports keyword search via `k` and location via `l`
    naukri = f"https://www.naukri.com/{role_q}-jobs-in-{loc_q}"

    # Glassdoor supports `sc.keyword` and location via `locT`/`locId`,
    # but a simple keyword query URL works well for a generic search entry.
    glassdoor = f"https://www.glassdoor.com/Job/jobs.htm?sc.keyword={role_q}&locT=C&locKeyword={loc_q}"

    return {
        "LinkedIn": linkedin,
        "Indeed": indeed,
        "Naukri": naukri,
        "Glassdoor": glassdoor,
    }

