"""Tiny job feed for freshers. Read, clean, search and filter job posts."""
import json
import re
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}


def load(path="data/jobs.json"):
    """Load job posts from JSON. The default works from the repository root."""
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    """Normalize city names and aliases without regard to input casing."""
    if city is None:
        return None
    cleaned = " ".join(str(city).strip().split())
    if not cleaned:
        return ""
    return CITY_ALIASES.get(cleaned.casefold(), cleaned.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = str(experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min((int(n) for n in nums), default=None)


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1


def _canonical_url(url):
    """Remove tracking query parameters when comparing duplicate URLs."""
    if not url:
        return ""
    parts = urlsplit(url.strip())
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
             if not (k.casefold().startswith("utm_") or k.casefold() in {
                 "ref", "referrer", "source", "fbclid", "gclid"
             })]
    return urlunsplit((parts.scheme.casefold(), parts.netloc.casefold(),
                       parts.path.rstrip("/"), urlencode(query), ""))


def dedupe(jobs):
    """Remove repeated posts using case-insensitive company/title/city fields."""
    seen, out = set(), []
    for job in jobs:
        key = (
            str(job.get("company", "")).strip().casefold(),
            str(job.get("title", "")).strip().casefold(),
            str(job.get("city", "")).strip().casefold(),
        )
        # The post identity is company + title + city; URL tracking data is
        # intentionally not part of that identity.
        if key not in seen:
            seen.add(key)
            out.append(job)
    return out


def fresher_feed(jobs):
    """Return unique fresher jobs with normalized city names."""
    return [dict(job, city=normalize_city(job.get("city")))
            for job in dedupe(jobs) if is_fresher(job)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and role text, optionally limiting to freshers.

    Results are deduplicated, have normalized city names, and are newest first.
    """
    results = fresher_feed(jobs) if fresher_only else [
        dict(job, city=normalize_city(job.get("city"))) for job in dedupe(jobs)
    ]

    if city:
        wanted_city = normalize_city(city).casefold()
        results = [job for job in results
                   if str(job.get("city", "")).casefold() == wanted_city]

    if role_contains:
        needle = str(role_contains).strip().casefold()
        results = [job for job in results
                   if needle in str(job.get("title", "")).casefold()]

    return sorted(results, key=lambda job: str(job.get("posted_on", "")), reverse=True)
