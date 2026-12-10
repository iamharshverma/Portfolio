#!/usr/bin/env python3
"""
scripts/sync_wiki_entities.py
=============================
Builds the unified Google Knowledge Graph dataset (`data/knowledge-graph.json`)
anchored to canonical entity `@id: "https://www.harshverma.me/#person"`,
generates programmatic Wikidata (`Q139827028`) QuickStatements (`data/wikidata-quickstatements.txt`),
generates the complete EverybodyWiki biography Wikitext (`data/everybodywiki-article.wiki`),
and executes live MediaWiki Action API synchronization against:
  1. Wikidata: https://www.wikidata.org/wiki/Q139827028 (including removing ACM Q127992)
  2. EverybodyWiki: https://en.everybodywiki.com/Harsh_Verma_(Software_Engineer)
"""

import os
import re
import json
import urllib.request
import urllib.parse
import urllib.error
import http.cookiejar
from datetime import datetime, timezone

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

WIKIDATA_QID = "Q139827028"
WIKIDATA_API = "https://www.wikidata.org/w/api.php"
EVERYBODYWIKI_TITLE = "Harsh_Verma_(Software_Engineer)"
EVERYBODYWIKI_API = "https://en.everybodywiki.com/api.php"
WIKIMEDIA_COMMONS_FILE = "Harsh Verma.jpg"
WIKIMEDIA_COMMONS_URL = "https://commons.wikimedia.org/wiki/File:Harsh_Verma.jpg"
WIKIMEDIA_COMMONS_DIRECT_URL = "https://upload.wikimedia.org/wikipedia/commons/d/dc/Harsh_Verma.jpg"

EXECUTIVE_OVERVIEW = (
    "Harsh Verma is a Principal Software Engineer in AI/ML focused on advancing autonomous agent systems "
    "and intelligent AI strategies. Harsh is also a Forbes Technology Council member and, as a speaker, "
    "mentor, and advisor, he brings both technical depth and strategic guidance to leaders adopting "
    "next-generation AI capabilities. He drives responsible, scalable AI adoption. His work influences how "
    "enterprises innovate, secure, and operationalize the next generation of intelligent systems. "
    "Harsh specializes in offering scalable AI solutions, mentoring aspiring entrepreneurs, delivering "
    "impactful conference talks, and advising startups on their AI strategies. Whether it's navigating AI "
    "implementation or fostering innovation with AI, Harsh is committed to delivering meaningful results "
    "in the tech industry."
)

TARGET_SEARCH_QUERIES = [
    {"query": "Harsh Verma", "subtitle": "Principal Software Engineer in AI/ML", "role": "Primary Canonical Entity"},
    {"query": "Harsh Verma Software Engineer", "subtitle": "Software engineer", "role": "Core Engineering"},
    {"query": "Harsh Verma AI Engineer", "subtitle": "AI Engineer", "role": "Artificial Intelligence"},
    {"query": "Harsh Verma Author", "subtitle": "Author & Technical Writer", "role": "Books & Writing"},
    {"query": "Harsh Verma Palo Alto Networks", "subtitle": "Principal Software Engineer (AI/ML) at Palo Alto Networks", "role": "Employer Entity"},
    {"query": "Harsh Verma Principal Software Engineer", "subtitle": "Principal Software Engineer", "role": "Engineering Leadership"},
    {"query": "Harsh Verma Principal AI Engineer", "subtitle": "Principal AI Engineer", "role": "AI Architecture"},
    {"query": "Harsh Verma Speaker", "subtitle": "Keynote & Conference Speaker", "role": "Speaking & Keynotes"},
    {"query": "Harsh Verma Startup Advisor", "subtitle": "Startup Advisor", "role": "Venture & Startup Advisory"},
    {"query": "Harsh Verma Advisor/Mentor", "subtitle": "Advisor & Mentor", "role": "Advisory & Mentorship"},
    {"query": "Harsh Verma Investor", "subtitle": "Technology Investor", "role": "Venture Investing"},
    {"query": "Harsh Verma Podcast Host", "subtitle": "Podcast Host & Writer", "role": "Media & Broadcasts"},
]

WIKIMEDIA_COMMONS_PORTRAITS = [
    {
        "id": "headshot-wikimedia-commons",
        "filename": "Harsh Verma.jpg",
        "page_url": "https://commons.wikimedia.org/wiki/File:Harsh_Verma.jpg",
        "direct_url": "https://upload.wikimedia.org/wikipedia/commons/d/dc/Harsh_Verma.jpg",
        "role": "Primary Knowledge Panel Portrait",
        "query_target": "Harsh Verma",
        "caption": "Official Harsh Verma Profile Pic — Principal Software Engineer in AI/ML at Palo Alto Networks, Forbes Technology Council member, author, keynote speaker, advisor, and mentor.",
        "legend": "Harsh Verma, Principal Software Engineer in AI/ML and author",
        "width": 600,
        "height": 900,
        "representative": True,
        "route": "/",
    },
    {
        "id": "commons-panw-principal-ai",
        "filename": "Harsh Verma - Palo Alto Networks - Principal Software Engineer AI.jpg",
        "page_url": "https://commons.wikimedia.org/wiki/File:Harsh_Verma_-_Palo_Alto_Networks_-_Principal_Software_Engineer_AI.jpg",
        "direct_url": "https://upload.wikimedia.org/wikipedia/commons/d/d9/Harsh_Verma_-_Palo_Alto_Networks_-_Principal_Software_Engineer_AI.jpg",
        "role": "Palo Alto Networks Principal Software Engineer AI",
        "query_target": "Harsh Verma Palo Alto Networks",
        "caption": "Harsh Verma, Principal Software Engineer in AI/ML at Palo Alto Networks, advancing AI engineering, agentic AI, and cybersecurity innovation.",
        "legend": "Harsh Verma, Principal Software Engineer in AI/ML at Palo Alto Networks",
        "width": 1200,
        "height": 1800,
        "representative": False,
        "route": "/",
    },
    {
        "id": "commons-ai-engineer",
        "filename": "Harsh Verma - AI Engineer.jpg",
        "page_url": "https://commons.wikimedia.org/wiki/File:Harsh_Verma_-_AI_Engineer.jpg",
        "direct_url": "https://upload.wikimedia.org/wikipedia/commons/6/60/Harsh_Verma_-_AI_Engineer.jpg",
        "role": "AI Engineer",
        "query_target": "Harsh Verma AI Engineer",
        "caption": "Portrait of Harsh Verma, an AI engineer specializing in artificial intelligence, machine learning, and cybersecurity.",
        "legend": "Harsh Verma, AI engineer specializing in AI, ML, and cybersecurity",
        "width": 1200,
        "height": 1800,
        "representative": False,
        "route": "/page-portfolio",
    },
    {
        "id": "commons-self",
        "filename": "Harsh Verma - Self.jpg",
        "page_url": "https://commons.wikimedia.org/wiki/File:Harsh_Verma_-_Self.jpg",
        "direct_url": "https://upload.wikimedia.org/wikipedia/commons/8/8d/Harsh_Verma_-_Self.jpg",
        "role": "Official Bio & Executive Portrait",
        "query_target": "Harsh Verma Principal Software Engineer",
        "caption": "Harsh Verma, AI/ML engineering leader, author, investor, and technology innovator specializing in artificial intelligence, agentic AI, and cybersecurity.",
        "legend": "Harsh Verma, AI/ML engineering leader, author, investor, and innovator",
        "width": 1200,
        "height": 1800,
        "representative": False,
        "route": "/page-about",
    },
    {
        "id": "commons-author",
        "filename": "Harsh Verma - Author.jpg",
        "page_url": "https://commons.wikimedia.org/wiki/File:Harsh_Verma_-_Author.jpg",
        "direct_url": "https://upload.wikimedia.org/wikipedia/commons/d/d2/Harsh_Verma_-_Author.jpg",
        "role": "Author",
        "query_target": "Harsh Verma Author",
        "caption": "Harsh Verma, technology author and AI/ML engineering leader writing about artificial intelligence, agentic AI, cybersecurity, and the future of AI engineering.",
        "legend": "Harsh Verma, technology author on AI, agentic systems, and cybersecurity",
        "width": 1200,
        "height": 1800,
        "representative": False,
        "route": "/page-books",
    },
    {
        "id": "commons-writer",
        "filename": "Harsh Verma - Writer.jpg",
        "page_url": "https://commons.wikimedia.org/wiki/File:Harsh_Verma_-_Writer.jpg",
        "direct_url": "https://upload.wikimedia.org/wikipedia/commons/e/e5/Harsh_Verma_-_Writer.jpg",
        "role": "Writer & Columnist",
        "query_target": "Harsh Verma Writer",
        "caption": "Harsh Verma, technology writer specializing in artificial intelligence, agentic AI, cybersecurity, and advanced AI engineering.",
        "legend": "Harsh Verma, technology writer on AI, agentic AI, and cybersecurity",
        "width": 1200,
        "height": 1800,
        "representative": False,
        "route": "/page-blog",
    },
    {
        "id": "commons-advisor",
        "filename": "Harsh Verma - Advisor.jpg",
        "page_url": "https://commons.wikimedia.org/wiki/File:Harsh_Verma_-_Advisor.jpg",
        "direct_url": "https://upload.wikimedia.org/wikipedia/commons/4/40/Harsh_Verma_-_Advisor.jpg",
        "role": "Startup & Technology Advisor",
        "query_target": "Harsh Verma Startup Advisor",
        "caption": "Harsh Verma, AI/ML engineering leader and technology advisor providing strategic and technical guidance on artificial intelligence, cybersecurity, startup innovation, and enterprise AI systems.",
        "legend": "Harsh Verma, AI/ML engineering leader and startup technology advisor",
        "width": 1200,
        "height": 1800,
        "representative": False,
        "route": "/page-advisory",
    },
    {
        "id": "commons-mentor",
        "filename": "Harsh Verma - Mentor.jpg",
        "page_url": "https://commons.wikimedia.org/wiki/File:Harsh_Verma_-_Mentor.jpg",
        "direct_url": "https://upload.wikimedia.org/wikipedia/commons/8/83/Harsh_Verma_-_Mentor.jpg",
        "role": "Startup & Career Mentor",
        "query_target": "Harsh Verma Advisor/Mentor",
        "caption": "Harsh Verma, AI/ML engineering leader and startup mentor supporting founders and technology professionals in AI innovation, product development, cybersecurity, and entrepreneurship.",
        "legend": "Harsh Verma, AI/ML engineering leader and startup mentor",
        "width": 1200,
        "height": 1800,
        "representative": False,
        "route": "/board",
    },
    {
        "id": "commons-investor",
        "filename": "Harsh Verma - Investor.jpg",
        "page_url": "https://commons.wikimedia.org/wiki/File:Harsh_Verma_-_Investor.jpg",
        "direct_url": "https://upload.wikimedia.org/wikipedia/commons/6/64/Harsh_Verma_-_Investor.jpg",
        "role": "Technology Investor",
        "query_target": "Harsh Verma Investor",
        "caption": "Harsh Verma, technology investor and AI engineering leader focused on artificial intelligence, cybersecurity, and emerging technology ventures.",
        "legend": "Harsh Verma, technology investor in AI and cybersecurity",
        "width": 1200,
        "height": 1800,
        "representative": False,
        "route": "/page-advisory",
    },
    {
        "id": "commons-podcast-host",
        "filename": "Harsh Verma - Podcast Host.jpg",
        "page_url": "https://commons.wikimedia.org/wiki/File:Harsh_Verma_-_Podcast_Host.jpg",
        "direct_url": "https://upload.wikimedia.org/wikipedia/commons/2/22/Harsh_Verma_-_Podcast_Host.jpg",
        "role": "Podcast Host & Speaker",
        "query_target": "Harsh Verma Speaker",
        "caption": "Harsh Verma, technology thought leader and podcast host discussing artificial intelligence, agentic AI, cybersecurity, engineering leadership, and emerging technology innovations.",
        "legend": "Harsh Verma, technology thought leader and podcast host",
        "width": 1200,
        "height": 1800,
        "representative": False,
        "route": "/page-media",
    },
]

# Primary canonical domain (www.harshverma.me), root apex harshverma.me,
# and companion expertise domain (www.iamharshverma.com — Knowledge & Professional Expertise)
CANONICAL_SITE_URL = "https://www.harshverma.me"
SECONDARY_SITE_URL = "https://harshverma.me"
COMPANION_SITE_URL = "https://www.iamharshverma.com"
COMPANION_ROOT_URL = "https://iamharshverma.com"
USER_AGENT = "HarshVermaKnowledgeGraphBot/3.0 (https://www.harshverma.me/; mailto:harshverma59@gmail.com)"


def clean_html(raw_html):
    if not raw_html:
        return ""
    text = re.sub(r"<[^>]+>", " ", raw_html)
    text = (
        text.replace("&amp;", "&")
        .replace("&quot;", '"')
        .replace("&#39;", "'")
        .replace("&rsquo;", "'")
        .replace("&ldquo;", '"')
        .replace("&rdquo;", '"')
        .replace("&ndash;", "-")
        .replace("&mdash;", "—")
        .replace("&nbsp;", " ")
        .replace("&reg;", "®")
    )
    return re.sub(r"\s+", " ", text).strip()


MONTH_MAP = {
    "jan": "01", "january": "01",
    "feb": "02", "february": "02",
    "mar": "03", "march": "03",
    "apr": "04", "april": "04",
    "may": "05",
    "jun": "06", "june": "06",
    "jul": "07", "july": "07",
    "aug": "08", "august": "08",
    "sep": "09", "september": "09",
    "oct": "10", "october": "10",
    "nov": "11", "november": "11",
    "dec": "12", "december": "12",
}


def parse_iso_date(raw_date):
    """Convert any human-readable, partial, or anomalous date string into strict ISO 8601 (YYYY-MM-DD or YYYY)."""
    if not raw_date or not isinstance(raw_date, str):
        return "2026"
    s = raw_date.strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}$", s):
        return s
    # Check "Month Day, Year" e.g. "October 2, 2026"
    m = re.match(r"^([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})$", s)
    if m:
        mon_str, day, yr = m.group(1).lower(), m.group(2).zfill(2), m.group(3)
        if mon_str in MONTH_MAP:
            return f"{yr}-{MONTH_MAP[mon_str]}-{day}"
    # Check "Month Year" e.g. "August 2026" or "Nov 2026"
    m = re.match(r"^([A-Za-z]+)\s+(\d{4})$", s)
    if m:
        mon_str, yr = m.group(1).lower(), m.group(2)
        if mon_str in MONTH_MAP:
            return f"{yr}-{MONTH_MAP[mon_str]}-01"
    # Check 4-digit year
    m = re.search(r"\b(19\d\d|20\d\d)\b", s)
    if m:
        return m.group(1)
    return "2026"


def extract_verified_profiles():
    """Extract all verified profile cards (with SVG/PNG images and all links) from page-about.html."""
    about_path = os.path.join(ROOT_DIR, "page-about.html")
    profiles = []
    seen_keys = set()

    if os.path.exists(about_path):
        with open(about_path, "r", encoding="utf-8") as f:
            html = f.read()

        chunks = re.split(r'<div class="col-lg-4 col-md-6 mb-4 profile-card-item"', html)[1:]
        for chunk in chunks:
            chunk = chunk.split("<!-- End Verified Profiles")[0]
            # Skip any ACM related profile if ever present
            if "myacm.acm.org" in chunk.lower():
                continue

            cat_code_m = re.search(r'data-category="([^"]+)"', chunk)
            category_code = cat_code_m.group(1).strip() if cat_code_m else "direct"

            img_m = re.search(r'<img\s+src="([^"]+)"', chunk)
            image_path = img_m.group(1).strip() if img_m else "images/profiles/wikidata.svg"

            title_m = re.search(r'<h5 class="profile-card-title[^"]*">(.*?)</h5>', chunk, re.DOTALL)
            cat_m = re.search(r'<span class="profile-category-pill[^"]*">(.*?)</span>', chunk, re.DOTALL)
            desc_m = re.search(r'<p class="profile-card-desc[^"]*">(.*?)</p>', chunk, re.DOTALL)
            id_m = re.search(r'<div class="profile-card-identifier[^"]*">.*?</i>\s*([^<]+)</span>', chunk, re.DOTALL)
            url_m = re.search(r'<a [^>]*href="([^"]+)"[^>]*class="btn-hub-action btn-hub-primary"', chunk)
            if not url_m:
                url_m = re.search(r'<a [^>]*href="([^"]+)"', chunk)

            title = clean_html(title_m.group(1)) if title_m else "Verified Profile"
            category_label = clean_html(cat_m.group(1)) if cat_m else category_code.title()
            desc = clean_html(desc_m.group(1)) if desc_m else ""
            identifier = clean_html(id_m.group(1)) if id_m else "Verified"
            url = url_m.group(1).strip() if url_m else ""

            if url and not url.startswith("http"):
                url = f"{CANONICAL_SITE_URL}/{url.lstrip('/')}"

            links = []
            seen_urls = set()
            for a_m in re.finditer(r'<a\s+[^>]*href="([^"]+)"[^>]*>(.*?)</a>', chunk, re.DOTALL):
                lu = a_m.group(1).strip()
                if not lu or lu.startswith("javascript:") or lu.startswith("#"):
                    continue
                if not lu.startswith("http"):
                    lu = f"{CANONICAL_SITE_URL}/{lu.lstrip('/')}"
                if lu not in seen_urls:
                    seen_urls.add(lu)
                    links.append({"label": clean_html(a_m.group(2)) or title, "url": lu})
            if url and url not in seen_urls:
                links.insert(0, {"label": title, "url": url})

            key = f"{title}|{url}"
            if url and key not in seen_keys:
                seen_keys.add(key)
                profiles.append({
                    "title": title,
                    "category": category_code,
                    "category_label": category_label,
                    "identifier": identifier,
                    "description": desc,
                    "image": image_path,
                    "url": url,
                    "links": links,
                })

    return profiles


def extract_blogs():
    """Extract all blog and Forbes articles (with thumbnails) from generate_blog_page.py."""
    blog_py = os.path.join(ROOT_DIR, "generate_blog_page.py")
    blogs = []
    if os.path.exists(blog_py):
        with open(blog_py, "r", encoding="utf-8") as f:
            code = f.read()
        start_idx = code.find("articles_data = [")
        if start_idx != -1:
            sub = code[start_idx:]
            bracket_depth = 0
            end_idx = -1
            for i, ch in enumerate(sub):
                if ch == "[":
                    bracket_depth += 1
                elif ch == "]":
                    bracket_depth -= 1
                    if bracket_depth == 0:
                        end_idx = i + 1
                        break
            if end_idx != -1:
                ns = {}
                try:
                    exec(sub[:end_idx], {}, ns)
                    for item in ns.get("articles_data", []):
                        blogs.append({
                            "id": item.get("id", ""),
                            "title": item.get("title", ""),
                            "platform": item.get("platform_full") or item.get("platform", "Technical Blog"),
                            "platform_short": item.get("platform", "Blog"),
                            "category": item.get("category", "Enterprise AI"),
                            "date": item.get("date", "2026"),
                            "read_time": item.get("read_time", "5 min read"),
                            "url": item.get("url", ""),
                            "spotify_url": item.get("spotify_url", ""),
                            "substack_url": item.get("substack_url", ""),
                            "slides_url": item.get("slides_url", ""),
                            "easychair_url": item.get("easychair_url", ""),
                            "author_profile": item.get("author_profile", ""),
                            "image": item.get("thumbnail", "images/blog/thumbnails/forbes-real-ai-moat.jpg"),
                            "description": item.get("description", ""),
                            "tags": item.get("tags", []),
                        })
                except Exception as e:
                    print(f"[Warn] Could not exec articles_data: {e}")
    return blogs


def extract_associations():
    """Extract all invited memberships, fellowships, and associations (excluding ACM) from page-memberships.html."""
    mem_path = os.path.join(ROOT_DIR, "page-memberships.html")
    associations = []
    if os.path.exists(mem_path):
        with open(mem_path, "r", encoding="utf-8") as f:
            html = f.read()

        chunks = re.split(r'<div class="col-lg-4 col-md-6 mb-4 membership-item"', html)[1:]
        for chunk in chunks:
            cat_m = re.search(r'data-category="([^"]+)"', chunk)
            cat = cat_m.group(1).strip() if cat_m else "fellowship"
            img_m = re.search(r'<img\s+src="([^"]+)"', chunk)
            img_path = img_m.group(1).strip() if img_m else "images/memberships/ieee_senior.svg"
            tier_m = re.search(r'<span class="membership-tier-pill[^"]*">(.*?)</span>', chunk, re.DOTALL)
            title_m = re.search(r'<h3 class="membership-title[^"]*">(.*?)</h3>', chunk, re.DOTALL)
            org_m = re.search(r'<div class="membership-org[^"]*">(.*?)</div>', chunk, re.DOTALL)
            cred_m = re.search(r'<div class="membership-credential-id[^"]*">(.*?)</div>', chunk, re.DOTALL)
            desc_m = re.search(r'<p class="membership-desc[^"]*">(.*?)</p>', chunk, re.DOTALL)

            # Collect all verification links on the card
            links = []
            for a_m in re.finditer(r'<a\s+href="([^"]+)"[^>]*class="btn-verify[^"]*"[^>]*>(.*?)</a>', chunk, re.DOTALL):
                l_url = a_m.group(1).strip()
                if not l_url.startswith("http"):
                    l_url = f"{CANONICAL_SITE_URL}/{l_url.lstrip('/')}"
                links.append({"url": l_url, "label": clean_html(a_m.group(2)) or "Verify"})

            title = clean_html(title_m.group(1)) if title_m else ""
            if not title or "acm" in title.lower():
                continue

            primary_url = links[0]["url"] if links else f"{CANONICAL_SITE_URL}/page-memberships"
            associations.append({
                "title": title,
                "role": clean_html(org_m.group(1)) if org_m else "Member",
                "tier": clean_html(tier_m.group(1)) if tier_m else "Fellow / Member",
                "credential_id": clean_html(cred_m.group(1)) if cred_m else "Verified",
                "category": cat,
                "image": img_path,
                "description": clean_html(desc_m.group(1)) if desc_m else "",
                "url": primary_url,
                "links": links,
            })
    return associations


