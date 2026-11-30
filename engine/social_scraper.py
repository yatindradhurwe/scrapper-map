"""Public profile data scraper for Instagram, Facebook, and LinkedIn URLs.

Extracts publicly available metadata (follower counts, likes, bio/description,
industry/category, and contact info in bio) from business social URLs without
bypassing login walls or CAPTCHAs.
"""
import concurrent.futures
import html
import json
import re
import urllib.error
import urllib.parse
import urllib.request

UA_BROWSER = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)

SOCIAL_DATA_FIELDS = [
    "ig_followers",
    "ig_bio",
    "fb_followers",
    "fb_bio",
    "li_followers",
    "li_industry",
    "li_bio",
]

_META_RE = re.compile(
    r'<meta\s+[^>]*?(?:property|name)\s*=\s*["\']([^"\']+)["\'][^>]*?content\s*=\s*["\']([^"\']*)["\']'
    r'|<meta\s+[^>]*?content\s*=\s*["\']([^"\']*)["\'][^>]*?(?:property|name)\s*=\s*["\']([^"\']+)["\']',
    re.I | re.S,
)
_IG_COUNTS_RE = re.compile(
    r"([\d.,]+[KMBkmb]?)\s+Followers?,\s*([\d.,]+[KMBkmb]?)\s+Following,\s*([\d.,]+[KMBkmb]?)\s+Posts?",
    re.I,
)
_FB_LIKES_RE = re.compile(r"([\d.,]+[KMBkmb]?)\s+(?:likes?|followers?)", re.I)
_LI_FOLLOWERS_RE = re.compile(r"([\d.,]+[KMBkmb]?)\s+followers?\s+on\s+LinkedIn", re.I)
_LI_EMPLOYEES_RE = re.compile(r"([\d,]+\+?|\d+-\d+)\s+employees?", re.I)


def _extract_meta(page):
    meta = {}
    for m in _META_RE.finditer(page or ""):
        if m.group(1) is not None:
            k, v = m.group(1).lower(), m.group(2)
        else:
            k, v = m.group(4).lower(), m.group(3)
        if k and k not in meta:
            meta[k] = html.unescape(v).strip()
    return meta


def fetch_social_html(url, timeout=10):
    """Fetch public HTML for a social URL; returns '' on error or non-HTML."""
    if not url or not url.startswith(("http://", "https://")):
        return ""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": UA_BROWSER,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            ct = (resp.headers.get("Content-Type") or "").lower()
            if "html" not in ct and "xml" not in ct and ct:
                return ""
            return resp.read(500_000).decode("utf-8", "replace")
    except Exception:
        return ""


def parse_instagram(page):
    """Extract public followers and bio from Instagram profile HTML."""
    if not page:
        return {}
    meta = _extract_meta(page)
    desc = meta.get("og:description") or meta.get("description") or ""
    title = meta.get("og:title") or ""
    out = {}
    m = _IG_COUNTS_RE.search(desc)
    if m:
        out["ig_followers"] = m.group(1)
    # Bio often appears after " - " or ": " in og:description
    if " - " in desc:
        bio = desc.split(" - ", 1)[1].strip()
    elif ": " in desc:
        bio = desc.split(": ", 1)[1].strip()
    else:
        bio = desc.strip()
    if bio and "See Instagram photos and videos" not in bio:
        out["ig_bio"] = bio[:400]
    elif title and "Login" not in title:
        out["ig_bio"] = title[:200]
    return out


def parse_facebook(page):
    """Extract public likes/followers and bio from Facebook page HTML."""
    if not page:
        return {}
    meta = _extract_meta(page)
    desc = meta.get("og:description") or meta.get("description") or ""
    title = meta.get("og:title") or ""
    out = {}
    m = _FB_LIKES_RE.search(desc)
    if m:
        out["fb_followers"] = m.group(1)
    if desc:
        out["fb_bio"] = desc[:400]
    elif title and "Log in" not in title and "Log In" not in title:
        out["fb_bio"] = title[:200]
    return out


def parse_linkedin(page):
    """Extract public followers, industry/employees, and bio from LinkedIn page HTML."""
    if not page:
        return {}
    meta = _extract_meta(page)
    desc = meta.get("og:description") or meta.get("description") or ""
    title = meta.get("og:title") or ""
    out = {}
    m = _LI_FOLLOWERS_RE.search(desc) or _LI_FOLLOWERS_RE.search(page[:100_000])
    if m:
        out["li_followers"] = m.group(1)
    emp = _LI_EMPLOYEES_RE.search(desc) or _LI_EMPLOYEES_RE.search(page[:100_000])
    if emp:
        out["li_industry"] = f"{emp.group(1)} employees"
    # Try JSON-LD for industry/description
    for jm in re.finditer(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', page, re.I | re.S):
        try:
            data = json.loads(jm.group(1))
            if isinstance(data, dict):
                if data.get("industry") and not out.get("li_industry"):
                    out["li_industry"] = str(data["industry"])[:120]
                if data.get("description") and not out.get("li_bio"):
                    out["li_bio"] = str(data["description"])[:400]
        except Exception:
            pass
    if desc and not out.get("li_bio"):
        out["li_bio"] = desc[:400]
    elif title and "Sign In" not in title and not out.get("li_bio"):
        out["li_bio"] = title[:200]
    return out


def scrape_social_profiles(rows, fetch=None, stop=lambda: False, workers=4):
    """Enrich rows in-place with public IG/FB/LI profile data. Returns count of enriched rows."""
    fetch = fetch or fetch_social_html
    todo = [r for r in rows if r.get("instagram") or r.get("facebook") or r.get("linkedin")]
    if not todo:
        return 0

    def work(r):
        updated = False
        if stop():
            return False
        if r.get("instagram") and not (r.get("ig_followers") or r.get("ig_bio")):
            data = parse_instagram(fetch(r["instagram"]))
            if data:
                r.update(data)
                updated = True
        if r.get("facebook") and not (r.get("fb_followers") or r.get("fb_bio")):
            data = parse_facebook(fetch(r["facebook"]))
            if data:
                r.update(data)
                updated = True
        if r.get("linkedin") and not (r.get("li_followers") or r.get("li_bio")):
            data = parse_linkedin(fetch(r["linkedin"]))
            if data:
                r.update(data)
                updated = True
        return updated

    count = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(work, r) for r in todo]
        for f in concurrent.futures.as_completed(futs):
            if stop():
                break
            try:
                if f.result():
                    count += 1
            except Exception:
                pass
    return count