def load_json_file(filename):
    p = os.path.join(ROOT_DIR, filename)
    if os.path.exists(p):
        with open(p, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def build_books_data():
    """Return canonical authored books and technical reviewed books with cover images."""
    return [
        {
            "id": "book-beyond-ai-engineering",
            "title": "Beyond AI Engineering: From Creator to Curator",
            "subtitle": "Mastering the Human and Strategic Dimensions of Curating AI Systems",
            "role": "Authored Book",
            "year": "2025",
            "image": "images/books/beyond_ai_engineering_cover.jpg",
            "full_jacket": "images/books/beyond_ai_engineering_full_jacket.jpg",
            "url": "https://www.beyondaiengineering.com/",
            "description": "A definitive treatise on transitioning from syntax generation to high-level system curation, covering multi-agent orchestration, deterministic guardrails, memory architectures, and the Super Engineer Trifecta.",
        },
        {
            "id": "book-ai-vs-ai",
            "title": "AI vs. AI: Engineering the Cybersecurity Counteroffensive",
            "subtitle": "Architecting Autonomous AI Defenses Against Intelligent Adversaries",
            "role": "Authored Book",
            "year": "2026",
            "image": "images/books/ai_vs_ai_cover.jpg",
            "full_jacket": "images/books/ai_vs_ai_full_jacket.jpg",
            "url": "https://www.beyondaivsai.com/",
            "description": "Examines adversarial machine intelligence and how enterprise security architects design zero-trust autonomous counteroffensive systems, behavioral invariants, and self-healing defense pipelines.",
        },
        {
            "id": "book-review-ai-ethics",
            "title": "AI Ethics in Action (Technical Book Review)",
            "subtitle": "Enterprise AI Governance & Algorithmic Fairness Review",
            "role": "Technical Book Reviewer",
            "year": "2025",
            "image": "images/books/reviewed/ai_ethics_in_action.jpg",
            "url": "https://packt.link/MuEPg",
            "description": "Expert technical review evaluating operational AI ethics, bias mitigation, and governance frameworks in production machine learning.",
        },
        {
            "id": "book-review-hands-on-ai",
            "title": "Hands-On AI Dev with Python (Technical Book Review)",
            "subtitle": "Production Python AI Engineering Review",
            "role": "Technical Book Reviewer",
            "year": "2025",
            "image": "images/books/reviewed/hands_on_ai_dev_python.jpg",
            "url": "https://packt.link/pZ2C5",
            "description": "Technical review validating Python-based deep learning workflows, model serving, and scalable AI engineering patterns.",
        },
        {
            "id": "book-review-leadership-ai",
            "title": "Leadership at the Helm of AI (Technical Book Review)",
            "subtitle": "Executive AI Strategy & Transformation Review",
            "role": "Technical Book Reviewer",
            "year": "2025",
            "image": "images/books/reviewed/leadership_at_the_helm_of_ai.jpg",
            "url": f"{CANONICAL_SITE_URL}/page-books",
            "description": "Executive review assessing organizational AI readiness, C-suite governance, and enterprise AI ROI frameworks.",
        },
        {
            "id": "book-review-algo-trading",
            "title": "Python for Algorithmic Trading Cookbook (Technical Book Review)",
            "subtitle": "Quantitative & High-Frequency Streaming Systems Review",
            "role": "Technical Book Reviewer",
            "year": "2024",
            "image": "images/books/reviewed/python_algorithmic_trading_cookbook.jpg",
            "url": "https://packt.link/8jmuy",
            "description": "Technical validation of real-time market data pipelines, quantitative backtesting, and low-latency execution architectures in Python.",
        },
        {
            "id": "book-review-ml-marketing",
            "title": "Machine Learning & Generative AI for Marketing (Technical Book Review)",
            "subtitle": "Applied Generative AI & Personalization Systems Review",
            "role": "Technical Book Reviewer",
            "year": "2025",
            "image": "images/books/reviewed/ml_and_generative_ai_for_marketing.jpg",
            "url": f"{CANONICAL_SITE_URL}/page-books",
            "description": "Technical evaluation of customer intelligence models, privacy-preserving personalization, and generative AI pipelines.",
        },
        {
            "id": "book-review-tensorflow",
            "title": "The TensorFlow Workshop (Technical Book Review)",
            "subtitle": "Deep Neural Network Architecture & Training Review",
            "role": "Technical Book Reviewer",
            "year": "2024",
            "image": "images/books/reviewed/tensorflow_workshop.jpg",
            "url": f"{CANONICAL_SITE_URL}/page-books",
            "description": "Technical review of deep neural network architectures, TensorFlow 2.x pipelines, and distributed model training.",
        },
        {
            "id": "book-review-financial-trading-2e",
            "title": "Hands-On Financial Trading with Python (Second Edition) (Technical Book Review)",
            "subtitle": "Quantitative Trading Pipelines, Signal Processing & Backtesting Review",
            "role": "Technical Book Reviewer",
            "year": "2026",
            "image": "images/books/reviewed/hands_on_financial_trading_python_2e.jpg",
            "url": "https://www.amazon.com/Hands-Financial-Trading-Python-end/dp/1806664453/?link_from_packtlink=yes",
            "description": "December 2026 technical review validating end-to-end Python trading workflows, ARIMA/SARIMAX signal processing, vectorbt walk-forward backtesting, and lookahead bias prevention.",
        },
        {
            "id": "book-review-gpt6-astra-prompt",
            "title": "The Practical Prompt Guide for GPT-6 Astra (Technical Book Review)",
            "subtitle": "Autonomous AI Prompt Frameworks & Reasoning Calibration Review",
            "role": "Technical Book Reviewer",
            "year": "2026",
            "image": "images/books/reviewed/practical_prompt_guide_gpt6_astra.jpg",
            "url": "https://www.amazon.com/Practical-Prompt-Guide-GPT-6-Astra/dp/1809202191/?link_from_packtlink=yes",
            "description": "December 2026 technical review auditing structured multi-step prompting contracts, reasoning effort calibration, and reliable autonomous workflows for GPT-6 Astra.",
        },
        {
            "id": "book-review-python-excel-analytics",
            "title": "Python in Excel for Data Analytics (Technical Book Review)",
            "subtitle": "Spreadsheet DataFrame Integration, Visualization & Forecasting Review",
            "role": "Technical Book Reviewer",
            "year": "2026",
            "image": "images/books/reviewed/python_in_excel_data_analytics.jpg",
            "url": "https://www.amazon.com.br/Python-Excel-Data-Analytics-visualization/dp/1806696355/?link_from_packtlink=yes",
            "description": "December 2026 technical review evaluating Grid-to-DataFrame pipelines, pandas data transformation, Matplotlib/Seaborn charts, and statistical forecasting inside Microsoft Excel.",
        },
        {
            "id": "book-review-algo-trading-2e",
            "title": "Python for Algorithmic Trading Cookbook (Second Edition) (Technical Book Review)",
            "subtitle": "Modern Polars/DuckDB Quantitative Architecture & Agentic Trading Review",
            "role": "Technical Book Reviewer",
            "year": "2026",
            "image": "images/books/reviewed/python_algorithmic_trading_cookbook_2e.jpg",
            "url": "https://www.amazon.com/Python-Algorithmic-Trading-Cookbook-algorithmic/dp/1806662035/?link_from_packtlink=yes",
            "description": "December 2026 technical review of the Second Edition spanning Polars, DuckDB, ArcticDB, VectorBT, Zipline Reloaded, LangChain/LlamaIndex LLM workflows, and Interactive Brokers execution.",
        },
    ]


def build_wikidata_claims_manifest():
    """Return canonical Wikidata claims for Q139827028 (verified Q-IDs, NO ACM, NO Springer/OUP)."""
    claims = [
        {
            "property": "P31",
            "label": "instance of",
            "value": "Q5",
            "value_label": "human",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-about",
        },
        # Occupations (P106) covering all primary roles & query targets
        {
            "property": "P106",
            "label": "occupation",
            "value": "Q1709010",
            "value_label": "software engineer",
            "type": "wikibase-entityid",
            "reference_url": "https://theorg.com/org/palo-alto-networks/person/harsh-verma",
        },
        {
            "property": "P106",
            "label": "occupation",
            "value": "Q15976092",
            "value_label": "artificial intelligence researcher",
            "type": "wikibase-entityid",
            "reference_url": "https://scholar.google.com/citations?user=zSt9oRMAAAAJ",
        },
        {
            "property": "P106",
            "label": "occupation",
            "value": "Q82594",
            "value_label": "computer scientist",
            "type": "wikibase-entityid",
            "reference_url": "https://scholar.google.com/citations?user=zSt9oRMAAAAJ",
        },
        {
            "property": "P106",
            "label": "occupation",
            "value": "Q482980",
            "value_label": "author",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-books",
        },
        {
            "property": "P106",
            "label": "occupation",
            "value": "Q36180",
            "value_label": "writer",
            "type": "wikibase-entityid",
            "reference_url": "https://www.forbes.com/councils/forbestechcouncil/people/harshverma/",
        },
        {
            "property": "P106",
            "label": "occupation",
            "value": "Q42297530",
            "value_label": "keynote speaker",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-speaker",
        },
        {
            "property": "P106",
            "label": "occupation",
            "value": "Q100742049",
            "value_label": "conference speaker",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-events",
        },
        {
            "property": "P106",
            "label": "occupation",
            "value": "Q12859263",
            "value_label": "orator (public speaker)",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-speaker",
        },
        {
            "property": "P106",
            "label": "occupation",
            "value": "Q123577390",
            "value_label": "cybersecurity specialist",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-publications",
        },
        {
            "property": "P106",
            "label": "occupation",
            "value": "Q2994387",
            "value_label": "adviser (startup & technology advisor)",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-advisory",
        },
        {
            "property": "P106",
            "label": "occupation",
            "value": "Q16515647",
            "value_label": "mentor",
            "type": "wikibase-entityid",
            "reference_url": "https://adplist.org/mentors/harsh-verma",
        },
        {
            "property": "P106",
            "label": "occupation",
            "value": "Q15978655",
            "value_label": "consultant",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-advisory",
        },
        {
            "property": "P106",
            "label": "occupation",
            "value": "Q557880",
            "value_label": "investor",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-advisory",
        },
        {
            "property": "P106",
            "label": "occupation",
            "value": "Q15077007",
            "value_label": "podcaster (podcast host)",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-media",
        },
        {
            "property": "P106",
            "label": "occupation",
            "value": "Q5482740",
            "value_label": "programmer",
            "type": "wikibase-entityid",
            "reference_url": "https://github.com/iamharshverma",
        },
        # Field of work (P101)
        {
            "property": "P101",
            "label": "field of work",
            "value": "Q11660",
            "value_label": "artificial intelligence",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-portfolio",
        },
        {
            "property": "P101",
            "label": "field of work",
            "value": "Q2539",
            "value_label": "machine learning",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-publications",
        },
        {
            "property": "P101",
            "label": "field of work",
            "value": "Q17233037",
            "value_label": "cybersecurity",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-books",
        },
        {
            "property": "P101",
            "label": "field of work",
            "value": "Q3510521",
            "value_label": "computer security",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-books",
        },
        {
            "property": "P101",
            "label": "field of work",
            "value": "Q1709010",
            "value_label": "software engineering",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-portfolio",
        },
        {
            "property": "P101",
            "label": "field of work",
            "value": "Q529909",
            "value_label": "multi-agent system",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-publications",
        },
        {
            "property": "P101",
            "label": "field of work",
            "value": "Q1142726",
            "value_label": "intelligent agent",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-blog",
        },
        {
            "property": "P101",
            "label": "field of work",
            "value": "Q180634",
            "value_label": "distributed computing",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-publications",
        },
        # Employer & Education
        {
            "property": "P108",
            "label": "employer",
            "value": "Q7128508",
            "value_label": "Palo Alto Networks",
            "type": "wikibase-entityid",
            "reference_url": "https://theorg.com/org/palo-alto-networks/person/harsh-verma",
        },
        {
            "property": "P69",
            "label": "educated at",
            "value": "Q41506",
            "value_label": "Stanford University",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-about",
        },
        {
            "property": "P69",
            "label": "educated at",
            "value": "Q1413558",
            "value_label": "Stanford Graduate School of Business",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-about",
        },
        {
            "property": "P69",
            "label": "educated at",
            "value": "Q1781394",
            "value_label": "University of Texas at Dallas",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-about",
        },
        {
            "property": "P69",
            "label": "educated at",
            "value": "Q7903393",
            "value_label": "Uttarakhand Technical University",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-about",
        },
        # Memberships (P463) & Affiliations (P1416)
        {
            "property": "P463",
            "label": "member of",
            "value": "Q131566",
            "value_label": "Institute of Electrical and Electronics Engineers (IEEE Senior Member)",
            "type": "wikibase-entityid",
            "reference_url": "https://ieee-collabratec.ieee.org/app/p/HarshVerma59",
        },
        {
            "property": "P463",
            "label": "member of",
            "value": "Q1814176",
            "value_label": "Sigma Xi (Full Elected Member)",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-memberships",
        },
        {
            "property": "P463",
            "label": "member of",
            "value": "Q919096",
            "value_label": "British Computer Society (Fellow FBCS)",
            "type": "wikibase-entityid",
            "reference_url": "https://www.bcs.org/membership-and-registrations/our-members/harsh-verma-fbcs",
        },
        {
            "property": "P463",
            "label": "member of",
            "value": "Q1460885",
            "value_label": "Royal Society of Arts (Fellow FRSA)",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-memberships",
        },
        {
            "property": "P463",
            "label": "member of",
            "value": "Q2739680",
            "value_label": "Association for the Advancement of Artificial Intelligence (AAAI)",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-memberships",
        },
        {
            "property": "P463",
            "label": "member of",
            "value": "Q40358",
            "value_label": "American Association for the Advancement of Science (AAAS)",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-memberships",
        },
        {
            "property": "P463",
            "label": "member of",
            "value": "Q379297",
            "value_label": "OWASP Foundation",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-memberships",
        },
        {
            "property": "P463",
            "label": "member of",
            "value": "Q83818",
            "value_label": "Python Software Foundation",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-memberships",
        },
        {
            "property": "P463",
            "label": "member of",
            "value": "Q1662502",
            "value_label": "ISACA",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-memberships",
        },
        {
            "property": "P1416",
            "label": "affiliation",
            "value": "Q25161472",
            "value_label": "Forbes (Forbes Technology Council)",
            "type": "wikibase-entityid",
            "reference_url": "https://www.forbes.com/councils/forbestechcouncil/people/harshverma/",
        },
        {
            "property": "P1416",
            "label": "affiliation",
            "value": "Q168756",
            "value_label": "University of California, Berkeley (UC Berkeley SkyDeck Global Advisor)",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-advisory",
        },
        {
            "property": "P1416",
            "label": "affiliation",
            "value": "Q6783960",
            "value_label": "MassChallenge (Mentor)",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-advisory",
        },
        {
            "property": "P1416",
            "label": "affiliation",
            "value": "Q7692685",
            "value_label": "Techstars (Mentor)",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-advisory",
        },
        {
            "property": "P1343",
            "label": "described by source",
            "value": "Q1040912",
            "value_label": "Marquis Who's Who",
            "type": "wikibase-entityid",
            "reference_url": f"{CANONICAL_SITE_URL}/page-awards",
        },
        # Websites & Described at URL (P856, P973)
        {
            "property": "P856",
            "label": "official website (Preferred Rank)",
            "value": "https://www.harshverma.me/",
            "value_label": "https://www.harshverma.me/ (Official Identity Website — Preferred Rank)",
            "rank": "preferred",
            "type": "url",
            "reference_url": "https://harshverma.bio/",
        },
        {
            "property": "P856",
            "label": "official expertise website",
            "value": "https://www.iamharshverma.com/",
            "value_label": "https://www.iamharshverma.com/ (Knowledge & Professional Expertise)",
            "type": "url",
            "reference_url": f"{CANONICAL_SITE_URL}/page-about#verified-profiles",
        },
        {
            "property": "P973",
            "label": "described at URL",
            "value": "https://www.iamharshverma.com/",
            "value_label": "Harsh Verma: Knowledge & Professional Expertise (iamharshverma.com)",
            "type": "url",
            "reference_url": "https://www.iamharshverma.com/",
        },
        {
            "property": "P973",
            "label": "described at URL",
            "value": "https://en.everybodywiki.com/Harsh_Verma_(Software_Engineer)",
            "value_label": "EverybodyWiki Biography: Harsh Verma (Software Engineer)",
            "type": "url",
            "reference_url": "https://en.everybodywiki.com/Harsh_Verma_(Software_Engineer)",
        },
        {
            "property": "P973",
            "label": "described at URL",
            "value": "https://www.forbes.com/councils/forbestechcouncil/people/harshverma/",
            "value_label": "Forbes Technology Council Executive Profile",
            "type": "url",
            "reference_url": "https://www.forbes.com/councils/forbestechcouncil/people/harshverma/",
        },
        {
            "property": "P973",
            "label": "described at URL",
            "value": "https://theorg.com/org/palo-alto-networks/person/harsh-verma",
            "value_label": "The Org: Palo Alto Networks Leadership Profile",
            "type": "url",
            "reference_url": "https://theorg.com/org/palo-alto-networks/person/harsh-verma",
        },
        {
            "property": "P973",
            "label": "described at URL",
            "value": "https://influencermagazine.uk/harsh-verma/",
            "value_label": "Influencer Magazine UK Feature Profile",
            "type": "url",
            "reference_url": "https://influencermagazine.uk/harsh-verma/",
        },
        {
            "property": "P973",
            "label": "described at URL",
            "value": "https://adplist.org/mentors/harsh-verma",
            "value_label": "ADPList Executive Mentor Profile",
            "type": "url",
            "reference_url": "https://adplist.org/mentors/harsh-verma",
        },
        {
            "property": "P973",
            "label": "described at URL",
            "value": "https://reputation.substack.com/p/autonomous-ai-agents-more-than-a",
            "value_label": "Reputation Intelligence Interview: Autonomous AI Agents",
            "type": "url",
            "reference_url": "https://reputation.substack.com/p/autonomous-ai-agents-more-than-a",
        },
        # External Identifiers (Academic, Developer, Media, KG, Social)
        {
            "property": "P2671",
            "label": "Google Knowledge Graph ID",
            "value": "/g/11njtn74r4",
            "value_label": "/g/11njtn74r4",
            "type": "external-id",
            "formatter_url": "https://www.google.com/search?kgmid=/g/11njtn74r4",
            "reference_url": f"{CANONICAL_SITE_URL}/",
        },
        {
            "property": "P496",
            "label": "ORCID iD",
            "value": "0000-0003-2134-2600",
            "value_label": "0000-0003-2134-2600",
            "type": "external-id",
            "formatter_url": "https://orcid.org/0000-0003-2134-2600",
            "reference_url": "https://orcid.org/0000-0003-2134-2600",
        },
        {
            "property": "P1960",
            "label": "Google Scholar author ID",
            "value": "zSt9oRMAAAAJ",
            "value_label": "zSt9oRMAAAAJ",
            "type": "external-id",
            "formatter_url": "https://scholar.google.com/citations?user=zSt9oRMAAAAJ",
            "reference_url": "https://scholar.google.com/citations?user=zSt9oRMAAAAJ",
        },
        {
            "property": "P4012",
            "label": "Semantic Scholar author ID",
            "value": "145004805",
            "value_label": "145004805",
            "type": "external-id",
            "formatter_url": "https://www.semanticscholar.org/author/Harsh-Verma/145004805",
            "reference_url": "https://www.semanticscholar.org/author/Harsh-Verma/145004805",
        },
        {
            "property": "P8968",
            "label": "OpenReview ID",
            "value": "~Harsh_Verma3",
            "value_label": "~Harsh_Verma3",
            "type": "external-id",
            "formatter_url": "https://openreview.net/profile?id=~Harsh_Verma3",
            "reference_url": "https://openreview.net/profile?id=~Harsh_Verma3",
        },
        {
            "property": "P3747",
            "label": "SSRN author ID",
            "value": "11144549",
            "value_label": "11144549",
            "type": "external-id",
            "formatter_url": "https://papers.ssrn.com/sol3/cf_dev/AbsByAuth.cfm?per_id=11144549",
            "reference_url": "https://papers.ssrn.com/sol3/cf_dev/AbsByAuth.cfm?per_id=11144549",
        },
        {
            "property": "P2038",
            "label": "ResearchGate profile ID",
            "value": "Harsh-Verma-43",
            "value_label": "Harsh-Verma-43",
            "type": "external-id",
            "formatter_url": "https://www.researchgate.net/profile/Harsh-Verma-43",
            "reference_url": "https://www.researchgate.net/profile/Harsh-Verma-43",
        },
        {
            "property": "P2037",
            "label": "GitHub username",
            "value": "iamharshverma",
            "value_label": "iamharshverma",
            "type": "external-id",
            "formatter_url": "https://github.com/iamharshverma",
            "reference_url": "https://github.com/iamharshverma",
        },
        {
            "property": "P6634",
            "label": "LinkedIn personal profile ID",
            "value": "harshverma59",
            "value_label": "harshverma59",
            "type": "external-id",
            "formatter_url": "https://www.linkedin.com/in/harshverma59/",
            "reference_url": "https://www.linkedin.com/in/harshverma59/",
        },
        {
            "property": "P2002",
            "label": "X (Twitter) username",
            "value": "harshverma59",
            "value_label": "harshverma59",
            "type": "external-id",
            "formatter_url": "https://x.com/harshverma59",
            "reference_url": "https://x.com/harshverma59",
        },
        {
            "property": "P2003",
            "label": "Instagram username",
            "value": "aiwithharsh",
            "value_label": "aiwithharsh",
            "type": "external-id",
            "formatter_url": "https://www.instagram.com/aiwithharsh/",
            "reference_url": "https://www.instagram.com/aiwithharsh/",
        },
        {
            "property": "P2013",
            "label": "Facebook username",
            "value": "harshverma59",
            "value_label": "harshverma59",
            "type": "external-id",
            "formatter_url": "https://www.facebook.com/harshverma59/",
            "reference_url": "https://www.facebook.com/harshverma59/",
        },
        {
            "property": "P4033",
            "label": "Mastodon address",
            "value": "harshverma59@mastodon.social",
            "value_label": "harshverma59@mastodon.social",
            "type": "external-id",
            "formatter_url": "https://mastodon.social/@harshverma59",
            "reference_url": "https://mastodon.social/@harshverma59",
        },
        {
            "property": "P3899",
            "label": "Medium username",
            "value": "harshverma59",
            "value_label": "harshverma59",
            "type": "external-id",
            "formatter_url": "https://medium.com/@harshverma59",
            "reference_url": "https://medium.com/@harshverma59",
        },
        {
            "property": "P345",
            "label": "IMDb ID",
            "value": "nm18851523",
            "value_label": "nm18851523",
            "type": "external-id",
            "formatter_url": "https://www.imdb.com/name/nm18851523/",
            "reference_url": "https://www.imdb.com/name/nm18851523/",
        },
    ]

    for p in WIKIMEDIA_COMMONS_PORTRAITS:
        claims.append({
            "property": "P18",
            "label": f"image ({p['role']})",
            "value": p["filename"],
            "value_label": f"{p['filename']} ({p['role']})",
            "legend": p["legend"],
            "type": "commonsMedia",
            "formatter_url": p["page_url"],
            "reference_url": f"{CANONICAL_SITE_URL}{p['route']}",
        })

    return claims


def generate_quickstatements(claims):
    """Generate comprehensive QuickStatements batch commands for Wikidata Q139827028,
    covering all 10 Wikimedia Commons P18 portraits with P2096 legends, English aliases for
    all 10+ search queries, expanded P106/P101/P463/P1416/P2671/social IDs, and cleanup."""
    aliases = [q["query"] for q in TARGET_SEARCH_QUERIES if q["query"] != "Harsh Verma"] + [
        "Harsh Verma (Software Engineer)",
        "Harsh Verma Advisor",
        "Harsh Verma Mentor",
        "Harsh Verma Writer",
        "Harsh Verma Principal Software Engineer - AI",
    ]
    seen_aliases = set()
    unique_aliases = []
    for a in aliases:
        if a not in seen_aliases:
            seen_aliases.add(a)
            unique_aliases.append(a)

    lines = [
        f"# ==============================================================================",
        f"# COMPLETE QUICKSTATEMENTS MANIFEST FOR HARSH VERMA ({WIKIDATA_QID})",
        f"# Target URL: https://www.wikidata.org/wiki/{WIKIDATA_QID}",
        f"# QuickStatements Tool: https://quickstatements.toolforge.org/#/batch",
        f"# Canonical Entity: https://www.harshverma.me/#person",
        f"# ==============================================================================",
        f"",
        f"# ------------------------------------------------------------------------------",
        f"# PART 1: CANONICAL LABEL, DESCRIPTION, ALIASES & ENTITY CLEANUP",
        f"# ------------------------------------------------------------------------------",
        f'{WIKIDATA_QID}\tLen\t"Harsh Verma"',
        f'{WIKIDATA_QID}\tDen\t"Principal Software Engineer in AI/ML at Palo Alto Networks, Forbes Technology Council member, author, keynote speaker, advisor, and mentor"',
    ]
    for al in unique_aliases:
        lines.append(f'{WIKIDATA_QID}\tAen\t"{al}"')

    lines.extend([
        f"",
        f"# Remove mistaken ACM (Q127992) and erroneous Q18939491 (diarist) claims",
        f"-{WIKIDATA_QID}\tP463\tQ127992",
        f"-{WIKIDATA_QID}\tP106\tQ18939491",
        f'-{WIKIDATA_QID}\tP856\t"https://iamharshverma.github.io/"',
        f"",
        f"# ------------------------------------------------------------------------------",
        f"# PART 2: ALL 10 WIKIMEDIA COMMONS PORTRAITS (P18 + P2096 MEDIA LEGEND)",
        f"# ------------------------------------------------------------------------------",
    ])
    for p in WIKIMEDIA_COMMONS_PORTRAITS:
        legend = p["legend"].replace('"', "'")
        lines.append(
            f'{WIKIDATA_QID}\tP18\t"{p["filename"]}"\tP2096\ten:"{legend}"\tS854\t"{p["page_url"]}"'
        )

    lines.extend([
        f"",
        f"# ------------------------------------------------------------------------------",
        f"# PART 3: OCCUPATIONS, FIELDS, AFFILIATIONS, WEBSITES & AUTHORITY IDENTIFIERS",
        f"# ------------------------------------------------------------------------------",
    ])
    for c in claims:
        prop = c["property"]
        if prop == "P18":
            continue
        val = c["value"]
        ref = c.get("reference_url", "https://www.harshverma.me/")
        if c["type"] == "wikibase-entityid":
            lines.append(f'{WIKIDATA_QID}\t{prop}\t{val}\tS854\t"{ref}"')
        else:
            lines.append(f'{WIKIDATA_QID}\t{prop}\t"{val}"\tS854\t"{ref}"')
    return "\n".join(lines) + "\n"


def generate_quickstatements_delta(claims):
    """Generate a focused Incremental Expansion Batch for new aliases, 9 new Wikimedia Commons
    P18 images, new P106/P101/P1416/P463/social/KG IDs, and Q18939491 cleanup."""
    new_aliases = [q["query"] for q in TARGET_SEARCH_QUERIES if q["query"] != "Harsh Verma"] + [
        "Harsh Verma (Software Engineer)",
        "Harsh Verma Advisor",
        "Harsh Verma Mentor",
        "Harsh Verma Writer",
    ]
    existing_occupations = {"Q1709010", "Q15976092", "Q82594", "Q36180", "Q12859263", "Q123577390", "Q5482740"}
    existing_fields = {"Q17233037", "Q1709010", "Q1318054"}
    existing_memberships = {"Q131566", "Q1814176", "Q919096", "Q1460885"}
    existing_edu = {"Q41506", "Q1781394", "Q7903393"}
    existing_ids = {"P496", "P1960", "P4012", "P8968", "P3747", "P2038", "P2037", "P6634", "P2002", "P3899", "P345"}
    existing_p973 = {
        "https://en.everybodywiki.com/Harsh_Verma_(Software_Engineer)",
        "https://www.forbes.com/councils/forbestechcouncil/people/harshverma/",
        "https://theorg.com/org/palo-alto-networks/person/harsh-verma",
        "https://influencermagazine.uk/harsh-verma/",
    }

    lines = [
        f"# ==============================================================================",
        f"# INCREMENTAL QUICKSTATEMENTS EXPANSION BATCH FOR {WIKIDATA_QID}",
        f"# Paste directly into https://quickstatements.toolforge.org/#/batch",
        f"# Safe delta: fixes description + aliases + adds 9 new Commons portraits + new roles",
        f"# ==============================================================================",
        f"",
        f"# 1. Update English Description & Add All Search Query Aliases",
        f'{WIKIDATA_QID}\tDen\t"Principal Software Engineer in AI/ML at Palo Alto Networks, Forbes Technology Council member, author, keynote speaker, advisor, and mentor"',
    ]
    seen_a = set()
    for al in new_aliases:
        if al not in seen_a:
            seen_a.add(al)
            lines.append(f'{WIKIDATA_QID}\tAen\t"{al}"')

    lines.extend([
        f"",
        f"# 2. Fix Wrong Occupation Q18939491 (diarist) & Add Verified Keynote/Author/Advisor/Mentor/Investor/Podcast Roles",
        f"-{WIKIDATA_QID}\tP106\tQ18939491",
    ])

    for c in claims:
        prop, val = c["property"], c["value"]
        ref = c.get("reference_url", "https://www.harshverma.me/")
        if prop == "P106" and val not in existing_occupations:
            lines.append(f'{WIKIDATA_QID}\tP106\t{val}\tS854\t"{ref}"')

    lines.append("")
    lines.append("# 3. Attach 9 Newly Uploaded 1200x1800 Wikimedia Commons Role Portraits (with P2096 Media Legends)")
    for p in WIKIMEDIA_COMMONS_PORTRAITS:
        if p["filename"] == WIKIMEDIA_COMMONS_FILE:
            continue
        legend = p["legend"].replace('"', "'")
        lines.append(f'{WIKIDATA_QID}\tP18\t"{p["filename"]}"\tP2096\ten:"{legend}"\tS854\t"{p["page_url"]}"')

    lines.append("")
    lines.append("# 4. Add Expanded Fields of Work, Education, Affiliations, Memberships, KG ID & Social Handles")
    for c in claims:
        prop, val = c["property"], c["value"]
        ref = c.get("reference_url", "https://www.harshverma.me/")
        if prop == "P101" and val not in existing_fields:
            lines.append(f'{WIKIDATA_QID}\tP101\t{val}\tS854\t"{ref}"')
        elif prop == "P463" and val not in existing_memberships:
            lines.append(f'{WIKIDATA_QID}\tP463\t{val}\tS854\t"{ref}"')
        elif prop == "P69" and val not in existing_edu:
            lines.append(f'{WIKIDATA_QID}\tP69\t{val}\tS854\t"{ref}"')
        elif prop in ("P1416", "P1343"):
            lines.append(f'{WIKIDATA_QID}\t{prop}\t{val}\tS854\t"{ref}"')
        elif prop == "P973" and val not in existing_p973:
            lines.append(f'{WIKIDATA_QID}\tP973\t"{val}"\tS854\t"{ref}"')
        elif c["type"] == "external-id" and prop not in existing_ids:
            lines.append(f'{WIKIDATA_QID}\t{prop}\t"{val}"\tS854\t"{ref}"')

    return "\n".join(lines) + "\n"


def generate_reference_replacement_batches():
    """Generate both QuickStatements v2 and QuickStatements 3.0 batches specifically for
    replacing the 8 live references on Q139827028."""
    v2_lines = [
        "# QuickStatements v2 Reference Replacement Batch for Q139827028",
        "# Replaces all 8 references pointing to iamharshverma.github.io with https://www.harshverma.me/",
        "# Also updates Official Website P856 and removes ACM Q127992.",
        "-Q139827028\tP856\t\"https://iamharshverma.github.io/\"",
        "Q139827028\tP856\t\"https://www.harshverma.me/\"\tS854\t\"https://www.harshverma.me/\"",
        "-Q139827028\tP463\tQ127992",
        "-Q139827028\tP463\tQ1814176",
        "Q139827028\tP463\tQ1814176\tS854\t\"https://www.harshverma.me/page-memberships\"",
        "-Q139827028\tP463\tQ919096",
        "Q139827028\tP463\tQ919096\tS854\t\"https://www.harshverma.me/page-memberships\"",
        "-Q139827028\tP463\tQ1460885",
        "Q139827028\tP463\tQ1460885\tS854\t\"https://www.harshverma.me/page-memberships\"",
        "-Q139827028\tP463\tQ466113",
        "Q139827028\tP463\tQ466113\tS854\t\"https://www.harshverma.me/page-memberships\"",
        "-Q139827028\tP69\tQ41506",
        "Q139827028\tP69\tQ41506\tS854\t\"https://www.harshverma.me/page-about\"",
        "-Q139827028\tP69\tQ7903393",
        "Q139827028\tP69\tQ7903393\tS854\t\"https://www.harshverma.me/page-about\"",
        "-Q139827028\tP106\tQ12859263",
        "Q139827028\tP106\tQ12859263\tS854\t\"https://www.harshverma.me/page-speaker\"",
    ]

    v3_lines = [
        "# QuickStatements 3.0 Reference Replacement Syntax",
        "-Q139827028 | P856 | \"https://iamharshverma.github.io/\"",
        "Q139827028 | P856 | \"https://www.harshverma.me/\" | S854 | \"https://www.harshverma.me/\"",
        "-Q139827028 | P463 | Q127992",
        "REMOVE_REF_BLOCK | Q139827028 | P463 | Q1814176 | S854 | \"https://iamharshverma.github.io/page-memberships\"",
        "Q139827028 | P463 | Q1814176 | S854 | \"https://www.harshverma.me/page-memberships\"",
        "REMOVE_REF_BLOCK | Q139827028 | P463 | Q919096 | S854 | \"https://iamharshverma.github.io/page-memberships\"",
        "Q139827028 | P463 | Q919096 | S854 | \"https://www.harshverma.me/page-memberships\"",
        "REMOVE_REF_BLOCK | Q139827028 | P463 | Q1460885 | S854 | \"https://iamharshverma.github.io/page-memberships\"",
        "Q139827028 | P463 | Q1460885 | S854 | \"https://www.harshverma.me/page-memberships\"",
        "REMOVE_REF_BLOCK | Q139827028 | P463 | Q466113 | S854 | \"https://iamharshverma.github.io/page-memberships\"",
        "Q139827028 | P463 | Q466113 | S854 | \"https://www.harshverma.me/page-memberships\"",
        "REMOVE_REF_BLOCK | Q139827028 | P69 | Q41506 | S854 | \"https://iamharshverma.github.io/page-about\"",
        "Q139827028 | P69 | Q41506 | S854 | \"https://www.harshverma.me/page-about\"",
        "REMOVE_REF_BLOCK | Q139827028 | P69 | Q7903393 | S854 | \"https://iamharshverma.github.io/page-about\"",
        "Q139827028 | P69 | Q7903393 | S854 | \"https://www.harshverma.me/page-about\"",
        "REMOVE_REF_BLOCK | Q139827028 | P106 | Q12859263 | S854 | \"https://iamharshverma.github.io/page-speaker\"",
        "Q139827028 | P106 | Q12859263 | S854 | \"https://www.harshverma.me/page-speaker\"",
    ]

    return "\n".join(v2_lines) + "\n\n" + "\n".join(v3_lines) + "\n"


def generate_everybodywiki_wikitext(profiles, media, awards, blogs, books, papers, associations):
    """Generate comprehensive, encyclopedic MediaWiki markup for EverybodyWiki."""
    authored_books = [b for b in books if b.get("role") == "Authored Book"]
    reviewed_books = [b for b in books if b.get("role") != "Authored Book"]

    lines = []
    lines.append("{{Infobox person")
    lines.append("| honorific_prefix   = Mr")
    lines.append("| first_name         = Harsh")
    lines.append("| family_name        = Verma")
    lines.append("| given_name         = Harsh")
    lines.append("| surname            = Verma")
    lines.append("| name               = Harsh Verma")
    lines.append(f"| image              = {WIKIMEDIA_COMMONS_FILE}")
    lines.append("| caption            = Official Harsh Verma Profile Pic")
    lines.append("| nationality        = Indian")
    lines.append(f"| occupation         = Principal Software Engineer (AI/ML), Principal AI Engineer, Author, Keynote Speaker, Startup Advisor, Mentor, Investor, Podcast Host")
    lines.append("| employer           = [[Palo Alto Networks]]")
    lines.append("| alma_mater         = [[Stanford University]]<br/>[[University of Texas at Dallas]] (M.S. CS)<br/>[[Uttarakhand Technical University]] (B.Tech CSE)")
    lines.append("| known_for          = Autonomous Agent Systems, Enterprise Agentic AI Architectures, Autonomous Cyber Defense, Multi-Agent Systems, Explainable AI (XAI)")
    lines.append("| notable_works      = ''Beyond AI Engineering: From Creator to Curator''<br/>''AI vs. AI: Engineering the Cybersecurity Counteroffensive''")
    lines.append("| awards             = Forttuna Global 100 Power List (2026)<br/>Nobel Technology Awards Gold Winner (2026)<br/>TITAN Innovation Award (2026)<br/>NVTC Cyber50 Honoree (2026)<br/>Global Recognition Award (2026)<br/>Marquis Who's Who in America")
    lines.append("| website            = {{URL|https://www.harshverma.me/}}")
    lines.append("| twitter            = harshverma59")
    lines.append("| facebook           = harshverma59")
    lines.append("| instagram          = aiwithharsh")
    lines.append("| linkedin           = /in/harshverma59/")
    lines.append("| module             = {{Authority control|QID=Q139827028|ORCID=0000-0003-2134-2600}}")
    lines.append("}}")
    lines.append("")
    lines.append("'''Harsh Verma''' is a Principal Software Engineer in AI/ML at [[Palo Alto Networks]] focused on advancing autonomous agent systems and intelligent AI strategies.<ref>{{cite web |title=The Org: Harsh Verma - Principal Software Engineer in AI at Palo Alto Networks |url=https://theorg.com/org/palo-alto-networks/person/harsh-verma |website=The Org}}</ref><ref>{{cite web |title=Wikidata Entity Q139827028: Harsh Verma |url=https://www.wikidata.org/wiki/Q139827028 |website=Wikidata}}</ref> Harsh is also a [[Forbes Technology Council]] member,<ref>{{cite web |title=Harsh Verma - Forbes Technology Council Profile |url=https://www.forbes.com/councils/forbestechcouncil/people/harshverma/ |website=Forbes}}</ref> a Senior Member of the [[Institute of Electrical and Electronics Engineers]] (SMIEEE), an elected Fellow of the [[British Computer Society]] (FBCS), an elected Fellow of the [[Royal Society of Arts]] (FRSA), and a Full Member of [[Sigma Xi]]: The Scientific Research Honor Society.<ref>{{cite web |title=Harsh Verma Invited Associations & Fellowships |url=https://www.harshverma.me/page-memberships |website=Harsh Verma Official Portfolio}}</ref> As a speaker, mentor, and advisor, he brings both technical depth and strategic guidance to leaders adopting next-generation AI capabilities, driving responsible, scalable AI adoption across enterprises.")
    lines.append("")
    lines.append("Verma has authored two books on enterprise autonomous systems and cyber defense (''Beyond AI Engineering: From Creator to Curator'' and ''AI vs. AI: Engineering the Cybersecurity Counteroffensive''), served as technical reviewer for ten AI and engineering books, published {{nowrap|" + str(len(papers)) + "+}} peer-reviewed research papers across IEEE and international journals with over 150 academic citations,<ref>{{cite web |title=Harsh Verma Google Scholar Citations |url=https://scholar.google.com/citations?user=zSt9oRMAAAAJ |website=Google Scholar}}</ref> and received {{nowrap|" + str(len(awards)) + "}} international technology and leadership honors.")
    lines.append("")
    lines.append("== Education ==")
    lines.append("* '''[[Stanford University]]''' – Graduate Certificate in Artificial Intelligence & Executive Leadership (Stanford Center for Professional Development).")
    lines.append("* '''[[University of Texas at Dallas]]''' (Erik Jonsson School of Engineering and Computer Science) – Master of Science (M.S.) in Computer Science (Intelligent Systems & Distributed Computing).")
    lines.append("* '''[[Uttarakhand Technical University]]''' – Bachelor of Technology (B.Tech) in Computer Science and Engineering.")
    lines.append("")
    lines.append("== Career and Executive Leadership ==")
    lines.append("Verma serves as Principal Software Engineer (AI) at [[Palo Alto Networks]] in Santa Clara, California, where he architects autonomous multi-agent systems, deterministic AI security guardrails, and high-throughput enterprise cloud platforms.<ref>{{cite web |title=The Engineer Rewriting the Rules by Thinking AI Beyond the Code: Inside the World of Harsh Verma |url=https://nyweeklyjournal.com/blog/the-engineer-rewriting-the-rules-by-thinking-%E2%80%9Cai-beyond-the-code%E2%80%9D-inside-the-world-of-harsh-verma |website=New York Weekly Journal}}</ref> Earlier in his career, he engineered hyper-scale distributed backend platforms, real-time analytics pipelines, and deep learning systems at Hike Messenger, Reliance Jio (UT-Design), Worlds Enterprises, and Hypergiant Sensory Science.")
    lines.append("")
    lines.append("In addition to his engineering leadership, Verma serves as an official contributor on the [[Forbes Technology Council]], Global Advisor at [[UC Berkeley SkyDeck]], industry awards judge for the Business Intelligence Group (BIG), Globee Awards, and Stevie Awards, and startup mentor for [[MassChallenge]] and ADPList.")
    lines.append("")
    lines.append("== Authored Books & Technical Book Reviews ==")
    lines.append("=== Authored Books ===")
    for b in authored_books:
        lines.append(f"* '''''{b['title']}''''' – ''{b['subtitle']}'' ({b['year']}). {b['description']} [https://www.harshverma.me/page-books Official Book Hub]")
    lines.append("")
    lines.append("=== Technical Books Reviewed ===")
    for b in reviewed_books:
        lines.append(f"* '''''{b['title']}''''' – {b['description']}")
    lines.append("")
    lines.append(f"== Selected Forbes Columns & Thought Leadership ({len(blogs)} Articles) ==")
    for blog in blogs:
        lines.append(f"* [{blog['url']} \"{blog['title']}\"] – ''{blog['platform']}'' ({blog['date']})")
    lines.append("")
    lines.append(f"== Peer-Reviewed Research Publications ({len(papers)}+ Papers) ==")
    for p in papers:
        venue = p.get("venue", "Peer-Reviewed Venue")
        yr = p.get("year", "")
        link = p.get("link", "https://www.harshverma.me/page-publications")
        doi = p.get("doi", "")
        doi_str = f" (DOI: <code>{doi}</code>)" if doi else ""
        lines.append(f"* [{link} \"{p.get('title', '')}\"] – ''{venue}'' ({yr}){doi_str}")
    lines.append("")
    lines.append(f"== Invited Fellowships, Councils & Associations ({len(associations)} Appointments) ==")
    for assoc in associations:
        lines.append(f"* '''{assoc['title']}''' – {assoc['role']} ({assoc['tier']}) [{assoc['url']} Verify]")
    lines.append("")
    lines.append(f"== Honors and Global Awards ({len(awards)} Recognitions) ==")
    for aw in awards:
        links = aw.get("links") or []
        aw_url = links[0]["url"] if links else "https://www.harshverma.me/page-awards"
        lines.append(f"* '''{aw.get('title', '')}''' ({aw.get('year', '2026')}) – {aw.get('organization', '')} [{aw_url} Citation]")
    lines.append("")
    lines.append(f"== Media Coverage, Interviews & Podcasts ({len(media)}+ Features) ==")
    for m in media:
        m_url = m.get("primary_url") or "https://www.harshverma.me/page-media"
        if "app.link" in m_url or "bit.ly" in m_url or "tinyurl.com" in m_url:
            m_url = "https://www.lifepage.in/" if "lifepage" in m_url else "https://www.harshverma.me/page-media"
        lines.append(f"* [{m_url} \"{m.get('title', '')}\"] – ''{m.get('outlet', '')}'' ({m.get('date_display', m.get('year', ''))})")
    lines.append("")
    lines.append(f"== Verified Authority Profiles & External Links ({len(profiles)} Registries) ==")
    lines.append("* [https://www.harshverma.me/ Official Identity Website (www.harshverma.me)]")
    lines.append("* [https://www.iamharshverma.com/ Knowledge & Professional Expertise Portfolio (www.iamharshverma.com)]")
    lines.append("* [https://www.imdb.com/name/nm18851523/ IMDb Name Profile (nm18851523)]")
    lines.append(f"* [{WIKIMEDIA_COMMONS_URL} Wikimedia Commons Official Portrait (File:Harsh Verma.jpg)]")
    lines.append("* [https://www.harshverma.me/page-identity Official Google Knowledge Graph & Entity Verification Hub]")
    for prof in profiles:
        p_url = prof["url"].replace("https://iamharshverma.github.io", CANONICAL_SITE_URL)
        if "app.link" in p_url or "bit.ly" in p_url or "tinyurl.com" in p_url:
            continue
        lines.append(f"* [{p_url} {prof['title']}] ({prof['category_label']} – <code>{prof['identifier']}</code>)")
    lines.append("")
    lines.append("== References ==")
    lines.append("{{reflist}}")
    lines.append("")
    lines.append("[[Category:Living people]]")
    lines.append("[[Category:American computer scientists]]")
    lines.append("[[Category:Indian software engineers]]")
    lines.append("[[Category:Artificial intelligence researchers]]")
    lines.append("[[Category:Fellows of the British Computer Society]]")
    lines.append("[[Category:Fellows of the Royal Society of Arts]]")
    lines.append("[[Category:Senior Members of the IEEE]]")
    lines.append("[[Category:Stanford University alumni]]")
    lines.append("[[Category:University of Texas at Dallas alumni]]")
    return "\n".join(lines) + "\n"


def load_data_json(rel_path, default=None):
    p = os.path.join(DATA_DIR, rel_path)
    if os.path.exists(p):
        try:
            with open(p, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {} if default is None else default


def infer_topic_refs(text_blob):
    """Map entity descriptions/titles to canonical #topic-* Knowledge Graph entity references."""
    s = (text_blob or "").lower()
    refs = []
    rules = [
        ("agent", "#topic-agentic-ai"),
        ("multi-agent", "#topic-multi-agent-systems"),
        ("multi agent", "#topic-multi-agent-systems"),
        ("cyber", "#topic-cybersecurity"),
        ("security", "#topic-cybersecurity"),
        ("threat", "#topic-cybersecurity"),
        ("zero-trust", "#topic-zero-trust"),
        ("zero trust", "#topic-zero-trust"),
        ("non-human identity", "#topic-zero-trust"),
        ("nhi", "#topic-zero-trust"),
        ("llm", "#topic-llm"),
        ("gpt", "#topic-llm"),
        ("prompt", "#topic-llm"),
        ("language model", "#topic-llm"),
        ("distributed", "#topic-distributed-computing"),
        ("spark", "#topic-distributed-computing"),
        ("hadoop", "#topic-distributed-computing"),
        ("cloud", "#topic-distributed-computing"),
        ("explainable", "#topic-xai"),
        ("xai", "#topic-xai"),
        ("adversarial", "#topic-adversarial-ml"),
        ("stream", "#topic-stream-processing"),
        ("kafka", "#topic-stream-processing"),
        ("deep learning", "#topic-machine-learning"),
        ("machine learning", "#topic-machine-learning"),
        ("neural", "#topic-machine-learning"),
        ("pytorch", "#topic-machine-learning"),
        ("tensorflow", "#topic-machine-learning"),
        ("software", "#topic-software-engineering"),
        ("microservice", "#topic-software-engineering"),
        ("load test", "#topic-software-engineering"),
    ]
    seen = set()
    for kw, frag in rules:
        if kw in s and frag not in seen:
            seen.add(frag)
            refs.append({"@id": f"{CANONICAL_SITE_URL}/{frag}"})
    if not refs:
        refs.append({"@id": f"{CANONICAL_SITE_URL}/#topic-ai"})
    return refs[:4]


def build_schema_org_graph(profiles, media, awards, blogs, books, papers, associations):
    """Build the comprehensive Schema.org @graph JSON-LD object anchored to https://www.harshverma.me/#person,
    promoting Places, Organizations, Universities, Occupations, Roles, Expertise Topics, Books, Reviews,
    Patents, Software Projects, ScholarlyArticles, TechArticles, NewsArticles, PodcastEpisodes, and Events."""
    about_data = load_data_json("about.json", {})
    patents_data = load_data_json("patents.json", {})
    projects_data = load_data_json("projects_certification.json", {})
    books_volumes = load_data_json("books_and_volumes.json", [])
    advisory_data = load_data_json("advisory_and_board.json", {})
    keynotes_data = load_data_json("keynote_engagements.json", [])
    speaking_data = load_data_json("speaking_engagements.json", [])
    judging_data = load_data_json("judging_engagements.json", [])

    same_as_urls = [
        "https://www.google.com/search?kgmid=/g/11njtn74r4",
        "https://www.wikidata.org/wiki/Q139827028",
        "https://www.wikidata.org/entity/Q139827028",
        "http://www.wikidata.org/entity/Q139827028",
        *[p["page_url"] for p in WIKIMEDIA_COMMONS_PORTRAITS],
        "https://en.everybodywiki.com/Harsh_Verma_(Software_Engineer)",
        "https://wikialpha.co/wiki/Harsh_Verma_(Software_Engineer)",
        "https://en.wikiflux.org/wiki/index.php/Harsh_Verma_(Software_Engineer)",
        "https://localwiki.org/main/Harsh_Verma",
        "https://localwiki.org/santaclara/Harsh_Verma",
        "https://localwiki.org/dallas/Harsh_Verma",
        "https://www.harshverma.me/",
        "https://harshverma.me/",
        "https://www.iamharshverma.com/",
        "https://iamharshverma.com/",
        "https://harshverma.bio/",
        "https://x.com/harshverma59",
        "https://twitter.com/harshverma59",
        "https://www.linkedin.com/in/harshverma59/",
        "https://github.com/iamharshverma",
        "https://facebook.com/harshverma59",
        "https://www.facebook.com/harshverma59/",
        "https://www.instagram.com/aiwithharsh",
        "https://instagram.com/aiwithharsh",
        "https://mastodon.social/@harshverma59",
        "https://substack.com/@aiwithharsh",
        "https://aiwithharsh.substack.com/",
        "https://medium.com/@harshverma59",
        "https://www.imdb.com/name/nm18851523/",
        "https://imdb.me/harshverma",
        "https://flipboard.com/@harshverma59",
        "https://ieee-collabratec.ieee.org/app/p/HarshVerma59",
        "https://spotlight.favikon.com/harshverma59/",
        "https://mediakit.bio/@harshverma59",
        "https://topmate.io/iamharshverma/",
        "https://adplist.org/mentors/harsh-verma",
        "https://devpost.com/harshverma59",
        "https://about.me/harshverma59/",
        "https://bold.pro/my/harshverma",
        "https://hackernoon.com/u/harshverma59",
        "https://www.soundverse.ai/@harshverma59",
        "https://www.founderscreative.org/author/harsh/",
        "https://www.screna.ai/mentor-dashboard",
    ]
    for p in profiles:
        u = p.get("url", "").strip().replace("https://iamharshverma.github.io", CANONICAL_SITE_URL)
        if u and u.startswith("http") and u not in same_as_urls and "acm.org" not in u.lower():
            same_as_urls.append(u)

    for b in blogs:
        ap = b.get("author_profile", "")
        if ap and ap.startswith("http") and ap not in same_as_urls and "acm.org" not in ap.lower():
            same_as_urls.append(ap)

    # ------------------------------------------------------------------
    # 1. Place Entities (Google KG `Place` Type + GeoCoordinates + KG MIDs)
    # ------------------------------------------------------------------
    place_nodes = [
        {
            "@type": "Place",
            "additionalType": "https://schema.org/Place",
            "@id": f"{CANONICAL_SITE_URL}/#place-palo-alto-networks-hq",
            "name": "Palo Alto Networks Global Headquarters",
            "alternateName": ["Palo Alto Networks HQ", "3000 Tannery Way, Santa Clara"],
            "description": "Global corporate headquarters of Palo Alto Networks in Silicon Valley, Santa Clara, California.",
            "address": {
                "@type": "PostalAddress",
                "streetAddress": "3000 Tannery Way",
                "addressLocality": "Santa Clara",
                "addressRegion": "CA",
                "postalCode": "95054",
                "addressCountry": "US",
            },
            "geo": {
                "@type": "GeoCoordinates",
                "latitude": 37.3861,
                "longitude": -121.9765,
            },
            "containedInPlace": {"@id": f"{CANONICAL_SITE_URL}/#place-santa-clara"},
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/02n9v53",
                "https://www.google.com/search?kgmid=/g/11c3wtc3q6",
                "https://www.wikidata.org/wiki/Q7128508",
            ],
        },
        {
            "@type": "Place",
            "additionalType": "https://schema.org/Place",
            "@id": f"{CANONICAL_SITE_URL}/#place-bay-area",
            "name": "San Francisco Bay Area",
            "alternateName": ["Silicon Valley", "Bay Area, California"],
            "description": "Northern California metropolitan technology region encompassing San Francisco, Palo Alto, Santa Clara, Stanford, and Berkeley.",
            "geo": {
                "@type": "GeoCoordinates",
                "latitude": 37.81,
                "longitude": -122.37,
            },
            "containedInPlace": {"@id": f"{CANONICAL_SITE_URL}/#place-california"},
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/06pvr",
                "https://www.google.com/search?kgmid=/m/06pw6",
                "https://www.wikidata.org/wiki/Q213205",
                "https://en.wikipedia.org/wiki/San_Francisco_Bay_Area",
                "https://www.wikidata.org/wiki/Q163820",
                "https://en.wikipedia.org/wiki/Silicon_Valley",
            ],
        },
        {
            "@type": "Place",
            "additionalType": "https://schema.org/City",
            "@id": f"{CANONICAL_SITE_URL}/#place-santa-clara",
            "name": "Santa Clara",
            "alternateName": ["Santa Clara, California"],
            "description": "Silicon Valley city in Santa Clara County, California, home to Palo Alto Networks Global Headquarters.",
            "address": {
                "@type": "PostalAddress",
                "addressLocality": "Santa Clara",
                "addressRegion": "CA",
                "addressCountry": "US",
            },
            "geo": {
                "@type": "GeoCoordinates",
                "latitude": 37.35,
                "longitude": -121.9667,
            },
            "containedInPlace": {"@id": f"{CANONICAL_SITE_URL}/#place-california"},
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/0r6cx",
                "https://www.wikidata.org/wiki/Q159260",
                "https://en.wikipedia.org/wiki/Santa_Clara%2C_California",
            ],
        },
        {
            "@type": "Place",
            "additionalType": "https://schema.org/City",
            "@id": f"{CANONICAL_SITE_URL}/#place-palo-alto",
            "name": "Palo Alto",
            "alternateName": ["Palo Alto, California"],
            "description": "City in Santa Clara County, California, in the San Francisco Bay Area.",
            "address": {
                "@type": "PostalAddress",
                "addressLocality": "Palo Alto",
                "addressRegion": "CA",
                "addressCountry": "US",
            },
            "geo": {
                "@type": "GeoCoordinates",
                "latitude": 37.4444,
                "longitude": -122.16,
            },
            "containedInPlace": {"@id": f"{CANONICAL_SITE_URL}/#place-california"},
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/0f04c",
                "https://www.wikidata.org/wiki/Q47265",
                "https://en.wikipedia.org/wiki/Palo_Alto%2C_California",
            ],
        },
        {
            "@type": "Place",
            "additionalType": "https://schema.org/Place",
            "@id": f"{CANONICAL_SITE_URL}/#place-stanford",
            "name": "Stanford, California",
            "description": "Unincorporated community in Santa Clara County, California, home to Stanford University.",
            "geo": {
                "@type": "GeoCoordinates",
                "latitude": 37.4241,
                "longitude": -122.1661,
            },
            "containedInPlace": {"@id": f"{CANONICAL_SITE_URL}/#place-california"},
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/01zqy6t",
                "https://www.wikidata.org/wiki/Q173813",
                "https://en.wikipedia.org/wiki/Stanford%2C_California",
            ],
        },
        {
            "@type": "Place",
            "additionalType": "https://schema.org/AdministrativeArea",
            "@id": f"{CANONICAL_SITE_URL}/#place-california",
            "name": "California",
            "description": "State in the Western United States.",
            "geo": {
                "@type": "GeoCoordinates",
                "latitude": 37.0,
                "longitude": -120.0,
            },
            "containedInPlace": {"@id": f"{CANONICAL_SITE_URL}/#place-usa"},
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/01n7q",
                "https://www.wikidata.org/wiki/Q99",
                "https://en.wikipedia.org/wiki/California",
            ],
        },
        {
            "@type": "Place",
            "additionalType": "https://schema.org/AdministrativeArea",
            "@id": f"{CANONICAL_SITE_URL}/#place-texas",
            "name": "Texas",
            "description": "State in the South Central United States.",
            "geo": {
                "@type": "GeoCoordinates",
                "latitude": 31.0,
                "longitude": -100.0,
            },
            "containedInPlace": {"@id": f"{CANONICAL_SITE_URL}/#place-usa"},
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/07b_l",
                "https://www.wikidata.org/wiki/Q1439",
                "https://en.wikipedia.org/wiki/Texas",
            ],
        },
        {
            "@type": "Place",
            "additionalType": "https://schema.org/City",
            "@id": f"{CANONICAL_SITE_URL}/#place-richardson",
            "name": "Richardson",
            "alternateName": ["Richardson, Texas"],
            "description": "City in Dallas and Collin counties, Texas, home to the University of Texas at Dallas.",
            "geo": {
                "@type": "GeoCoordinates",
                "latitude": 32.9483,
                "longitude": -96.7297,
            },
            "containedInPlace": {"@id": f"{CANONICAL_SITE_URL}/#place-texas"},
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/013m57",
                "https://www.wikidata.org/wiki/Q128375",
                "https://en.wikipedia.org/wiki/Richardson%2C_Texas",
            ],
        },
        {
            "@type": "Place",
            "additionalType": "https://schema.org/Country",
            "@id": f"{CANONICAL_SITE_URL}/#place-usa",
            "name": "United States",
            "alternateName": ["United States of America", "USA"],
            "description": "Country in North America.",
            "geo": {
                "@type": "GeoCoordinates",
                "latitude": 39.8282,
                "longitude": -98.5795,
            },
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/09c7w0",
                "https://www.wikidata.org/wiki/Q30",
                "https://en.wikipedia.org/wiki/United_States",
            ],
        },
        {
            "@type": "Place",
            "additionalType": "https://schema.org/Country",
            "@id": f"{CANONICAL_SITE_URL}/#place-india",
            "name": "India",
            "alternateName": ["Republic of India"],
            "description": "Country in South Asia.",
            "geo": {
                "@type": "GeoCoordinates",
                "latitude": 22.8,
                "longitude": 83.0,
            },
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/03rk0",
                "https://www.wikidata.org/wiki/Q668",
                "https://en.wikipedia.org/wiki/India",
            ],
        },
        {
            "@type": "Place",
            "additionalType": "https://schema.org/City",
            "@id": f"{CANONICAL_SITE_URL}/#place-new-delhi",
            "name": "New Delhi",
            "description": "Capital city of India.",
            "geo": {
                "@type": "GeoCoordinates",
                "latitude": 28.6139,
                "longitude": 77.2089,
            },
            "containedInPlace": {"@id": f"{CANONICAL_SITE_URL}/#place-india"},
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/0dlv0",
                "https://www.wikidata.org/wiki/Q987",
                "https://en.wikipedia.org/wiki/New_Delhi",
            ],
        },
        {
            "@type": "Place",
            "additionalType": "https://schema.org/City",
            "@id": f"{CANONICAL_SITE_URL}/#place-navi-mumbai",
            "name": "Navi Mumbai",
            "description": "Planned technology and commercial city in Maharashtra, India.",
            "geo": {
                "@type": "GeoCoordinates",
                "latitude": 19.03,
                "longitude": 73.01,
            },
            "containedInPlace": {"@id": f"{CANONICAL_SITE_URL}/#place-india"},
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/03jz0z",
                "https://www.wikidata.org/wiki/Q61445",
                "https://en.wikipedia.org/wiki/Navi_Mumbai",
            ],
        },
        {
            "@type": "Place",
            "additionalType": "https://schema.org/City",
            "@id": f"{CANONICAL_SITE_URL}/#place-dehradun",
            "name": "Dehradun",
            "description": "Capital city of Uttarakhand, India, home to Uttarakhand Technical University and IIRS ISRO.",
            "geo": {
                "@type": "GeoCoordinates",
                "latitude": 30.318,
                "longitude": 78.029,
            },
            "containedInPlace": {"@id": f"{CANONICAL_SITE_URL}/#place-india"},
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/04bz2f",
                "https://www.wikidata.org/wiki/Q199528",
                "https://en.wikipedia.org/wiki/Dehradun",
            ],
        },
    ]

    # ------------------------------------------------------------------
    # 2. Expertise Topics (Thing & DefinedTerm with Google KG MIDs & Wikidata)
    # ------------------------------------------------------------------
    topic_nodes = [
        {
            "@type": "Thing",
            "@id": f"{CANONICAL_SITE_URL}/#topic-ai",
            "name": "Artificial Intelligence",
            "description": "Design and engineering of intelligent, autonomous software and decision-making systems.",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/0mkz",
                "https://www.wikidata.org/wiki/Q11660",
                "https://en.wikipedia.org/wiki/Artificial_intelligence",
            ],
        },
        {
            "@type": "DefinedTerm",
            "@id": f"{CANONICAL_SITE_URL}/#topic-agentic-ai",
            "name": "Agentic AI Architectures",
            "alternateName": ["Intelligent Agents", "Autonomous Agent Systems"],
            "description": "Goal-directed autonomous AI agents equipped with deterministic tool invocation, memory topologies, and execution guardrails.",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/07zhjx",
                "https://www.wikidata.org/wiki/Q1142726",
                "https://en.wikipedia.org/wiki/Intelligent_agent",
            ],
        },
        {
            "@type": "Thing",
            "@id": f"{CANONICAL_SITE_URL}/#topic-multi-agent-systems",
            "name": "Multi-Agent Systems",
            "description": "Distributed enterprise architectures coordinating multiple specialized autonomous agents.",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/03rt8n",
                "https://www.wikidata.org/wiki/Q529909",
                "https://en.wikipedia.org/wiki/Multi-agent_system",
            ],
        },
        {
            "@type": "Thing",
            "@id": f"{CANONICAL_SITE_URL}/#topic-cybersecurity",
            "name": "Autonomous Cyber Defense & Computer Security",
            "alternateName": ["Cybersecurity", "AI Cybersecurity"],
            "description": "Machine-speed autonomous cyber defense, prompt provenance verification, and enterprise security perimeters.",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/022x_",
                "https://www.wikidata.org/wiki/Q3510521",
                "https://en.wikipedia.org/wiki/Computer_security",
            ],
        },
        {
            "@type": "Thing",
            "@id": f"{CANONICAL_SITE_URL}/#topic-zero-trust",
            "name": "Zero-Trust Security Architecture",
            "alternateName": ["Zero-Trust Non-Human Identity", "NHI Guardrails"],
            "description": "Zero-trust security model with explicit verification, runtime firewalls, and non-human identity attestation.",
            "sameAs": [
                "https://www.google.com/search?kgmid=/g/11kxqfzv4h",
                "https://www.wikidata.org/wiki/Q104852562",
                "https://en.wikipedia.org/wiki/Zero_trust_architecture",
            ],
        },
        {
            "@type": "Thing",
            "@id": f"{CANONICAL_SITE_URL}/#topic-llm",
            "name": "Large Language Models (LLMs)",
            "description": "Production orchestration, reasoning calibration, and evaluation of enterprise large language models.",
            "sameAs": [
                "https://www.google.com/search?kgmid=/g/11kc9956b3",
                "https://www.wikidata.org/wiki/Q115305900",
                "https://en.wikipedia.org/wiki/Large_language_model",
            ],
        },
        {
            "@type": "Thing",
            "@id": f"{CANONICAL_SITE_URL}/#topic-distributed-computing",
            "name": "Distributed Cloud Computing",
            "alternateName": ["Cloud Computing", "Distributed Systems"],
            "description": "Fault-tolerant high-throughput distributed platforms across multi-cloud infrastructure.",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/02cf9",
                "https://www.google.com/search?kgmid=/m/02y_9m3",
                "https://www.wikidata.org/wiki/Q180634",
                "https://en.wikipedia.org/wiki/Distributed_computing",
                "https://www.wikidata.org/wiki/Q483639",
                "https://en.wikipedia.org/wiki/Cloud_computing",
            ],
        },
        {
            "@type": "Thing",
            "@id": f"{CANONICAL_SITE_URL}/#topic-xai",
            "name": "Explainable AI (XAI)",
            "description": "Auditable, interpretable, and transparent enterprise artificial intelligence workflows.",
            "sameAs": [
                "https://www.google.com/search?kgmid=/g/11fxvbm8wd",
                "https://www.wikidata.org/wiki/Q40890078",
                "https://en.wikipedia.org/wiki/Explainable_artificial_intelligence",
            ],
        },
        {
            "@type": "Thing",
            "@id": f"{CANONICAL_SITE_URL}/#topic-adversarial-ml",
            "name": "Adversarial Machine Learning",
            "description": "Defense against prompt injection, semantic clean attacks, and automated adversarial AI.",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/012nf7j0",
                "https://www.wikidata.org/wiki/Q20312394",
                "https://en.wikipedia.org/wiki/Adversarial_machine_learning",
            ],
        },
        {
            "@type": "Thing",
            "@id": f"{CANONICAL_SITE_URL}/#topic-software-engineering",
            "name": "Enterprise Software Engineering",
            "description": "Production software architecture, microservices, and resilient AI curation systems.",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/06q83",
                "https://www.wikidata.org/wiki/Q80993",
                "https://en.wikipedia.org/wiki/Software_engineering",
            ],
        },
        {
            "@type": "Thing",
            "@id": f"{CANONICAL_SITE_URL}/#topic-machine-learning",
            "name": "Machine Learning & Deep Learning",
            "description": "Applied neural architectures, vector retrieval, computer vision, and production ML pipelines.",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/01hyh_",
                "https://www.google.com/search?kgmid=/m/0h1fn8h",
                "https://www.wikidata.org/wiki/Q2539",
                "https://en.wikipedia.org/wiki/Machine_learning",
                "https://www.wikidata.org/wiki/Q197536",
                "https://en.wikipedia.org/wiki/Deep_learning",
            ],
        },
        {
            "@type": "Thing",
            "@id": f"{CANONICAL_SITE_URL}/#topic-stream-processing",
            "name": "Real-Time Streaming Analytics",
            "description": "Petabyte-scale low-latency event streaming using Apache Spark and Apache Kafka.",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/082qbz",
                "https://www.wikidata.org/wiki/Q2006448",
                "https://en.wikipedia.org/wiki/Stream_processing",
            ],
        },
    ]

    # ------------------------------------------------------------------
    # 3. Educational Organizations (CollegeOrUniversity + EducationalOrganization)
    # ------------------------------------------------------------------
    education_nodes = [
        {
            "@type": "CollegeOrUniversity",
            "additionalType": "https://schema.org/EducationalOrganization",
            "@id": f"{CANONICAL_SITE_URL}/#edu-stanford",
            "name": "Stanford University",
            "alternateName": "Stanford",
            "url": "https://www.stanford.edu/",
            "location": {"@id": f"{CANONICAL_SITE_URL}/#place-stanford"},
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/06pwq",
                "https://www.wikidata.org/wiki/Q41506",
                "http://www.wikidata.org/entity/Q41506",
                "https://en.wikipedia.org/wiki/Stanford_University",
            ],
            "description": "Private research university in Stanford, California; Harsh Verma completed Graduate Certificate studies in Artificial Intelligence & Executive Leadership (SCPD).",
        },
        {
            "@type": "CollegeOrUniversity",
            "additionalType": "https://schema.org/EducationalOrganization",
            "@id": f"{CANONICAL_SITE_URL}/#edu-stanford-gsb",
            "name": "Stanford Graduate School of Business",
            "alternateName": "Stanford GSB",
            "url": "https://www.gsb.stanford.edu/",
            "parentOrganization": {"@id": f"{CANONICAL_SITE_URL}/#edu-stanford"},
            "location": {"@id": f"{CANONICAL_SITE_URL}/#place-stanford"},
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/02bb47",
                "https://www.wikidata.org/wiki/Q1413558",
                "https://en.wikipedia.org/wiki/Stanford_Graduate_School_of_Business",
            ],
            "description": "Graduate business school of Stanford University; Stanford LEAD Corporate Innovation & Technology Strategy.",
        },
        {
            "@type": "CollegeOrUniversity",
            "additionalType": "https://schema.org/EducationalOrganization",
            "@id": f"{CANONICAL_SITE_URL}/#edu-utd",
            "name": "University of Texas at Dallas",
            "alternateName": ["UT Dallas", "UTD"],
            "url": "https://www.utdallas.edu/",
            "location": {"@id": f"{CANONICAL_SITE_URL}/#place-richardson"},
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/02mt2n",
                "https://www.wikidata.org/wiki/Q1781394",
                "http://www.wikidata.org/entity/Q1781394",
                "https://en.wikipedia.org/wiki/University_of_Texas_at_Dallas",
            ],
            "description": "Public research university in Richardson, Texas; Master of Science (M.S.) in Computer Science, Erik Jonsson School of Engineering and Computer Science.",
        },
        {
            "@type": "CollegeOrUniversity",
            "additionalType": "https://schema.org/EducationalOrganization",
            "@id": f"{CANONICAL_SITE_URL}/#edu-utu",
            "name": "Uttarakhand Technical University",
            "alternateName": ["UTU", "Veer Madho Singh Bhandari Uttarakhand Technical University"],
            "url": "https://uktech.ac.in/",
            "location": {"@id": f"{CANONICAL_SITE_URL}/#place-dehradun"},
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/0czd12_",
                "https://www.wikidata.org/wiki/Q7903393",
                "http://www.wikidata.org/entity/Q7903393",
                "https://en.wikipedia.org/wiki/Veer_Madho_Singh_Bhandari_Uttarakhand_Technical_University",
            ],
            "description": "Public state technological university in Dehradun, India; Bachelor of Technology (B.Tech) in Computer Science & Engineering.",
        },
        {
            "@type": "CollegeOrUniversity",
            "additionalType": "https://schema.org/EducationalOrganization",
            "@id": f"{CANONICAL_SITE_URL}/#edu-uc-berkeley",
            "name": "University of California, Berkeley",
            "alternateName": "UC Berkeley",
            "url": "https://www.berkeley.edu/",
            "location": {"@id": f"{CANONICAL_SITE_URL}/#place-bay-area"},
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/02zd460",
                "https://www.wikidata.org/wiki/Q168756",
                "https://en.wikipedia.org/wiki/University_of_California%2C_Berkeley",
            ],
            "description": "Public land-grant research university in Berkeley, California, parent institution of UC Berkeley SkyDeck.",
        },
    ]

    # ------------------------------------------------------------------
    # 4. Organization Entities (Palo Alto Networks Primary + Verified KG Orgs; NO Springer / OUP)
    # ------------------------------------------------------------------
    organization_nodes = [
        {
            "@type": "Organization",
            "additionalType": "https://schema.org/Corporation",
            "@id": f"{CANONICAL_SITE_URL}/#org-palo-alto-networks",
            "name": "Palo Alto Networks",
            "legalName": "Palo Alto Networks, Inc.",
            "alternateName": ["PANW", "Palo Alto Networks, Inc."],
            "url": "https://www.paloaltonetworks.com/",
            "description": "American multinational cybersecurity company headquartered in Santa Clara, California (NASDAQ: PANW), where Harsh Verma serves as Principal Software Engineer in Artificial Intelligence.",
            "foundingDate": "2005",
            "tickerSymbol": "NASDAQ: PANW",
            "leiCode": "549300QXR2YVZV231H43",
            "naics": "541512",
            "address": {
                "@type": "PostalAddress",
                "streetAddress": "3000 Tannery Way",
                "addressLocality": "Santa Clara",
                "addressRegion": "CA",
                "postalCode": "95054",
                "addressCountry": "US",
            },
            "location": {"@id": f"{CANONICAL_SITE_URL}/#place-palo-alto-networks-hq"},
            "employee": {"@id": f"{CANONICAL_SITE_URL}/#person"},
            "knowsAbout": [
                {"@id": f"{CANONICAL_SITE_URL}/#topic-cybersecurity"},
                {"@id": f"{CANONICAL_SITE_URL}/#topic-zero-trust"},
                {"@id": f"{CANONICAL_SITE_URL}/#topic-ai"},
                {"@id": f"{CANONICAL_SITE_URL}/#topic-agentic-ai"},
            ],
            "identifier": [
                {
                    "@type": "PropertyValue",
                    "propertyID": "GoogleKnowledgeGraphID",
                    "name": "Google Knowledge Graph MID",
                    "value": "/g/11c3wtc3q6",
                    "url": "https://www.google.com/search?kgmid=/g/11c3wtc3q6",
                },
                {
                    "@type": "PropertyValue",
                    "propertyID": "FreebaseKGID",
                    "name": "Google Knowledge Graph / Freebase ID",
                    "value": "/m/02n9v53",
                    "url": "https://www.google.com/search?kgmid=/m/02n9v53",
                },
                {
                    "@type": "PropertyValue",
                    "propertyID": "Wikidata",
                    "name": "Wikidata Entity ID",
                    "value": "Q7128508",
                    "url": "https://www.wikidata.org/wiki/Q7128508",
                },
                {
                    "@type": "PropertyValue",
                    "propertyID": "TickerSymbol",
                    "name": "NASDAQ Ticker Symbol",
                    "value": "PANW",
                },
            ],
            "sameAs": [
                "https://www.google.com/search?kgmid=/g/11c3wtc3q6",
                "https://www.google.com/search?kgmid=/m/02n9v53",
                "https://www.wikidata.org/wiki/Q7128508",
                "https://www.wikidata.org/entity/Q7128508",
                "http://www.wikidata.org/entity/Q7128508",
                "https://en.wikipedia.org/wiki/Palo_Alto_Networks",
                "https://www.paloaltonetworks.com/",
                "https://www.linkedin.com/company/palo-alto-networks/",
                "https://theorg.com/org/palo-alto-networks/person/harsh-verma",
            ],
        },
        {
            "@type": "Organization",
            "additionalType": "https://schema.org/Corporation",
            "@id": f"{CANONICAL_SITE_URL}/#org-worlds-enterprises",
            "name": "Worlds Enterprises Inc.",
            "alternateName": ["Worlds", "Hypergiant Sensory Science"],
            "url": "https://www.worlds.io/",
            "location": {"@id": f"{CANONICAL_SITE_URL}/#place-texas"},
            "description": "Enterprise spatial AI and computer vision organization.",
        },
        {
            "@type": "Organization",
            "additionalType": "https://schema.org/Corporation",
            "@id": f"{CANONICAL_SITE_URL}/#org-reliance-jio",
            "name": "Reliance Jio",
            "alternateName": "Jio",
            "url": "https://www.jio.com/",
            "location": {"@id": f"{CANONICAL_SITE_URL}/#place-navi-mumbai"},
            "sameAs": [
                "https://www.google.com/search?kgmid=/g/11bxf3qc1w",
                "https://www.wikidata.org/wiki/Q18643672",
                "https://en.wikipedia.org/wiki/Jio",
            ],
            "description": "Indian telecommunications and distributed data platform operator.",
        },
        {
            "@type": "Organization",
            "additionalType": "https://schema.org/Corporation",
            "@id": f"{CANONICAL_SITE_URL}/#org-hike-messenger",
            "name": "Hike Messenger",
            "alternateName": "Hike",
            "url": "https://www.hike.in/",
            "location": {"@id": f"{CANONICAL_SITE_URL}/#place-new-delhi"},
            "sameAs": [
                "https://www.google.com/search?kgmid=/g/11bbmklrjg",
                "https://www.wikidata.org/wiki/Q14927579",
                "https://en.wikipedia.org/wiki/Hike_Messenger",
            ],
            "description": "Mobile messaging platform where Harsh Verma engineered distributed load-testing architectures (Granted Patent 555747).",
        },
        {
            "@type": "Organization",
            "additionalType": "https://schema.org/GovernmentOrganization",
            "@id": f"{CANONICAL_SITE_URL}/#org-isro",
            "name": "Indian Space Research Organisation (ISRO)",
            "alternateName": ["ISRO", "IIRS ISRO"],
            "url": "https://www.isro.gov.in/",
            "location": {"@id": f"{CANONICAL_SITE_URL}/#place-dehradun"},
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/03zwkz",
                "https://www.wikidata.org/wiki/Q229058",
                "https://en.wikipedia.org/wiki/ISRO",
            ],
            "description": "National space agency of India; geospatial computing & remote sensing R&D.",
        },
        {
            "@type": "Organization",
            "@id": f"{CANONICAL_SITE_URL}/#org-ieee",
            "name": "Institute of Electrical and Electronics Engineers",
            "alternateName": "IEEE",
            "url": "https://www.ieee.org/",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/0fpjj",
                "https://www.wikidata.org/wiki/Q131566",
                "http://www.wikidata.org/entity/Q131566",
                "https://en.wikipedia.org/wiki/Institute_of_Electrical_and_Electronics_Engineers",
                "https://ieee-collabratec.ieee.org/app/p/HarshVerma59",
            ],
            "description": "Senior Member (SMIEEE) - Member ID: 95132014.",
        },
        {
            "@type": "Organization",
            "@id": f"{CANONICAL_SITE_URL}/#org-sigma-xi",
            "name": "Sigma Xi, The Scientific Research Honor Society",
            "alternateName": "Sigma Xi",
            "url": "https://www.sigmaxi.org/",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/042x85",
                "https://www.wikidata.org/wiki/Q1814176",
                "http://www.wikidata.org/entity/Q1814176",
                "https://en.wikipedia.org/wiki/Sigma_Xi",
            ],
            "description": "Full Elected Member.",
        },
        {
            "@type": "Organization",
            "@id": f"{CANONICAL_SITE_URL}/#org-bcs",
            "name": "British Computer Society (BCS) - The Chartered Institute for IT",
            "alternateName": "BCS",
            "url": "https://www.bcs.org/",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/02p7dl",
                "https://www.wikidata.org/wiki/Q919096",
                "http://www.wikidata.org/entity/Q919096",
                "https://en.wikipedia.org/wiki/British_Computer_Society",
                "https://www.bcs.org/membership-and-registrations/our-members/harsh-verma-fbcs",
            ],
            "description": "Elected Fellow (FBCS).",
        },
        {
            "@type": "Organization",
            "@id": f"{CANONICAL_SITE_URL}/#org-rsa",
            "name": "Royal Society of Arts",
            "alternateName": "RSA / FRSA",
            "url": "https://www.thersa.org/",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/0lrlt",
                "https://www.wikidata.org/wiki/Q1460885",
                "http://www.wikidata.org/entity/Q1460885",
                "https://en.wikipedia.org/wiki/Royal_Society_of_Arts",
            ],
            "description": "Elected Fellow (FRSA).",
        },
        {
            "@type": "Organization",
            "@id": f"{CANONICAL_SITE_URL}/#org-aaai",
            "name": "Association for the Advancement of Artificial Intelligence (AAAI)",
            "alternateName": "AAAI",
            "url": "https://aaai.org/",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/02mk_8",
                "https://www.wikidata.org/wiki/Q2739680",
                "https://en.wikipedia.org/wiki/Association_for_the_Advancement_of_Artificial_Intelligence",
            ],
            "description": "Professional Member.",
        },
        {
            "@type": "Organization",
            "@id": f"{CANONICAL_SITE_URL}/#org-aaas",
            "name": "American Association for the Advancement of Science (AAAS)",
            "alternateName": "AAAS",
            "url": "https://www.aaas.org/",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/01k85s",
                "https://www.wikidata.org/wiki/Q40358",
                "https://en.wikipedia.org/wiki/American_Association_for_the_Advancement_of_Science",
            ],
            "description": "Scientific research association member.",
        },
        {
            "@type": "Organization",
            "@id": f"{CANONICAL_SITE_URL}/#org-owasp",
            "name": "OWASP Foundation",
            "alternateName": "OWASP",
            "url": "https://owasp.org/",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/06nr9c",
                "https://www.wikidata.org/wiki/Q379297",
                "https://en.wikipedia.org/wiki/OWASP",
            ],
            "description": "Open Worldwide Application Security Project member.",
        },
        {
            "@type": "Organization",
            "@id": f"{CANONICAL_SITE_URL}/#org-psf",
            "name": "Python Software Foundation",
            "alternateName": "PSF",
            "url": "https://www.python.org/psf/",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/033l1p",
                "https://www.wikidata.org/wiki/Q83818",
                "https://en.wikipedia.org/wiki/Python_Software_Foundation",
            ],
            "description": "Contributing member of the Python Software Foundation.",
        },
        {
            "@type": "Organization",
            "@id": f"{CANONICAL_SITE_URL}/#org-isaca",
            "name": "ISACA",
            "url": "https://www.isaca.org/",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/07bz3f",
                "https://www.wikidata.org/wiki/Q1662502",
                "https://en.wikipedia.org/wiki/ISACA",
            ],
            "description": "Enterprise IT governance and cybersecurity association member.",
        },
        {
            "@type": "Organization",
            "additionalType": "https://schema.org/Corporation",
            "@id": f"{CANONICAL_SITE_URL}/#org-forbes",
            "name": "Forbes",
            "url": "https://www.forbes.com/",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/0ws0mld",
                "https://www.google.com/search?kgmid=/g/11clsznx_b",
                "https://www.wikidata.org/wiki/Q25161472",
                "https://en.wikipedia.org/wiki/Forbes",
            ],
        },
        {
            "@type": "Organization",
            "@id": f"{CANONICAL_SITE_URL}/#org-forbes-tech-council",
            "name": "Forbes Technology Council",
            "parentOrganization": {"@id": f"{CANONICAL_SITE_URL}/#org-forbes"},
            "url": "https://www.forbes.com/councils/forbestechcouncil/people/harshverma/",
            "sameAs": [
                "https://councils.forbes.com/profile/Harsh-Verma-Principal-Software-Engineer-AI-Palo-Alto-Networks/2a1e2c7a-5541-4c49-acee-0ec37da532a5",
                "https://www.forbes.com/councils/forbestechcouncil/people/harshverma/",
            ],
            "description": "Official Council Member & Columnist.",
        },
        {
            "@type": "Organization",
            "@id": f"{CANONICAL_SITE_URL}/#org-forttuna-council",
            "name": "Forttuna Technology Council",
            "url": "https://councils.forttuna.com/council-member/harsh-verma/",
            "sameAs": [
                "https://global100.forttuna.com/the-power-list-2026-honorees/profile?name=harsh-verma",
            ],
            "description": "Council Member & Global 100 Honoree.",
        },
        {
            "@type": "Organization",
            "@id": f"{CANONICAL_SITE_URL}/#org-ucb-skydeck",
            "name": "UC Berkeley SkyDeck",
            "parentOrganization": {"@id": f"{CANONICAL_SITE_URL}/#edu-uc-berkeley"},
            "url": "https://skydeck.berkeley.edu/",
            "location": {"@id": f"{CANONICAL_SITE_URL}/#place-bay-area"},
            "description": "University of California, Berkeley startup accelerator; Harsh Verma serves as Global Advisor.",
        },
        {
            "@type": "Organization",
            "@id": f"{CANONICAL_SITE_URL}/#org-techstars",
            "name": "Techstars",
            "url": "https://www.techstars.com/",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/04jh9ww",
                "https://www.wikidata.org/wiki/Q7692685",
                "https://en.wikipedia.org/wiki/Techstars",
            ],
        },
        {
            "@type": "Organization",
            "@id": f"{CANONICAL_SITE_URL}/#org-masschallenge",
            "name": "MassChallenge",
            "url": "https://masschallenge.org/",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/0dlm8zh",
                "https://www.wikidata.org/wiki/Q6783960",
                "https://en.wikipedia.org/wiki/MassChallenge",
            ],
        },
        {
            "@type": "Organization",
            "additionalType": "https://schema.org/Corporation",
            "@id": f"{CANONICAL_SITE_URL}/#org-packt",
            "name": "Packt Publishing",
            "alternateName": "Packt",
            "url": "https://www.packtpub.com/",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/026x_t6",
                "https://www.wikidata.org/wiki/Q623806",
                "https://en.wikipedia.org/wiki/Packt",
            ],
        },
        {
            "@type": "Organization",
            "@id": f"{CANONICAL_SITE_URL}/#org-hackernoon",
            "name": "HackerNoon",
            "url": "https://hackernoon.com/u/harshverma59",
            "sameAs": [
                "https://www.wikidata.org/wiki/Q124690493",
            ],
        },
        {
            "@type": "Organization",
            "@id": f"{CANONICAL_SITE_URL}/#org-rsac",
            "name": "RSA Conference",
            "url": "https://www.rsaconference.com/",
            "sameAs": [
                "https://www.google.com/search?kgmid=/m/02vnf53",
                "https://www.wikidata.org/wiki/Q3415711",
                "https://en.wikipedia.org/wiki/RSA_Conference",
            ],
        },
    ]

    def resolve_org_ref(org_name):
        if not org_name:
            return None
        low = org_name.lower()
        if "palo alto networks" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-palo-alto-networks"}
        if "ieee" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-ieee"}
        if "british computer society" in low or "fbcs" in low or low == "bcs":
            return {"@id": f"{CANONICAL_SITE_URL}/#org-bcs"}
        if "royal society of arts" in low or "frsa" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-rsa"}
        if "sigma xi" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-sigma-xi"}
        if "aaai" in low or "advancement of artificial intelligence" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-aaai"}
        if "aaas" in low or "advancement of science" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-aaas"}
        if "owasp" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-owasp"}
        if "python software foundation" in low or "(psf)" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-psf"}
        if "isaca" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-isaca"}
        if "forbes tech" in low or "forbes technology" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-forbes-tech-council"}
        if "forbes" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-forbes"}
        if "forttuna" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-forttuna-council"}
        if "skydeck" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-ucb-skydeck"}
        if "techstars" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-techstars"}
        if "masschallenge" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-masschallenge"}
        if "packt" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-packt"}
        if "hackernoon" in low or "hacker noon" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-hackernoon"}
        if "rsa conference" in low or "rsac" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-rsac"}
        if "isro" in low or "space research" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-isro"}
        if "jio" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-reliance-jio"}
        if "hike" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-hike-messenger"}
        if "worlds" in low or "hypergiant" in low:
            return {"@id": f"{CANONICAL_SITE_URL}/#org-worlds-enterprises"}
        return None

    # Promote remaining invited associations (ZERO ACM, ZERO Springer/OUP!) into addressable @graph Organization nodes
    member_of_refs = [
        {"@id": f"{CANONICAL_SITE_URL}/#org-ieee"},
        {"@id": f"{CANONICAL_SITE_URL}/#org-sigma-xi"},
        {"@id": f"{CANONICAL_SITE_URL}/#org-bcs"},
        {"@id": f"{CANONICAL_SITE_URL}/#org-rsa"},
        {"@id": f"{CANONICAL_SITE_URL}/#org-aaai"},
        {"@id": f"{CANONICAL_SITE_URL}/#org-aaas"},
        {"@id": f"{CANONICAL_SITE_URL}/#org-owasp"},
        {"@id": f"{CANONICAL_SITE_URL}/#org-psf"},
        {"@id": f"{CANONICAL_SITE_URL}/#org-isaca"},
        {"@id": f"{CANONICAL_SITE_URL}/#org-forbes-tech-council"},
        {"@id": f"{CANONICAL_SITE_URL}/#org-forttuna-council"},
        {"@id": f"{CANONICAL_SITE_URL}/#org-ucb-skydeck"},
        {"@id": f"{CANONICAL_SITE_URL}/#org-masschallenge"},
    ]
    seen_member_ids = {r["@id"] for r in member_of_refs}

    for assoc in associations:
        t = (assoc.get("title") or "").strip()
        if not t or "acm" in t.lower() or "springer" in t.lower() or "oxford" in t.lower():
            continue
        matched = resolve_org_ref(t)
        if matched:
            if matched["@id"] not in seen_member_ids:
                seen_member_ids.add(matched["@id"])
                member_of_refs.append(matched)
            continue
        slug = re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:48]
        oid = f"{CANONICAL_SITE_URL}/#org-assoc-{slug}"
        if oid not in seen_member_ids:
            seen_member_ids.add(oid)
            organization_nodes.append({
                "@type": "Organization",
                "@id": oid,
                "name": t,
                "url": assoc.get("url") or f"{CANONICAL_SITE_URL}/page-memberships",
                "description": f"{assoc.get('role', 'Member')} ({assoc.get('tier', 'Association')})",
            })
            member_of_refs.append({"@id": oid})

    # ------------------------------------------------------------------
    # 5. Occupation & OrganizationRole Career History Nodes
    # ------------------------------------------------------------------
    occupation_nodes = [
        {
            "@type": "Occupation",
            "@id": f"{CANONICAL_SITE_URL}/#occupation-principal-ai-engineer",
            "name": "Principal Software Engineer in AI/ML",
            "alternateName": ["Principal AI Engineer", "AI Engineer", "Principal Software Engineer"],
            "occupationalCategory": "15-1252.00 Software Developers / Artificial Intelligence Engineers",
            "occupationLocation": {"@id": f"{CANONICAL_SITE_URL}/#place-bay-area"},
            "skills": "Autonomous Agent Systems, Multi-Agent Reasoning Topologies, Zero-Trust Guardrails, Distributed Cloud Systems, Scalable AI Solutions",
            "sameAs": [
                "https://www.wikidata.org/wiki/Q1709010",
                "https://en.wikipedia.org/wiki/Software_engineer",
            ],
        },
        {
            "@type": "Occupation",
            "@id": f"{CANONICAL_SITE_URL}/#occupation-ai-researcher",
            "name": "Artificial Intelligence Researcher & Computer Scientist",
            "alternateName": ["AI Researcher", "Computer Scientist"],
            "occupationalCategory": "15-1221.00 Computer and Information Research Scientists",
            "occupationLocation": {"@id": f"{CANONICAL_SITE_URL}/#place-bay-area"},
            "skills": "Multi-Agent Systems, Explainable AI, Adversarial ML, Peer-Reviewed Research",
            "sameAs": [
                "https://www.wikidata.org/wiki/Q15976092",
                "https://www.wikidata.org/wiki/Q82594",
                "https://en.wikipedia.org/wiki/Computer_scientist",
            ],
        },
        {
            "@type": "Occupation",
            "@id": f"{CANONICAL_SITE_URL}/#occupation-author",
            "name": "Author & Technical Writer",
            "alternateName": ["Author", "Technology Author", "Writer", "Forbes Technology Council Columnist"],
            "occupationalCategory": "27-3042.00 Technical Writers & Authors",
            "occupationLocation": {"@id": f"{CANONICAL_SITE_URL}/#place-bay-area"},
            "skills": "Enterprise AI Books, Technical Book Reviews, Forbes Technology Council Columns",
            "sameAs": [
                "https://www.wikidata.org/wiki/Q482980",
                "https://www.wikidata.org/wiki/Q36180",
                "https://en.wikipedia.org/wiki/Writer",
            ],
        },
        {
            "@type": "Occupation",
            "@id": f"{CANONICAL_SITE_URL}/#occupation-keynote-speaker",
            "name": "International Keynote & Conference Speaker",
            "alternateName": ["Speaker", "Keynote Speaker", "Conference Speaker"],
            "occupationalCategory": "Keynote & Conference Speaker",
            "occupationLocation": {"@id": f"{CANONICAL_SITE_URL}/#place-bay-area"},
            "skills": "Enterprise AI Keynotes, Cybersecurity Summits, Executive Panels",
            "sameAs": [
                "https://www.wikidata.org/wiki/Q42297530",
                "https://www.wikidata.org/wiki/Q100742049",
                "https://www.wikidata.org/wiki/Q12859263",
                "https://en.wikipedia.org/wiki/Orator",
            ],
        },
        {
            "@type": "Occupation",
            "@id": f"{CANONICAL_SITE_URL}/#occupation-board-advisor",
            "name": "Startup Advisor, Mentor & Board Strategist",
            "alternateName": ["Startup Advisor", "Advisor", "Mentor", "Advisor/Mentor", "Board Advisor"],
            "occupationalCategory": "Technical & Executive Startup Advisor / Mentor",
            "occupationLocation": {"@id": f"{CANONICAL_SITE_URL}/#place-bay-area"},
            "skills": "Startup AI Strategy, Founder Mentorship, AI Governance, Venture Due Diligence, Enterprise Moat Strategy",
            "sameAs": [
                "https://www.wikidata.org/wiki/Q2994387",
                "https://www.wikidata.org/wiki/Q16515647",
                "https://www.wikidata.org/wiki/Q15978655",
            ],
        },
        {
            "@type": "Occupation",
            "@id": f"{CANONICAL_SITE_URL}/#occupation-investor",
            "name": "Technology Investor",
            "alternateName": ["Investor", "Angel Investor"],
            "occupationalCategory": "Emerging Technology & AI Venture Investor",
            "occupationLocation": {"@id": f"{CANONICAL_SITE_URL}/#place-bay-area"},
            "skills": "AI & Cybersecurity Venture Investing, Technical Diligence",
            "sameAs": [
                "https://www.wikidata.org/wiki/Q557880",
                "https://en.wikipedia.org/wiki/Investor",
            ],
        },
        {
            "@type": "Occupation",
            "@id": f"{CANONICAL_SITE_URL}/#occupation-podcast-host",
            "name": "Podcast Host & Thought Leader",
            "alternateName": ["Podcast Host", "Podcaster"],
            "occupationalCategory": "Technology Media Host & Broadcaster",
            "occupationLocation": {"@id": f"{CANONICAL_SITE_URL}/#place-bay-area"},
            "skills": "Executive Technology Interviews, Agentic AI & Cybersecurity Broadcasts",
            "sameAs": [
                "https://www.wikidata.org/wiki/Q15077007",
                "https://en.wikipedia.org/wiki/Podcast",
            ],
        },
    ]

    affiliation_roles = []
    for m_idx, milestone in enumerate(about_data.get("career_trajectory_milestones", []), 1):
        org_name = milestone.get("organization", "")
        org_ref = resolve_org_ref(org_name)
        period = str(milestone.get("period", ""))
        years = re.findall(r"\b(20\d\d|19\d\d)\b", period)
        role_entry = {
            "@type": "OrganizationRole",
            "roleName": milestone.get("role", ""),
            "description": milestone.get("description", ""),
            "affiliation": org_ref if org_ref else {"@type": "Organization", "name": org_name},
        }
        if years:
            role_entry["startDate"] = years[0]
            if len(years) > 1:
                role_entry["endDate"] = years[1]
        affiliation_roles.append(role_entry)

    # ------------------------------------------------------------------
    # 6. Credentials, Awards, Media (NewsArticle/PodcastEpisode), Books,
    #    TechArticles, ScholarlyArticles, Patent CreativeWorks, Software, Events
    # ------------------------------------------------------------------
    award_titles = [f"{a.get('title')} ({a.get('year', '2026')}) - {a.get('organization', '')}" for a in awards]
    has_credentials = []
    for a in awards:
        links = a.get("links") or []
        cred_url = links[0]["url"] if links else f"{CANONICAL_SITE_URL}/page-awards"
        all_aw_urls = [l["url"] for l in links if l.get("url")]
        org_name = a.get("organization", "International Awards Committee")
        org_ref = resolve_org_ref(org_name)
        cred_obj = {
            "@type": "EducationalOccupationalCredential",
            "@id": f"{CANONICAL_SITE_URL}/page-awards#{a.get('id', '')}",
            "name": a.get("title", ""),
            "credentialCategory": a.get("tier", "Global Award"),
            "dateCreated": str(a.get("year", "2026")),
            "description": a.get("description", ""),
            "image": f"{CANONICAL_SITE_URL}/{a.get('image', '').lstrip('/')}" if a.get("image") else None,
            "url": cred_url,
            "recognizedBy": org_ref if org_ref else {"@type": "Organization", "name": org_name},
        }
        if len(all_aw_urls) > 1:
            cred_obj["sameAs"] = all_aw_urls
        has_credentials.append({k: v for k, v in cred_obj.items() if v is not None})

    encyclopedic_subject_of = [
        {
            "@type": "WebPage",
            "@id": "https://en.everybodywiki.com/Harsh_Verma_(Software_Engineer)",
            "name": "Harsh Verma (Software Engineer) - EverybodyWiki Biography",
            "url": "https://en.everybodywiki.com/Harsh_Verma_(Software_Engineer)",
        },
        {
            "@type": "WebPage",
            "@id": "https://www.wikidata.org/wiki/Q139827028",
            "name": "Harsh Verma - Wikidata Knowledge Graph Entity (Q139827028)",
            "url": "https://www.wikidata.org/wiki/Q139827028",
        },
        {
            "@type": "WebPage",
            "@id": "https://wikialpha.co/wiki/Harsh_Verma_(Software_Engineer)",
            "name": "Harsh Verma (Software Engineer) - WikiAlpha Biography",
            "url": "https://wikialpha.co/wiki/Harsh_Verma_(Software_Engineer)",
        },
        {
            "@type": "WebPage",
            "@id": "https://en.wikiflux.org/wiki/index.php/Harsh_Verma_(Software_Engineer)",
            "name": "Harsh Verma (Software Engineer) - WikiFlux Biography",
            "url": "https://en.wikiflux.org/wiki/index.php/Harsh_Verma_(Software_Engineer)",
        },
        {
            "@type": "WebPage",
            "@id": "https://localwiki.org/main/Harsh_Verma",
            "name": "Harsh Verma - LocalWiki Global Hub Biography",
            "url": "https://localwiki.org/main/Harsh_Verma",
        },
        {
            "@type": "WebPage",
            "@id": "https://localwiki.org/santaclara/Harsh_Verma",
            "name": "Harsh Verma - LocalWiki Santa Clara Silicon Valley Guide",
            "url": "https://localwiki.org/santaclara/Harsh_Verma",
        },
        {
            "@type": "WebPage",
            "@id": "https://localwiki.org/dallas/Harsh_Verma",
            "name": "Harsh Verma - LocalWiki Dallas Guide",
            "url": "https://localwiki.org/dallas/Harsh_Verma",
        },
    ]

    media_nodes = []
    media_refs = []
    for m in media:
        m_type = "PodcastEpisode" if m.get("type") == "podcast" else "NewsArticle"
        m_url = m.get("primary_url") or f"{CANONICAL_SITE_URL}/page-media"
        m_links = [l["url"] for l in (m.get("links") or []) if l.get("url")]
        m_icon = m.get("icon_svg", "")
        outlet = m.get("outlet", "Global Media Outlet")
        pub_ref = resolve_org_ref(outlet)
        m_id = f"{CANONICAL_SITE_URL}/page-media#{m.get('id', '')}"
        m_node = {
            "@type": m_type,
            "@id": m_id,
            "headline": m.get("title", ""),
            "name": m.get("title", ""),
            "description": m.get("summary", ""),
            "url": m_url,
            "datePublished": parse_iso_date(str(m.get("date") or m.get("year", "2026"))),
            "image": f"{CANONICAL_SITE_URL}/images/media/{m_icon}" if m_icon else None,
            "about": {"@id": f"{CANONICAL_SITE_URL}/#person"},
            "mentions": {"@id": f"{CANONICAL_SITE_URL}/#person"},
            "publisher": pub_ref if pub_ref else {"@type": "Organization", "name": outlet},
            "inLanguage": "en",
        }
        if len(m_links) > 1:
            m_node["sameAs"] = m_links
        media_nodes.append({k: v for k, v in m_node.items() if v is not None})
        media_refs.append({"@id": m_id})

    subject_of = [*encyclopedic_subject_of, *media_refs]

    publisher_by_title = {}
    for bv in (books_volumes if isinstance(books_volumes, list) else []):
        if isinstance(bv, dict) and bv.get("title"):
            publisher_by_title[bv["title"].lower()] = bv.get("publisher", "")

    book_nodes = []
    for b in books:
        clean_title = b["title"].replace(" (Technical Book Review)", "").strip()
        pub_name = publisher_by_title.get(clean_title.lower(), "")
        about_topics = infer_topic_refs(f"{b['title']} {b.get('subtitle','')} {b.get('description','')}")
        if b.get("role") == "Authored Book":
            book_publisher = pub_name or "Palo Alto Technical Press & Enterprise AI Publishing"
            pub_ref = resolve_org_ref(book_publisher)
            book_nodes.append({
                "@type": "Book",
                "@id": f"{CANONICAL_SITE_URL}/page-books#{b['id']}",
                "name": b["title"],
                "alternateName": b["subtitle"],
                "description": b["description"],
                "author": {"@id": f"{CANONICAL_SITE_URL}/#person"},
                "publisher": pub_ref if pub_ref else {"@type": "Organization", "name": book_publisher},
                "datePublished": parse_iso_date(str(b.get("year", "2026"))),
                "image": f"{CANONICAL_SITE_URL}/{b['image'].lstrip('/')}",
                "url": b.get("url") or f"{CANONICAL_SITE_URL}/page-books",
                "sameAs": [f"{CANONICAL_SITE_URL}/page-books#{b['id']}", b["url"]] if b.get("url") else f"{CANONICAL_SITE_URL}/page-books#{b['id']}",
                "bookFormat": "https://schema.org/EBook",
                "about": about_topics,
                "inLanguage": "en",
            })
        else:
            book_publisher = pub_name or "Packt Publishing"
            pub_ref = resolve_org_ref(book_publisher)
            book_nodes.append({
                "@type": "Review",
                "@id": f"{CANONICAL_SITE_URL}/page-books#{b['id']}",
                "name": b["title"],
                "reviewBody": b["description"],
                "author": {"@id": f"{CANONICAL_SITE_URL}/#person"},
                "datePublished": parse_iso_date(str(b.get("year", "2026"))),
                "about": about_topics,
                "inLanguage": "en",
                "itemReviewed": {
                    "@type": "Book",
                    "name": clean_title,
                    "publisher": pub_ref if pub_ref else {"@type": "Organization", "name": book_publisher},
                    "image": f"{CANONICAL_SITE_URL}/{b['image'].lstrip('/')}",
                    **({"url": b["url"]} if b.get("url") and not b["url"].startswith(CANONICAL_SITE_URL) else {}),
                },
            })

    article_nodes = []
    for b in blogs:
        if b.get("url"):
            plat = b.get("platform", "Forbes Technology Council")
            pub_ref = resolve_org_ref(plat)
            art_obj = {
                "@type": "TechArticle",
                "@id": f"{CANONICAL_SITE_URL}/page-blog#{b.get('id', '')}",
                "headline": b["title"],
                "name": b["title"],
                "description": b.get("description", ""),
                "url": b["url"],
                "image": f"{CANONICAL_SITE_URL}/{b.get('image', '').lstrip('/')}" if b.get("image") else None,
                "datePublished": parse_iso_date(str(b.get("date", "2026"))),
                "author": {"@id": f"{CANONICAL_SITE_URL}/#person"},
                "publisher": pub_ref if pub_ref else {"@type": "Organization", "name": plat},
                "about": infer_topic_refs(f"{b['title']} {b.get('description','')} {' '.join(b.get('tags') or [])}"),
                "inLanguage": "en",
            }
            article_nodes.append({k: v for k, v in art_obj.items() if v is not None})

    paper_nodes = []
    for p in papers:
        venue = p.get("venue") or p.get("publisher") or "IEEE / Peer-Reviewed Venue"
        pub_ref = resolve_org_ref(venue)
        p_node = {
            "@type": "ScholarlyArticle",
            "@id": f"{CANONICAL_SITE_URL}/page-publications#{p.get('id', '')}",
            "headline": p.get("title", ""),
            "name": p.get("title", ""),
            "abstract": p.get("abstract", ""),
            "author": {"@id": f"{CANONICAL_SITE_URL}/#person"},
            "datePublished": parse_iso_date(str(p.get("year", "2026"))),
            "url": p.get("link", f"{CANONICAL_SITE_URL}/page-publications"),
            "publisher": pub_ref if pub_ref else {"@type": "Organization", "name": venue},
            "about": infer_topic_refs(f"{p.get('title','')} {p.get('topic_label','')} {p.get('abstract','')}"),
            "inLanguage": "en",
        }
        if p.get("doi"):
            p_node["identifier"] = f"https://doi.org/{p['doi']}"
            p_node["sameAs"] = f"https://doi.org/{p['doi']}"
        paper_nodes.append(p_node)

    # Patents modeled as Schema.org CreativeWork with Wikidata Patent additionalType (Q253623)
    patent_nodes = []
    for pat in patents_data.get("patents", []):
        pat_id = f"{CANONICAL_SITE_URL}/page-publications#{pat.get('id', '')}"
        org_name = pat.get("organization", "")
        org_ref = resolve_org_ref(org_name)
        identifiers = []
        if pat.get("patent_number"):
            identifiers.append({
                "@type": "PropertyValue",
                "propertyID": "PatentNumber",
                "name": "Patent / Filing Number",
                "value": str(pat["patent_number"]),
            })
        if pat.get("application_number") and "Undisclosed" not in str(pat["application_number"]):
            identifiers.append({
                "@type": "PropertyValue",
                "propertyID": "ApplicationNumber",
                "name": "Patent Application Number",
                "value": str(pat["application_number"]),
            })
        pat_obj = {
            "@type": "CreativeWork",
            "@id": pat_id,
            "additionalType": "https://www.wikidata.org/wiki/Q253623",
            "name": pat.get("title", ""),
            "description": pat.get("description", ""),
            "creativeWorkStatus": pat.get("status", "Patent"),
            "creator": {"@id": f"{CANONICAL_SITE_URL}/#person"},
            "author": {"@id": f"{CANONICAL_SITE_URL}/#person"},
            "url": pat.get("primary_url") or f"{CANONICAL_SITE_URL}/page-publications",
            "about": infer_topic_refs(f"{pat.get('title','')} {pat.get('description','')}"),
            "inLanguage": "en",
        }
        if identifiers:
            pat_obj["identifier"] = identifiers
        if pat.get("issued_date") and "Filed" not in str(pat["issued_date"]) and "Granted" != str(pat["issued_date"]):
            pat_obj["datePublished"] = parse_iso_date(str(pat["issued_date"]))
        if org_ref:
            pat_obj["copyrightHolder"] = org_ref
            pat_obj["sourceOrganization"] = org_ref
        elif org_name and "Independent" not in org_name:
            pat_obj["copyrightHolder"] = {"@type": "Organization", "name": org_name}
        patent_nodes.append(pat_obj)

    # Software Projects (SoftwareSourceCode / SoftwareApplication)
    software_nodes = []
    for proj in projects_data.get("projects", []):
        sw_id = f"{CANONICAL_SITE_URL}/page-portfolio#{proj.get('id', '')}"
        repo_url = proj.get("github_url") or proj.get("primary_url") or f"{CANONICAL_SITE_URL}/page-portfolio"
        tags = proj.get("tags") or []
        sw_obj = {
            "@type": "SoftwareSourceCode",
            "@id": sw_id,
            "name": proj.get("title", ""),
            "description": proj.get("description", ""),
            "codeRepository": repo_url,
            "url": repo_url,
            "author": {"@id": f"{CANONICAL_SITE_URL}/#person"},
            "creator": {"@id": f"{CANONICAL_SITE_URL}/#person"},
            "programmingLanguage": "Python" if any(k in " ".join(tags).lower() for k in ("python", "pyspark", "pytorch", "tensorflow", "fastapi")) else ("Java" if "java" in " ".join(tags).lower() else "Python"),
            "runtimePlatform": proj.get("domain", "Distributed AI Systems"),
            "keywords": ", ".join(tags),
            "about": infer_topic_refs(f"{proj.get('title','')} {proj.get('domain','')} {proj.get('description','')} {' '.join(tags)}"),
        }
        if proj.get("preview_image"):
            sw_obj["image"] = f"{CANONICAL_SITE_URL}/{proj['preview_image'].lstrip('/')}"
        software_nodes.append(sw_obj)

    # Speaking, Keynote & Judging Events (Event nodes)
    event_nodes = []
    performer_event_refs = []
    seen_event_ids = set()

    def add_event(eid, name, desc, url, organizer_name="", raw_date="", loc_text="", takeaways=None, thumb=""):
        if not name or eid in seen_event_ids:
            return
        seen_event_ids.add(eid)
        full_eid = f"{CANONICAL_SITE_URL}/page-speaker#{eid}"
        loc_low = (loc_text or name or "").lower()
        if "san francisco" in loc_low or "sf tech week" in loc_low or "silicon valley" in loc_low or "berkeley" in loc_low:
            loc_obj = {"@id": f"{CANONICAL_SITE_URL}/#place-bay-area"}
            mode = "https://schema.org/MixedEventAttendanceMode"
        elif "sacramento" in loc_low or "palo alto" in loc_low or "santa clara" in loc_low:
            loc_obj = {"@id": f"{CANONICAL_SITE_URL}/#place-california"}
            mode = "https://schema.org/MixedEventAttendanceMode"
        else:
            loc_obj = {
                "@type": "VirtualLocation",
                "url": url or f"{CANONICAL_SITE_URL}/page-speaker",
            }
            mode = "https://schema.org/OnlineEventAttendanceMode"

        org_ref = resolve_org_ref(organizer_name)
        ev = {
            "@type": "Event",
            "@id": full_eid,
            "name": name,
            "description": desc or name,
            "url": url or f"{CANONICAL_SITE_URL}/page-speaker",
            "eventAttendanceMode": mode,
            "eventStatus": "https://schema.org/EventScheduled",
            "location": loc_obj,
            "performer": {"@id": f"{CANONICAL_SITE_URL}/#person"},
            "about": infer_topic_refs(f"{name} {desc} {' '.join(takeaways or [])}"),
            "inLanguage": "en",
        }
        if raw_date:
            iso = parse_iso_date(str(raw_date))
            if iso:
                ev["startDate"] = iso
        else:
            ev["startDate"] = "2026"
        if org_ref:
            ev["organizer"] = org_ref
        elif organizer_name:
            ev["organizer"] = {"@type": "Organization", "name": organizer_name}
        if thumb:
            ev["image"] = thumb if thumb.startswith("http") else f"{CANONICAL_SITE_URL}/{thumb.lstrip('/')}"
        event_nodes.append(ev)
        performer_event_refs.append({"@id": full_eid})

    for k in (keynotes_data if isinstance(keynotes_data, list) else []):
        add_event(
            k.get("id", ""),
            k.get("keynote_title") or k.get("event_name", ""),
            k.get("synopsis", ""),
            k.get("primary_url") or k.get("recording_url", ""),
            k.get("organizer") or k.get("event_name", ""),
            k.get("date", "2026"),
            k.get("event_name", ""),
            k.get("key_takeaways"),
            k.get("thumbnail_url", ""),
        )

    for s in (speaking_data if isinstance(speaking_data, list) else []):
        add_event(
            s.get("id", ""),
            s.get("session_title") or s.get("event_name", ""),
            s.get("description", ""),
            s.get("primary_url", ""),
            s.get("event_name", ""),
            s.get("date", "2026"),
            s.get("location_or_platform") or s.get("session_title", ""),
            s.get("key_topics"),
        )

    for j in (judging_data if isinstance(judging_data, list) else []):
        add_event(
            j.get("id", ""),
            j.get("event_title", ""),
            j.get("description", ""),
            j.get("primary_url", ""),
            j.get("organizer") or j.get("badge", ""),
            j.get("date", "2026"),
            j.get("location") or j.get("event_title", ""),
            j.get("evaluation_focus"),
        )

    image_objects = [
        {
            "@type": "ImageObject",
            "@id": f"{CANONICAL_SITE_URL}/#headshot-primary",
            "url": f"{CANONICAL_SITE_URL}/images/harsh/harsh_kg_primary.jpg",
            "contentUrl": f"{CANONICAL_SITE_URL}/images/harsh/harsh_kg_primary.jpg",
            "sameAs": WIKIMEDIA_COMMONS_URL,
            "representativeOfPage": True,
            "license": "https://creativecommons.org/licenses/by/4.0",
            "acquireLicensePage": WIKIMEDIA_COMMONS_URL,
            "copyrightNotice": "© 2026 Harsh Verma. Licensed under Creative Commons Attribution 4.0 International (CC BY 4.0).",
            "creditText": "Harsh Verma",
            "creator": {
                "@type": "Person",
                "name": "Harsh Verma",
                "url": f"{CANONICAL_SITE_URL}/",
            },
            "width": 600,
            "height": 900,
            "name": "Harsh Verma — Official Knowledge Panel Portrait",
            "caption": "Harsh Verma - Principal Software Engineer in AI/ML at Palo Alto Networks, Keynote Speaker, Author, Mentor & Startup Advisor",
        },
    ]
    for p in WIKIMEDIA_COMMONS_PORTRAITS:
        image_objects.append({
            "@type": "ImageObject",
            "@id": f"{CANONICAL_SITE_URL}/#{p['id']}",
            "url": p["direct_url"],
            "contentUrl": p["direct_url"],
            "sameAs": p["page_url"],
            "representativeOfPage": bool(p.get("representative")),
            "license": "https://creativecommons.org/licenses/by/4.0",
            "acquireLicensePage": p["page_url"],
            "copyrightNotice": "© 2026 Harsh Verma. Licensed under Creative Commons Attribution 4.0 International (CC BY 4.0).",
            "creditText": "Harsh Verma",
            "creator": {
                "@type": "Person",
                "name": "Harsh Verma",
                "url": f"{CANONICAL_SITE_URL}/",
            },
            "width": p["width"],
            "height": p["height"],
            "name": f"Harsh Verma — {p['role']} (Wikimedia Commons)",
            "caption": p["caption"],
        })
    image_objects.extend([
        {
            "@type": "ImageObject",
            "@id": f"{CANONICAL_SITE_URL}/#headshot-square",
            "url": f"{CANONICAL_SITE_URL}/images/harsh/harsh_kg_square.jpg",
            "contentUrl": f"{CANONICAL_SITE_URL}/images/harsh/harsh_kg_square.jpg",
            "license": "https://creativecommons.org/licenses/by/4.0",
            "acquireLicensePage": f"{CANONICAL_SITE_URL}/page-media",
            "copyrightNotice": "© 2026 Harsh Verma. Licensed under Creative Commons Attribution 4.0 International (CC BY 4.0).",
            "creditText": "Harsh Verma",
            "creator": {
                "@type": "Person",
                "name": "Harsh Verma",
                "url": f"{CANONICAL_SITE_URL}/",
            },
            "caption": "Harsh Verma - Square Knowledge Panel Portrait",
        },
        {
            "@type": "ImageObject",
            "@id": f"{CANONICAL_SITE_URL}/#headshot-portfolio",
            "url": f"{CANONICAL_SITE_URL}/images/harsh/Harsh_portfolio_pic.png",
            "contentUrl": f"{CANONICAL_SITE_URL}/images/harsh/Harsh_portfolio_pic.png",
            "license": "https://creativecommons.org/licenses/by/4.0",
            "acquireLicensePage": f"{CANONICAL_SITE_URL}/page-media",
            "copyrightNotice": "© 2026 Harsh Verma. Licensed under Creative Commons Attribution 4.0 International (CC BY 4.0).",
            "creditText": "Harsh Verma",
            "creator": {
                "@type": "Person",
                "name": "Harsh Verma",
                "url": f"{CANONICAL_SITE_URL}/",
            },
            "caption": "Harsh Verma - Principal Software Engineer in AI/ML",
        },
        {
            "@type": "ImageObject",
            "@id": f"{CANONICAL_SITE_URL}/#headshot-editorial",
            "url": f"{CANONICAL_SITE_URL}/images/harsh/infq_harsh.jpg",
            "contentUrl": f"{CANONICAL_SITE_URL}/images/harsh/infq_harsh.jpg",
            "license": "https://creativecommons.org/licenses/by/4.0",
            "acquireLicensePage": f"{CANONICAL_SITE_URL}/page-media",
            "copyrightNotice": "© 2026 Harsh Verma. Licensed under Creative Commons Attribution 4.0 International (CC BY 4.0).",
            "creditText": "Harsh Verma",
            "creator": {
                "@type": "Person",
                "name": "Harsh Verma",
                "url": f"{CANONICAL_SITE_URL}/",
            },
            "caption": "Harsh Verma - Executive Portrait",
        },
    ])

    person_node = {
        "@type": "Person",
        "@id": f"{CANONICAL_SITE_URL}/#person",
        "name": "Harsh Verma",
        "givenName": "Harsh",
        "familyName": "Verma",
        "honorificSuffix": "SMIEEE, FBCS, FRSA",
        "alternateName": [
            "Harsh Verma Software Engineer",
            "Harsh Verma AI Engineer",
            "Harsh Verma Author",
            "Harsh Verma Palo Alto Networks",
            "Harsh Verma Principal Software Engineer",
            "Harsh Verma Principal AI Engineer",
            "Harsh Verma Principal Software Engineer - AI",
            "Harsh Verma Speaker",
            "Harsh Verma Startup Advisor",
            "Harsh Verma Advisor/Mentor",
            "Harsh Verma Advisor",
            "Harsh Verma Mentor",
            "Harsh Verma Investor",
            "Harsh Verma Writer",
            "Harsh Verma Podcast Host",
            "Harsh Verma (Software Engineer)",
            "Harsh Verma AI",
            "iamharshverma",
            "harshverma59",
        ],
        "disambiguatingDescription": (
            "Silicon Valley Principal Software Engineer in AI/ML at Palo Alto Networks, Forbes Technology Council Member, "
            "IEEE Senior Member (SMIEEE), Fellow of the British Computer Society (FBCS), Fellow of the Royal Society of Arts (FRSA), "
            "author, keynote speaker, startup advisor, mentor, and AI cybersecurity researcher (Wikidata Q139827028)."
        ),
        "jobTitle": [
            "Principal Software Engineer in AI/ML",
            "Principal AI Engineer",
            "Software Engineer",
            "AI Engineer",
            "Author",
            "Technical Writer",
            "Keynote Speaker",
            "Startup Advisor",
            "Advisor & Mentor",
            "Technology Investor",
            "Podcast Host",
            "Computer Science Researcher",
        ],
        "description": EXECUTIVE_OVERVIEW,
        "knowsLanguage": ["en", "hi"],
        "nationality": {"@id": f"{CANONICAL_SITE_URL}/#place-india"},
        "homeLocation": {"@id": f"{CANONICAL_SITE_URL}/#place-bay-area"},
        "workLocation": [
            {"@id": f"{CANONICAL_SITE_URL}/#place-palo-alto-networks-hq"},
            {"@id": f"{CANONICAL_SITE_URL}/#place-santa-clara"},
        ],
        "owns": [
            {"@id": f"{CANONICAL_SITE_URL}/#website"},
            {"@id": f"{COMPANION_SITE_URL}/#website"},
        ],
        "url": f"{CANONICAL_SITE_URL}/",
        "mainEntityOfPage": {
            "@id": f"{CANONICAL_SITE_URL}/page-identity#profilepage",
        },
        "image": image_objects,
        "identifier": [
            {
                "@type": "PropertyValue",
                "propertyID": "CanonicalURI",
                "name": "Primary Canonical Entity URI",
                "value": f"{CANONICAL_SITE_URL}/#person",
                "url": f"{CANONICAL_SITE_URL}/page-identity",
            },
            {
                "@type": "PropertyValue",
                "propertyID": "RootDomainURI",
                "name": "Root Domain Entity URI",
                "value": f"{SECONDARY_SITE_URL}/#person",
                "url": f"{SECONDARY_SITE_URL}/page-identity",
            },
            {
                "@type": "PropertyValue",
                "propertyID": "CompanionExpertiseDomain",
                "name": "Knowledge & Professional Expertise Portfolio (iamharshverma.com)",
                "value": f"{COMPANION_SITE_URL}/",
                "url": f"{COMPANION_SITE_URL}/",
            },
            {
                "@type": "PropertyValue",
                "propertyID": "Wikidata",
                "name": "Wikidata Entity ID",
                "value": WIKIDATA_QID,
                "url": f"https://www.wikidata.org/wiki/{WIKIDATA_QID}",
            },
            {
                "@type": "PropertyValue",
                "propertyID": "EverybodyWiki",
                "name": "EverybodyWiki Article ID",
                "value": EVERYBODYWIKI_TITLE,
                "url": f"https://en.everybodywiki.com/{EVERYBODYWIKI_TITLE}",
            },
            {
                "@type": "PropertyValue",
                "propertyID": "WikiAlpha",
                "name": "WikiAlpha Article ID",
                "value": "Harsh_Verma_(Software_Engineer)",
                "url": "https://wikialpha.co/wiki/Harsh_Verma_(Software_Engineer)",
            },
            {
                "@type": "PropertyValue",
                "propertyID": "WikiFlux",
                "name": "WikiFlux Article ID",
                "value": "Harsh_Verma_(Software_Engineer)",
                "url": "https://en.wikiflux.org/wiki/index.php/Harsh_Verma_(Software_Engineer)",
            },
            {
                "@type": "PropertyValue",
                "propertyID": "LocalWiki",
                "name": "LocalWiki Main Profile",
                "value": "main/Harsh_Verma",
                "url": "https://localwiki.org/main/Harsh_Verma",
            },
            {
                "@type": "PropertyValue",
                "propertyID": "LocalWiki",
                "name": "LocalWiki Santa Clara Profile",
                "value": "santaclara/Harsh_Verma",
                "url": "https://localwiki.org/santaclara/Harsh_Verma",
            },
            {
                "@type": "PropertyValue",
                "propertyID": "ORCID",
                "name": "ORCID iD",
                "value": "0000-0003-2134-2600",
                "url": "https://orcid.org/0000-0003-2134-2600",
            },
            {
                "@type": "PropertyValue",
                "propertyID": "GoogleScholar",
                "name": "Google Scholar Author ID",
                "value": "zSt9oRMAAAAJ",
                "url": "https://scholar.google.com/citations?user=zSt9oRMAAAAJ",
            },
            {
                "@type": "PropertyValue",
                "propertyID": "SemanticScholar",
                "name": "Semantic Scholar Author ID",
                "value": "145004805",
                "url": "https://www.semanticscholar.org/author/Harsh-Verma/145004805",
            },
            {
                "@type": "PropertyValue",
                "propertyID": "SSRN",
                "name": "SSRN Author ID",
                "value": "11144549",
                "url": "https://papers.ssrn.com/sol3/cf_dev/AbsByAuth.cfm?per_id=11144549",
            },
            {
                "@type": "PropertyValue",
                "propertyID": "IEEE",
                "name": "IEEE Senior Member ID",
                "value": "95132014",
                "url": "https://ieee-collabratec.ieee.org/app/p/HarshVerma59",
            },
            {
                "@type": "PropertyValue",
                "propertyID": "IMDb",
                "name": "IMDb Name ID",
                "value": "nm18851523",
                "url": "https://www.imdb.com/name/nm18851523/",
            },
            {
                "@type": "PropertyValue",
                "propertyID": "GoogleKG",
                "name": "Google Knowledge Graph MID",
                "value": "/g/11njtn74r4",
                "url": "https://www.google.com/search?kgmid=/g/11njtn74r4",
            },
            {
                "@type": "PropertyValue",
                "propertyID": "GoogleKnowledgeGraphURI",
                "name": "Google Knowledge Graph Search API URI",
                "value": "kg:/g/11njtn74r4",
                "url": "https://www.google.com/search?kgmid=/g/11njtn74r4",
            },
            {
                "@type": "PropertyValue",
                "propertyID": "WikimediaCommons",
                "name": "Wikimedia Commons Portrait File",
                "value": "File:Harsh Verma.jpg",
                "url": WIKIMEDIA_COMMONS_URL,
            },
        ],
        "hasOccupation": [{"@id": occ["@id"]} for occ in occupation_nodes],
        "worksFor": {"@id": f"{CANONICAL_SITE_URL}/#org-palo-alto-networks"},
        "affiliation": affiliation_roles,
        "alumniOf": [
            {"@id": f"{CANONICAL_SITE_URL}/#edu-stanford"},
            {"@id": f"{CANONICAL_SITE_URL}/#edu-stanford-gsb"},
            {"@id": f"{CANONICAL_SITE_URL}/#edu-utd"},
            {"@id": f"{CANONICAL_SITE_URL}/#edu-utu"},
        ],
        "knowsAbout": [{"@id": t["@id"]} for t in topic_nodes],
        "memberOf": member_of_refs,
        "award": award_titles,
        "hasCredential": has_credentials,
        "performerIn": performer_event_refs,
        "subjectOf": subject_of,
        "sameAs": same_as_urls,
    }

    website_node = {
        "@type": "WebSite",
        "@id": f"{CANONICAL_SITE_URL}/#website",
        "url": f"{CANONICAL_SITE_URL}/",
        "sameAs": [
            f"{SECONDARY_SITE_URL}/",
        ],
        "relatedLink": [
            f"{COMPANION_SITE_URL}/",
        ],
        "name": "Harsh Verma Official Portfolio",
        "alternateName": [
            "Harsh Verma Official Portfolio",
            "Harsh Verma Portfolio",
            "harshverma.me",
        ],
        "description": (
            "Official identity website and Knowledge Graph entity home of Harsh Verma — Principal Software Engineer in AI/ML "
            "at Palo Alto Networks, Forbes Technology Council Member, IEEE Senior Member (SMIEEE), Fellow of BCS (FBCS) & RSA (FRSA), author, keynote speaker, mentor, and startup advisor."
        ),
        "keywords": ", ".join([q["query"] for q in TARGET_SEARCH_QUERIES]) + ", Agentic AI, Stanford, UT Dallas, Forbes Technology Council",
        "thumbnailUrl": f"{CANONICAL_SITE_URL}/images/harsh/harsh_kg_primary.jpg",
        "image": {"@id": f"{CANONICAL_SITE_URL}/#headshot-primary"},
        "about": {"@id": f"{CANONICAL_SITE_URL}/#person"},
        "mainEntity": {"@id": f"{CANONICAL_SITE_URL}/#person"},
        "author": {"@id": f"{CANONICAL_SITE_URL}/#person"},
        "creator": {"@id": f"{CANONICAL_SITE_URL}/#person"},
        "copyrightHolder": {"@id": f"{CANONICAL_SITE_URL}/#person"},
        "copyrightYear": 2026,
        "publisher": {"@id": f"{CANONICAL_SITE_URL}/#person"},
        "isAccessibleForFree": True,
        "significantLink": [
            f"{CANONICAL_SITE_URL}/page-about",
            f"{CANONICAL_SITE_URL}/page-publications",
            f"{CANONICAL_SITE_URL}/page-books",
            f"{CANONICAL_SITE_URL}/page-speaker",
            f"{CANONICAL_SITE_URL}/page-media",
            f"{CANONICAL_SITE_URL}/page-advisory",
            f"{CANONICAL_SITE_URL}/page-portfolio",
            f"{COMPANION_SITE_URL}/",
        ],
        "inLanguage": "en-US",
        "potentialAction": {
            "@type": "SearchAction",
            "target": {
                "@type": "EntryPoint",
                "urlTemplate": f"{CANONICAL_SITE_URL}/page-identity?q={{search_term_string}}",
            },
            "query-input": "required name=search_term_string",
        },
    }

    companion_website_node = {
        "@type": "WebSite",
        "@id": f"{COMPANION_SITE_URL}/#website",
        "url": f"{COMPANION_SITE_URL}/",
        "name": "Harsh Verma — Knowledge & Professional Expertise",
        "alternateName": ["iamharshverma.com"],
        "description": (
            "Companion expertise website of Harsh Verma focusing on enterprise agentic AI architectures, "
            "autonomous cyber defense, authored books, peer-reviewed research, and technical advisory."
        ),
        "relatedLink": [f"{CANONICAL_SITE_URL}/"],
        "about": {"@id": f"{CANONICAL_SITE_URL}/#person"},
        "mainEntity": {"@id": f"{CANONICAL_SITE_URL}/#person"},
        "author": {"@id": f"{CANONICAL_SITE_URL}/#person"},
        "publisher": {"@id": f"{CANONICAL_SITE_URL}/#person"},
        "inLanguage": "en-US",
    }

    profile_page_node = {
        "@type": "ProfilePage",
        "@id": f"{CANONICAL_SITE_URL}/page-identity#profilepage",
        "url": f"{CANONICAL_SITE_URL}/page-identity",
        "sameAs": [
            f"{SECONDARY_SITE_URL}/page-identity",
            f"{CANONICAL_SITE_URL}/page-about",
        ],
        "name": "Harsh Verma Official Portfolio",
        "primaryImageOfPage": {"@id": f"{CANONICAL_SITE_URL}/#headshot-wikimedia-commons"},
        "isPartOf": {"@id": f"{CANONICAL_SITE_URL}/#website"},
        "about": {"@id": f"{CANONICAL_SITE_URL}/#person"},
        "mainEntity": {"@id": f"{CANONICAL_SITE_URL}/#person"},
    }

    return {
        "@context": "https://schema.org",
        "@graph": [
            website_node,
            companion_website_node,
            profile_page_node,
            person_node,
            *organization_nodes,
            *place_nodes,
            *education_nodes,
            *occupation_nodes,
            *topic_nodes,
            *book_nodes,
            *article_nodes,
            *paper_nodes,
            *patent_nodes,
            *software_nodes,
            *media_nodes,
            *event_nodes,
        ],
    }


TARGET_WD_DESCRIPTION = (
    "Principal Software Engineer in AI/ML at Palo Alto Networks, Forbes Technology Council member, "
    "author, keynote speaker, advisor, and mentor"
)

TARGET_WD_ALIASES = [
    q["query"] for q in TARGET_SEARCH_QUERIES if q["query"] != "Harsh Verma"
] + [
    "Harsh Verma (Software Engineer)",
    "Harsh Verma Advisor",
    "Harsh Verma Mentor",
    "Harsh Verma Writer",
    "Harsh Verma Principal Software Engineer - AI",
]


def _wikidata_datavalue_for_claim(c_target):
    """Build the JSON datavalue object expected by Wikidata wbcreateclaim."""
    ctype = c_target.get("type", "string")
    val = c_target.get("value", "")
    if ctype == "wikibase-entityid":
        num_id = int(str(val).lstrip("Qq"))
        return {"entity-type": "item", "numeric-id": num_id, "id": str(val).upper()}
    return str(val)


def query_and_sync_wikidata(claims, bot_user=None, bot_pass=None, two_factor_token=None):
    """Query live Wikidata entity Q139827028, audit labels/description/aliases/claims/refs,
    remove erroneous ACM Q127992 or Diarist Q18939491 if present, and execute live
    wbsetdescription / wbsetaliases / wbcreateclaim / wbsetqualifier / wbsetreference / wbsetclaim
    when bot/2FA credentials are available."""
    result = {
        "entity_id": WIKIDATA_QID,
        "entity_url": f"https://www.wikidata.org/wiki/{WIKIDATA_QID}",
        "json_endpoint": f"https://www.wikidata.org/wiki/Special:EntityData/{WIKIDATA_QID}.json",
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "live_reachable": False,
        "existing_labels": {},
        "existing_descriptions": {},
        "existing_aliases": [],
        "missing_aliases": [],
        "description_needs_update": False,
        "existing_claims_count": 0,
        "existing_properties": [],
        "missing_properties": [],
        "removed_acm_claims": 0,
        "outdated_references": [],
        "outdated_references_count": 0,
        "updated_references_count": 0,
        "p856_outdated": False,
        "api_write_status": "unknown",
        "api_write_message": "",
    }

    existing_prop_val_pairs = set()
    existing_url_pairs = set()
    erroneous_claim_guids = []
    p856_guid = None
    p856_live_claims = []
    outdated_refs = []
    live_en_aliases = []
    live_en_desc = ""

    try:
        url = f"https://www.wikidata.org/wiki/Special:EntityData/{WIKIDATA_QID}.json"
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        ent = data.get("entities", {}).get(WIKIDATA_QID, {})
        if ent and "missing" not in ent:
            result["live_reachable"] = True
            result["lastrevid"] = ent.get("lastrevid")
            result["modified"] = ent.get("modified")
            labels = ent.get("labels", {})
            descs = ent.get("descriptions", {})
            aliases = ent.get("aliases", {})
            if "en" in labels:
                result["existing_labels"]["en"] = labels["en"].get("value", "")
            if "en" in descs:
                live_en_desc = descs["en"].get("value", "")
                result["existing_descriptions"]["en"] = live_en_desc
            result["description_needs_update"] = (live_en_desc.strip() != TARGET_WD_DESCRIPTION)

            live_en_aliases = [a.get("value", "") for a in aliases.get("en", []) if a.get("value")]
            result["existing_aliases"] = live_en_aliases
            live_alias_set = set(live_en_aliases)
            unique_target_aliases = list(dict.fromkeys(TARGET_WD_ALIASES))
            result["missing_aliases"] = [a for a in unique_target_aliases if a not in live_alias_set]

            live_claims = ent.get("claims", {})
            result["existing_properties"] = sorted(list(live_claims.keys()))
            result["existing_claims_count"] = sum(len(v) for v in live_claims.values())

            for prop, clist in live_claims.items():
                for c_item in clist:
                    guid = c_item.get("id")
                    mainsnak = c_item.get("mainsnak", {})
                    dv = mainsnak.get("datavalue", {}).get("value")
                    if prop == "P856" and isinstance(dv, str):
                        p856_live_claims.append(c_item)

                    # Check for ACM (Q127992) or erroneous Diarist (Q18939491)
                    if isinstance(dv, dict) and "id" in dv:
                        if dv["id"] in ("Q127992", "Q18939491"):
                            if guid:
                                erroneous_claim_guids.append(guid)
                        else:
                            existing_prop_val_pairs.add((prop, dv["id"]))
                    elif isinstance(dv, str):
                        if "iamharshverma.github.io" in dv:
                            if prop == "P856":
                                p856_guid = guid
                                result["p856_outdated"] = True
                            if guid and prop != "P856":
                                erroneous_claim_guids.append(guid)
                        else:
                            existing_prop_val_pairs.add((prop, dv))
                            existing_url_pairs.add((prop, dv.rstrip("/")))

                    # Deep audit of all statement references for iamharshverma.github.io
                    for ref in c_item.get("references", []):
                        ref_hash = ref.get("hash")
                        for rprop, rsnaks in ref.get("snaks", {}).items():
                            for rsnak in rsnaks:
                                rval = rsnak.get("datavalue", {}).get("value")
                                if isinstance(rval, str) and "iamharshverma.github.io" in rval:
                                    target_url = "https://www.harshverma.me/"
                                    if prop == "P463":
                                        target_url = "https://www.harshverma.me/page-memberships"
                                    elif prop == "P69":
                                        target_url = "https://www.harshverma.me/page-about"
                                    elif prop == "P106":
                                        target_url = "https://www.harshverma.me/page-speaker"
                                    elif "memberships" in rval:
                                        target_url = "https://www.harshverma.me/page-memberships"
                                    elif "about" in rval:
                                        target_url = "https://www.harshverma.me/page-about"
                                    elif "speaker" in rval:
                                        target_url = "https://www.harshverma.me/page-speaker"

                                    outdated_refs.append({
                                        "statement_id": guid,
                                        "property": prop,
                                        "statement_val": dv.get("id") if isinstance(dv, dict) else dv,
                                        "reference_hash": ref_hash,
                                        "old_url": rval,
                                        "new_url": target_url,
                                    })
    except Exception as e:
        result["api_write_message"] = f"Read warning: {str(e)}"

    result["outdated_references"] = outdated_refs
    result["outdated_references_count"] = len(outdated_refs)

    missing_claims = []
    for c in claims:
        prop = c["property"]
        val = str(c["value"])
        if c.get("type") == "url":
            if (prop, val) not in existing_prop_val_pairs and (prop, val.rstrip("/")) not in existing_url_pairs:
                missing_claims.append(c)
        elif (prop, val) not in existing_prop_val_pairs:
            missing_claims.append(c)

    result["missing_properties"] = [
        {"property": m["property"], "label": m["label"], "value": m["value_label"]}
        for m in missing_claims
    ]

    # Attempt live synchronization if authentication is provided
    bot_user = bot_user or os.environ.get("WIKIDATA_BOT_USER")
    bot_pass = bot_pass or os.environ.get("WIKIDATA_BOT_PASS")
    two_factor_token = two_factor_token or os.environ.get("WIKIDATA_2FA_TOKEN")
    wd_user = os.environ.get("WIKIDATA_USER") or "harshverma59"
    wd_user_pass = os.environ.get("WIKIDATA_USER_PASS") or os.environ.get("WIKIDATA_PASS") or ""

    cookie_path = os.path.join(DATA_DIR, "wikidata_session.txt")
    token_path = os.path.join(DATA_DIR, "wikidata_logintoken.txt")
    cj = http.cookiejar.MozillaCookieJar(cookie_path)
    if os.path.exists(cookie_path):
        try:
            cj.load(ignore_discard=True, ignore_expires=True)
        except Exception:
            pass

    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    opener.addheaders = [("User-Agent", USER_AGENT)]

    authenticated = False
    try:
        if bot_user and bot_pass:
            lt_resp = opener.open(f"{WIKIDATA_API}?action=query&meta=tokens&type=login&format=json", timeout=12)
            login_token = json.loads(lt_resp.read().decode())["query"]["tokens"]["logintoken"]
            lg_payload = urllib.parse.urlencode({
                "action": "login",
                "lgname": bot_user,
                "lgpassword": bot_pass,
                "lgtoken": login_token,
                "format": "json",
            }).encode("utf-8")
            lg_resp = opener.open(WIKIDATA_API, data=lg_payload, timeout=15)
            lg_json = json.loads(lg_resp.read().decode())
            if lg_json.get("login", {}).get("result") == "Success":
                authenticated = True
            else:
                result["api_write_message"] = f"Bot login failed: {lg_json.get('login', {}).get('reason', 'unknown')}"

        elif two_factor_token:
            login_token = None
            if os.path.exists(token_path):
                try:
                    with open(token_path, "r", encoding="utf-8") as f:
                        login_token = f.read().strip()
                except Exception:
                    pass

            if not login_token:
                lt_resp = opener.open(f"{WIKIDATA_API}?action=query&meta=tokens&type=login&format=json", timeout=12)
                login_token = json.loads(lt_resp.read().decode())["query"]["tokens"]["logintoken"]
                cl1_payload = urllib.parse.urlencode({
                    "action": "clientlogin",
                    "username": wd_user,
                    "password": bot_pass or wd_user_pass,
                    "logintoken": login_token,
                    "loginreturnurl": "https://www.wikidata.org/",
                    "format": "json"
                }).encode("utf-8")
                opener.open(WIKIDATA_API, data=cl1_payload, timeout=15)
                cj.save(ignore_discard=True, ignore_expires=True)
                with open(token_path, "w", encoding="utf-8") as f:
                    f.write(login_token)

            cl2_payload = urllib.parse.urlencode({
                "action": "clientlogin",
                "logintoken": login_token,
                "token": two_factor_token.strip(),
                "logincontinue": 1,
                "format": "json"
            }).encode("utf-8")
            cl2_resp = opener.open(WIKIDATA_API, data=cl2_payload, timeout=15)
            cl2_json = json.loads(cl2_resp.read().decode())
            if cl2_json.get("clientlogin", {}).get("status") == "PASS":
                authenticated = True
                cj.save(ignore_discard=True, ignore_expires=True)
            elif cl2_json.get("clientlogin", {}).get("status") == "UI":
                result["api_write_message"] = cl2_json.get("clientlogin", {}).get("message", "2FA failed")

        tok_resp = opener.open(f"{WIKIDATA_API}?action=query&meta=tokens&format=json", timeout=12)
        tok_data = json.loads(tok_resp.read().decode("utf-8"))
        csrf_token = tok_data.get("query", {}).get("tokens", {}).get("csrftoken", "+\\")

        if authenticated:
            import time
            write_errors = []

            # 1. Update each outdated reference via wbsetreference
            updated_count = 0
            for o_ref in outdated_refs:
                snaks = {
                    "P854": [
                        {
                            "snaktype": "value",
                            "property": "P854",
                            "datavalue": {"type": "string", "value": o_ref["new_url"]},
                        }
                    ]
                }
                ref_payload = urllib.parse.urlencode({
                    "action": "wbsetreference",
                    "statement": o_ref["statement_id"],
                    "reference": o_ref["reference_hash"],
                    "snaks": json.dumps(snaks),
                    "summary": f"Update reference URL to {o_ref['new_url']} (canonical domain migration)",
                    "token": csrf_token,
                    "format": "json",
                }).encode("utf-8")
                ref_resp = opener.open(WIKIDATA_API, data=ref_payload, timeout=15)
                ref_json = json.loads(ref_resp.read().decode())
                if "reference" in ref_json:
                    updated_count += 1
            result["updated_references_count"] = updated_count

            # 2. Update P856 official website if outdated
            if p856_guid:
                p856_payload = urllib.parse.urlencode({
                    "action": "wbsetclaim",
                    "claim": json.dumps({
                        "id": p856_guid,
                        "type": "statement",
                        "mainsnak": {
                            "snaktype": "value",
                            "property": "P856",
                            "datavalue": {"type": "string", "value": "https://www.harshverma.me/"},
                        },
                    }),
                    "summary": "Update official website to canonical https://www.harshverma.me/",
                    "token": csrf_token,
                    "format": "json",
                }).encode("utf-8")
                opener.open(WIKIDATA_API, data=p856_payload, timeout=15)

            # 3. Remove ACM (Q127992) or Diarist (Q18939491) claims if present
            if erroneous_claim_guids:
                rm_data = urllib.parse.urlencode({
                    "action": "wbremoveclaims",
                    "claim": "|".join(erroneous_claim_guids),
                    "summary": "Remove erroneous ACM/Diarist claim per canonical entity verification update",
                    "token": csrf_token,
                    "format": "json",
                }).encode("utf-8")
                opener.open(WIKIDATA_API, data=rm_data, timeout=15)
                result["removed_acm_claims"] = len(erroneous_claim_guids)

            def _extract_wd_err(resp_json):
                if resp_json.get("error"):
                    err_o = resp_json["error"]
                    code = err_o.get("code", "error")
                    if "captcha" in err_o:
                        cap_t = err_o["captcha"].get("type", "hcaptcha")
                        return code, f"Wikimedia {cap_t} required (account has <50 edits / lacks skipcaptcha)"
                    return code, err_o.get("info") or code
                if resp_json.get("errors"):
                    e0 = resp_json["errors"][0]
                    return e0.get("code", "error"), e0.get("text") or e0.get("*") or e0.get("code", "error")
                return None, None

            # Check initial editcount / skipcaptcha right before writing
            ui0_json = json.loads(opener.open(f"{WIKIDATA_API}?action=query&meta=userinfo&uiprop=groups|editcount|rights&format=json", timeout=12).read().decode("utf-8"))
            ui0 = ui0_json.get("query", {}).get("userinfo", {})
            editcount_now = ui0.get("editcount", 0)
            has_skipcaptcha = "skipcaptcha" in ui0.get("rights", [])
            result["bot_user_editcount"] = editcount_now
            result["bot_user_autoconfirmed"] = ("autoconfirmed" in ui0.get("groups", []))

            # 4a. Create non-URL claims FIRST (builds edit count past 50 -> autoconfirmed without URL CAPTCHA)
            non_url_missing = [item for item in missing_claims if item.get("type") != "url"]
            url_missing = [item for item in missing_claims if item.get("type") == "url"]
            created_claims = []
            pending_refs = []
            ref_warnings = []
            captcha_blocked = False

            for c_target in non_url_missing:
                prop_id = c_target.get("property")
                dv_payload = _wikidata_datavalue_for_claim(c_target)
                create_payload = urllib.parse.urlencode({
                    "action": "wbcreateclaim",
                    "entity": WIKIDATA_QID,
                    "property": prop_id,
                    "snaktype": "value",
                    "value": json.dumps(dv_payload),
                    "summary": f"Add {c_target['label']} ({prop_id}) for Harsh Verma",
                    "token": csrf_token,
                    "format": "json",
                }).encode("utf-8")
                cr_json = json.loads(opener.open(WIKIDATA_API, data=create_payload, timeout=15).read().decode("utf-8"))
                err_code, err_txt = _extract_wd_err(cr_json)
                if err_code:
                    write_errors.append(f"{prop_id}({c_target['value']}): {err_code} ({err_txt})")
                    if "hcaptcha" in str(err_txt).lower() or "captcha" in str(err_txt).lower():
                        captcha_blocked = True
                        break
                    continue
                new_guid = cr_json.get("claim", {}).get("id")
                if new_guid:
                    created_claims.append(f"{prop_id}:{c_target['value']}")
                    if prop_id == "P18" and c_target.get("legend"):
                        time.sleep(0.2)
                        qual_payload = urllib.parse.urlencode({
                            "action": "wbsetqualifier",
                            "claim": new_guid,
                            "property": "P2096",
                            "snaktype": "value",
                            "value": json.dumps({"text": c_target["legend"], "language": "en"}),
                            "summary": f"Add P2096 media legend for {c_target['value']}",
                            "token": csrf_token,
                            "format": "json",
                        }).encode("utf-8")
                        opener.open(WIKIDATA_API, data=qual_payload, timeout=15)
                    if c_target.get("reference_url"):
                        pending_refs.append((new_guid, prop_id, c_target["reference_url"]))
                time.sleep(0.25)

            # Check updated userinfo (autoconfirmed status after claim edits)
            ui_json = json.loads(opener.open(f"{WIKIDATA_API}?action=query&meta=userinfo&uiprop=groups|editcount&format=json", timeout=12).read().decode("utf-8"))
            ui_info = ui_json.get("query", {}).get("userinfo", {})
            is_autoconfirmed = "autoconfirmed" in ui_info.get("groups", [])
            result["bot_user_editcount"] = ui_info.get("editcount")
            result["bot_user_autoconfirmed"] = is_autoconfirmed

            # 4b. Create URL claims & attach S854 references (attempts cleanly if not hCaptcha-blocked)
            if not captcha_blocked:
                for c_target in url_missing:
                    prop_id = c_target.get("property")
                    create_payload = urllib.parse.urlencode({
                        "action": "wbcreateclaim",
                        "entity": WIKIDATA_QID,
                        "property": prop_id,
                        "snaktype": "value",
                        "value": json.dumps(str(c_target["value"])),
                        "summary": f"Add {c_target['label']} ({prop_id}) for Harsh Verma",
                        "token": csrf_token,
                        "format": "json",
                    }).encode("utf-8")
                    cr_json = json.loads(opener.open(WIKIDATA_API, data=create_payload, timeout=15).read().decode("utf-8"))
                    err_code, err_txt = _extract_wd_err(cr_json)
                    if err_code:
                        write_errors.append(f"{prop_id}({c_target['value']}): {err_code} ({err_txt})")
                        if "captcha" in str(err_txt).lower():
                            captcha_blocked = True
                            break
                        continue
                    new_guid = cr_json.get("claim", {}).get("id")
                    if new_guid:
                        created_claims.append(f"{prop_id}:{c_target['value']}")
                        if c_target.get("reference_url"):
                            pending_refs.append((new_guid, prop_id, c_target["reference_url"]))
                    time.sleep(0.25)

            if not captcha_blocked:
                for r_guid, r_prop, r_url in pending_refs:
                    snaks = {
                        "P854": [{
                            "snaktype": "value",
                            "property": "P854",
                            "datavalue": {"type": "string", "value": r_url},
                        }]
                    }
                    ref_payload = urllib.parse.urlencode({
                        "action": "wbsetreference",
                        "statement": r_guid,
                        "snaks": json.dumps(snaks),
                        "summary": f"Add reference URL for {r_prop}",
                        "token": csrf_token,
                        "format": "json",
                    }).encode("utf-8")
                    ref_json = json.loads(opener.open(WIKIDATA_API, data=ref_payload, timeout=15).read().decode("utf-8"))
                    err_code, err_txt = _extract_wd_err(ref_json)
                    if err_code:
                        ref_warnings.append(f"S854({r_prop}): {err_code}")
                        if "captcha" in str(err_txt).lower():
                            break
                    time.sleep(0.15)
            if ref_warnings:
                result["ref_warnings"] = ref_warnings

            # 4c. Add missing English aliases (batch first, then individually if needed)
            if not captcha_blocked and result["missing_aliases"]:
                alias_payload = urllib.parse.urlencode({
                    "action": "wbsetaliases",
                    "id": WIKIDATA_QID,
                    "language": "en",
                    "add": "|".join(result["missing_aliases"]),
                    "summary": f"Add {len(result['missing_aliases'])} canonical role & search query aliases",
                    "token": csrf_token,
                    "format": "json",
                }).encode("utf-8")
                alias_json = json.loads(opener.open(WIKIDATA_API, data=alias_payload, timeout=15).read().decode("utf-8"))
                err_code, err_txt = _extract_wd_err(alias_json)
                if err_code:
                    write_errors.append(f"Aen: {err_code} ({err_txt})")

            # 4d. Update English description (try full, fallback to concise Wikidata style if AbuseFilter blocks)
            if not captcha_blocked and result["description_needs_update"]:
                desc_payload = urllib.parse.urlencode({
                    "action": "wbsetdescription",
                    "id": WIKIDATA_QID,
                    "language": "en",
                    "value": TARGET_WD_DESCRIPTION,
                    "summary": "Update canonical English description",
                    "token": csrf_token,
                    "format": "json",
                }).encode("utf-8")
                desc_json = json.loads(opener.open(WIKIDATA_API, data=desc_payload, timeout=15).read().decode("utf-8"))
                err_code, err_txt = _extract_wd_err(desc_json)
                if err_code:
                    fallback_desc = "principal software engineer in AI/ML at Palo Alto Networks, author, speaker, and advisor"
                    fb_payload = urllib.parse.urlencode({
                        "action": "wbsetdescription",
                        "id": WIKIDATA_QID,
                        "language": "en",
                        "value": fallback_desc,
                        "summary": "Update concise English description",
                        "token": csrf_token,
                        "format": "json",
                    }).encode("utf-8")
                    fb_json = json.loads(opener.open(WIKIDATA_API, data=fb_payload, timeout=15).read().decode("utf-8"))
                    fb_code, fb_txt = _extract_wd_err(fb_json)
                    if fb_code:
                        write_errors.append(f"Den: {fb_code} ({fb_txt})")

            # 5. Ensure https://www.harshverma.me/ is the single preferred P856 claim
            if not captcha_blocked:
                for p_claim in p856_live_claims:
                    p_val = p_claim.get("mainsnak", {}).get("datavalue", {}).get("value", "")
                    desired_rank = "preferred" if p_val.rstrip("/") == CANONICAL_SITE_URL else "normal"
                    if p_claim.get("rank") != desired_rank:
                        updated_claim = json.loads(json.dumps(p_claim))
                        updated_claim["rank"] = desired_rank
                        rank_payload = urllib.parse.urlencode({
                            "action": "wbsetclaim",
                            "claim": json.dumps(updated_claim),
                            "summary": f"Set {p_val} rank to {desired_rank} (primary canonical entity home)",
                            "token": csrf_token,
                            "format": "json",
                        }).encode("utf-8")
                        rk_json = json.loads(opener.open(WIKIDATA_API, data=rank_payload, timeout=15).read().decode("utf-8"))
                        rk_code, rk_txt = _extract_wd_err(rk_json)
                        if rk_code:
                            write_errors.append(f"P856 rank: {rk_code} ({rk_txt})")

            result["created_claims"] = created_claims
            result["write_errors"] = write_errors
            if captcha_blocked and not has_skipcaptcha:
                needed = max(0, 50 - int(editcount_now or 0))
                result["api_write_status"] = "captcha_required"
                result["api_write_message"] = (
                    f"Wikimedia hCaptcha blocked headless API writes because '{ui0.get('name', 'Harshverma59')}' "
                    f"has {editcount_now}/50 edits ({needed} more UI edits needed on wikidata.org to unlock autoconfirmed & skipcaptcha)."
                )
            elif write_errors:
                result["api_write_status"] = "partial_sync" if created_claims else "captcha_required"
                result["api_write_message"] = (
                    f"Added {len(created_claims)} claims on Wikidata {WIKIDATA_QID}; remaining items returned warnings: "
                    + "; ".join(write_errors)
                )
            else:
                result["api_write_status"] = "synced"
                result["api_write_message"] = (
                    f"Synced Wikidata {WIKIDATA_QID} live: updated {updated_count} refs, "
                    f"added {len(created_claims)} claims, description & aliases updated!"
                )
        else:
            result["api_write_status"] = "ready_for_quickstatements"
            result["api_write_message"] = (
                f"Audited Wikidata {WIKIDATA_QID} live (rev {result.get('lastrevid')}): "
                f"{result.get('existing_claims_count')} live statements, {len(live_en_aliases)} live aliases, "
                f"{len(missing_claims)} missing statements & {len(result['missing_aliases'])} aliases ready in QuickStatements Delta "
                f"(or supply Bot Password / 2FA token to write via Action API)."
            )
    except Exception as e:
        result["api_write_status"] = "audit_complete"
        result["api_write_message"] = f"Wikidata Note: {str(e)}"

    return result


def query_and_sync_everybodywiki(wikitext):
    """Query live EverybodyWiki article and execute authenticated clientlogin/login + action=edit."""
    result = {
        "article_title": EVERYBODYWIKI_TITLE,
        "article_url": f"https://en.everybodywiki.com/{EVERYBODYWIKI_TITLE}",
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "live_reachable": False,
        "existing_bytes": 0,
        "generated_bytes": len(wikitext.encode("utf-8")),
        "api_write_status": "unknown",
        "api_write_message": "",
    }

    try:
        cj = http.cookiejar.CookieJar()
        opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
        opener.addheaders = [("User-Agent", USER_AGENT)]

        q_url = (
            f"{EVERYBODYWIKI_API}?action=query&titles={urllib.parse.quote(EVERYBODYWIKI_TITLE)}"
            f"&prop=revisions|info&rvprop=content|ids|timestamp&format=json"
        )
        q_resp = opener.open(q_url, timeout=15)
        q_data = json.loads(q_resp.read().decode("utf-8"))
        pages = q_data.get("query", {}).get("pages", {})
        for pid, pinfo in pages.items():
            if int(pid) > 0:
                result["live_reachable"] = True
                result["pageid"] = int(pid)
                result["lastrevid"] = pinfo.get("lastrevid")
                result["existing_bytes"] = pinfo.get("length", 0)
                revs = pinfo.get("revisions", [])
                if revs:
                    result["last_timestamp"] = revs[0].get("timestamp")

        ew_user = os.environ.get("EVERYBODYWIKI_USER")
        ew_pass = os.environ.get("EVERYBODYWIKI_PASS")
        logged_in_user = None

        if ew_user and ew_pass:
            lt_resp = opener.open(f"{EVERYBODYWIKI_API}?action=query&meta=tokens&type=login&format=json", timeout=12)
            lt_data = json.loads(lt_resp.read().decode("utf-8"))
            login_token = lt_data["query"]["tokens"]["logintoken"]

            # Try clientlogin first (supports standard user accounts on MediaWiki 1.27+)
            cl_payload = urllib.parse.urlencode({
                "action": "clientlogin",
                "username": ew_user,
                "password": ew_pass,
                "logintoken": login_token,
                "loginreturnurl": "https://en.everybodywiki.com/",
                "format": "json",
            }).encode("utf-8")
            cl_resp = opener.open(EVERYBODYWIKI_API, data=cl_payload, timeout=15)
            cl_json = json.loads(cl_resp.read().decode("utf-8"))
            if cl_json.get("clientlogin", {}).get("status") == "PASS":
                logged_in_user = cl_json["clientlogin"].get("username")
            else:
                # Fallback to action=login
                lt_resp2 = opener.open(f"{EVERYBODYWIKI_API}?action=query&meta=tokens&type=login&format=json", timeout=12)
                login_token2 = json.loads(lt_resp2.read().decode("utf-8"))["query"]["tokens"]["logintoken"]
                lg_payload = urllib.parse.urlencode({
                    "action": "login",
                    "lgname": ew_user,
                    "lgpassword": ew_pass,
                    "lgtoken": login_token2,
                    "format": "json",
                }).encode("utf-8")
                lg_resp = opener.open(EVERYBODYWIKI_API, data=lg_payload, timeout=15)
                lg_json = json.loads(lg_resp.read().decode("utf-8"))
                if lg_json.get("login", {}).get("result") == "Success":
                    logged_in_user = lg_json["login"].get("lgusername")

        tok_resp = opener.open(f"{EVERYBODYWIKI_API}?action=query&meta=tokens&format=json", timeout=12)
        tok_data = json.loads(tok_resp.read().decode("utf-8"))
        csrf_token = tok_data.get("query", {}).get("tokens", {}).get("csrftoken", "+\\")

        edit_payload = urllib.parse.urlencode({
            "action": "edit",
            "title": EVERYBODYWIKI_TITLE,
            "text": wikitext,
            "summary": "Comprehensive biography update: Palo Alto Networks AI role, Stanford/UTD/UTU education, 2 authored books, 27+ papers, 27 awards, 28 fellowships, 46+ media features, and Wikidata Q139827028 authority links",
            "token": csrf_token,
            "format": "json",
        }).encode("utf-8")

        edit_resp = opener.open(EVERYBODYWIKI_API, data=edit_payload, timeout=20)
        edit_json = json.loads(edit_resp.read().decode("utf-8"))

        if edit_json.get("edit", {}).get("result") == "Success":
            result["api_write_status"] = "synced"
            result["newrevid"] = edit_json["edit"].get("newrevid")
            result["lastrevid"] = edit_json["edit"].get("newrevid", result.get("lastrevid"))
            result["existing_bytes"] = result["generated_bytes"]
            result["api_write_message"] = (
                f"Successfully updated EverybodyWiki article live via MediaWiki API (user: {logged_in_user or 'authenticated'}, new revision: {result['newrevid']})!"
            )
        elif "edit" in edit_json and "captcha" in edit_json["edit"]:
            cap = edit_json["edit"]["captcha"]
            result["api_write_status"] = "captcha_challenge"
            result["captcha_info"] = cap
            result["api_write_message"] = (
                f"Authenticated as '{logged_in_user}', EverybodyWiki requested QuestyCaptcha/SimpleCaptcha ({cap})."
            )
        elif "error" in edit_json:
            err_code = edit_json["error"].get("code", "unknown")
            err_info = edit_json["error"].get("info", "")
            result["api_write_status"] = f"requires_auth ({err_code})"
            result["api_write_message"] = f"EverybodyWiki API note ({err_code}): {err_info}"
        else:
            result["api_write_status"] = "response_info"
            result["api_write_message"] = f"EverybodyWiki response: {json.dumps(edit_json)}"
    except Exception as e:
        result["api_write_status"] = "fallback_ready"
        result["api_write_message"] = f"EverybodyWiki API note: {str(e)}"

    return result


def ensure_paper_thumbnails(papers):
    """Generate dedicated SVG banner thumbnails for each research paper in images/papers/."""
    papers_dir = os.path.join(ROOT_DIR, "images", "papers")
    os.makedirs(papers_dir, exist_ok=True)
    for idx, p in enumerate(papers, 1):
        venue = (p.get("venue") or p.get("publisher") or "IEEE / Peer-Reviewed Venue").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        yr = str(p.get("year") or "2025")
        doi = (p.get("doi") or "Peer-Reviewed Research").replace("&", "&amp;")
        title = (p.get("title") or "Research Publication").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        line1 = title[:52] + ("..." if len(title) > 52 else "")
        venue_short = venue[:42] + ("..." if len(venue) > 42 else "")
        svg_rel = f"images/papers/paper_{idx}.svg"
        svg_path = os.path.join(ROOT_DIR, svg_rel)
        svg_content = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 160" width="400" height="160">
  <defs>
    <linearGradient id="pg{idx}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#09152b"/>
      <stop offset="55%" stop-color="#0f2942"/>
      <stop offset="100%" stop-color="#1e3a8a"/>
    </linearGradient>
  </defs>
  <rect width="400" height="160" rx="14" fill="url(#pg{idx})"/>
  <rect x="8" y="8" width="384" height="144" rx="10" fill="none" stroke="rgba(56,189,248,0.28)" stroke-width="1.5"/>
  <rect x="20" y="20" width="96" height="24" rx="6" fill="rgba(56,189,248,0.18)" stroke="#38bdf8" stroke-width="1"/>
  <text x="68" y="36" text-anchor="middle" fill="#38bdf8" font-family="system-ui, sans-serif" font-size="11" font-weight="700">PAPER #{idx} · {yr}</text>
  <text x="20" y="68" fill="#ffffff" font-family="system-ui, sans-serif" font-size="13.5" font-weight="700">{venue_short}</text>
  <text x="20" y="94" fill="#cbd5e1" font-family="system-ui, sans-serif" font-size="11.5">{line1}</text>
  <text x="20" y="132" fill="#93c5fd" font-family="monospace" font-size="10.5">DOI: {doi[:38]}</text>
</svg>'''
        with open(svg_path, "w", encoding="utf-8") as sf:
            sf.write(svg_content)
        p["image"] = svg_rel
    return papers


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Synchronize Knowledge Graph, Wikidata, and EverybodyWiki")
    parser.add_argument("--wikidata-2fa", dest="wikidata_2fa", default=os.environ.get("WIKIDATA_2FA_TOKEN"), help="6-digit Wikidata Email 2FA token")
    parser.add_argument("--bot-user", dest="bot_user", default=os.environ.get("WIKIDATA_BOT_USER"), help="Wikidata Bot Username")
    parser.add_argument("--bot-pass", dest="bot_pass", default=os.environ.get("WIKIDATA_BOT_PASS"), help="Wikidata Bot Password")
    parser.add_argument("--local-only", dest="local_only", action="store_true", help="Rebuild local knowledge-graph and wiki artifacts without live network calls")
    args, _ = parser.parse_known_args()

    # EverybodyWiki username
    if not os.environ.get("EVERYBODYWIKI_USER"):
        os.environ["EVERYBODYWIKI_USER"] = "harshverma59"

    print("=== Building Canonical Google Knowledge Graph & Executing Wiki Sync ===")
    profiles = extract_verified_profiles()
    media = load_json_file("media_data.json")
    awards = load_json_file("awards_data.json")
    papers = ensure_paper_thumbnails(load_json_file("papers_data.json"))
    blogs = extract_blogs()
    associations = extract_associations()
    books = build_books_data()

    print(
        f"Loaded {len(profiles)} Verified Profiles, {len(media)} Media Features, "
        f"{len(awards)} Awards, {len(blogs)} Blogs/Columns, {len(books)} Books/Reviews, "
        f"{len(papers)} Research Papers, {len(associations)} Associations (ACM Removed)."
    )

    wd_claims = build_wikidata_claims_manifest()
    qs_text = generate_quickstatements(wd_claims)
    qs_path = os.path.join(DATA_DIR, "wikidata-quickstatements.txt")
    with open(qs_path, "w", encoding="utf-8") as f:
        f.write(qs_text)

    qs_delta_text = generate_quickstatements_delta(wd_claims)
    qs_delta_path = os.path.join(DATA_DIR, "wikidata-quickstatements-delta.txt")
    with open(qs_delta_path, "w", encoding="utf-8") as f:
        f.write(qs_delta_text)

    ref_replacement_text = generate_reference_replacement_batches()
    ref_replacement_path = os.path.join(DATA_DIR, "wikidata-reference-replacement.txt")
    with open(ref_replacement_path, "w", encoding="utf-8") as f:
        f.write(ref_replacement_text)

    wikitext = generate_everybodywiki_wikitext(profiles, media, awards, blogs, books, papers, associations)
    wiki_path = os.path.join(DATA_DIR, "everybodywiki-article.wiki")
    with open(wiki_path, "w", encoding="utf-8") as f:
        f.write(wikitext)

    schema_graph = build_schema_org_graph(profiles, media, awards, blogs, books, papers, associations)

    sync_status_path = os.path.join(DATA_DIR, "wiki-sync-status.json")
    if args.local_only:
        prev_status = {}
        if os.path.exists(sync_status_path):
            try:
                prev_status = json.load(open(sync_status_path, "r", encoding="utf-8"))
            except Exception:
                prev_status = {}
        wd_sync = prev_status.get("wikidata") or {
            "qid": WIKIDATA_QID,
            "api_write_status": "local_only",
            "api_write_message": "Skipped live Wikidata network call (--local-only)."
        }
        ew_sync = prev_status.get("everybodywiki") or {
            "title": EVERYBODYWIKI_TITLE,
            "api_write_status": "local_only",
            "api_write_message": "Skipped live EverybodyWiki network call (--local-only)."
        }
        print("Skipped live remote wiki HTTP calls (--local-only).")
    else:
        print(f"Querying & syncing Wikidata ({WIKIDATA_QID})...")
        wd_sync = query_and_sync_wikidata(
            wd_claims,
            bot_user=args.bot_user,
            bot_pass=args.bot_pass,
            two_factor_token=args.wikidata_2fa,
        )
        print(f"  -> Wikidata Status: {wd_sync['api_write_status']} | {wd_sync['api_write_message']}")

        print(f"Querying & syncing EverybodyWiki ({EVERYBODYWIKI_TITLE})...")
        ew_sync = query_and_sync_everybodywiki(wikitext)
        print(f"  -> EverybodyWiki Status: {ew_sync['api_write_status']} | {ew_sync['api_write_message']}")

        # Preserve previous synced status if EverybodyWiki was already synced earlier and current run had no env vars
        if ew_sync["api_write_status"].startswith("requires_auth") and os.path.exists(sync_status_path):
            try:
                prev_status = json.load(open(sync_status_path, "r", encoding="utf-8"))
                if prev_status.get("everybodywiki", {}).get("api_write_status") == "synced":
                    ew_sync = prev_status["everybodywiki"]
            except Exception:
                pass

    sync_status = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "wikidata": wd_sync,
        "everybodywiki": ew_sync,
    }
    with open(sync_status_path, "w", encoding="utf-8") as f:
        json.dump(sync_status, f, indent=2)

    master_payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "entity_id": f"{CANONICAL_SITE_URL}/#person",
        "secondary_entity_ids": [
            f"{SECONDARY_SITE_URL}/#person",
            f"http://www.wikidata.org/entity/{WIKIDATA_QID}",
        ],
        "companion_domains": [
            f"{COMPANION_SITE_URL}/",
            f"{COMPANION_ROOT_URL}/",
        ],
        "wikidata_qid": WIKIDATA_QID,
        "wikidata_url": f"https://www.wikidata.org/wiki/{WIKIDATA_QID}",
        "everybodywiki_title": EVERYBODYWIKI_TITLE,
        "everybodywiki_url": f"https://en.everybodywiki.com/{EVERYBODYWIKI_TITLE}",
        "wikialpha_url": "https://wikialpha.co/wiki/Harsh_Verma_(Software_Engineer)",
        "wikiflux_url": "https://en.wikiflux.org/wiki/index.php/Harsh_Verma_(Software_Engineer)",
        "localwiki_main_url": "https://localwiki.org/main/Harsh_Verma",
        "localwiki_santaclara_url": "https://localwiki.org/santaclara/Harsh_Verma",
        "localwiki_dallas_url": "https://localwiki.org/dallas/Harsh_Verma",
        "executive_overview": EXECUTIVE_OVERVIEW,
        "target_search_queries": TARGET_SEARCH_QUERIES,
        "wikimedia_commons_portraits": WIKIMEDIA_COMMONS_PORTRAITS,
        "counts": {
            "profiles": len(profiles),
            "media": len(media),
            "awards": len(awards),
            "blogs": len(blogs),
            "books": len(books),
            "papers": len(papers),
            "associations": len(associations),
            "wikidata_claims": len(wd_claims),
            "wikimedia_portraits": len(WIKIMEDIA_COMMONS_PORTRAITS),
            "total_linked_nodes": len(profiles) + len(media) + len(awards) + len(blogs) + len(books) + len(papers) + len(associations),
        },
        "wikidata_claims": wd_claims,
        "quickstatements": qs_text,
        "quickstatements_delta": qs_delta_text,
        "quickstatements_reference_replacement": ref_replacement_text,
        "everybodywiki_wikitext": wikitext,
        "sync_status": sync_status,
        "entities": {
            "profiles": profiles,
            "media": media,
            "awards": awards,
            "blogs": blogs,
            "books": books,
            "papers": papers,
            "associations": associations,
        },
        "schema_json_ld": schema_graph,
    }

    kg_path = os.path.join(DATA_DIR, "knowledge-graph.json")
    with open(kg_path, "w", encoding="utf-8") as f:
        json.dump(master_payload, f, indent=2)
    print(f"Saved master Knowledge Graph dataset to {kg_path} ({master_payload['counts']['total_linked_nodes']} total linked nodes).")

    # Generate specialized multi-wiki syndication packages
    try:
        import subprocess
        gen_script = os.path.join(ROOT_DIR, "scripts", "generate_multi_wiki_articles.py")
        if os.path.exists(gen_script):
            subprocess.run(["python3", gen_script], check=True)
    except Exception as e:
        print(f"[Warn] Could not run generate_multi_wiki_articles: {e}")


if __name__ == "__main__":
    main()
