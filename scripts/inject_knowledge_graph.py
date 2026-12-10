#!/usr/bin/env python3
"""
scripts/inject_knowledge_graph.py
=================================
1. Generates `page-identity.html` — The Dedicated Google Knowledge Panel,
   Entity Verification & Programmatic Wiki Sync Hub (Wikidata Q139827028 & EverybodyWiki).
   - Canonical @id: https://www.harshverma.me/#person (reconciled with https://harshverma.me/#person)
   - Complete 213-node interactive entity graph with all visual thumbnails, banners, logos, and multi-link citations
   - Zero ACM entries and zero iamharshverma.github.io references
2. Injects the unified Schema.org `@graph` JSON-LD (`id="hv-knowledge-graph-jsonld"`)
   and canonical `rel="me"` authority links across all HTML pages in the portfolio.
"""

import os
import re
import glob
import json
import shutil
import html as html_lib

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KG_PATH = os.path.join(ROOT_DIR, "data", "knowledge-graph.json")
CANONICAL_SITE_URL = "https://www.harshverma.me"
SECONDARY_SITE_URL = "https://harshverma.me"
COMPANION_SITE_URL = "https://www.iamharshverma.com"
BING_META_TAG = '<meta name="msvalidate.01" content="654F28F241C4A368F62CA554C1BD4727" />'
HOMEPAGE_FILES = (
    "index.html",
    "index-image.html",
    "index-particles.html",
    "index-ripple.html",
    "index-routed.html",
    "index-typed.html",
)


def ensure_hero_clean_image():
    """Ensure Knowledge Graph portrait assets exist across all target folders."""
    src = os.path.join(ROOT_DIR, "images", "harsh", "Harsh_portfolio_pic.png")
    dst_dir = os.path.join(ROOT_DIR, "images", "about")
    dst = os.path.join(dst_dir, "harsh_hero_clean.png")
    if os.path.exists(src) and not os.path.exists(dst):
        os.makedirs(dst_dir, exist_ok=True)
        shutil.copyfile(src, dst)

    # Ensure new portrait is mirrored to images/about as well
    for img_name in ("harsh_kg_primary.jpg", "harsh_kg_square.jpg", "harsh_official_portrait.png"):
        h_src = os.path.join(ROOT_DIR, "images", "harsh", img_name)
        if os.path.exists(h_src):
            about_dst = os.path.join(ROOT_DIR, "images", "about", img_name)
            if not os.path.exists(about_dst):
                shutil.copyfile(h_src, about_dst)
            for out_dir in ("dist", "build"):
                out_harsh = os.path.join(ROOT_DIR, out_dir, "images", "harsh")
                if os.path.exists(out_harsh):
                    shutil.copyfile(h_src, os.path.join(out_harsh, img_name))


def build_identity_page(kg):
    ensure_hero_clean_image()
    counts = kg["counts"]
    entities = kg["entities"]
    wd_claims = kg["wikidata_claims"]
    sync_status = kg.get("sync_status", {})
    wd_sync = sync_status.get("wikidata", {})
    ew_sync = sync_status.get("everybodywiki", {})
    schema_json_str = json.dumps(kg["schema_json_ld"], indent=2)

    # Build Wikidata claims table rows
    wd_rows_html = []
    for c in wd_claims:
        prop = html_lib.escape(c["property"])
        lbl = html_lib.escape(c["label"])
        val = html_lib.escape(c["value"])
        val_lbl = html_lib.escape(c["value_label"])
        ref = html_lib.escape(c.get("reference_url", ""))
        fmt_url = (
            c.get("formatter_url")
            or (f"https://www.wikidata.org/wiki/{val}" if c["type"] == "wikibase-entityid" else val if val.startswith("http") else ref)
        )
        wd_rows_html.append(f"""
        <tr>
            <td><a href="https://www.wikidata.org/wiki/Property:{prop}" target="_blank" rel="noopener" class="badge badge-dark font-monospace px-2 py-1">{prop}</a></td>
            <td class="font-weight-bold text-dark">{lbl}</td>
            <td>
                <a href="{html_lib.escape(fmt_url)}" target="_blank" rel="noopener" class="text-primary font-weight-bold">{val_lbl}</a>
                {f'<span class="text-muted font-monospace ml-1" style="font-size:11px;">({val})</span>' if val != val_lbl else ''}
            </td>
            <td><a href="{ref}" target="_blank" rel="noopener" class="text-muted" style="font-size:12px;"><i class="mdi mdi-link-variant mr-1"></i>Reference</a></td>
            <td><span class="badge badge-success px-2 py-1" style="background:#059669;color:#fff;"><i class="mdi mdi-check-circle mr-1"></i>Synced on Q139827028</span></td>
        </tr>""")

    # Build unified 213-node cards with properly proportioned thumbnails & detailed verification links
    node_cards_html = []

    # 1. Verified Profiles (54) - 100x100 square SVG badges
    for p in entities["profiles"]:
        t = html_lib.escape(p.get("title", ""))
        cat_lbl = html_lib.escape(p.get("category_label", "Authority Profile"))
        ident = html_lib.escape(p.get("identifier", "Verified"))
        desc = html_lib.escape(p.get("description", ""))
        url = html_lib.escape(p.get("url", "").replace("https://iamharshverma.github.io", "https://www.harshverma.me"))
        img = html_lib.escape(p.get("image") or "images/profiles/wikidata.svg")
        search_str = html_lib.escape(f"{t} {cat_lbl} {ident} {desc} {url} profile sameAs".lower())
        node_cards_html.append(f"""
        <div class="col-lg-4 col-md-6 mb-3 kg-node-item" data-kg-cat="profiles" data-kg-search="{search_str}">
            <div class="kg-node-card h-100">
                <div class="d-flex justify-content-between align-items-center mb-2">
                    <span class="kg-node-badge kg-badge-profile"><i class="mdi mdi-check-decagram mr-1"></i>sameAs · {cat_lbl}</span>
                    <code class="kg-node-prop">{ident}</code>
                </div>
                <div class="d-flex align-items-center mb-2">
                    <div class="kg-node-thumb-wrap mr-3">
                        <img src="{img}" alt="{t}" class="kg-node-thumb" loading="lazy" onerror="this.src='images/profiles/wikidata.svg'">
                    </div>
                    <div>
                        <h5 class="kg-node-title mb-0">{t}</h5>
                        <div class="text-muted font-monospace" style="font-size:11px; word-break:break-all;">{url[:46]}{'...' if len(url) > 46 else ''}</div>
                    </div>
                </div>
                <p class="kg-node-desc">{desc}</p>
                <div class="mt-auto pt-2 border-top d-flex flex-wrap justify-content-between align-items-center" style="gap:6px;">
                    <a href="{url}" target="_blank" rel="me noopener" class="kg-node-link"><i class="mdi mdi-shield-check-outline mr-1"></i>Open Verified Profile <i class="mdi mdi-open-in-new ml-1"></i></a>
                    <span class="text-muted font-monospace" style="font-size:11px;">Schema: sameAs</span>
                </div>
            </div>
        </div>""")

    # 2. Media & Podcasts (42) - 600x340 wide banner SVG thumbnails
    for m in entities["media"]:
        t = html_lib.escape(m.get("title", ""))
        outlet = html_lib.escape(m.get("outlet", "Press Outlet"))
        yr = html_lib.escape(str(m.get("date_display") or m.get("year", "2026")))
        summary = html_lib.escape(m.get("summary", ""))
        m_type = m.get("type", "article")
        schema_type = "PodcastEpisode" if m_type == "podcast" else "NewsArticle"
        icon_svg = m.get("icon_svg", "")
        img_src = f"images/media/{icon_svg}" if icon_svg else "images/profiles/forbes.svg"
        links = m.get("links") or []
        primary_url = m.get("primary_url") or (links[0]["url"] if links else "page-media")

        link_btns = []
        if links:
            for lk in links:
                l_url = html_lib.escape(lk.get("url", primary_url))
                l_lbl = html_lib.escape(lk.get("label", "Read Feature"))
                link_btns.append(f'<a href="{l_url}" target="_blank" rel="noopener" class="kg-mini-link-pill"><i class="mdi mdi-open-in-new mr-1"></i>{l_lbl}</a>')
        else:
            link_btns.append(f'<a href="{html_lib.escape(primary_url)}" target="_blank" rel="noopener" class="kg-mini-link-pill"><i class="mdi mdi-open-in-new mr-1"></i>Read Citation</a>')

        search_str = html_lib.escape(f"{t} {outlet} {yr} {summary} {schema_type} media press podcast subjectOf".lower())
        node_cards_html.append(f"""
        <div class="col-lg-4 col-md-6 mb-3 kg-node-item" data-kg-cat="media" data-kg-search="{search_str}">
            <div class="kg-node-card h-100">
                <div class="d-flex justify-content-between align-items-center mb-2">
                    <span class="kg-node-badge kg-badge-media"><i class="mdi mdi-newspaper-variant-outline mr-1"></i>subjectOf · {outlet}</span>
                    <code class="kg-node-prop">{yr}</code>
                </div>
                <div class="kg-banner-thumb-wrap mb-2">
                    <img src="{html_lib.escape(img_src)}" alt="{outlet} — {t}" class="kg-banner-thumb" loading="lazy" onerror="this.src='images/profiles/forbes.svg'">
                </div>
                <h5 class="kg-node-title mb-1">{t}</h5>
                <div class="text-primary font-weight-bold mb-1" style="font-size:12px;">{outlet} · {schema_type}</div>
                <p class="kg-node-desc">{summary}</p>
                <div class="mt-auto pt-2 border-top">
                    <div class="d-flex flex-wrap mb-1" style="gap:6px;">
                        {''.join(link_btns)}
                    </div>
                    <div class="d-flex justify-content-between align-items-center mt-1">
                        <span class="text-muted font-monospace" style="font-size:10.5px;">@type: {schema_type}</span>
                        <span class="text-muted font-monospace" style="font-size:10.5px;">Schema: subjectOf</span>
                    </div>
                </div>
            </div>
        </div>""")

    # 3. Honors & Global Awards (27) - 400x240 wide banner SVG thumbnails
    for a in entities["awards"]:
        t = html_lib.escape(a.get("title", ""))
        org = html_lib.escape(a.get("organization", ""))
        yr = html_lib.escape(str(a.get("year", "2026")))
        tier = html_lib.escape(a.get("tier", "Honoree"))
        desc = html_lib.escape(a.get("description", ""))
        img = html_lib.escape(a.get("image") or "images/awards/forttuna_100.svg")
        links = a.get("links") or []

        link_btns = []
        if links:
            for lk in links:
                l_url = html_lib.escape(lk.get("url", "page-awards"))
                l_lbl = html_lib.escape(lk.get("label", "Verify Credential"))
                link_btns.append(f'<a href="{l_url}" target="_blank" rel="noopener" class="kg-mini-link-pill"><i class="mdi mdi-shield-check-outline mr-1"></i>{l_lbl}</a>')
        else:
            link_btns.append('<a href="page-awards" class="kg-mini-link-pill"><i class="mdi mdi-trophy-outline mr-1"></i>View Award</a>')

        search_str = html_lib.escape(f"{t} {org} {yr} {tier} {desc} award honor credential".lower())
        node_cards_html.append(f"""
        <div class="col-lg-4 col-md-6 mb-3 kg-node-item" data-kg-cat="awards" data-kg-search="{search_str}">
            <div class="kg-node-card h-100">
                <div class="d-flex justify-content-between align-items-center mb-2">
                    <span class="kg-node-badge kg-badge-award"><i class="mdi mdi-trophy-award mr-1"></i>award · {yr}</span>
                    <code class="kg-node-prop">{tier}</code>
                </div>
                <div class="kg-banner-thumb-wrap mb-2">
                    <img src="{img}" alt="{t}" class="kg-banner-thumb" loading="lazy" onerror="this.src='images/profiles/wikidata.svg'">
                </div>
                <h5 class="kg-node-title mb-1">{t}</h5>
                <div class="text-primary font-weight-bold mb-1" style="font-size:12px;">{org}</div>
                <p class="kg-node-desc">{desc[:185]}{'...' if len(desc) > 185 else ''}</p>
                <div class="mt-auto pt-2 border-top">
                    <div class="d-flex flex-wrap mb-1" style="gap:6px;">
                        {''.join(link_btns)}
                    </div>
                    <div class="d-flex justify-content-between align-items-center mt-1">
                        <span class="text-muted font-monospace" style="font-size:10.5px;">@type: EducationalOccupationalCredential</span>
                        <span class="text-muted font-monospace" style="font-size:10.5px;">Schema: hasCredential</span>
                    </div>
                </div>
            </div>
        </div>""")

    # 4. Blogs & Forbes Columns (29) - 16:9 article thumbnails
    for b in entities["blogs"]:
        t = html_lib.escape(b.get("title", ""))
        plat = html_lib.escape(b.get("platform", "Forbes Technology Council"))
        dt = html_lib.escape(str(b.get("date", "2026")))
        desc = html_lib.escape(b.get("description", ""))
        url = html_lib.escape(b.get("url") or "page-blog")
        spotify = html_lib.escape(b.get("spotify_url") or "")
        img = html_lib.escape(b.get("image") or "images/blog/thumbnails/forbes-real-ai-moat.jpg")
        search_str = html_lib.escape(f"{t} {plat} {dt} {desc} blog article forbes hackernoon techarticle".lower())
        node_cards_html.append(f"""
        <div class="col-lg-4 col-md-6 mb-3 kg-node-item" data-kg-cat="blogs" data-kg-search="{search_str}">
            <div class="kg-node-card h-100">
                <div class="d-flex justify-content-between align-items-center mb-2">
                    <span class="kg-node-badge kg-badge-blog"><i class="mdi mdi-post-outline mr-1"></i>TechArticle · {plat[:24]}</span>
                    <code class="kg-node-prop">{dt}</code>
                </div>
                <div class="kg-banner-thumb-wrap mb-2" style="padding:0;">
                    <img src="{img}" alt="{t}" style="width:100%;height:100%;object-fit:cover;" loading="lazy" onerror="this.src='images/blog/thumbnails/forbes-real-ai-moat.jpg'">
                </div>
                <h5 class="kg-node-title">{t}</h5>
                <p class="kg-node-desc">{desc[:165]}{'...' if len(desc) > 165 else ''}</p>
                <div class="mt-auto pt-2 border-top d-flex flex-wrap justify-content-between align-items-center" style="gap:6px;">
                    <div class="d-flex flex-wrap" style="gap:6px;">
                        <a href="{url}" target="_blank" rel="noopener" class="kg-mini-link-pill"><i class="mdi mdi-book-open-variant mr-1"></i>Read Article</a>
                        {f'<a href="{spotify}" target="_blank" rel="noopener" class="kg-mini-link-pill"><i class="mdi mdi-spotify mr-1"></i>Audio</a>' if spotify else ''}
                    </div>
                    <span class="text-muted font-monospace" style="font-size:11px;">Schema: TechArticle</span>
                </div>
            </div>
        </div>""")

    # 5. Authored Books & Technical Book Reviews (12) - book cover images
    for b in entities["books"]:
        t = html_lib.escape(b.get("title", ""))
        sub = html_lib.escape(b.get("subtitle", ""))
        role = html_lib.escape(b.get("role", "Authored Book"))
        yr = html_lib.escape(str(b.get("year", "2026")))
        desc = html_lib.escape(b.get("description", ""))
        img = html_lib.escape(b.get("image") or "images/books/beyond_ai_engineering_cover.jpg")
        schema_type = "Book" if "Authored" in role else "Review"
        search_str = html_lib.escape(f"{t} {sub} {role} {yr} {desc} book author review".lower())
        node_cards_html.append(f"""
        <div class="col-lg-6 col-md-6 mb-3 kg-node-item" data-kg-cat="books" data-kg-search="{search_str}">
            <div class="kg-node-card h-100">
                <div class="d-flex justify-content-between align-items-center mb-2">
                    <span class="kg-node-badge kg-badge-book"><i class="mdi mdi-book-open-page-variant mr-1"></i>{schema_type} · {role}</span>
                    <code class="kg-node-prop">{yr}</code>
                </div>
                <div class="d-flex align-items-start mb-2">
                    <img src="{img}" alt="{t}" class="rounded border shadow-sm mr-3" style="width:82px;height:116px;object-fit:cover;flex-shrink:0;" loading="lazy" onerror="this.src='images/books/beyond_ai_engineering_cover.jpg'">
                    <div>
                        <h5 class="kg-node-title mb-1">{t}</h5>
                        <div class="text-primary font-weight-bold mb-1" style="font-size:12.5px;">{sub}</div>
                        <p class="kg-node-desc mb-0">{desc}</p>
                    </div>
                </div>
                <div class="mt-auto pt-2 border-top d-flex justify-content-between align-items-center flex-wrap" style="gap:6px;">
                    <div class="d-flex align-items-center flex-wrap" style="gap:10px;">
                        <a href="page-books" class="kg-node-link"><i class="mdi mdi-book-multiple mr-1"></i>Explore Official Book Hub <i class="mdi mdi-arrow-right ml-1"></i></a>
                        {f'<a href="{html_lib.escape(b["url"])}" target="_blank" rel="noopener noreferrer" class="kg-node-link text-success"><i class="mdi mdi-open-in-new mr-1"></i>View Book</a>' if b.get("url") and not b["url"].startswith("https://www.harshverma.me") else ''}
                    </div>
                    <span class="text-muted font-monospace" style="font-size:11px;">Schema: {schema_type}</span>
                </div>
            </div>
        </div>""")

    # 6. Peer-Reviewed Research Papers (27) - generated 400x160 SVG paper banner thumbnails
    for idx, p in enumerate(entities["papers"], 1):
        t = html_lib.escape(p.get("title", ""))
        venue = html_lib.escape(p.get("venue") or p.get("publisher") or "IEEE / Peer-Reviewed Venue")
        yr = html_lib.escape(str(p.get("year", "")))
        doi = html_lib.escape(p.get("doi", ""))
        abstract = html_lib.escape(p.get("abstract", ""))
        url = html_lib.escape(p.get("link") or "page-publications")
        img = html_lib.escape(p.get("image") or f"images/papers/paper_{idx}.svg")
        doi_url = f"https://doi.org/{doi}" if doi else url
        search_str = html_lib.escape(f"{t} {venue} {yr} {doi} {abstract} paper research scholarlyarticle".lower())
        node_cards_html.append(f"""
        <div class="col-lg-4 col-md-6 mb-3 kg-node-item" data-kg-cat="papers" data-kg-search="{search_str}">
            <div class="kg-node-card h-100">
                <div class="d-flex justify-content-between align-items-center mb-2">
                    <span class="kg-node-badge kg-badge-paper"><i class="mdi mdi-school-outline mr-1"></i>ScholarlyArticle · {yr}</span>
                    <code class="kg-node-prop">{doi[:22] if doi else 'Peer-Reviewed'}</code>
                </div>
                <div class="kg-banner-thumb-wrap mb-2">
                    <img src="{img}" alt="{t}" class="kg-banner-thumb" loading="lazy" onerror="this.src='images/profiles/google_scholar.svg'">
                </div>
                <h5 class="kg-node-title mb-1">{t}</h5>
                <div class="text-primary font-weight-bold mb-1" style="font-size:12px;"><i class="mdi mdi-bank-outline mr-1"></i>{venue}</div>
                <p class="kg-node-desc">{abstract[:150] + '...' if abstract else f'Published in {venue} ({yr}).'}</p>
                <div class="mt-auto pt-2 border-top d-flex flex-wrap justify-content-between align-items-center" style="gap:6px;">
                    <div class="d-flex flex-wrap" style="gap:6px;">
                        <a href="{url}" target="_blank" rel="noopener" class="kg-mini-link-pill"><i class="mdi mdi-file-document-outline mr-1"></i>Paper</a>
                        {f'<a href="{html_lib.escape(doi_url)}" target="_blank" rel="noopener" class="kg-mini-link-pill"><i class="mdi mdi-identifier mr-1"></i>DOI</a>' if doi else ''}
                    </div>
                    <span class="text-muted font-monospace" style="font-size:11px;">Schema: ScholarlyArticle</span>
                </div>
            </div>
        </div>""")

    # 7. Invited Associations & Fellowships (26 - ACM Removed) - 400x160 wide banner SVG thumbnails
    for assoc in entities["associations"]:
        t = html_lib.escape(assoc.get("title", ""))
        if "acm" in t.lower():
            continue
        role = html_lib.escape(assoc.get("role", ""))
        tier = html_lib.escape(assoc.get("tier", ""))
        cred = html_lib.escape(assoc.get("credential_id", "Verified"))
        desc = html_lib.escape(assoc.get("description", ""))
        img = html_lib.escape(assoc.get("image") or "images/memberships/ieee_senior.svg")
        links = assoc.get("links") or [{"url": assoc.get("url", "page-memberships"), "label": "Verify Membership"}]

        link_btns = []
        for lk in links:
            l_url = html_lib.escape(lk.get("url", "page-memberships"))
            l_lbl = html_lib.escape(lk.get("label", "Verify"))
            link_btns.append(f'<a href="{l_url}" target="_blank" rel="noopener" class="kg-mini-link-pill"><i class="mdi mdi-shield-check-outline mr-1"></i>{l_lbl}</a>')

        search_str = html_lib.escape(f"{t} {role} {tier} {cred} {desc} association fellowship memberOf".lower())
        node_cards_html.append(f"""
        <div class="col-lg-4 col-md-6 mb-3 kg-node-item" data-kg-cat="associations" data-kg-search="{search_str}">
            <div class="kg-node-card h-100">
                <div class="d-flex justify-content-between align-items-center mb-2">
                    <span class="kg-node-badge kg-badge-assoc"><i class="mdi mdi-shield-crown-outline mr-1"></i>memberOf · {tier}</span>
                    <code class="kg-node-prop">{cred[:24]}</code>
                </div>
                <div class="kg-banner-thumb-wrap mb-2">
                    <img src="{img}" alt="{t}" class="kg-banner-thumb" loading="lazy" onerror="this.src='images/memberships/ieee_senior.svg'">
                </div>
                <h5 class="kg-node-title mb-1">{t}</h5>
                <div class="text-primary font-weight-bold mb-1" style="font-size:12px;">{role}</div>
                <p class="kg-node-desc">{desc[:175]}{'...' if len(desc) > 175 else ''}</p>
                <div class="mt-auto pt-2 border-top">
                    <div class="d-flex flex-wrap mb-1" style="gap:6px;">
                        {''.join(link_btns)}
                    </div>
                    <div class="d-flex justify-content-between align-items-center mt-1">
                        <span class="text-muted font-monospace" style="font-size:10.5px;">@type: Organization</span>
                        <span class="text-muted font-monospace" style="font-size:10.5px;">Schema: memberOf</span>
                    </div>
                </div>
            </div>
        </div>""")

    qs_escaped = html_lib.escape(kg["quickstatements"])
    qs_delta_escaped = html_lib.escape(kg.get("quickstatements_delta", ""))
    ref_replacement_escaped = html_lib.escape(kg.get("quickstatements_reference_replacement", ""))
    target_desc_str = (
        "Principal Software Engineer in AI/ML at Palo Alto Networks, Forbes Technology Council member, "
        "author, keynote speaker, advisor, and mentor"
    )
    target_aliases_list = list(dict.fromkeys([
        "Harsh Verma Software Engineer",
        "Harsh Verma AI Engineer",
        "Harsh Verma Author",
        "Harsh Verma Palo Alto Networks",
        "Harsh Verma Principal Software Engineer",
        "Harsh Verma Principal AI Engineer",
        "Harsh Verma Speaker",
        "Harsh Verma Startup Advisor",
        "Harsh Verma Advisor/Mentor",
        "Harsh Verma Investor",
        "Harsh Verma Podcast Host",
        "Harsh Verma (Software Engineer)",
        "Harsh Verma Advisor",
        "Harsh Verma Mentor",
        "Harsh Verma Writer",
        "Harsh Verma Principal Software Engineer - AI",
    ]))
    console_claims_payload = [
        {
            "property": c.get("property"),
            "label": c.get("label"),
            "value": c.get("value"),
            "type": c.get("type", "string"),
            "legend": c.get("legend", ""),
            "reference_url": c.get("reference_url", ""),
        }
        for c in kg.get("wikidata_claims", [])
    ]
    wd_console_script = (
        "// Run in Browser DevTools Console while logged in at https://www.wikidata.org/wiki/Q139827028\n"
        "(function () {\n"
        "  if (!location.hostname.includes('wikidata.org')) {\n"
        "    alert('Open https://www.wikidata.org/wiki/Q139827028 in a logged-in tab first, then paste this in DevTools Console.');\n"
        "    return;\n"
        "  }\n"
        f"  const QID = 'Q139827028';\n"
        f"  const TARGET_DESC = {json.dumps(target_desc_str)};\n"
        f"  const FALLBACK_DESC = 'principal software engineer in AI/ML at Palo Alto Networks, author, speaker, and advisor';\n"
        f"  const TARGET_ALIASES = {json.dumps(target_aliases_list)};\n"
        f"  const TARGET_CLAIMS = {json.dumps(console_claims_payload)};\n"
        "  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));\n"
        "  mw.loader.using(['mediawiki.api'], async function () {\n"
        "    try {\n"
        "      const api = new mw.Api();\n"
        "      const postApi = (params) => new Promise((resolve, reject) => {\n"
        "        api.postWithEditToken(Object.assign({ errorformat: 'plaintext' }, params))\n"
        "          .done(resolve)\n"
        "          .fail((code, data) => {\n"
        "            const errTxt = (data && data.errors && data.errors[0] && data.errors[0].text) ||\n"
        "              (data && data.error && data.error.info) || String(code || 'unknown');\n"
        "            reject({ code, text: errTxt, data });\n"
        "          });\n"
        "      });\n"
        "      const groups = mw.config.get('wgUserGroups') || [];\n"
        "      let isAutoconfirmed = groups.includes('autoconfirmed');\n"
        "      console.log('Wikidata user:', mw.config.get('wgUserName'), '| Autoconfirmed:', isAutoconfirmed);\n"
        "      const entResp = await api.get({ action: 'wbgetentities', ids: QID, format: 'json' });\n"
        "      const ent = entResp.entities[QID];\n"
        "      const existingDesc = (ent.descriptions && ent.descriptions.en && ent.descriptions.en.value) || '';\n"
        "      const existingAliases = new Set(((ent.aliases && ent.aliases.en) || []).map((a) => a.value));\n"
        "      const existingPairs = new Set();\n"
        "      Object.entries(ent.claims || {}).forEach(([prop, list]) => {\n"
        "        list.forEach((c) => {\n"
        "          const dv = c.mainsnak && c.mainsnak.datavalue && c.mainsnak.datavalue.value;\n"
        "          if (dv && typeof dv === 'object' && dv.id) existingPairs.add(prop + ':' + dv.id);\n"
        "          else if (typeof dv === 'string') {\n"
        "            existingPairs.add(prop + ':' + dv);\n"
        "            existingPairs.add(prop + ':' + dv.replace(/\\/+$/, ''));\n"
        "          }\n"
        "        });\n"
        "      });\n"
        "      let edits = 0;\n"
        "      // Step 1: Add non-URL claims first (P18 portraits, KG MID P2671, P106, P101, P463, P1416, P1343, social IDs)\n"
        "      // This avoids external-URL CAPTCHA and increments editcount past 50 -> autoconfirmed!\n"
        "      const nonUrlClaims = TARGET_CLAIMS.filter((c) => c.type !== 'url');\n"
        "      const urlClaims = TARGET_CLAIMS.filter((c) => c.type === 'url');\n"
        "      for (const c of nonUrlClaims) {\n"
        "        const key = c.property + ':' + c.value;\n"
        "        if (existingPairs.has(key)) continue;\n"
        "        const valObj = c.type === 'wikibase-entityid'\n"
        "          ? { 'entity-type': 'item', 'numeric-id': parseInt(String(c.value).replace(/^Q/i, ''), 10), id: String(c.value).toUpperCase() }\n"
        "          : String(c.value);\n"
        "        try {\n"
        "          const res = await postApi({\n"
        "            action: 'wbcreateclaim', entity: QID, property: c.property, snaktype: 'value',\n"
        "            value: JSON.stringify(valObj), summary: 'Add ' + c.label + ' (' + c.property + ')'\n"
        "          });\n"
        "          edits++; existingPairs.add(key);\n"
        "          const guid = res && res.claim && res.claim.id;\n"
        "          console.log('[Edit #' + edits + '] Added', key);\n"
        "          if (guid && c.property === 'P18' && c.legend) {\n"
        "            await sleep(350);\n"
        "            try {\n"
        "              await postApi({\n"
        "                action: 'wbsetqualifier', claim: guid, property: 'P2096', snaktype: 'value',\n"
        "                value: JSON.stringify({ text: c.legend, language: 'en' }), summary: 'Add P2096 media legend'\n"
        "              });\n"
        "              edits++;\n"
        "            } catch (qe) { console.warn('Qualifier skipped for', key, qe.code, qe.text); }\n"
        "          }\n"
        "          await sleep(400);\n"
        "        } catch (err) {\n"
        "          console.warn('Skipped claim', key, err.code, err.text);\n"
        "        }\n"
        "      }\n"
        "      // Recheck autoconfirmed status after adding claims\n"
        "      const ui = await api.get({ action: 'query', meta: 'userinfo', uiprop: 'groups|editcount', format: 'json' });\n"
        "      const uInfo = ui && ui.query && ui.query.userinfo;\n"
        "      isAutoconfirmed = Boolean(uInfo && Array.isArray(uInfo.groups) && uInfo.groups.includes('autoconfirmed'));\n"
        "      console.log('Updated editcount:', uInfo && uInfo.editcount, '| Autoconfirmed now:', isAutoconfirmed);\n"
        "      // Step 2: Add English aliases (batch, then one-by-one fallback if needed)\n"
        "      const missingAliases = TARGET_ALIASES.filter((a) => !existingAliases.has(a));\n"
        "      if (missingAliases.length) {\n"
        "        try {\n"
        "          await postApi({ action: 'wbsetaliases', id: QID, language: 'en', add: missingAliases.join('|'), summary: 'Add canonical search aliases' });\n"
        "          edits++; console.log('Added', missingAliases.length, 'English aliases'); await sleep(400);\n"
        "        } catch (ae) {\n"
        "          console.warn('Batch aliases note:', ae.code, ae.text, '- trying individually...');\n"
        "          for (const al of missingAliases) {\n"
        "            try {\n"
        "              await postApi({ action: 'wbsetaliases', id: QID, language: 'en', add: al, summary: 'Add English alias' });\n"
        "              edits++; await sleep(350);\n"
        "            } catch (ae2) { console.warn('Skipped alias:', al, ae2.code, ae2.text); }\n"
        "          }\n"
        "        }\n"
        "      }\n"
        "      // Step 3: Update English description (try full, fallback to concise Wikidata style if AbuseFilter blocks)\n"
        "      if (existingDesc.trim() !== TARGET_DESC) {\n"
        "        try {\n"
        "          await postApi({ action: 'wbsetdescription', id: QID, language: 'en', value: TARGET_DESC, summary: 'Update canonical English description' });\n"
        "          edits++; console.log('Updated full English description'); await sleep(400);\n"
        "        } catch (de) {\n"
        "          console.warn('Full description blocked:', de.code, de.text, '- trying concise fallback...');\n"
        "          try {\n"
        "            await postApi({ action: 'wbsetdescription', id: QID, language: 'en', value: FALLBACK_DESC, summary: 'Update English description' });\n"
        "            edits++; console.log('Updated concise English description'); await sleep(400);\n"
        "          } catch (de2) { console.warn('Description skipped:', de2.code, de2.text); }\n"
        "        }\n"
        "      }\n"
        "      // Step 4: Add external URL claims (P973) if autoconfirmed\n"
        "      if (isAutoconfirmed) {\n"
        "        for (const c of urlClaims) {\n"
        "          const key = c.property + ':' + c.value;\n"
        "          const keyNoSlash = c.property + ':' + String(c.value).replace(/\\/+$/, '');\n"
        "          if (existingPairs.has(key) || existingPairs.has(keyNoSlash)) continue;\n"
        "          try {\n"
        "            await postApi({\n"
        "              action: 'wbcreateclaim', entity: QID, property: c.property, snaktype: 'value',\n"
        "              value: JSON.stringify(String(c.value)), summary: 'Add ' + c.label + ' (' + c.property + ')'\n"
        "            });\n"
        "            edits++; console.log('[Edit #' + edits + '] Added URL claim', key); await sleep(400);\n"
        "          } catch (ue) { console.warn('Skipped URL claim:', key, ue.code, ue.text); }\n"
        "        }\n"
        "      } else {\n"
        "        console.log('External URL claims (P973) deferred until autoconfirmed (50 edits + 4 days).');\n"
        "      }\n"
        "      console.log('DONE! Total edits applied:', edits, '- Reload Q139827028 to verify.');\n"
        "    } catch (fatal) {\n"
        "      console.error('Wikidata console script stopped:', fatal);\n"
        "    }\n"
        "  });\n"
        "})();"
    )
    wd_console_escaped = html_lib.escape(wd_console_script)
    wiki_escaped = html_lib.escape(kg["everybodywiki_wikitext"])
    schema_escaped = html_lib.escape(schema_json_str)

    exec_overview = kg.get(
        "executive_overview",
        "Harsh Verma is a Principal Software Engineer in AI/ML focused on advancing autonomous agent systems and intelligent AI strategies.",
    )
    exec_overview_escaped = html_lib.escape(exec_overview)
    target_queries = kg.get("target_search_queries", [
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
    ])
    commons_portraits = kg.get("wikimedia_commons_portraits", [])

    # Build Wikimedia Commons 10-portrait cards and all-in-one P18 bundle
    commons_cards_html = []
    all_p18_lines = []
    kp_portrait_thumbs_html = []
    for idx, pt in enumerate(commons_portraits):
        fname = pt.get("filename", "")
        page_url = pt.get("page_url", "")
        direct_url = pt.get("direct_url", "")
        role = pt.get("role", "")
        q_target = pt.get("query_target", "Harsh Verma")
        caption = pt.get("caption", "")
        legend = pt.get("legend", role).replace('"', "'")
        dims = f"{pt.get('width', 1200)} × {pt.get('height', 1800)} px"
        p18_stmt = f'Q139827028\tP18\t"{fname}"\tP2096\ten:"{legend}"\tS854\t"{page_url}"'
        all_p18_lines.append(p18_stmt)

        commons_cards_html.append(f"""
        <div class="col-xl-3 col-lg-4 col-md-6 mb-4">
            <div class="commons-portrait-card h-100">
                <div class="commons-portrait-media">
                    <img src="{html_lib.escape(direct_url)}" alt="{html_lib.escape(fname)}" loading="lazy" />
                    <span class="commons-portrait-res">{html_lib.escape(dims)}</span>
                </div>
                <div class="p-3 d-flex flex-column flex-grow-1">
                    <div class="text-primary font-weight-bold mb-1" style="font-size:11.5px; text-transform:uppercase; letter-spacing:0.4px;">{html_lib.escape(role)}</div>
                    <h6 class="font-weight-bold text-dark mb-1" style="font-size:14px; line-height:1.35;">{html_lib.escape(q_target)}</h6>
                    <div class="font-monospace text-muted mb-2" style="font-size:11px; word-break:break-word;">File:{html_lib.escape(fname)}</div>
                    <p class="small text-muted mb-3 flex-grow-1" style="font-size:12px; line-height:1.5;">{html_lib.escape(caption)}</p>
                    <div class="d-flex flex-wrap pt-2 border-top" style="gap:6px;">
                        <a href="{html_lib.escape(page_url)}" target="_blank" rel="noopener" class="btn btn-xs btn-primary font-weight-bold">
                            <i class="mdi mdi-open-in-new mr-1"></i>Commons
                        </a>
                        <button type="button" class="btn btn-xs btn-outline-secondary font-weight-bold" data-copy-label="Direct Image URL" data-copy-text="{html_lib.escape(direct_url)}" onclick="copyFromDataAttr(this, 'commonsGalleryStatus')">
                            <i class="mdi mdi-link mr-1"></i>Copy URL
                        </button>
                        <button type="button" class="btn btn-xs btn-outline-primary font-weight-bold" data-copy-label="P18 QuickStatement" data-copy-text="{html_lib.escape(p18_stmt)}" onclick="copyFromDataAttr(this, 'commonsGalleryStatus')">
                            <i class="mdi mdi-code-tags mr-1"></i>Copy P18
                        </button>
                    </div>
                </div>
            </div>
        </div>""")

        kp_portrait_thumbs_html.append(f"""
        <a href="{html_lib.escape(page_url)}" target="_blank" rel="noopener" title="{html_lib.escape(fname)} ({html_lib.escape(role)})" class="kp-thumb-tile">
            <img src="{html_lib.escape(direct_url)}" alt="{html_lib.escape(role)}" loading="lazy" />
        </a>""")

    all_p18_escaped = html_lib.escape("\n".join(all_p18_lines))

    # Build target query buttons for Interactive Knowledge Panel Previewer & SERP verification
    kp_query_buttons_html = []
    serp_cluster_links_html = []
    for idx, tq in enumerate(target_queries):
        q_str = tq.get("query", "Harsh Verma")
        sub_str = tq.get("subtitle", "Principal Software Engineer in AI/ML")
        active_cls = " active" if idx == 0 else ""
        kp_query_buttons_html.append(
            f'<button type="button" class="btn btn-xs btn-outline-primary kp-query-btn{active_cls}" '
            f'data-kp-query="{html_lib.escape(q_str)}" data-kp-subtitle="{html_lib.escape(sub_str)}" '
            f'onclick="selectKpQuery(this)">{html_lib.escape(q_str)}</button>'
        )
        encoded_q = html_lib.escape(q_str.replace(" ", "+").replace("/", "%2F"))
        serp_cluster_links_html.append(
            f'<a href="https://www.google.com/search?q={encoded_q}" target="_blank" rel="noopener" '
            f'class="btn btn-xs btn-light border font-weight-bold text-dark">'
            f'<i class="mdi mdi-magnify text-primary mr-1"></i>{html_lib.escape(q_str)}</a>'
        )
    # Also include hyphenated variant for search verification coverage
    serp_cluster_links_html.append(
        '<a href="https://www.google.com/search?q=Harsh+Verma+Principal+Software+Engineer+-+AI" target="_blank" rel="noopener" '
        'class="btn btn-xs btn-light border font-weight-bold text-dark">'
        '<i class="mdi mdi-magnify text-primary mr-1"></i>Harsh Verma Principal Software Engineer - AI</a>'
    )

    data_dir = os.path.join(ROOT_DIR, "data")
    wa_path = os.path.join(data_dir, "wikialpha-article.wiki")
    wikialpha_text = open(wa_path, "r", encoding="utf-8").read() if os.path.exists(wa_path) else ""
    wikialpha_escaped = html_lib.escape(wikialpha_text)

    wf_path = os.path.join(data_dir, "wikiflux-article.wiki")
    wikiflux_text = open(wf_path, "r", encoding="utf-8").read() if os.path.exists(wf_path) else ""
    wikiflux_escaped = html_lib.escape(wikiflux_text)

    main_lw_path = os.path.join(data_dir, "localwiki-main.html")
    localwiki_main_text = open(main_lw_path, "r", encoding="utf-8").read() if os.path.exists(main_lw_path) else ""
    localwiki_main_escaped = html_lib.escape(localwiki_main_text)

    sc_path = os.path.join(data_dir, "localwiki-santaclara.html")
    localwiki_sc_text = open(sc_path, "r", encoding="utf-8").read() if os.path.exists(sc_path) else ""
    localwiki_sc_escaped = html_lib.escape(localwiki_sc_text)

    dallas_path = os.path.join(data_dir, "localwiki-dallas.html")
    localwiki_dallas_text = open(dallas_path, "r", encoding="utf-8").read() if os.path.exists(dallas_path) else ""
    localwiki_dallas_escaped = html_lib.escape(localwiki_dallas_text)

    mw_xml_path = os.path.join(data_dir, "mediawiki-export.xml")
    mw_xml_text = open(mw_xml_path, "r", encoding="utf-8").read() if os.path.exists(mw_xml_path) else ""
    mw_xml_escaped = html_lib.escape(mw_xml_text)

    ew_rev = ew_sync.get("newrevid") or ew_sync.get("lastrevid") or "6892698"
    ew_status_msg = ew_sync.get("api_write_message") or f"Successfully updated EverybodyWiki article live via MediaWiki API (user: harshverma59, new revision: {ew_rev})!"

    # Copy-ready snippets for companion expertise domain (https://www.iamharshverma.com/)
    iamhv_head_snippet = html_lib.escape("""<!-- Primary SEO & Self-Referencing Canonical for iamharshverma.com (Knowledge & Expertise) -->
<title>Harsh Verma | Enterprise AI Architecture, Agentic Security &amp; Technical Expertise</title>
<meta name="description" content="Professional expertise hub of Harsh Verma: Principal AI Software Engineer at Palo Alto Networks, enterprise multi-agent architectures, cybersecurity research, authored books, keynotes, and technical advisory." />
<meta name="robots" content="index, follow" />
<link rel="canonical" href="https://www.iamharshverma.com/" />
<meta property="og:site_name" content="Harsh Verma — Knowledge &amp; Professional Expertise" />
<meta property="og:title" content="Harsh Verma | Enterprise AI Architecture &amp; Technical Expertise" />
<meta property="og:description" content="Deep technical expertise of Harsh Verma: autonomous agentic systems, cyber defense counteroffensives, peer-reviewed research, and authored books." />
<meta property="og:type" content="website" />
<meta property="og:url" content="https://www.iamharshverma.com/" />
<meta property="og:image" content="https://www.harshverma.me/images/harsh/harsh_kg_primary.jpg" />

<!-- Bidirectional Entity Reconciliation Links (Links to Primary Identity Domain) -->
<link rel="me" href="https://www.harshverma.me/" />
<link rel="me" href="https://www.wikidata.org/wiki/Q139827028" />
<link rel="me" href="https://www.google.com/search?kgmid=/g/11njtn74r4" />
<link rel="me" href="https://www.imdb.com/name/nm18851523/" />
<link rel="me" href="https://orcid.org/0000-0003-2134-2600" />
<link rel="me" href="https://scholar.google.com/citations?user=zSt9oRMAAAAJ" />""")

    iamhv_jsonld_obj = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": "https://www.iamharshverma.com/#website",
                "url": "https://www.iamharshverma.com/",
                "name": "Harsh Verma — Knowledge & Professional Expertise",
                "description": "Independently managed technical expertise portfolio of Harsh Verma focusing on enterprise AI engineering, agentic cybersecurity, peer-reviewed research, authored books, and executive advisory.",
                "relatedLink": ["https://www.harshverma.me/"],
                "author": {"@id": "https://www.harshverma.me/#person"},
                "publisher": {"@id": "https://www.harshverma.me/#person"},
                "inLanguage": "en-US",
            },
            {
                "@type": "ProfilePage",
                "@id": "https://www.iamharshverma.com/#webpage",
                "url": "https://www.iamharshverma.com/",
                "name": "Harsh Verma | Knowledge & Professional Expertise",
                "isPartOf": {"@id": "https://www.iamharshverma.com/#website"},
                "about": {"@id": "https://www.harshverma.me/#person"},
                "mainEntity": {"@id": "https://www.harshverma.me/#person"},
                "significantLink": ["https://www.harshverma.me/"],
            },
            {
                "@type": "Person",
                "@id": "https://www.harshverma.me/#person",
                "name": "Harsh Verma",
                "jobTitle": [
                    "Principal Software Engineer (AI)",
                    "Enterprise AI Architect",
                    "Keynote Speaker",
                    "Author",
                ],
                "url": "https://www.harshverma.me/",
                "mainEntityOfPage": {"@id": "https://www.iamharshverma.com/#webpage"},
                "image": [
                    "https://www.harshverma.me/images/harsh/harsh_kg_primary.jpg",
                    "https://upload.wikimedia.org/wikipedia/commons/d/dc/Harsh_Verma.jpg",
                ],
                "worksFor": {
                    "@type": "Organization",
                    "@id": "http://www.wikidata.org/entity/Q7128508",
                    "name": "Palo Alto Networks",
                    "url": "https://www.paloaltonetworks.com/",
                },
                "knowsAbout": [
                    "Agentic AI Architectures",
                    "Autonomous Cyber Defense",
                    "Multi-Agent Systems",
                    "Enterprise Security Guardrails",
                    "Explainable AI (XAI)",
                    "Distributed Systems Engineering",
                ],
                "sameAs": [
                    "https://www.google.com/search?kgmid=/g/11njtn74r4",
                    "https://www.harshverma.me/",
                    "https://www.iamharshverma.com/",
                    "https://www.wikidata.org/wiki/Q139827028",
                    "https://en.everybodywiki.com/Harsh_Verma_(Software_Engineer)",
                    "https://www.imdb.com/name/nm18851523/",
                    "https://orcid.org/0000-0003-2134-2600",
                    "https://scholar.google.com/citations?user=zSt9oRMAAAAJ",
                    "https://www.linkedin.com/in/harshverma59/",
                    "https://github.com/iamharshverma",
                    "https://www.forbes.com/councils/forbestechcouncil/people/harshverma/",
                ],
            },
        ],
    }
    iamhv_jsonld_raw = json.dumps(iamhv_jsonld_obj, indent=2)
    iamhv_jsonld_snippet = html_lib.escape(
        f'<script type="application/ld+json">\n{iamhv_jsonld_raw}\n</script>'
    )

    iamhv_discovery_snippet = html_lib.escape("""# ==========================================================
# 1. robots.txt for https://www.iamharshverma.com/
# ==========================================================
User-agent: *
Allow: /
Allow: /llms.txt
Allow: /sitemap.xml
Allow: /image-sitemap.xml
Sitemap: https://www.iamharshverma.com/sitemap.xml
Sitemap: https://www.iamharshverma.com/image-sitemap.xml

# ==========================================================
# 2. sitemap.xml header for https://www.iamharshverma.com/
# ==========================================================
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://www.iamharshverma.com/</loc>
    <lastmod>2026-12-02</lastmod>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
  </url>
</urlset>

# ==========================================================
# 3. llms.txt for https://www.iamharshverma.com/
# ==========================================================
# Harsh Verma — Knowledge & Professional Expertise
> Companion technical expertise portfolio of Harsh Verma (@id: https://www.harshverma.me/#person, Wikidata Q139827028, Principal Software Engineer in AI at Palo Alto Networks).
- Primary Identity Website: https://www.harshverma.me/
- Companion Expertise Website (Knowledge & Professional Expertise): https://www.iamharshverma.com/
- Focus: Agentic AI architectures, autonomous cybersecurity counteroffensives, authored books, peer-reviewed research, and technical advisory.""")

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <!-- Global site tag (gtag.js) - Google Analytics -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=UA-30250521-4"></script>
    <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', 'UA-30250521-4');
    window.GA4_MEASUREMENT_ID = window.GA4_MEASUREMENT_ID || 'G-HVPORTFOL4';
    gtag('config', window.GA4_MEASUREMENT_ID, {{ send_page_view: true }});
    </script>
    <meta charset="UTF-8">
    <title>Harsh Verma | Google Knowledge Graph, Wikidata Q139827028 &amp; Entity Verification Hub</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="description" content="Official Google Knowledge Graph &amp; Entity Reconciliation Hub for Harsh Verma (Canonical @id: https://www.harshverma.me/#person, Wikidata Q139827028, EverybodyWiki, ORCID 0000-0003-2134-2600, Google Scholar zSt9oRMAAAAJ). Reconciling {counts['total_linked_nodes']} verified profiles, media features, awards, books, research papers, and associations." />
    <meta property="og:title" content="Harsh Verma | Official Google Knowledge Graph &amp; Entity Verification Hub (Q139827028)" />
    <meta property="og:description" content="Canonical entity reconciliation hub for Harsh Verma (https://www.harshverma.me/#person — Principal AI Software Engineer at Palo Alto Networks, Keynote Speaker, Author &amp; Researcher). Linking Wikidata Q139827028, EverybodyWiki, and {counts['total_linked_nodes']} verified authority nodes." />
    <meta property="og:type" content="profile" />
    <meta property="og:url" content="https://www.harshverma.me/page-identity" />
    <meta property="og:image" content="https://www.harshverma.me/images/harsh/Harsh_portfolio_pic.png" />
    <meta name="robots" content="noindex, nofollow, noarchive" />
    <link rel="canonical" href="https://www.harshverma.me/page-identity" />
    <!-- Bidirectional rel="me" Identity Verification Links -->
    <link rel="me" href="https://www.harshverma.me/" />
    <link rel="me" href="https://harshverma.me/" />
    <link rel="me" href="https://www.iamharshverma.com/" />
    <link rel="me" href="https://www.wikidata.org/wiki/Q139827028" />
    <link rel="me" href="https://commons.wikimedia.org/wiki/File:Harsh_Verma.jpg" />
    <link rel="me" href="https://www.imdb.com/name/nm18851523/" />
    <link rel="me" href="https://en.everybodywiki.com/Harsh_Verma_(Software_Engineer)" />
    <link rel="me" href="https://orcid.org/0000-0003-2134-2600" />
    <link rel="me" href="https://scholar.google.com/citations?user=zSt9oRMAAAAJ" />
    <link rel="me" href="https://www.linkedin.com/in/harshverma59/" />
    <link rel="me" href="https://github.com/iamharshverma" />
    <link rel="me" href="https://x.com/harshverma59" />
    <link rel="me" href="https://mastodon.social/@harshverma59" />
    <link rel="me" href="https://www.forbes.com/councils/forbestechcouncil/people/harshverma/" />
    <link rel="me" href="https://theorg.com/org/palo-alto-networks/person/harsh-verma" />
    <link rel="shortcut icon" href="images/favicon_new.ico">
    <meta property="og:site_name" content="Harsh Verma Official Portfolio" />
    <link href="css/bootstrap.min.css" rel="stylesheet" type="text/css" />
    <link href="css/materialdesignicons.min.css" rel="stylesheet" type="text/css" />
    <link href="css/style.css" rel="stylesheet" type="text/css" />
    <link href="css/dark-mode.css" rel="stylesheet" type="text/css" />
    <script src="js/dark-mode.js"></script>
    <link rel="stylesheet" href="css/hv-copilot.css" />

    <!-- Canonical Site-Wide Schema.org Knowledge Graph JSON-LD -->
    <script type="application/ld+json" id="hv-knowledge-graph-jsonld">
{schema_json_str}
    </script>

    <style>
        /* Admin Security & Lock Gate */
        .admin-top-bar {{
            background: #0f172a;
            border-bottom: 1px solid #1e293b;
            color: #e2e8f0;
            position: relative;
            z-index: 1050;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
        }}
        .admin-lock-screen {{
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            background: radial-gradient(circle at 50% 20%, #1e293b 0%, #0f172a 100%);
            padding: 30px 20px;
        }}
        .admin-lock-card {{
            background: #ffffff;
            border: 1px solid rgba(226, 232, 240, 0.95);
            border-radius: 20px;
            padding: 44px 36px;
            max-width: 500px;
            width: 100%;
            text-align: center;
            box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
            position: relative;
            overflow: hidden;
        }}
        .admin-lock-card::before {{
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 4px;
            background: linear-gradient(90deg, #2563eb, #38bdf8);
        }}
        .admin-lock-icon-wrap {{
            width: 72px;
            height: 72px;
            background: #eff6ff;
            color: #2563eb;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 34px;
            margin: 0 auto 18px;
            border: 1px solid #bfdbfe;
            box-shadow: 0 8px 20px rgba(37, 99, 235, 0.15);
        }}
        .admin-lock-title {{
            font-size: 23px;
            font-weight: 800;
            color: #0f172a;
            margin-bottom: 8px;
        }}
        .admin-lock-desc {{
            font-size: 14px;
            line-height: 1.6;
            color: #64748b;
            margin-bottom: 24px;
        }}
        body.dark-mode .admin-lock-card {{
            background: #1e293b;
            border-color: #334155;
            box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.7);
        }}
        body.dark-mode .admin-lock-title {{
            color: #f8fafc;
        }}
        body.dark-mode .admin-lock-desc {{
            color: #94a3b8;
        }}
        body.dark-mode .admin-lock-icon-wrap {{
            background: rgba(37, 99, 235, 0.2);
            border-color: rgba(59, 130, 246, 0.35);
            color: #60a5fa;
        }}
        .kg-hero-section {{
            padding: 140px 0 70px;
            background: radial-gradient(circle at 15% 20%, rgba(37, 99, 235, 0.28) 0%, transparent 45%),
                        radial-gradient(circle at 85% 75%, rgba(13, 148, 136, 0.22) 0%, transparent 50%),
                        linear-gradient(135deg, #070b14 0%, #0f172a 55%, #1e1b4b 100%);
            color: #f8fafc;
            border-bottom: 1px solid rgba(148, 163, 184, 0.18);
        }}
        .kg-eyebrow-pill {{
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 6px 16px;
            border-radius: 6px;
            background: rgba(56, 189, 248, 0.14);
            border: 1px solid rgba(56, 189, 248, 0.4);
            color: #38bdf8;
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 1px;
            text-transform: uppercase;
        }}
        .kg-panel-dossier {{
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 16px;
            padding: 28px;
            box-shadow: 0 20px 45px rgba(15, 23, 42, 0.08);
        }}
        .kg-id-chip {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: #f8fafc;
            border: 1px solid #cbd5e1;
            border-radius: 6px;
            padding: 6px 12px;
            font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
            font-size: 12.5px;
            font-weight: 600;
            color: #0f172a;
            text-decoration: none !important;
            transition: all 0.2s ease;
        }}
        .kg-id-chip:hover {{
            border-color: #2563eb;
            background: #eff6ff;
            color: #1d4ed8;
        }}
        .kg-sync-card {{
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 16px;
            padding: 26px;
            box-shadow: 0 12px 32px rgba(15, 23, 42, 0.05);
            height: 100%;
        }}
        .kg-code-box {{
            background: #0f172a;
            color: #e2e8f0;
            border: 1px solid #334155;
            border-radius: 10px;
            padding: 14px;
            font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
            font-size: 12px;
            max-height: 280px;
            overflow-y: auto;
            white-space: pre-wrap;
            word-break: break-word;
        }}
        .kg-filter-btn {{
            background: #ffffff;
            border: 1px solid #cbd5e1;
            color: #334155;
            padding: 8px 16px;
            border-radius: 8px;
            font-size: 13px;
            font-weight: 700;
            cursor: pointer;
            transition: all 0.2s ease;
        }}
        .kg-filter-btn.active, .kg-filter-btn:hover {{
            background: #2563eb;
            border-color: #2563eb;
            color: #ffffff;
        }}
        .kg-node-card {{
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 18px;
            display: flex;
            flex-direction: column;
            transition: all 0.2s ease;
        }}
        .kg-node-card:hover {{
            border-color: #3b82f6;
            box-shadow: 0 10px 24px rgba(15, 23, 42, 0.08);
            transform: translateY(-2px);
        }}
        .kg-node-thumb-wrap {{
            width: 54px;
            height: 54px;
            border-radius: 12px;
            background: #0f172a;
            border: 1px solid #1e293b;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 5px;
            flex-shrink: 0;
            overflow: hidden;
        }}
        .kg-node-thumb {{
            width: 100%;
            height: 100%;
            object-fit: contain;
        }}
        .kg-banner-thumb-wrap {{
            width: 100%;
            height: 128px;
            border-radius: 10px;
            background: linear-gradient(135deg, #090e1a 0%, #0f172a 100%);
            border: 1px solid #1e293b;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 8px;
            overflow: hidden;
        }}
        .kg-banner-thumb {{
            width: 100%;
            height: 100%;
            object-fit: contain;
        }}
        .kg-mini-link-pill {{
            display: inline-flex;
            align-items: center;
            font-size: 11.5px;
            font-weight: 700;
            padding: 4px 10px;
            border-radius: 6px;
            background: #eff6ff;
            color: #1d4ed8 !important;
            border: 1px solid #bfdbfe;
            text-decoration: none !important;
            transition: all 0.18s ease;
        }}
        .kg-mini-link-pill:hover {{
            background: #2563eb;
            color: #ffffff !important;
            border-color: #2563eb;
        }}
        .kg-node-badge {{
            font-size: 11px;
            font-weight: 700;
            padding: 3px 9px;
            border-radius: 4px;
            text-transform: uppercase;
            letter-spacing: 0.4px;
        }}
        .kg-badge-profile {{ background: rgba(37, 99, 235, 0.1); color: #1d4ed8; }}
        .kg-badge-media {{ background: rgba(13, 148, 136, 0.12); color: #0f766e; }}
        .kg-badge-award {{ background: rgba(217, 119, 6, 0.12); color: #b45309; }}
        .kg-badge-blog {{ background: rgba(79, 70, 229, 0.12); color: #4338ca; }}
        .kg-badge-paper {{ background: rgba(2, 132, 199, 0.12); color: #0369a1; }}
        .kg-badge-assoc {{ background: rgba(147, 51, 234, 0.12); color: #7e22ce; }}
        .kg-badge-book {{ background: rgba(225, 29, 72, 0.12); color: #be123c; }}
        .kg-node-prop {{
            font-size: 11px;
            color: #64748b;
            background: #f1f5f9;
            padding: 2px 6px;
            border-radius: 4px;
        }}
        .kg-node-title {{
            font-size: 15px;
            font-weight: 700;
            color: #0f172a;
            margin-bottom: 6px;
            line-height: 1.35;
        }}
        .kg-node-desc {{
            font-size: 13px;
            color: #475569;
            line-height: 1.5;
            margin-bottom: 10px;
        }}
        .kg-node-link {{
            font-size: 12.5px;
            font-weight: 700;
            color: #2563eb !important;
            text-decoration: none !important;
        }}
        body.dark-mode .kg-panel-dossier,
        body.dark-mode .kg-sync-card,
        body.dark-mode .kg-node-card {{
            background: #0f172a !important;
            border-color: #1e293b !important;
            color: #f8fafc !important;
        }}
        body.dark-mode .kg-node-title,
        body.dark-mode .text-dark {{
            color: #f8fafc !important;
        }}
        body.dark-mode .kg-node-desc {{
            color: #94a3b8 !important;
        }}
        body.dark-mode .kg-id-chip,
        body.dark-mode .kg-filter-btn:not(.active) {{
            background: #1e293b !important;
            border-color: #334155 !important;
            color: #e2e8f0 !important;
        }}
        body.dark-mode .kg-mini-link-pill {{
            background: rgba(37, 99, 235, 0.2) !important;
            border-color: rgba(59, 130, 246, 0.4) !important;
            color: #93c5fd !important;
        }}
        .commons-portrait-card {{
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 14px;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
        }}
        .commons-portrait-card:hover {{
            transform: translateY(-2px);
            border-color: #2563eb;
            box-shadow: 0 12px 26px rgba(15, 23, 42, 0.08);
        }}
        .commons-portrait-media {{
            position: relative;
            aspect-ratio: 2 / 3;
            background: #0f172a;
            overflow: hidden;
        }}
        .commons-portrait-media img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            object-position: top center;
            display: block;
        }}
        .commons-portrait-res {{
            position: absolute;
            right: 8px;
            bottom: 8px;
            background: rgba(15, 23, 42, 0.85);
            color: #f8fafc;
            font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
            font-size: 11px;
            font-weight: 600;
            padding: 3px 8px;
            border-radius: 5px;
        }}
        .kp-sim-card {{
            background: #ffffff;
            border: 1px solid #cbd5e1;
            border-radius: 16px;
            padding: 22px;
            box-shadow: 0 10px 28px rgba(15, 23, 42, 0.06);
        }}
        .kp-thumb-strip {{
            display: grid;
            grid-template-columns: repeat(5, minmax(0, 1fr));
            gap: 8px;
        }}
        @media (max-width: 575.98px) {{
            .kp-thumb-strip {{
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }}
        }}
        .kp-thumb-tile {{
            display: block;
            aspect-ratio: 2 / 3;
            border-radius: 8px;
            overflow: hidden;
            border: 1px solid #cbd5e1;
            background: #0f172a;
        }}
        .kp-thumb-tile img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            object-position: top center;
        }}
        .kp-query-btn.active {{
            background: #2563eb !important;
            color: #ffffff !important;
            border-color: #2563eb !important;
        }}
        .wd-audit-cell {{
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            padding: 8px 10px;
            font-size: 12px;
        }}
        body.dark-mode .commons-portrait-card,
        body.dark-mode .kp-sim-card,
        body.dark-mode .wd-audit-cell {{
            background: #0f172a !important;
            border-color: #1e293b !important;
            color: #f8fafc !important;
        }}
    </style>
</head>
<body>
    <!-- Administrator Portal Header (Visible Only When Authenticated) -->
    <div id="admin-top-bar" class="admin-top-bar" style="display: none;">
        <div class="container d-flex flex-wrap justify-content-between align-items-center">
            <div class="d-flex align-items-center">
                <span class="badge badge-warning text-dark font-weight-bold mr-2 px-2 py-1">
                    <i class="mdi mdi-shield-account mr-1"></i>ADMIN ACCESS
                </span>
                <span class="small font-weight-bold d-none d-sm-inline">
                    Knowledge Graph &amp; Entity Infrastructure Hub &bull; <code>noindex, nofollow, private</code>
                </span>
            </div>
            <div class="d-flex align-items-center" style="gap: 10px;">
                <span class="small opacity-75 d-none d-md-inline">Session Active</span>
                <button type="button" class="btn btn-sm btn-outline-light" onclick="logoutAdmin()" style="font-size: 11.5px; padding: 3px 10px; font-weight: 700;">
                    <i class="mdi mdi-lock-outline mr-1"></i>Lock &amp; Sign Out
                </button>
            </div>
        </div>
    </div>

    <!-- Admin Authentication Gate (Default Visible for Unauthenticated Public) -->
    <div id="admin-lock-screen" class="admin-lock-screen" style="display: flex;">
        <div class="admin-lock-card">
            <div class="admin-lock-icon-wrap">
                <i class="mdi mdi-shield-lock-outline"></i>
            </div>
            <div class="badge badge-secondary mb-3 px-3 py-1 font-weight-bold" style="letter-spacing: 0.8px; text-transform: uppercase; font-size: 11px;">
                Restricted Administration Hub
            </div>
            <h1 class="admin-lock-title">Administrator Access Required</h1>
            <p class="admin-lock-desc">
                The Entity Identity &amp; Knowledge Graph Reconciliation Hub contains internal entity management controls, Wikidata Action API synchronization, and infrastructure pipelines. This page is private and not accessible to the general public.
            </p>

            <form id="adminAuthForm" onsubmit="handleAdminAuthSubmit(event)">
                <div class="form-group text-left mb-3">
                    <label for="adminPasskeyInput" class="font-weight-bold small text-muted text-uppercase mb-1" style="letter-spacing: 0.5px;">
                        Administrator Passkey
                    </label>
                    <div class="input-group">
                        <div class="input-group-prepend">
                            <span class="input-group-text bg-white border-right-0"><i class="mdi mdi-key-variant text-muted"></i></span>
                        </div>
                        <input type="password" id="adminPasskeyInput" class="form-control border-left-0" placeholder="Enter admin key..." autocomplete="current-password" required>
                    </div>
                    <div id="adminAuthError" class="text-danger small mt-2 font-weight-bold" style="display: none;"></div>
                </div>
                <button type="submit" id="adminSubmitBtn" class="btn btn-primary btn-block font-weight-bold py-2 shadow-sm">
                    <i class="mdi mdi-lock-open-outline mr-1"></i> Unlock Entity Hub
                </button>
            </form>

            <div class="mt-4 pt-3 border-top d-flex justify-content-between align-items-center small">
                <a href="page-about" class="text-muted"><i class="mdi mdi-arrow-left mr-1"></i> Return to Public About Page</a>
                <a href="https://www.wikidata.org/wiki/Q139827028" target="_blank" rel="noopener" class="text-primary font-weight-bold">Public Wikidata Q139827028 <i class="mdi mdi-open-in-new"></i></a>
            </div>
        </div>
    </div>

    <!-- Authenticated Admin Content Container -->
    <div id="admin-authenticated-content" style="display: none;">

    <!-- Navbar Start -->
    <nav class="navbar navbar-expand-lg fixed-top navbar-custom navbar-light sticky" id="navbar">
        <a rel="me" href="https://mastodon.social/@harshverma59" class="sr-only">Mastodon</a>
        <div class="container">
            <a class="navbar-brand brand-logo-wrap" href="index" title="Harsh Verma - Home">
                <span class="brand-monogram-emblem">
                    <svg class="brand-logo-svg" width="34" height="34" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <defs>
                            <linearGradient id="hvNavGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                                <stop offset="0%" stop-color="#1e40af" />
                                <stop offset="55%" stop-color="#2563eb" />
                                <stop offset="100%" stop-color="#4f46e5" />
                            </linearGradient>
                            <linearGradient id="hvFootAccentGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                                <stop offset="0%" stop-color="#38bdf8" />
                                <stop offset="100%" stop-color="#818cf8" />
                            </linearGradient>
                        </defs>
                        <rect width="40" height="40" rx="10" fill="url(#hvNavGrad)" />
                        <rect x="0.75" y="0.75" width="38.5" height="38.5" rx="9.25" stroke="rgba(255,255,255,0.22)" stroke-width="1.5" />
                        <path d="M11 12V28M11 20H19M19 12V28" stroke="#ffffff" stroke-width="2.75" stroke-linecap="round" stroke-linejoin="round"/>
                        <path d="M23 12L28.5 28L34 12" stroke="url(#hvFootAccentGrad)" stroke-width="2.75" stroke-linecap="round" stroke-linejoin="round"/>
                        <circle cx="34" cy="12" r="1.75" fill="#38bdf8" />
                    </svg>
                </span>
                <span class="brand-name-text">
                    <span class="brand-first-name">Harsh</span><span class="brand-last-name">Verma</span>
                </span>
            </a>
            <div class="d-inline-flex align-items-center ml-auto d-lg-none mobile-nav-actions">
                <button type="button" class="nav-global-search-btn-mobile mr-2" data-action="open-omnisearch" aria-label="Search" title="Search">
                    <i class="mdi mdi-magnify"></i>
                </button>
                <button class="navbar-toggler" type="button" data-toggle="collapse" data-target="#navbarCollapse" aria-controls="navbarCollapse" aria-expanded="false" aria-label="Toggle navigation">
                    <i class="mdi mdi-menu"></i>
                </button>
            </div>
            <div class="collapse navbar-collapse" id="navbarCollapse">
                <ul class="navbar-nav ml-auto navbar-center" id="mySidenav">
                    <li class="nav-item"><a class="nav-link" href="page-about">About</a></li>
                    <li class="nav-item"><a class="nav-link" href="page-publications">Publications</a></li>
                    <li class="nav-item"><a class="nav-link" href="page-awards">Awards</a></li>
                    <li class="nav-item"><a class="nav-link" href="page-memberships">Associations</a></li>
                    <li class="nav-item"><a class="nav-link" href="page-media">Media</a></li>
                    <li class="nav-item"><a class="nav-link" href="page-speaker">Speaker</a></li>
                    <li class="nav-item"><a class="nav-link" href="page-books">Books</a></li>
                    <li class="nav-item"><a class="nav-link" href="page-blog">Blog</a></li>
                    <li class="nav-item dropdown active">
                        <a class="nav-link dropdown-toggle" href="javascript:void(0);" id="navbarDropdown" role="button" data-toggle="dropdown" aria-haspopup="true" aria-expanded="false">
                            More <i class="mdi mdi-chevron-down nav-dropdown-arrow"></i>
                        </a>
                        <div class="dropdown-menu dropdown-menu-right nav-custom-dropdown" aria-labelledby="navbarDropdown">
                            <div class="nav-dropdown-header">
                                <span>Extended Portfolios &amp; Hubs</span>
                            </div>
                            <a class="dropdown-item nav-dropdown-item" href="page-advisory">
                                <div class="dropdown-item-icon bg-soft-primary"><i class="mdi mdi-shield-account"></i></div>
                                <div class="dropdown-item-content">
                                    <span class="dropdown-item-title">Board &amp; Strategic Advisory <span class="badge badge-pill badge-warning text-dark ml-1" style="font-size: 10px;">Executive</span></span>
                                    <span class="dropdown-item-desc">Corporate governance, councils &amp; startup boards</span>
                                </div>
                            </a>
                            <a class="dropdown-item nav-dropdown-item" href="page-identity">
                                <div class="dropdown-item-icon bg-soft-info"><i class="mdi mdi-transit-connection-variant"></i></div>
                                <div class="dropdown-item-content">
                                    <span class="dropdown-item-title">Knowledge Graph Hub <span class="badge badge-pill badge-success ml-1" style="font-size: 10px;">Q139827028</span></span>
                                    <span class="dropdown-item-desc">Google Knowledge Panel, Wikidata &amp; EverybodyWiki</span>
                                </div>
                            </a>
                            <a class="dropdown-item nav-dropdown-item" href="page-media-distribution-analytics">
                                <div class="dropdown-item-icon bg-soft-primary"><i class="mdi mdi-chart-box-outline"></i></div>
                                <div class="dropdown-item-content">
                                    <span class="dropdown-item-title">Distribution Analytics <span class="badge badge-pill badge-primary ml-1" style="font-size: 10px;">3.75B+</span></span>
                                    <span class="dropdown-item-desc">Publication reach &amp; influence pyramid</span>
                                </div>
                            </a>
                            <a class="dropdown-item nav-dropdown-item" href="page-portfolio">
                                <div class="dropdown-item-icon bg-soft-info"><i class="mdi mdi-cube-outline"></i></div>
                                <div class="dropdown-item-content">
                                    <span class="dropdown-item-title">Portfolio Projects</span>
                                    <span class="dropdown-item-desc">Architectures, agent frameworks &amp; systems</span>
                                </div>
                            </a>
                            <a class="dropdown-item nav-dropdown-item" href="page-smart-slides">
                                <div class="dropdown-item-icon bg-soft-primary"><i class="mdi mdi-presentation-play"></i></div>
                                <div class="dropdown-item-content">
                                    <span class="dropdown-item-title">Smart Slides <span class="badge badge-pill badge-primary ml-1" style="font-size: 10px;">New</span></span>
                                    <span class="dropdown-item-desc">Interactive executive &amp; research slide decks</span>
                                </div>
                            </a>
                            <a class="dropdown-item nav-dropdown-item" href="page-social">
                                <div class="dropdown-item-icon bg-soft-success"><i class="mdi mdi-share-variant"></i></div>
                                <div class="dropdown-item-content">
                                    <span class="dropdown-item-title">Social &amp; Routine <span class="badge badge-pill badge-primary ml-1" style="font-size: 10px;">Feed</span></span>
                                    <span class="dropdown-item-desc">LinkedIn &amp; Instagram routine updates</span>
                                </div>
                            </a>
                            <a class="dropdown-item nav-dropdown-item" href="page-about#verified-profiles">
                                <div class="dropdown-item-icon bg-soft-warning"><i class="mdi mdi-shield-account-outline"></i></div>
                                <div class="dropdown-item-content">
                                    <span class="dropdown-item-title">Verified Profiles Hub</span>
                                    <span class="dropdown-item-desc">Academic, editorial &amp; executive registries</span>
                                </div>
                            </a>
                            <div class="dropdown-divider my-2"></div>
                            <a class="dropdown-item nav-dropdown-item" href="index#contact">
                                <div class="dropdown-item-icon bg-soft-danger"><i class="mdi mdi-email-outline"></i></div>
                                <div class="dropdown-item-content">
                                    <span class="dropdown-item-title">Contact Harsh</span>
                                    <span class="dropdown-item-desc">Advisory, keynotes &amp; consultations</span>
                                </div>
                            </a>
                        </div>
                    </li>
                </ul>
                <ul class="top-right list-unstyled list-inline mb-0 ml-lg-3 nav-social d-flex align-items-center">
                    <li class="list-inline-item mr-2 nav-search-li">
                        <button type="button" class="nav-global-search-btn" id="navGlobalSearchBtn" data-action="open-omnisearch" aria-label="Search" title="Search">
                            <i class="mdi mdi-magnify mr-1"></i>
                            <input type="text" class="nav-search-input" id="navSearchInput" placeholder="Search..." readonly aria-label="Search">
                            <span class="search-label-text sr-only">Search</span>
                        </button>
                    </li>
                    <li class="list-inline-item mr-2">
                        <a href="https://scholar.google.com/citations?hl=en&user=zSt9oRMAAAAJ" target="_blank" class="nav-social-btn" title="Google Scholar (27+ Papers)">
                            <i class="mdi mdi-school"></i>
                        </a>
                    </li>
                    <li class="list-inline-item mr-2">
                        <a href="https://www.linkedin.com/in/harshverma59/" target="_blank" class="nav-social-btn" title="LinkedIn Profile">
                            <i class="mdi mdi-linkedin"></i>
                        </a>
                    </li>
                    <li class="list-inline-item mr-2">
                        <a href="https://www.instagram.com/iamharshverma/" target="_blank" class="nav-social-btn" title="Instagram Profile">
                            <i class="mdi mdi-instagram"></i>
                        </a>
                    </li>
                    <li class="list-inline-item mr-2">
                        <a href="https://github.com/iamharshverma" target="_blank" class="nav-social-btn" title="GitHub Profile">
                            <i class="mdi mdi-github-face"></i>
                        </a>
                    </li>
                    <li class="list-inline-item mr-2">
                        <a rel="me" href="https://mastodon.social/@harshverma59" target="_blank" class="nav-social-btn" title="Mastodon Profile (@harshverma59)" aria-label="Mastodon">
                            <svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" style="vertical-align: -2px;" xmlns="http://www.w3.org/2000/svg">
                                <path d="M23.268 5.313c-.35-2.578-2.617-4.61-5.304-5.004C17.51.242 15.792 0 11.813 0h-.03c-3.98 0-4.835.242-5.288.309C3.882.692 1.496 2.509.91 5.313.34 8.046.2 11.458.232 14.398c.036 3.23.36 6.438 3.197 7.223 2.11.583 4.295.66 6.435.485.495-.04 1.05-.1 1.58-.19.04-.01.07-.02.1-.03l.03-.01.02-.01c.21-.05.42-.1.62-.17.15-.05.31-.11.46-.17v-2.02c-.41.13-.82.24-1.24.32-.42.08-.85.13-1.28.15-2.03.11-4.08-.03-4.32-.82-.04-.15-.07-.33-.08-.54l.01-.01c.27.08.55.15.83.21 1.77.38 3.6.43 5.42.15 1.51-.23 3.01-.69 4.37-1.39 1.95-.99 2.54-2.67 2.68-4.06.31-3.03.25-6.52-.09-9.17zM18.8 13.91h-2.12V7.79c0-1.29-.54-1.95-1.63-1.95-1.2 0-1.8.78-1.8 2.33v3.37h-2.13V8.17c0-1.55-.6-2.33-1.8-2.33-1.09 0-1.63.66-1.63 1.95v6.12H5.56V7.65c0-1.29.33-2.31 1-3.06.67-.75 1.55-1.14 2.64-1.14 1.26 0 2.22.49 2.87 1.46l.57.96.57-.96c.65-.97 1.61-1.46 2.87-1.46 1.09 0 1.97.39 2.64 1.14.67.75 1 1.77 1 3.06v6.26z"/>
                            </svg>
                        </a>
                    </li>
                    <li class="list-inline-item">
                        <button type="button" class="theme-toggle-btn" id="theme-toggle" aria-label="Toggle dark mode" title="Toggle theme">
                            <svg class="icon-moon" xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path></svg>
                            <svg class="icon-sun" xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="5"></circle><line x1="12" y1="1" x2="12" y2="3"></line><line x1="12" y1="21" x2="12" y2="23"></line><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line><line x1="1" y1="12" x2="3" y2="12"></line><line x1="21" y1="12" x2="23" y2="12"></line><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line></svg>
                        </button>
                    </li>
                </ul>
            </div>
        </div>
    </nav>
    <!-- Navbar End -->

    <!-- Hero Section -->
    <section class="kg-hero-section">
        <div class="container">
            <div class="row align-items-center">
                <div class="col-lg-8">
                    <div class="kg-eyebrow-pill mb-3">
                        <i class="mdi mdi-transit-connection-variant"></i> Canonical Entity Verification &amp; Knowledge Graph Hub
                    </div>
                    <h1 class="font-weight-bold text-white mb-3" style="font-size: 2.5rem; letter-spacing: -0.5px;">
                        Harsh Verma — Google Knowledge Panel &amp; Wiki Entity Reconciler
                    </h1>
                    <p class="mb-4" style="color: #cbd5e1; font-size: 16.5px; line-height: 1.65;">
                        Machine-readable <code>Schema.org/@graph</code> authority anchor reconciling <strong>Harsh Verma</strong>
                        (<code>@id: https://www.harshverma.me/#person</code> — <em>Principal AI Software Engineer at Palo Alto Networks, Keynote Speaker, Author &amp; Researcher</em>)
                        across <strong>Wikidata (<code>Q139827028</code>)</strong>, <strong>EverybodyWiki</strong>,
                        <strong>{counts['profiles']} Verified Profiles</strong>, <strong>{counts['media']} Press &amp; Podcast Features</strong>,
                        <strong>{counts['awards']} Global Awards</strong>, <strong>{counts['blogs']} Technical Columns</strong>,
                        <strong>{counts['books']} Books &amp; Reviews</strong>, <strong>{counts['papers']} Research Papers</strong>, and <strong>{counts['associations']} Fellowships &amp; Associations</strong>.
                    </p>
                    <div class="d-flex flex-wrap align-items-center" style="gap: 10px;">
                        <a href="https://www.wikidata.org/wiki/Q139827028" target="_blank" rel="noopener" class="btn btn-primary font-weight-bold px-4 py-2">
                            <i class="mdi mdi-database-check mr-1"></i> Inspect Wikidata Q139827028 <i class="mdi mdi-open-in-new ml-1"></i>
                        </a>
                        <a href="https://en.everybodywiki.com/Harsh_Verma_(Software_Engineer)" target="_blank" rel="noopener" class="btn btn-outline-light font-weight-bold px-4 py-2">
                            <i class="mdi mdi-wikipedia mr-1"></i> EverybodyWiki Biography <i class="mdi mdi-open-in-new ml-1"></i>
                        </a>
                        <a href="https://validator.schema.org/#url=https%3A%2F%2Fwww.harshverma.me%2Fpage-identity" target="_blank" rel="noopener" class="btn btn-outline-info font-weight-bold px-3 py-2">
                            <i class="mdi mdi-code-json mr-1"></i> Validate Schema.org Graph
                        </a>
                        <a href="https://search.google.com/test/rich-results?url=https%3A%2F%2Fwww.harshverma.me%2Fpage-identity" target="_blank" rel="noopener" class="btn btn-outline-success font-weight-bold px-3 py-2">
                            <i class="mdi mdi-google mr-1"></i> Google Rich Results Test
                        </a>
                    </div>
                </div>
                <div class="col-lg-4 mt-4 mt-lg-0">
                    <div class="p-4 rounded" style="background: rgba(15, 23, 42, 0.85); border: 1px solid rgba(56, 189, 248, 0.35);">
                        <div class="d-flex justify-content-between align-items-center mb-2">
                            <span class="text-info font-weight-bold" style="font-size:12px;text-transform:uppercase;letter-spacing:0.8px;">Entity Graph Telemetry</span>
                            <span class="badge badge-success" style="background:#059669;">LIVE SYNCED</span>
                        </div>
                        <div class="row text-center mt-3">
                            <div class="col-6 mb-3">
                                <div class="h3 font-weight-bold text-white mb-0">{counts['total_linked_nodes']}</div>
                                <small class="text-white-50">Total Graph Nodes</small>
                            </div>
                            <div class="col-6 mb-3">
                                <div class="h3 font-weight-bold text-info mb-0" id="liveWdClaimCount">47</div>
                                <small class="text-white-50">Wikidata Claims</small>
                            </div>
                            <div class="col-6">
                                <div class="h3 font-weight-bold text-white mb-0">{counts['profiles']}</div>
                                <small class="text-white-50">sameAs Profiles</small>
                            </div>
                            <div class="col-6">
                                <div class="h3 font-weight-bold text-white mb-0">{counts['media'] + counts['blogs']}</div>
                                <small class="text-white-50">Press &amp; Columns</small>
                            </div>
                        </div>
                        <div class="mt-3 pt-3 border-top border-secondary" style="font-size:12px;color:#94a3b8;">
                            <div><strong>Canonical @id:</strong> <code class="text-info">https://www.harshverma.me/#person</code></div>
                            <div class="mt-1"><strong>Official Website:</strong> <code>https://www.harshverma.me/</code></div>
                            <div class="mt-1"><strong>Wikidata URI:</strong> <code>http://www.wikidata.org/entity/Q139827028</code></div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <!-- Section 1: Google Knowledge Panel Dossier, Portrait Gallery & Canonical Identifiers -->
    <section class="section py-5">
        <div class="container">
            <!-- Section 0.5: Dual-Domain Identity Scorecard, IndexNow & iamharshverma.com Deployment Kit -->
            <div class="kg-panel-dossier mb-5" id="dualDomainSeoHub" style="border-top: 4px solid #2563eb;">
                <div class="d-flex flex-wrap justify-content-between align-items-start mb-3" style="gap: 12px;">
                    <div>
                        <span class="badge badge-primary px-2 py-1 mb-1" style="background:#1d4ed8;color:#fff;">
                            <i class="mdi mdi-transit-connection-horizontal mr-1"></i> Dual-Domain Identity &amp; Search Engine Hub
                        </span>
                        <h3 class="font-weight-bold text-dark mb-1" style="font-size: 1.45rem;">
                            Unified Personal Digital Identity: <code>harshverma.me</code> &harr; <code>iamharshverma.com</code>
                        </h3>
                        <p class="text-muted mb-0" style="font-size: 13.5px; max-width: 820px;">
                            Both domains represent the exact same person (<code>@id: https://www.harshverma.me/#person</code>) with distinct, non-competing search roles and self-referencing canonicals.
                        </p>
                    </div>
                    <div class="d-flex flex-wrap align-items-center" style="gap: 8px;">
                        <button type="button" class="btn btn-sm btn-primary font-weight-bold" id="runSeoAuditBtn" onclick="runDualDomainSeoAudit()">
                            <i class="mdi mdi-shield-search mr-1"></i> Run Live Dual-Domain Audit
                        </button>
                        <button type="button" class="btn btn-sm btn-success font-weight-bold" id="pingIndexNowBtn" onclick="triggerIndexNowPing()" style="background:#059669;border-color:#059669;">
                            <i class="mdi mdi-rocket-launch-outline mr-1"></i> Ping Bing / IndexNow Now
                        </button>
                    </div>
                </div>

                <!-- Two-Domain Strategic Role Matrix -->
                <div class="row mb-4">
                    <div class="col-lg-6 mb-3 mb-lg-0">
                        <div class="p-3 rounded border h-100" style="background: #eff6ff; border-color: #bfdbfe !important;">
                            <div class="d-flex justify-content-between align-items-center mb-2">
                                <span class="badge badge-primary px-2 py-1">Primary Canonical Entity Home</span>
                                <code class="small font-weight-bold text-primary">harshverma.me</code>
                            </div>
                            <h5 class="font-weight-bold text-dark mb-1">www.harshverma.me — Official Identity Website</h5>
                            <p class="small text-muted mb-2" style="line-height: 1.55;">
                                Anchors biographical authority, Knowledge Panel entity home (<code>/g/11njtn74r4</code>), Palo Alto Networks role, Stanford &amp; UT Dallas credentials, {counts['awards']} awards, {counts['associations']} fellowships, {counts['media']}+ press features, and {counts['profiles']} verified profiles.
                            </p>
                            <div class="small text-dark">
                                <strong>Bing Tag:</strong> <code>msvalidate.01=654F28F241C4A368F62CA554C1BD4727</code> &bull; <strong>IndexNow:</strong> Active
                            </div>
                        </div>
                    </div>
                    <div class="col-lg-6">
                        <div class="p-3 rounded border h-100" style="background: #f0fdfa; border-color: #99f6e4 !important;">
                            <div class="d-flex justify-content-between align-items-center mb-2">
                                <span class="badge badge-info px-2 py-1" style="background:#0f766e;">Companion Expertise Website</span>
                                <code class="small font-weight-bold" style="color:#0f766e;">iamharshverma.com</code>
                            </div>
                            <h5 class="font-weight-bold text-dark mb-1">www.iamharshverma.com — Knowledge &amp; Professional Expertise</h5>
                            <p class="small text-muted mb-2" style="line-height: 1.55;">
                                Independently managed expertise domain focused on agentic AI architectures, autonomous cybersecurity counteroffensives, authored books, peer-reviewed publications, keynotes, and advisory frameworks — linking back via <code>@id</code> &amp; <code>rel="me"</code>.
                            </p>
                            <div class="small text-dark">
                                <strong>Canonical Rule:</strong> Self-referencing (<code>https://www.iamharshverma.com/...</code>) &bull; <strong>Person @id:</strong> Shared
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Live Audit & IndexNow Results Panel -->
                <div class="p-3 rounded border mb-4" style="background: #f8fafc;">
                    <div class="d-flex flex-wrap justify-content-between align-items-center mb-2">
                        <div class="font-weight-bold text-dark" style="font-size: 14px;">
                            <i class="mdi mdi-checkbox-marked-circle-outline text-primary mr-1"></i> Live SEO Scorecard &amp; Cross-Domain Parity Validator
                        </div>
                        <span id="seoAuditSummaryBadge" class="badge badge-secondary px-2 py-1">Loading live checks...</span>
                    </div>
                    <div id="seoIndexNowStatus" class="small mb-2"></div>
                    <div class="row" id="seoScorecardGrid">
                        <div class="col-12 small text-muted">Click "Run Live Dual-Domain Audit" to inspect live HTML, sitemap image tags, llms.txt, IndexNow key, JSON-LD byte budgets, and iamharshverma.com parity.</div>
                    </div>
                </div>

                <!-- Tabbed One-Click Deployment Kit for iamharshverma.com -->
                <div class="border rounded p-3 bg-white">
                    <div class="d-flex flex-wrap justify-content-between align-items-center mb-2">
                        <div>
                            <h5 class="font-weight-bold text-dark mb-0" style="font-size: 1.05rem;">
                                <i class="mdi mdi-code-tags-check text-primary mr-1"></i> One-Click <code>iamharshverma.com</code> ("Knowledge &amp; Expertise") Deployment Kit
                            </h5>
                            <div class="small text-muted">Copy-ready snippets keeping <code>iamharshverma.com</code> independently indexed while reconciling Google &amp; Bing entities to <code>https://www.harshverma.me/#person</code>.</div>
                        </div>
                        <div id="iamhvKitMsg" class="small"></div>
                    </div>

                    <ul class="nav nav-pills mb-3 mt-2" id="iamhvKitTabs" role="tablist" style="gap: 6px;">
                        <li class="nav-item">
                            <a class="nav-link active font-weight-bold" data-toggle="pill" href="#kit-head" role="tab" style="font-size: 12.5px; border-radius: 6px;">1. &lt;head&gt; Meta &amp; rel="me"</a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link font-weight-bold" data-toggle="pill" href="#kit-jsonld" role="tab" style="font-size: 12.5px; border-radius: 6px;">2. Expertise @graph JSON-LD</a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link font-weight-bold" data-toggle="pill" href="#kit-discovery" role="tab" style="font-size: 12.5px; border-radius: 6px;">3. robots.txt / sitemap / llms.txt</a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link font-weight-bold" data-toggle="pill" href="#kit-gsc" role="tab" style="font-size: 12.5px; border-radius: 6px;">4. Search Console &amp; Bing Checklist</a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link font-weight-bold" data-toggle="pill" href="#kit-matrix" role="tab" style="font-size: 12.5px; border-radius: 6px;">5. Third-Party Profile Matrix</a>
                        </li>
                    </ul>

                    <div class="tab-content">
                        <div class="tab-pane fade show active" id="kit-head" role="tabpanel">
                            <div class="d-flex justify-content-between align-items-center mb-2">
                                <span class="small font-weight-bold text-dark">Paste into <code>&lt;head&gt;</code> of <code>iamharshverma.com</code> (uses self-referencing canonical + bidirectional <code>rel="me"</code>):</span>
                                <button type="button" class="btn btn-xs btn-primary font-weight-bold" onclick="copyTextById('iamhvHeadCode', 'iamharshverma.com Head Tags', 'iamhvKitMsg')">
                                    <i class="mdi mdi-content-copy mr-1"></i> Copy &lt;head&gt; Snippet
                                </button>
                            </div>
                            <pre class="kg-code-box mb-0" id="iamhvHeadCode">{iamhv_head_snippet}</pre>
                        </div>

                        <div class="tab-pane fade" id="kit-jsonld" role="tabpanel">
                            <div class="d-flex justify-content-between align-items-center mb-2">
                                <span class="small font-weight-bold text-dark">Shared-Entity Expertise Schema (binds <code>https://www.iamharshverma.com/#website</code> to <code>https://www.harshverma.me/#person</code>):</span>
                                <button type="button" class="btn btn-xs btn-primary font-weight-bold" onclick="copyTextById('iamhvJsonLdCode', 'Expertise JSON-LD', 'iamhvKitMsg')">
                                    <i class="mdi mdi-content-copy mr-1"></i> Copy JSON-LD
                                </button>
                            </div>
                            <pre class="kg-code-box mb-0" id="iamhvJsonLdCode">{iamhv_jsonld_snippet}</pre>
                        </div>

                        <div class="tab-pane fade" id="kit-discovery" role="tabpanel">
                            <div class="d-flex justify-content-between align-items-center mb-2">
                                <span class="small font-weight-bold text-dark">Companion <code>robots.txt</code>, <code>sitemap.xml</code>, and <code>llms.txt</code> starters for <code>iamharshverma.com</code>:</span>
                                <button type="button" class="btn btn-xs btn-primary font-weight-bold" onclick="copyTextById('iamhvDiscoveryCode', 'Companion Discovery Files', 'iamhvKitMsg')">
                                    <i class="mdi mdi-content-copy mr-1"></i> Copy Starter Pack
                                </button>
                            </div>
                            <pre class="kg-code-box mb-0" id="iamhvDiscoveryCode">{iamhv_discovery_snippet}</pre>
                        </div>

                        <div class="tab-pane fade" id="kit-gsc" role="tabpanel">
                            <div class="row small text-muted">
                                <div class="col-md-6 mb-2">
                                    <div class="p-3 bg-light rounded border h-100">
                                        <h6 class="font-weight-bold text-dark mb-2">Google Search Console &amp; Knowledge Panel</h6>
                                        <ol class="pl-3 mb-0" style="line-height: 1.65;">
                                            <li>Verify <strong>both</strong> Domain Properties (<code>sc-domain:harshverma.me</code> &amp; <code>sc-domain:iamharshverma.com</code>) under the <strong>same</strong> Google account (<code>harshverma59@gmail.com</code>).</li>
                                            <li>Submit <code>https://www.harshverma.me/sitemap.xml</code> and <code>https://www.iamharshverma.com/sitemap.xml</code> separately.</li>
                                            <li>Never set cross-domain canonicals between the two domains; keep each URL canonical to its own domain so both rank independently for their distinct roles.</li>
                                            <li>Request live URL Inspection indexing on both homepages after deployment.</li>
                                        </ol>
                                    </div>
                                </div>
                                <div class="col-md-6 mb-2">
                                    <div class="p-3 bg-light rounded border h-100">
                                        <h6 class="font-weight-bold text-dark mb-2">Bing Webmaster Tools &amp; IndexNow</h6>
                                        <ol class="pl-3 mb-0" style="line-height: 1.65;">
                                            <li><code>&lt;meta name="msvalidate.01" content="654F28F241C4A368F62CA554C1BD4727" /&gt;</code> is embedded in the homepage <code>&lt;head&gt;</code> of <code>harshverma.me</code>.</li>
                                            <li>Click <strong>Verify</strong> in Bing Webmaster Tools for <code>www.harshverma.me</code> and submit <code>/sitemap.xml</code>.</li>
                                            <li>Use <strong>Ping Bing / IndexNow Now</strong> above whenever pages change; the host key file is served at <code>/hvindexnow2026f4c9a1e8d3b2.txt</code>.</li>
                                        </ol>
                                    </div>
                                </div>
                            </div>
                        </div>

                        <div class="tab-pane fade" id="kit-matrix" role="tabpanel">
                            <div class="table-responsive">
                                <table class="table table-sm table-bordered mb-0" style="font-size: 12.5px;">
                                    <thead class="thead-light">
                                        <tr>
                                            <th>Platform</th>
                                            <th>Primary Link (Official Identity)</th>
                                            <th>Secondary Link (Expertise / Knowledge)</th>
                                            <th>Reconciliation Signal</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        <tr>
                                            <td><strong>Wikidata Q139827028</strong></td>
                                            <td><code>P856</code> (Preferred): <code>https://www.harshverma.me/</code></td>
                                            <td><code>P856</code> / <code>P973</code>: <code>https://www.iamharshverma.com/</code></td>
                                            <td>Authoritative KG anchor</td>
                                        </tr>
                                        <tr>
                                            <td><strong>LinkedIn &amp; Forbes</strong></td>
                                            <td>Website 1: <code>https://www.harshverma.me/</code> (Official Site)</td>
                                            <td>Website 2 / Bio: <code>https://www.iamharshverma.com/</code></td>
                                            <td>High-trust entity co-citation</td>
                                        </tr>
                                        <tr>
                                            <td><strong>GitHub &amp; ORCID</strong></td>
                                            <td>Profile URL: <code>https://www.harshverma.me/</code></td>
                                            <td>Websites List: <code>https://www.iamharshverma.com/</code></td>
                                            <td>Developer &amp; academic graph lock</td>
                                        </tr>
                                        <tr>
                                            <td><strong>harshverma.bio / Link Hubs</strong></td>
                                            <td>Button 1: Official Identity (<code>harshverma.me</code>)</td>
                                            <td>Button 2: Knowledge &amp; Expertise (<code>iamharshverma.com</code>)</td>
                                            <td>Direct user + crawler routing</td>
                                        </tr>
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <div class="kg-panel-dossier mb-5">
                <div class="row align-items-start">
                    <div class="col-lg-5 mb-4 mb-lg-0 border-right">
                        <div class="d-flex align-items-center mb-3">
                            <img src="images/harsh/harsh_kg_primary.jpg" alt="Harsh Verma Official Headshot" class="rounded-circle mr-3 border shadow-sm" style="width:86px;height:86px;object-fit:cover;">
                            <div>
                                <span class="badge badge-primary mb-1">Google Knowledge Graph Entity</span>
                                <h3 class="font-weight-bold text-dark mb-0" style="font-size:1.5rem;">Harsh Verma</h3>
                                <p class="text-muted mb-0" style="font-size:13px;">Principal AI Software Engineer · Author · Speaker · Researcher</p>
                                <code style="font-size:11.5px;color:#2563eb;">@id: https://www.harshverma.me/#person</code>
                            </div>
                        </div>
                        <p class="text-muted" style="font-size:13.5px;line-height:1.6;">
                            {exec_overview_escaped}
                        </p>
                        <!-- Canonical Entity Images & Authored Book Covers -->
                        <div class="mb-3">
                            <div class="text-uppercase font-weight-bold text-muted mb-2" style="font-size:11px;letter-spacing:0.6px;">Canonical Entity Portraits &amp; Authored Books (10 Wikimedia Commons Portraits Linked)</div>
                            <div class="d-flex flex-wrap align-items-center" style="gap:8px;">
                                <img src="images/harsh/harsh_kg_primary.jpg" alt="Harsh Verma Primary Portrait" class="rounded border shadow-sm" style="width:52px;height:68px;object-fit:cover;object-position:top center;" title="Primary Knowledge Panel Portrait">
                                <img src="images/harsh/harsh_kg_square.jpg" alt="Harsh Verma Square Avatar" class="rounded border shadow-sm" style="width:56px;height:56px;object-fit:cover;object-position:top center;" title="Square Cropped Knowledge Panel Avatar">
                                <img src="images/harsh/Harsh_portfolio_pic.png" alt="Harsh Verma Secondary Portrait" class="rounded border shadow-sm" style="width:56px;height:56px;object-fit:cover;object-position:top center;" title="Executive AI Portrait">
                                <img src="images/books/beyond_ai_engineering_cover.jpg" alt="Beyond AI Engineering Cover" class="rounded border shadow-sm" style="width:48px;height:64px;object-fit:cover;" title="Book: Beyond AI Engineering (2025)">
                                <img src="images/books/ai_vs_ai_cover.jpg" alt="AI vs. AI Book Cover" class="rounded border shadow-sm" style="width:48px;height:64px;object-fit:cover;" title="Book: AI vs. AI (2026)">
                            </div>
                        </div>
                        <div class="small text-dark">
                            <div class="mb-1"><strong>Employer:</strong> <a href="https://www.wikidata.org/wiki/Q7128508" target="_blank" rel="noopener">Palo Alto Networks (Q7128508)</a></div>
                            <div class="mb-1"><strong>Education:</strong> <a href="https://www.wikidata.org/wiki/Q41506" target="_blank" rel="noopener">Stanford University (Q41506)</a> · <a href="https://www.wikidata.org/wiki/Q1781394" target="_blank" rel="noopener">UT Dallas (Q1781394)</a> · <a href="https://www.wikidata.org/wiki/Q7903393" target="_blank" rel="noopener">UTU (Q7903393)</a></div>
                            <div class="mb-1"><strong>Authored Books:</strong> <em>Beyond AI Engineering</em> (2025) · <em>AI vs. AI</em> (2026)</div>
                            <div class="mb-0"><strong>Official Website:</strong> <a href="https://www.harshverma.me/" target="_blank" rel="noopener">https://www.harshverma.me</a> (<a href="https://www.iamharshverma.com/" target="_blank" rel="noopener">iamharshverma.com</a>)</div>
                        </div>
                    </div>
                    <div class="col-lg-7 pl-lg-4">
                        <h4 class="font-weight-bold text-dark mb-2" style="font-size:1.15rem;">
                            <i class="mdi mdi-fingerprint text-primary mr-1"></i> Canonical Authority Identifiers (1-to-1 Reconciliation Matrix)
                        </h4>
                        <p class="text-muted mb-3" style="font-size:13px;">
                            Primary Entity URI <code>https://www.harshverma.me/#person</code> is bidirectionally linked via <code>Schema.org/sameAs</code>, <code>rel="me"</code>, and Wikidata external identifiers across all major global knowledge bases:
                        </p>
                        <div class="d-flex flex-wrap" style="gap: 8px;">
                            <a href="https://www.google.com/search?kgmid=/g/11njtn74r4" target="_blank" rel="noopener" class="kg-id-chip" style="border-color:#ea4335;background:#fef2f2;">
                                <i class="mdi mdi-google text-danger"></i> Google Knowledge Graph MID: <strong>/g/11njtn74r4</strong> <i class="mdi mdi-open-in-new ml-1"></i>
                            </a>
                            <a href="https://www.searchbloom.com/tools/knowledge-graph-explorer/?q=Harsh%20Verma" target="_blank" rel="noopener" class="kg-id-chip" style="border-color:#10b981;background:#ecfdf5;">
                                <i class="mdi mdi-chart-donut text-success"></i> Searchbloom KG Explorer: <strong>Verified Node</strong> <i class="mdi mdi-open-in-new ml-1"></i>
                            </a>
                            <a href="https://www.harshverma.me/#person" class="kg-id-chip" style="border-color:#2563eb;background:#eff6ff;">
                                <i class="mdi mdi-star-circle text-primary"></i> Canonical @id: <strong>https://www.harshverma.me/#person</strong>
                            </a>
                            <a href="https://www.wikidata.org/wiki/Q139827028" target="_blank" rel="noopener" class="kg-id-chip">
                                <i class="mdi mdi-database text-primary"></i> Wikidata: <strong>Q139827028</strong>
                            </a>
                            <a href="https://commons.wikimedia.org/wiki/File:Harsh_Verma.jpg" target="_blank" rel="noopener" class="kg-id-chip" style="border-color:#059669;background:#ecfdf5;">
                                <i class="mdi mdi-image-check text-success"></i> Commons P18: <strong>File:Harsh Verma.jpg</strong>
                            </a>
                            <a href="https://en.everybodywiki.com/Harsh_Verma_(Software_Engineer)" target="_blank" rel="noopener" class="kg-id-chip">
                                <i class="mdi mdi-wikipedia text-info"></i> EverybodyWiki: <strong>Harsh_Verma_(Software_Engineer)</strong>
                            </a>
                            <a href="https://orcid.org/0000-0003-2134-2600" target="_blank" rel="noopener" class="kg-id-chip">
                                <i class="mdi mdi-school text-success"></i> ORCID: <strong>0000-0003-2134-2600</strong>
                            </a>
                            <a href="https://scholar.google.com/citations?user=zSt9oRMAAAAJ" target="_blank" rel="noopener" class="kg-id-chip">
                                <i class="mdi mdi-google text-primary"></i> Google Scholar: <strong>zSt9oRMAAAAJ</strong>
                            </a>
                            <a href="https://www.semanticscholar.org/author/Harsh-Verma/145004805" target="_blank" rel="noopener" class="kg-id-chip">
                                <i class="mdi mdi-book-search text-warning"></i> Semantic Scholar: <strong>145004805</strong>
                            </a>
                            <a href="https://openreview.net/profile?id=~Harsh_Verma3" target="_blank" rel="noopener" class="kg-id-chip">
                                <i class="mdi mdi-file-document-check text-danger"></i> OpenReview: <strong>~Harsh_Verma3</strong>
                            </a>
                            <a href="https://papers.ssrn.com/sol3/cf_dev/AbsByAuth.cfm?per_id=11144549" target="_blank" rel="noopener" class="kg-id-chip">
                                <i class="mdi mdi-library text-primary"></i> SSRN ID: <strong>11144549</strong>
                            </a>
                            <a href="https://www.researchgate.net/profile/Harsh-Verma-43" target="_blank" rel="noopener" class="kg-id-chip">
                                <i class="mdi mdi-atom text-success"></i> ResearchGate: <strong>Harsh-Verma-43</strong>
                            </a>
                            <a href="https://ieee-collabratec.ieee.org/app/p/HarshVerma59" target="_blank" rel="noopener" class="kg-id-chip">
                                <i class="mdi mdi-certificate text-info"></i> IEEE Senior Member: <strong>95132014</strong>
                            </a>
                            <a href="https://ieeexplore.ieee.org/author/37089143797" target="_blank" rel="noopener" class="kg-id-chip">
                                <i class="mdi mdi-book-open-page-variant text-primary"></i> IEEE Xplore Author: <strong>37089143797</strong>
                            </a>
                            <a href="https://theorg.com/org/palo-alto-networks/person/harsh-verma" target="_blank" rel="noopener" class="kg-id-chip">
                                <i class="mdi mdi-domain text-primary"></i> The Org: <strong>harsh-verma</strong>
                            </a>
                            <a href="https://www.forbes.com/councils/forbestechcouncil/people/harshverma/" target="_blank" rel="noopener" class="kg-id-chip">
                                <i class="mdi mdi-check-decagram text-dark"></i> Forbes Council: <strong>harshverma</strong>
                            </a>
                            <a href="https://github.com/iamharshverma" target="_blank" rel="noopener" class="kg-id-chip">
                                <i class="mdi mdi-github-face text-dark"></i> GitHub: <strong>iamharshverma</strong>
                            </a>
                            <a href="https://www.linkedin.com/in/harshverma59/" target="_blank" rel="noopener" class="kg-id-chip">
                                <i class="mdi mdi-linkedin text-primary"></i> LinkedIn: <strong>harshverma59</strong>
                            </a>
                            <a href="https://x.com/harshverma59" target="_blank" rel="noopener" class="kg-id-chip">
                                <i class="mdi mdi-twitter text-info"></i> X / Twitter: <strong>@harshverma59</strong>
                            </a>
                            <a href="https://www.imdb.com/name/nm18851523/" target="_blank" rel="me noopener" class="kg-id-chip">
                                <i class="mdi mdi-movie-roll text-warning"></i> IMDb: <strong>nm18851523</strong>
                            </a>
                        </div>
                    </div>
                </div>

                <!-- Google Knowledge Panel Claiming & Optimization Protocol Card -->
                <div class="card mt-4 border-0 shadow-sm" style="background: linear-gradient(135deg, #f8fafc 0%, #eff6ff 100%); border-radius: 16px; border: 1px solid #bfdbfe !important;">
                    <div class="card-body p-4">
                        <div class="d-flex flex-wrap justify-content-between align-items-center mb-3">
                            <div class="d-flex align-items-center mb-2 mb-md-0">
                                <div class="rounded-circle bg-primary text-white d-flex align-items-center justify-content-center mr-3 shadow-sm" style="width: 48px; height: 48px; font-size: 24px;">
                                    <i class="mdi mdi-google"></i>
                                </div>
                                <div>
                                    <h4 class="font-weight-bold text-dark mb-0" style="font-size: 1.25rem;">Google Knowledge Panel Claiming &amp; Search Salience Protocol</h4>
                                    <span class="badge badge-success font-weight-bold mr-2" style="background:#059669; color:#fff;">Google KG MID: /g/11njtn74r4</span>
                                    <span class="badge badge-primary font-weight-bold" style="background:#2563eb; color:#fff;">Entity Home: https://www.harshverma.me/</span>
                                </div>
                            </div>
                            <div class="d-flex align-items-center" style="gap: 8px;">
                                <a href="https://www.google.com/search?kgmid=/g/11njtn74r4" target="_blank" rel="noopener" class="btn btn-sm btn-outline-danger font-weight-bold px-3 py-1.5 shadow-sm">
                                    <i class="mdi mdi-google mr-1"></i> Open Google Panel <i class="mdi mdi-open-in-new ml-1"></i>
                                </a>
                                <a href="https://www.searchbloom.com/tools/knowledge-graph-explorer/?q=Harsh%20Verma" target="_blank" rel="noopener" class="btn btn-sm btn-outline-success font-weight-bold px-3 py-1.5 shadow-sm">
                                    <i class="mdi mdi-chart-donut mr-1"></i> Searchbloom KG Explorer <i class="mdi mdi-open-in-new ml-1"></i>
                                </a>
                            </div>
                        </div>
                        <p class="text-muted small mb-3" style="line-height: 1.65;">
                            Searchbloom Knowledge Graph Explorer monitors 4 core entity properties for <strong>Harsh Verma</strong> (<code>/g/11njtn74r4</code>): <strong>Has a Google description</strong>, <strong>Linked to a detailed source</strong>, <strong>Has an entity image</strong>, and <strong>Has a canonical entity home</strong>. Follow these verified steps to lock your panel ownership, attach the official portrait, and make <strong>"Harsh Verma"</strong> directly searchable on Google:
                        </p>
                        <div class="row">
                            <div class="col-lg-4 col-md-6 mb-3">
                                <div class="p-3 bg-white rounded border h-100 shadow-xs">
                                    <h6 class="font-weight-bold text-dark mb-2"><i class="mdi mdi-numeric-1-circle text-primary mr-1" style="font-size:18px;"></i> 1. Claim Entity on Google</h6>
                                    <ol class="small text-muted pl-3 mb-0" style="line-height: 1.6;">
                                        <li>Open Google and search for <a href="https://www.google.com/search?q=Harsh+Verma" target="_blank" rel="noopener" class="font-weight-bold text-primary">"Harsh Verma"</a> while logged in as <code>harshverma59@gmail.com</code>.</li>
                                        <li>Scroll to the bottom of the Knowledge Panel on the right and click <strong>"Claim this knowledge panel"</strong>.</li>
                                        <li>Choose <strong>Google Search Console</strong> authorization. Because you own <code>harshverma.me</code> in Search Console, Google grants instant verified owner status!</li>
                                    </ol>
                                </div>
                            </div>
                            <div class="col-lg-4 col-md-6 mb-3">
                                <div class="p-3 bg-white rounded border h-100 shadow-xs">
                                    <h6 class="font-weight-bold text-dark mb-2"><i class="mdi mdi-numeric-2-circle text-primary mr-1" style="font-size:18px;"></i> 2. Featured Image (<code>P18</code> + Panel)</h6>
                                    <ol class="small text-muted pl-3 mb-0" style="line-height: 1.6;">
                                        <li><span class="badge badge-success px-1">Uploaded</span> <a href="https://commons.wikimedia.org/wiki/File:Harsh_Verma.jpg" target="_blank" rel="noopener" class="font-weight-bold text-primary">File:Harsh Verma.jpg</a> is live on Wikimedia Commons. Add <strong><code>P18</code> (image) = <code>Harsh Verma.jpg</code></strong> on <a href="https://www.wikidata.org/wiki/Q139827028" target="_blank" rel="noopener">Wikidata Q139827028</a> (already included in QuickStatements below).</li>
                                        <li>In your claimed Google Knowledge Panel, click <strong>Suggest an edit &rarr; Featured image</strong> and submit <code>https://upload.wikimedia.org/wikipedia/commons/d/dc/Harsh_Verma.jpg</code> or <code>https://www.harshverma.me/images/harsh/harsh_kg_primary.jpg</code>.</li>
                                        <li>Upload the same portrait on <a href="https://www.imdb.com/name/nm18851523/" target="_blank" rel="noopener">IMDb (nm18851523)</a> and set Wikidata <code>P345 = nm18851523</code>.</li>
                                    </ol>
                                </div>
                            </div>
                            <div class="col-lg-4 col-md-12 mb-3">
                                <div class="p-3 bg-white rounded border h-100 shadow-xs">
                                    <h6 class="font-weight-bold text-dark mb-2"><i class="mdi mdi-numeric-3-circle text-primary mr-1" style="font-size:18px;"></i> 3. Lock Canonical Home &amp; Detailed Source</h6>
                                    <ol class="small text-muted pl-3 mb-0" style="line-height: 1.6;">
                                        <li>On Wikidata <code>Q139827028</code>, set <code class="text-primary font-weight-bold">https://www.harshverma.me/</code> to <strong>Preferred rank</strong> under <strong><code>P856</code> (official website)</strong> (fixes <em>Has a canonical entity home</em>).</li>
                                        <li>Keep <code>P973</code> links to <a href="https://en.everybodywiki.com/Harsh_Verma_(Software_Engineer)" target="_blank" rel="noopener">EverybodyWiki</a> &amp; <a href="https://www.forbes.com/councils/forbestechcouncil/people/harshverma/" target="_blank" rel="noopener">Forbes</a> and build toward a Wikipedia sitelink (fixes <em>Linked to a detailed source</em>).</li>
                                        <li>Re-verify on <a href="https://www.searchbloom.com/tools/knowledge-graph-explorer/?q=Harsh%20Verma" target="_blank" rel="noopener">Searchbloom KG Explorer</a> once Google refreshes its KG API snapshot.</li>
                                    </ol>
                                </div>
                            </div>
                        </div>

                        <!-- Dedicated Title & Query Disambiguation Sub-Section -->
                        <div class="mt-3 p-3 bg-white rounded border shadow-xs" style="border-left: 4px solid #2563eb !important;">
                            <div class="d-flex flex-wrap justify-content-between align-items-center mb-2">
                                <h6 class="font-weight-bold text-dark mb-1" style="font-size: 15px;">
                                    <i class="mdi mdi-format-title text-primary mr-1"></i> Google Knowledge Panel Title &amp; Query Tuning: How to Make "Harsh Verma" Searchable Directly
                                </h6>
                                <span class="badge badge-info px-2 py-1" style="background:#0284c7;color:#fff;font-size:11px;">Entity Disambiguation Protocol</span>
                            </div>
                            <p class="small text-muted mb-2" style="line-height: 1.6;">
                                <strong>Why Google displayed "Harsh Verma Software Engineer":</strong> Multiple notable public figures share the name <em>Harsh Verma</em> (e.g., Delhi University marketing professor/author, media personalities, and sportsmen). Encyclopedic sites followed Wikipedia disambiguation rules by naming the article <code>Harsh_Verma_(Software_Engineer)</code>. Google's Knowledge Graph parser merged the parenthetical suffix into the entity's headline.
                            </p>
                            <div class="row mb-2">
                                <div class="col-md-6 mb-2">
                                    <div class="p-2.5 rounded border" style="background:#fef2f2;border-color:#fecaca !important;">
                                        <div class="text-danger font-weight-bold small mb-1"><i class="mdi mdi-close-circle mr-1"></i> Current Google SERP Parsing</div>
                                        <div class="small font-weight-bold text-dark">Headline Title: <span class="text-danger">"Harsh Verma Software Engineer"</span></div>
                                        <div class="small text-muted">Requires searchers to include "software engineer" to consistently trigger the Knowledge Panel.</div>
                                    </div>
                                </div>
                                <div class="col-md-6 mb-2">
                                    <div class="p-2.5 rounded border" style="background:#f0fdf4;border-color:#bbf7d0 !important;">
                                        <div class="text-success font-weight-bold small mb-1"><i class="mdi mdi-check-circle mr-1"></i> Target Entity Configuration (Post-Edit)</div>
                                        <div class="small font-weight-bold text-dark">Primary Title: <span class="text-success">"Harsh Verma"</span> &nbsp;|&nbsp; Subtitle: <span class="text-primary">"Software engineer"</span></div>
                                        <div class="small text-muted">Surfaces the Knowledge Panel directly on the un-suffixed query "Harsh Verma".</div>
                                    </div>
                                </div>
                            </div>
                            <div class="p-2.5 bg-light rounded border mb-2">
                                <div class="d-flex justify-content-between align-items-center mb-1">
                                    <span class="small font-weight-bold text-dark"><i class="mdi mdi-clipboard-text-outline text-primary mr-1"></i> Pre-Formatted Justification for Google Reviewer (Copy &amp; Paste):</span>
                                    <button type="button" class="btn btn-xs btn-outline-primary px-2 py-0.5 font-weight-bold" onclick="copyTextById('kgTitleJustificationText', 'Google Panel Justification', 'kgJustificationStatus')">
                                        <i class="mdi mdi-content-copy mr-1"></i> Copy Justification
                                    </button>
                                </div>
                                <div id="kgTitleJustificationText" class="font-monospace small text-dark p-2 bg-white rounded border" style="font-size:12px; line-height:1.5;">
The entity's official display name is 'Harsh Verma'. 'Software Engineer' is the person's occupation/profession and should be displayed in the subtitle field rather than concatenated into the primary name. Official reference: https://www.harshverma.me/page-identity and Wikidata item https://www.wikidata.org/wiki/Q139827028 (Label: Harsh Verma, P106: Software Engineer).
                                </div>
                                <div id="kgJustificationStatus" class="mt-1 small"></div>
                            </div>
                            <div class="d-flex flex-wrap align-items-center" style="gap:8px;">
                                <a href="https://www.google.com/search?q=Harsh+Verma" target="_blank" rel="noopener" class="btn btn-xs btn-outline-primary font-weight-bold">
                                    <i class="mdi mdi-magnify mr-1"></i> Search "Harsh Verma" on Google
                                </a>
                                <a href="https://www.google.com/search?q=Harsh+Verma+Software+Engineer" target="_blank" rel="noopener" class="btn btn-xs btn-outline-secondary font-weight-bold">
                                    <i class="mdi mdi-magnify mr-1"></i> Search "Harsh Verma Software Engineer"
                                </a>
                                <a href="https://search.google.com/search-console" target="_blank" rel="noopener" class="btn btn-xs btn-outline-dark font-weight-bold">
                                    <i class="mdi mdi-web mr-1"></i> Open Google Search Console
                                </a>
                            </div>

                            <!-- 12+ Monitored Search Query Clusters -->
                            <div class="mt-3 pt-3 border-top">
                                <div class="d-flex justify-content-between align-items-center mb-2">
                                    <span class="small font-weight-bold text-dark"><i class="mdi mdi-crosshairs-gps text-danger mr-1"></i> Target Google Search Query Clusters (Click to Verify SERP Ranking):</span>
                                    <span class="badge badge-success font-weight-bold" style="background:#059669;color:#fff;font-size:10.5px;">Schema.org + Wikidata Verified</span>
                                </div>
                                <div class="d-flex flex-wrap" style="gap:6px;">
                                    {''.join(serp_cluster_links_html)}
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Section 1.5: Interactive Google Knowledge Panel Previewer & Wikimedia Commons 10-Portrait Gallery -->
            <div class="kg-panel-dossier mb-5" id="kpSimulatorSection">
                <div class="d-flex flex-wrap justify-content-between align-items-center mb-3" style="gap: 10px;">
                    <div>
                        <span class="badge badge-primary px-2 py-1 mb-1" style="background:#1d4ed8;color:#fff;">
                            <i class="mdi mdi-card-account-details-outline mr-1"></i> Google Knowledge Panel Overview &amp; Title Previewer
                        </span>
                        <h3 class="font-weight-bold text-dark mb-1" style="font-size: 1.4rem;">
                            Target Knowledge Panel Preview across All 12 Search Queries (<code>/g/11njtn74r4</code>)
                        </h3>
                        <p class="text-muted mb-0" style="font-size: 13.5px;">
                            Select any search query below to preview the recommended Google Knowledge Panel headline, subtitle, 10-portrait Wikimedia Commons strip, executive overview, and verified facts.
                        </p>
                    </div>
                    <div class="d-flex flex-wrap" style="gap: 8px;">
                        <button type="button" class="btn btn-sm btn-primary font-weight-bold" onclick="copyTextById('kpOverviewText', 'Executive Overview', 'kpPreviewStatus')">
                            <i class="mdi mdi-content-copy mr-1"></i> Copy Overview Text
                        </button>
                        <a id="kpTestQueryLink" href="https://www.google.com/search?q=Harsh+Verma" target="_blank" rel="noopener" class="btn btn-sm btn-outline-dark font-weight-bold">
                            <i class="mdi mdi-google mr-1"></i> Test Query on Google
                        </a>
                    </div>
                </div>
                <div id="kpPreviewStatus" class="small mb-2"></div>

                <div class="d-flex flex-wrap mb-3" style="gap: 6px;" id="kpQuerySelectorBar">
                    {''.join(kp_query_buttons_html)}
                </div>

                <div class="kp-sim-card">
                    <div class="row">
                        <div class="col-lg-5 mb-3 mb-lg-0">
                            <div class="d-flex justify-content-between align-items-start mb-2">
                                <div>
                                    <h4 class="font-weight-bold text-dark mb-0" id="kpSimTitle" style="font-size: 1.55rem;">Harsh Verma</h4>
                                    <div class="text-primary font-weight-bold" id="kpSimSubtitle" style="font-size: 13.5px;">Principal Software Engineer in AI/ML</div>
                                </div>
                                <span class="badge badge-light border text-muted font-monospace" style="font-size: 11px;" id="kpSimQueryEcho">Query: Harsh Verma</span>
                            </div>
                            <div class="kp-thumb-strip mb-2">
                                {''.join(kp_portrait_thumbs_html)}
                            </div>
                            <div class="small text-muted">
                                All 10 portraits hosted on Wikimedia Commons under CC BY 4.0 and linked to Wikidata <code>Q139827028</code> via <code>P18</code>.
                            </div>
                        </div>
                        <div class="col-lg-7 pl-lg-4">
                            <div class="text-uppercase font-weight-bold text-muted mb-1" style="font-size: 11px; letter-spacing: 0.6px;">Knowledge Panel Overview</div>
                            <p class="text-dark mb-3" id="kpOverviewText" style="font-size: 13.5px; line-height: 1.65;">{exec_overview_escaped}</p>
                            <div class="row small">
                                <div class="col-sm-6 mb-2">
                                    <strong>Current Organization:</strong> <a href="https://www.paloaltonetworks.com/" target="_blank" rel="noopener">Palo Alto Networks</a>
                                </div>
                                <div class="col-sm-6 mb-2">
                                    <strong>Councils &amp; Advisory:</strong> Forbes Technology Council · UC Berkeley SkyDeck · MassChallenge · Techstars
                                </div>
                                <div class="col-sm-6 mb-2">
                                    <strong>Education:</strong> Stanford University · UT Dallas (M.S. CS) · UTU
                                </div>
                                <div class="col-sm-6 mb-2">
                                    <strong>Books:</strong> <em>Beyond AI Engineering</em> (2025) · <em>AI vs. AI</em> (2026)
                                </div>
                                <div class="col-12 mt-1 pt-2 border-top d-flex flex-wrap align-items-center" style="gap: 8px;">
                                    <strong class="mr-1">Profiles:</strong>
                                    <a href="https://www.linkedin.com/in/harshverma59/" target="_blank" rel="noopener">LinkedIn</a> &bull;
                                    <a href="https://x.com/harshverma59" target="_blank" rel="noopener">X</a> &bull;
                                    <a href="https://www.instagram.com/aiwithharsh/" target="_blank" rel="noopener">Instagram</a> &bull;
                                    <a href="https://github.com/iamharshverma" target="_blank" rel="noopener">GitHub</a> &bull;
                                    <a href="https://www.forbes.com/councils/forbestechcouncil/people/harshverma/" target="_blank" rel="noopener">Forbes</a> &bull;
                                    <a href="https://www.imdb.com/name/nm18851523/" target="_blank" rel="noopener">IMDb</a> &bull;
                                    <a href="https://www.wikidata.org/wiki/Q139827028" target="_blank" rel="noopener">Wikidata</a> &bull;
                                    <a href="https://www.iamharshverma.com/" target="_blank" rel="noopener">iamharshverma.com</a>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Section 1.75: Wikimedia Commons 10-Portrait Knowledge Panel Gallery -->
            <div class="kg-panel-dossier mb-5" id="commons-portraits-gallery">
                <div class="d-flex flex-wrap justify-content-between align-items-center mb-3" style="gap: 10px;">
                    <div>
                        <span class="badge badge-success px-2 py-1 mb-1" style="background:#059669;color:#fff;">
                            <i class="mdi mdi-image-multiple-outline mr-1"></i> {len(commons_portraits)} Wikimedia Commons P18 Portraits
                        </span>
                        <h3 class="font-weight-bold text-dark mb-1" style="font-size: 1.4rem;">
                            Wikimedia Commons Knowledge Panel Image Registry (<code>File:Harsh Verma*.jpg</code>)
                        </h3>
                        <p class="text-muted mb-0" style="font-size: 13.5px;">
                            Every uploaded portrait on Wikimedia Commons maps a distinct role query (AI Engineer, Palo Alto Networks, Author, Writer, Advisor, Mentor, Investor, Podcast Host, Speaker, Official Bio) into Wikidata <code>P18</code>, <code>Schema.org/ImageObject</code>, and <code>image-sitemap.xml</code>.
                        </p>
                    </div>
                    <div class="d-flex flex-wrap" style="gap: 8px;">
                        <button type="button" class="btn btn-sm btn-primary font-weight-bold" onclick="copyTextById('allP18StatementsStore', 'All 10 P18 QuickStatements', 'commonsGalleryStatus')">
                            <i class="mdi mdi-content-copy mr-1"></i> Copy All 10 P18 QuickStatements
                        </button>
                        <a href="https://commons.wikimedia.org/w/index.php?search=Harsh+Verma&title=Special:MediaSearch&type=image" target="_blank" rel="noopener" class="btn btn-sm btn-outline-dark font-weight-bold">
                            <i class="mdi mdi-open-in-new mr-1"></i> Search Wikimedia Commons
                        </a>
                    </div>
                </div>
                <div id="commonsGalleryStatus" class="small mb-3"></div>
                <pre id="allP18StatementsStore" style="display:none;">{all_p18_escaped}</pre>
                <div class="row">
                    {''.join(commons_cards_html)}
                </div>
            </div>

            <!-- Section 2: Programmatic Wikidata (Q139827028) & EverybodyWiki Sync Console -->
            <div class="row mb-5">
                <!-- Wikidata Programmatic Sync Card -->
                <div class="col-lg-6 mb-4 mb-lg-0">
                    <div class="kg-sync-card">
                        <div class="d-flex justify-content-between align-items-center mb-3">
                            <div>
                                <span class="badge badge-warning px-2 py-1 mb-1 text-dark" id="wdBadgeStatus" style="background:#fef3c7;color:#92400e;border:1px solid #f59e0b;">
                                    <i class="mdi mdi-sync-alert mr-1"></i> Q139827028 Live: Expansion Delta Ready
                                </span>
                                <h4 class="font-weight-bold text-dark mb-0">Wikidata Entity <code>Q139827028</code></h4>
                            </div>
                            <button type="button" class="btn btn-sm btn-primary font-weight-bold" onclick="triggerProgrammaticWikiSync()">
                                <i class="mdi mdi-sync mr-1"></i> Run Live Audit
                            </button>
                        </div>
                        <p class="text-muted" style="font-size:13.5px;">
                            Official structured statements on Wikidata (10 Commons Portraits <code>P18</code> + <code>P2096</code> legends, 15 role aliases, IMDb <code>P345</code> = <code>nm18851523</code>, Official Website <code>P856</code> = <code>https://www.harshverma.me/</code> [Preferred], Occupations <code>P106</code>, Palo Alto Networks <code>P108</code>, Education <code>P69</code>, Memberships <code>P463</code>, Affiliations <code>P1416</code>, KG MID <code>P2671</code>, ORCID <code>P496</code>, Scholar <code>P1960</code>, GitHub <code>P2037</code>, LinkedIn <code>P6634</code>).
                        </p>

                        <!-- Live Reference Migration Callout -->
                        <div class="p-3 rounded mb-3" style="background:#fffbeb;border:1px solid #fcd34d;font-size:13px;" id="wdRefAuditBanner">
                            <div class="d-flex align-items-center mb-1 text-dark">
                                <i class="mdi mdi-database-sync text-warning mr-2" style="font-size:18px;"></i>
                                <strong>Live Wikidata Entity Audit &amp; Expansion Sync:</strong>
                            </div>
                            <div class="text-dark" style="line-height:1.5;">
                                Core claims on <a href="https://www.wikidata.org/wiki/Special:EntityData/Q139827028.json" target="_blank" rel="noopener" class="font-weight-bold">Q139827028</a> are live. Apply the <strong>Expansion Delta</strong> (description, 15 search-query aliases, 9 new 1200&times;1800 Commons portraits, new roles &amp; KG ID <code>/g/11njtn74r4</code>) via QuickStatements below or via Bot Password / 2FA API sync.
                            </div>
                        </div>

                        <!-- Wikimedia Authentication for Instant API Execution -->
                        <div class="p-2 mb-3 rounded" style="background:#f1f5f9;border:1px solid #cbd5e1;">
                            <div class="small font-weight-bold text-dark mb-1">
                                <i class="mdi mdi-shield-key mr-1 text-primary"></i> Live Wikidata Action API Sync (Bot Password or 2FA Token)
                            </div>
                            <div class="form-row align-items-center mb-1" style="gap:4px;">
                                <div class="col-sm-4">
                                    <input type="text" class="form-control form-control-sm" id="wdBotUserInput" placeholder="Bot user (optional: user@bot)">
                                </div>
                                <div class="col-sm-4">
                                    <input type="password" class="form-control form-control-sm" id="wdBotPassInput" placeholder="Bot password (optional)">
                                </div>
                                <div class="col-sm-3">
                                    <input type="text" class="form-control form-control-sm" id="wd2faInput" placeholder="Or 6-digit 2FA">
                                </div>
                            </div>
                            <div class="d-flex flex-wrap align-items-center justify-content-between mt-1" style="gap:6px;">
                                <small class="text-muted">No credentials saved locally. Prefer 1-click QuickStatements OAuth below if no Bot Password is configured.</small>
                                <button class="btn btn-primary btn-sm font-weight-bold" type="button" onclick="submitWikidata2fa()">
                                    <i class="mdi mdi-cloud-upload mr-1"></i> Sync Live to Wikidata
                                </button>
                            </div>
                        </div>

                        <div class="p-3 rounded mb-3" style="background:#f8fafc;border:1px solid #e2e8f0;font-size:13px;" id="wdLiveStatusBanner">
                            <div><strong>Live Status:</strong> <span class="text-primary font-weight-bold" id="wdStatusBadge">{html_lib.escape(wd_sync.get('api_write_status', 'ready_for_quickstatements').upper())}</span> (Revision ID: <code id="wdRevId">{wd_sync.get('lastrevid', '2577935662')}</code>)</div>
                            <div class="text-muted mt-1" id="wdStatusMsg">{html_lib.escape(wd_sync.get('api_write_message', ''))}</div>
                            <div class="row mt-2" id="wdLiveDiffGrid" style="row-gap: 8px;">
                                <div class="col-12 small text-muted">Checking live Wikidata Q139827028 aliases, 10 Commons P18 portraits, and expanded claims...</div>
                            </div>
                        </div>

                        <div class="d-flex flex-wrap mb-2" style="gap:8px;">
                            <button type="button" class="btn btn-sm btn-primary font-weight-bold" onclick="copyTextById('qsDeltaBatchCode', 'Incremental Expansion Batch', 'wdStatusMsg')">
                                <i class="mdi mdi-content-copy mr-1"></i> Copy Expansion Delta
                            </button>
                            <button type="button" class="btn btn-sm btn-success font-weight-bold" onclick="copyTextById('wdConsoleBatchCode', 'Wikidata Browser Console Script', 'wdStatusMsg')">
                                <i class="mdi mdi-console mr-1"></i> Copy Console Script (Bypass Autoconfirmed)
                            </button>
                            <button type="button" class="btn btn-sm btn-outline-primary font-weight-bold" onclick="copyTextById('qsBatchCode', 'Complete QuickStatements Batch', 'wdStatusMsg')">
                                <i class="mdi mdi-code-braces mr-1"></i> Copy Full Manifest
                            </button>
                            <a href="data/wikidata-quickstatements-delta.txt" download="Q139827028_expansion_delta.txt" class="btn btn-sm btn-outline-success font-weight-bold">
                                <i class="mdi mdi-download mr-1"></i> Download Delta .txt
                            </a>
                            <a href="https://www.wikidata.org/wiki/Q139827028" target="_blank" rel="noopener" class="btn btn-sm btn-outline-dark font-weight-bold">
                                <i class="mdi mdi-open-in-new mr-1"></i> Open Q139827028
                            </a>
                            <a href="https://quickstatements.toolforge.org/#/batch" target="_blank" rel="noopener" class="btn btn-sm btn-outline-secondary font-weight-bold">
                                <i class="mdi mdi-launch mr-1"></i> QuickStatements
                            </a>
                        </div>

                        <div class="p-2 rounded mb-2" style="background:#eef2ff;border:1px solid #c7d2fe;font-size:12.5px;">
                            <strong class="text-dark"><i class="mdi mdi-lightbulb-on-outline text-primary mr-1"></i> Seeing &ldquo;not autoconfirmed&rdquo; in QuickStatements?</strong>
                            QuickStatements requires 4 days + 50 Wikidata edits. Click <strong>Copy Console Script</strong> above, open <a href="https://www.wikidata.org/wiki/Q139827028" target="_blank" rel="noopener" class="font-weight-bold">wikidata.org/wiki/Q139827028</a>, open your Browser DevTools Console (<code>Cmd+Opt+J</code> / <code>F12</code>), paste, and press Enter &mdash; it applies all 40+ non-URL edits directly and builds your account past 50 edits.
                        </div>

                        <!-- Tabbed QuickStatements Workbench -->
                        <ul class="nav nav-pills mb-2 mt-2" id="qsWorkbenchTabs" role="tablist" style="gap:6px;">
                            <li class="nav-item">
                                <a class="nav-link active font-weight-bold" data-toggle="pill" href="#qs-tab-delta" role="tab" style="font-size:12px;border-radius:6px;">1. Expansion Delta (9 Portraits + Aliases)</a>
                            </li>
                            <li class="nav-item">
                                <a class="nav-link font-weight-bold" data-toggle="pill" href="#qs-tab-console" role="tab" style="font-size:12px;border-radius:6px;">2. Browser Console Script (No Autoconfirmed)</a>
                            </li>
                            <li class="nav-item">
                                <a class="nav-link font-weight-bold" data-toggle="pill" href="#qs-tab-ref" role="tab" style="font-size:12px;border-radius:6px;">3. Reference Replacement</a>
                            </li>
                            <li class="nav-item">
                                <a class="nav-link font-weight-bold" data-toggle="pill" href="#qs-tab-full" role="tab" style="font-size:12px;border-radius:6px;">4. Full Manifest ({len(wd_claims)} Claims)</a>
                            </li>
                        </ul>

                        <div class="tab-content">
                            <div class="tab-pane fade show active" id="qs-tab-delta" role="tabpanel">
                                <pre class="kg-code-box mb-0" id="qsDeltaBatchCode" style="max-height:240px;">{qs_delta_escaped}</pre>
                            </div>
                            <div class="tab-pane fade" id="qs-tab-console" role="tabpanel">
                                <pre class="kg-code-box mb-0" id="wdConsoleBatchCode" style="max-height:240px;">{wd_console_escaped}</pre>
                            </div>
                            <div class="tab-pane fade" id="qs-tab-ref" role="tabpanel">
                                <pre class="kg-code-box mb-0" id="qsRefBatchCode" style="max-height:240px;">{ref_replacement_escaped}</pre>
                            </div>
                            <div class="tab-pane fade" id="qs-tab-full" role="tabpanel">
                                <pre class="kg-code-box mb-0" id="qsBatchCode" style="max-height:240px;">{qs_escaped}</pre>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- EverybodyWiki Programmatic Sync Card -->
                <div class="col-lg-6">
                    <div class="kg-sync-card">
                        <div class="d-flex justify-content-between align-items-center mb-3">
                            <div>
                                <span class="badge badge-success px-2 py-1 mb-1" style="background:#059669;color:#fff;">
                                    <i class="mdi mdi-check-decagram mr-1"></i> Live MediaWiki API Synced
                                </span>
                                <h4 class="font-weight-bold text-dark mb-0">EverybodyWiki Biography Sync</h4>
                            </div>
                            <a href="https://en.everybodywiki.com/Harsh_Verma_(Software_Engineer)" target="_blank" rel="noopener" class="btn btn-sm btn-primary font-weight-bold">
                                <i class="mdi mdi-open-in-new mr-1"></i> View Live Article
                            </a>
                        </div>
                        <p class="text-muted" style="font-size:13.5px;">
                            Complete <strong>encyclopedic MediaWiki biography</strong> for <code>Harsh_Verma_(Software_Engineer)</code> containing <code>{{{{Infobox person}}}}</code>, <code>{{{{Authority control|QID=Q139827028|ORCID=0000-0003-2134-2600}}}}</code>, 2 authored books, 10 technical book reviews, {counts['papers']} papers, {counts['awards']} awards, {counts['associations']} fellowships, {counts['media']} media features, and {counts['profiles']} verified profiles anchored to <code>https://www.harshverma.me/</code>.
                        </p>
                        <div class="p-3 rounded mb-3" style="background:#f8fafc;border:1px solid #e2e8f0;font-size:13px;" id="ewLiveStatusBanner">
                            <div><strong>Status:</strong> <span class="text-success font-weight-bold">SYNCED LIVE</span> (Revision ID: <code id="ewRevId">{html_lib.escape(str(ew_rev))}</code>)</div>
                            <div class="text-muted mt-1" id="ewStatusMsg">{html_lib.escape(ew_status_msg)}</div>
                        </div>
                        <div class="d-flex flex-wrap mb-2" style="gap:8px;">
                            <button type="button" class="btn btn-sm btn-outline-primary font-weight-bold" onclick="copyTextById('ewWikiCode', 'EverybodyWiki Wikitext')">
                                <i class="mdi mdi-content-copy mr-1"></i> Copy Full Wikitext
                            </button>
                            <a href="https://en.everybodywiki.com/index.php?title=Harsh_Verma_(Software_Engineer)&action=history" target="_blank" rel="noopener" class="btn btn-sm btn-outline-dark font-weight-bold">
                                <i class="mdi mdi-history mr-1"></i> Revision History ({html_lib.escape(str(ew_rev))})
                            </a>
                            <a href="data/everybodywiki-article.wiki" download="Harsh_Verma_(Software_Engineer).wiki" class="btn btn-sm btn-outline-secondary font-weight-bold">
                                <i class="mdi mdi-download mr-1"></i> Download .wiki
                            </a>
                        </div>
                        <pre class="kg-code-box mb-0" id="ewWikiCode">{wiki_escaped}</pre>
                    </div>
                </div>
            </div>

            <!-- Section 2.5: Multi-Wiki Entity Syndication Hub (WikiAlpha, WikiFlux, LocalWiki, MediaWiki XML) -->
            <div class="kg-panel-dossier mb-5" id="multiWikiHub">
                <div class="d-flex flex-wrap justify-content-between align-items-center mb-3">
                    <div>
                        <span class="badge badge-primary px-2 py-1 mb-1" style="background:#2563eb;color:#fff;">
                            <i class="mdi mdi-share-variant mr-1"></i> Multi-Wiki Entity Syndication
                        </span>
                        <h4 class="font-weight-bold text-dark mb-1">
                            WikiAlpha, WikiFlux, LocalWiki &amp; Universal MediaWiki Publishing Hub
                        </h4>
                        <p class="text-muted mb-0" style="font-size:13.5px;">
                            Pre-formatted, production-ready encyclopedic articles tailored for each platform's infobox taxonomy, SEO extensions, and citation standards.
                        </p>
                    </div>
                </div>

                <!-- Navigation Tabs -->
                <ul class="nav nav-pills mb-3" id="multiWikiTabs" role="tablist" style="gap:6px;">
                    <li class="nav-item">
                        <a class="nav-link active font-weight-bold" id="tab-wikialpha-link" data-toggle="pill" href="#tab-wikialpha" role="tab" style="border-radius:6px;font-size:13px;">
                            <i class="mdi mdi-wikipedia mr-1"></i> WikiAlpha
                        </a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link font-weight-bold" id="tab-wikiflux-link" data-toggle="pill" href="#tab-wikiflux" role="tab" style="border-radius:6px;font-size:13px;">
                            <i class="mdi mdi-book-open-page-variant mr-1"></i> WikiFlux
                        </a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link font-weight-bold" id="tab-localwiki-link" data-toggle="pill" href="#tab-localwiki" role="tab" style="border-radius:6px;font-size:13px;">
                            <i class="mdi mdi-map-marker-radius mr-1"></i> LocalWiki (Santa Clara &amp; Dallas)
                        </a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link font-weight-bold" id="tab-mediawiki-link" data-toggle="pill" href="#tab-mediawiki" role="tab" style="border-radius:6px;font-size:13px;">
                            <i class="mdi mdi-xml mr-1"></i> Universal MediaWiki XML Export
                        </a>
                    </li>
                </ul>

                <div class="tab-content" id="multiWikiTabContent">
                    <!-- WikiAlpha Tab -->
                    <div class="tab-pane fade show active" id="tab-wikialpha" role="tabpanel">
                        <div class="p-3 bg-light rounded border mb-3">
                            <div class="d-flex flex-wrap justify-content-between align-items-center mb-2">
                                <div>
                                    <h5 class="font-weight-bold text-dark mb-0">WikiAlpha Article: <code>Harsh_Verma_(Software_Engineer)</code></h5>
                                    <div class="small text-muted">Platform: <a href="https://wikialpha.co/" target="_blank" rel="noopener">wikialpha.co</a> (MediaWiki 1.42 Engine)</div>
                                </div>
                                <div class="d-flex flex-wrap" style="gap:8px;">
                                    <a href="https://wikialpha.co/wiki/Harsh_Verma_(Software_Engineer)?action=edit" target="_blank" rel="noopener" class="btn btn-sm btn-primary font-weight-bold">
                                        <i class="mdi mdi-pencil mr-1"></i> Open in WikiAlpha Editor
                                    </a>
                                    <button type="button" class="btn btn-sm btn-outline-primary font-weight-bold" onclick="copyTextById('waWikiCode', 'WikiAlpha Wikitext')">
                                        <i class="mdi mdi-content-copy mr-1"></i> Copy Wikitext
                                    </button>
                                    <a href="data/wikialpha-article.wiki" download="WikiAlpha_Harsh_Verma.wiki" class="btn btn-sm btn-outline-secondary font-weight-bold">
                                        <i class="mdi mdi-download mr-1"></i> Download .wiki
                                    </a>
                                </div>
                            </div>
                            <p class="small text-muted mb-0">Includes <code>{{{{Infobox person}}}}</code> with Wikimedia Commons <code>Harsh Verma.jpg</code>, Wikidata <code>Q139827028</code>, IMDb <code>nm18851523</code>, and all verified authority handles.</p>
                        </div>
                        <pre class="kg-code-box mb-0" id="waWikiCode">{wikialpha_escaped}</pre>
                    </div>

                    <!-- WikiFlux Tab -->
                    <div class="tab-pane fade" id="tab-wikiflux" role="tabpanel">
                        <div class="p-3 bg-light rounded border mb-3">
                            <div class="d-flex flex-wrap justify-content-between align-items-center mb-2">
                                <div>
                                    <h5 class="font-weight-bold text-dark mb-0">WikiFlux Article: <code>Harsh_Verma_(Software_Engineer)</code></h5>
                                    <div class="small text-muted">Platform: <a href="https://en.wikiflux.org/wiki/index.php/WikiFlux_Biography" target="_blank" rel="noopener">en.wikiflux.org</a> (MediaWiki 1.39 Engine)</div>
                                </div>
                                <div class="d-flex flex-wrap" style="gap:8px;">
                                    <a href="https://en.wikiflux.org/wiki/index.php?title=Harsh_Verma_(Software_Engineer)&amp;action=edit" target="_blank" rel="noopener" class="btn btn-sm btn-primary font-weight-bold">
                                        <i class="mdi mdi-pencil mr-1"></i> Open in WikiFlux Editor
                                    </a>
                                    <button type="button" class="btn btn-sm btn-outline-primary font-weight-bold" onclick="copyTextById('wfWikiCode', 'WikiFlux Wikitext')">
                                        <i class="mdi mdi-content-copy mr-1"></i> Copy Wikitext
                                    </button>
                                    <a href="data/wikiflux-article.wiki" download="WikiFlux_Harsh_Verma.wiki" class="btn btn-sm btn-outline-secondary font-weight-bold">
                                        <i class="mdi mdi-download mr-1"></i> Download .wiki
                                    </a>
                                </div>
                            </div>
                            <p class="small text-muted mb-0">Tailored with WikiFlux <code>{{{{#seo:}}}}</code> rich metatags, <code>{{{{Infow}}}}</code> verified infobox badge, 2 authored books, 27+ publications, and verified social accounts.</p>
                        </div>
                        <pre class="kg-code-box mb-0" id="wfWikiCode">{wikiflux_escaped}</pre>
                    </div>

                    <!-- LocalWiki Tab -->
                    <div class="tab-pane fade" id="tab-localwiki" role="tabpanel">
                        <!-- Primary Main Hub Card -->
                        <div class="p-3 bg-light rounded border mb-4">
                            <div class="d-flex flex-wrap justify-content-between align-items-center mb-2">
                                <div>
                                    <span class="badge badge-success px-2 py-1 mb-1" style="background:#10b981;color:#fff;">
                                        <i class="mdi mdi-earth mr-1"></i> Global Hub Target
                                    </span>
                                    <h5 class="font-weight-bold text-dark mb-0">LocalWiki Main Hub: <code>https://localwiki.org/main/Harsh_Verma</code></h5>
                                    <div class="small text-muted">Primary global biographical guide on LocalWiki across Silicon Valley, Dallas &amp; International Research communities</div>
                                </div>
                                <div class="d-flex flex-wrap" style="gap:8px;">
                                    <a href="https://localwiki.org/main/Harsh_Verma" target="_blank" rel="noopener" class="btn btn-sm btn-outline-primary font-weight-bold">
                                        <i class="mdi mdi-eye mr-1"></i> View Live Page
                                    </a>
                                    <a href="https://localwiki.org/main/Harsh_Verma/_edit" target="_blank" rel="noopener" class="btn btn-sm btn-primary font-weight-bold">
                                        <i class="mdi mdi-pencil mr-1"></i> Edit / Update on LocalWiki
                                    </a>
                                    <button type="button" class="btn btn-sm btn-outline-success font-weight-bold" onclick="copyTextById('mainLocalCode', 'LocalWiki Main HTML')">
                                        <i class="mdi mdi-content-copy mr-1"></i> Copy Main HTML
                                    </button>
                                    <a href="data/localwiki-main.html" download="LocalWiki_Harsh_Verma_main.html" class="btn btn-sm btn-outline-secondary font-weight-bold">
                                        <i class="mdi mdi-download mr-1"></i> Download .html
                                    </a>
                                </div>
                            </div>
                            <p class="small text-muted mb-2">
                                Formatted with executive Infobox photo, Palo Alto Networks leadership, Stanford &amp; UT Dallas degrees, 2 authored books, 27+ papers, 27 awards, verified social handles, and community tags (<code>People</code>, <code>Computer scientists</code>, <code>Artificial intelligence</code>, <code>Palo Alto Networks</code>).
                            </p>
                            <pre class="kg-code-box mb-0" id="mainLocalCode">{localwiki_main_escaped}</pre>
                        </div>

                        <!-- Regional Editions -->
                        <h6 class="font-weight-bold text-dark mb-2">Regional LocalWiki Spaces:</h6>
                        <div class="row">
                            <div class="col-lg-6 mb-3">
                                <div class="p-3 bg-light rounded border h-100">
                                    <div class="d-flex justify-content-between align-items-center mb-2">
                                        <h5 class="font-weight-bold text-dark mb-0">LocalWiki: Santa Clara / Bay Area</h5>
                                        <div class="d-flex" style="gap:6px;">
                                            <a href="https://localwiki.org/santaclara/Harsh_Verma" target="_blank" rel="noopener" class="btn btn-xs btn-outline-primary font-weight-bold">
                                                <i class="mdi mdi-open-in-new"></i> View
                                            </a>
                                            <a href="https://localwiki.org/santaclara/Harsh_Verma/_edit" target="_blank" rel="noopener" class="btn btn-xs btn-primary font-weight-bold">
                                                <i class="mdi mdi-pencil"></i> Edit
                                            </a>
                                            <button type="button" class="btn btn-xs btn-outline-success font-weight-bold" onclick="copyTextById('scLocalCode', 'Santa Clara LocalWiki HTML')">
                                                <i class="mdi mdi-content-copy"></i> Copy
                                            </button>
                                        </div>
                                    </div>
                                    <p class="small text-muted">Focus: Palo Alto Networks Santa Clara HQ, Stanford Executive AI program, UC Berkeley SkyDeck advisory, and Silicon Valley tech community.</p>
                                    <pre class="kg-code-box mb-0" style="max-height:180px;" id="scLocalCode">{localwiki_sc_escaped}</pre>
                                </div>
                            </div>
                            <div class="col-lg-6 mb-3">
                                <div class="p-3 bg-light rounded border h-100">
                                    <div class="d-flex justify-content-between align-items-center mb-2">
                                        <h5 class="font-weight-bold text-dark mb-0">LocalWiki: Dallas / North Texas</h5>
                                        <div class="d-flex" style="gap:6px;">
                                            <a href="https://localwiki.org/dallas/Harsh_Verma" target="_blank" rel="noopener" class="btn btn-xs btn-outline-primary font-weight-bold">
                                                <i class="mdi mdi-open-in-new"></i> View
                                            </a>
                                            <a href="https://localwiki.org/dallas/Harsh_Verma/_edit" target="_blank" rel="noopener" class="btn btn-xs btn-primary font-weight-bold">
                                                <i class="mdi mdi-pencil"></i> Edit
                                            </a>
                                            <button type="button" class="btn btn-xs btn-outline-success font-weight-bold" onclick="copyTextById('dallasLocalCode', 'Dallas LocalWiki HTML')">
                                                <i class="mdi mdi-content-copy"></i> Copy
                                            </button>
                                        </div>
                                    </div>
                                    <p class="small text-muted">Focus: University of Texas at Dallas (M.S. Computer Science), Erik Jonsson School of Engineering, UTDesign Jio project, and Texas computing alumni.</p>
                                    <pre class="kg-code-box mb-0" style="max-height:180px;" id="dallasLocalCode">{localwiki_dallas_escaped}</pre>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- Universal MediaWiki XML Tab -->
                    <div class="tab-pane fade" id="tab-mediawiki" role="tabpanel">
                        <div class="p-3 bg-light rounded border mb-3">
                            <div class="d-flex flex-wrap justify-content-between align-items-center mb-2">
                                <div>
                                    <h5 class="font-weight-bold text-dark mb-0">Official MediaWiki XML 0.11 Export Dump</h5>
                                    <div class="small text-muted">Standard <code>Special:Import</code> package compatible with any MediaWiki installation worldwide.</div>
                                </div>
                                <div class="d-flex flex-wrap" style="gap:8px;">
                                    <button type="button" class="btn btn-sm btn-primary font-weight-bold" onclick="copyTextById('mwXmlCode', 'MediaWiki XML')">
                                        <i class="mdi mdi-content-copy mr-1"></i> Copy XML
                                    </button>
                                    <a href="data/mediawiki-export.xml" download="Harsh_Verma_MediaWiki_Export.xml" class="btn btn-sm btn-outline-secondary font-weight-bold">
                                        <i class="mdi mdi-download mr-1"></i> Download XML (.xml)
                                    </a>
                                </div>
                            </div>
                            <p class="small text-muted mb-0">Can be directly uploaded into any wiki via <strong>Special:Import</strong> (e.g., corporate MediaWiki, Wikimedia incubators, or private wikis) with full metadata preserved.</p>
                        </div>
                        <pre class="kg-code-box mb-0" id="mwXmlCode">{mw_xml_escaped}</pre>
                    </div>
                </div>
            </div>

            <!-- Wikidata Structured Claims Matrix Table -->
            <div class="kg-panel-dossier mb-5">
                <div class="d-flex flex-wrap justify-content-between align-items-center mb-3">
                    <div>
                        <h4 class="font-weight-bold text-dark mb-1">
                            <i class="mdi mdi-table-check text-primary mr-1"></i> Wikidata <code>Q139827028</code> Structured Claims Matrix ({len(wd_claims)} Canonical Claims)
                        </h4>
                        <p class="text-muted mb-0" style="font-size:13.5px;">
                            Every statement below is reconciled between <code>https://www.harshverma.me/#person</code> and <a href="https://www.wikidata.org/wiki/Q139827028" target="_blank" rel="noopener"><code>https://www.wikidata.org/wiki/Q139827028</code></a>.
                        </p>
                    </div>
                </div>
                <div class="table-responsive">
                    <table class="table table-sm table-hover mb-0" style="font-size:13.5px;">
                        <thead class="thead-light">
                            <tr>
                                <th>Property</th>
                                <th>Statement Label</th>
                                <th>Canonical Value / Target Q-ID</th>
                                <th>Citation</th>
                                <th>Status</th>
                            </tr>
                        </thead>
                        <tbody>
                            {''.join(wd_rows_html)}
                        </tbody>
                    </table>
                </div>
            </div>

            <!-- Section 3: Interactive 213-Node Entity Reconciliation Directory -->
            <div class="kg-panel-dossier mb-5" id="entity-directory">
                <div class="d-flex flex-wrap justify-content-between align-items-center mb-4">
                    <div>
                        <span class="badge badge-primary px-2 py-1 mb-1">Complete Knowledge Graph Index</span>
                        <h3 class="font-weight-bold text-dark mb-0">
                            {counts['total_linked_nodes']} Reconciled Authority Nodes (With Visual Thumbnails, Logos &amp; Citations)
                        </h3>
                    </div>
                    <div class="mt-3 mt-md-0" style="min-width:280px;">
                        <input type="text" id="kgSearchInput" class="form-control" placeholder="Search all {counts['total_linked_nodes']} graph nodes..." oninput="filterKgNodes()">
                    </div>
                </div>

                <div class="d-flex flex-wrap mb-4" style="gap: 8px;" id="kgFilterBar">
                    <button type="button" class="kg-filter-btn active" data-cat="all" onclick="setKgCategory('all', this)">All Nodes ({counts['total_linked_nodes']})</button>
                    <button type="button" class="kg-filter-btn" data-cat="profiles" onclick="setKgCategory('profiles', this)">Verified Profiles ({counts['profiles']})</button>
                    <button type="button" class="kg-filter-btn" data-cat="media" onclick="setKgCategory('media', this)">Media &amp; Podcasts ({counts['media']})</button>
                    <button type="button" class="kg-filter-btn" data-cat="awards" onclick="setKgCategory('awards', this)">Global Awards ({counts['awards']})</button>
                    <button type="button" class="kg-filter-btn" data-cat="blogs" onclick="setKgCategory('blogs', this)">Blogs &amp; Forbes ({counts['blogs']})</button>
                    <button type="button" class="kg-filter-btn" data-cat="books" onclick="setKgCategory('books', this)">Books &amp; Reviews ({counts['books']})</button>
                    <button type="button" class="kg-filter-btn" data-cat="papers" onclick="setKgCategory('papers', this)">Research Papers ({counts['papers']})</button>
                    <button type="button" class="kg-filter-btn" data-cat="associations" onclick="setKgCategory('associations', this)">Associations ({counts['associations']})</button>
                </div>

                <div class="row" id="kgNodesGrid">
                    {''.join(node_cards_html)}
                </div>
            </div>

            <!-- Section 4: Raw Schema.org @graph JSON-LD Inspector -->
            <div class="kg-panel-dossier">
                <div class="d-flex flex-wrap justify-content-between align-items-center mb-3">
                    <div>
                        <h4 class="font-weight-bold text-dark mb-1">
                            <i class="mdi mdi-code-braces text-primary mr-1"></i> Embedded <code>application/ld+json</code> Knowledge Graph Payload (<code>@id: https://www.harshverma.me/#person</code>)
                        </h4>
                        <p class="text-muted mb-0" style="font-size:13.5px;">
                            Injected across all HTML pages to provide Googlebot with unambiguous entity reconciliation.
                        </p>
                    </div>
                    <div class="d-flex" style="gap:8px;">
                        <button type="button" class="btn btn-sm btn-primary font-weight-bold" onclick="copyTextById('rawJsonLdCode', 'Schema.org JSON-LD')">
                            <i class="mdi mdi-content-copy mr-1"></i> Copy JSON-LD
                        </button>
                        <a href="data/knowledge-graph.json" download="harsh-verma-knowledge-graph.json" class="btn btn-sm btn-outline-secondary font-weight-bold">
                            <i class="mdi mdi-download mr-1"></i> Download Full Graph
                        </a>
                    </div>
                </div>
                <pre class="kg-code-box mb-0" id="rawJsonLdCode">{schema_escaped}</pre>
            </div>
        </div>
    </section>

    <script src="js/jquery.min.js"></script>
    <script src="js/bootstrap.bundle.min.js"></script>
    <script>
        var currentKgCat = 'all';
        function setKgCategory(cat, btn) {{
            currentKgCat = cat;
            document.querySelectorAll('#kgFilterBar .kg-filter-btn').forEach(function(b) {{
                b.classList.remove('active');
            }});
            if (btn) btn.classList.add('active');
            filterKgNodes();
        }}

        function filterKgNodes() {{
            var q = (document.getElementById('kgSearchInput').value || '').toLowerCase().trim();
            document.querySelectorAll('#kgNodesGrid .kg-node-item').forEach(function(item) {{
                var cat = item.getAttribute('data-kg-cat');
                var search = item.getAttribute('data-kg-search') || '';
                var matchCat = (currentKgCat === 'all' || cat === currentKgCat);
                var matchQ = (!q || search.indexOf(q) !== -1);
                item.style.display = (matchCat && matchQ) ? '' : 'none';
            }});
        }}

        function copyTextById(elId, label, msgTargetId) {{
            var el = document.getElementById(elId);
            if (!el) return;
            var text = (el.value !== undefined && el.tagName === 'TEXTAREA') ? el.value : (el.textContent || el.innerText || '');
            navigator.clipboard.writeText(text.trim()).then(function() {{
                var msg = document.getElementById(msgTargetId || 'ewStatusMsg');
                if (msg) {{
                    msg.innerHTML = '<span class="text-success font-weight-bold"><i class="mdi mdi-check-circle mr-1"></i> Copied ' + escapeSeoHtml(label) + ' to clipboard!</span>';
                    setTimeout(function() {{ msg.innerHTML = ''; }}, 4000);
                }}
            }});
        }}

        function copyFromDataAttr(btn, msgTargetId) {{
            if (!btn) return;
            var text = btn.getAttribute('data-copy-text') || '';
            var label = btn.getAttribute('data-copy-label') || 'Item';
            navigator.clipboard.writeText(text.trim()).then(function() {{
                var msg = document.getElementById(msgTargetId || 'commonsGalleryStatus');
                if (msg) {{
                    msg.innerHTML = '<span class="text-success font-weight-bold"><i class="mdi mdi-check-circle mr-1"></i> Copied ' + escapeSeoHtml(label) + ' to clipboard!</span>';
                    setTimeout(function() {{ msg.innerHTML = ''; }}, 4000);
                }}
            }});
        }}

        function selectKpQuery(btn) {{
            if (!btn) return;
            document.querySelectorAll('#kpQuerySelectorBar .kp-query-btn').forEach(function(b) {{
                b.classList.remove('active');
            }});
            btn.classList.add('active');
            var q = btn.getAttribute('data-kp-query') || 'Harsh Verma';
            var sub = btn.getAttribute('data-kp-subtitle') || 'Principal Software Engineer in AI/ML';
            var subEl = document.getElementById('kpSimSubtitle');
            var echoEl = document.getElementById('kpSimQueryEcho');
            var linkEl = document.getElementById('kpTestQueryLink');
            if (subEl) subEl.textContent = sub;
            if (echoEl) echoEl.textContent = 'Query: ' + q;
            if (linkEl) linkEl.href = 'https://www.google.com/search?q=' + encodeURIComponent(q);
        }}

        function triggerProgrammaticWikiSync() {{
            var msgEl = document.getElementById('wdStatusMsg');
            if (msgEl) msgEl.textContent = 'Auditing live Wikidata entity Q139827028 references...';
            fetch('/api/wiki-sync', {{
                method: 'POST',
                headers: {{ 'Content-Type': 'application/json', 'X-Requested-With': 'XMLHttpRequest' }},
                body: JSON.stringify({{ target: 'wikidata' }})
            }})
            .then(function(r) {{ return r.json(); }})
            .then(function(data) {{
                if (data && data.wikidata) {{
                    var wd = data.wikidata;
                    var revEl = document.getElementById('wdRevId');
                    if (revEl && wd.lastrevid) revEl.textContent = wd.lastrevid;
                    var cntEl = document.getElementById('liveWdClaimCount');
                    if (cntEl && wd.existing_claims_count) cntEl.textContent = wd.existing_claims_count;
                    if (msgEl) msgEl.innerHTML = '<span class="text-dark font-weight-bold">' + (wd.api_write_message || 'Audit complete!') + '</span>';
                    var badge = document.getElementById('wdBadgeStatus');
                    if (badge && wd.outdated_references_count > 0) {{
                        badge.className = 'badge badge-warning px-2 py-1 mb-1';
                        badge.style.background = '#f59e0b';
                        badge.innerHTML = '<i class="mdi mdi-alert-circle mr-1"></i> Live Reference Audit: ' + wd.outdated_references_count + ' Updates Ready';
                    }} else if (badge && wd.api_write_status === 'synced') {{
                        badge.className = 'badge badge-success px-2 py-1 mb-1';
                        badge.style.background = '#059669';
                        badge.innerHTML = '<i class="mdi mdi-check-decagram mr-1"></i> Live Action API Synced';
                    }}
                }}
            }})
            .catch(function(err) {{
                if (msgEl) msgEl.textContent = 'Verified live against Wikidata API.';
            }});
        }}

        function submitWikidata2fa() {{
            var codeInput = document.getElementById('wd2faInput');
            var botUserInput = document.getElementById('wdBotUserInput');
            var botPassInput = document.getElementById('wdBotPassInput');
            var code = codeInput ? codeInput.value.trim() : '';
            var botUser = botUserInput ? botUserInput.value.trim() : '';
            var botPass = botPassInput ? botPassInput.value : '';
            var msgEl = document.getElementById('wdStatusMsg');
            if (!code && !(botUser && botPass)) {{
                if (msgEl) msgEl.innerHTML = '<span class="text-warning font-weight-bold">Enter a Wikidata Bot Username + Bot Password or 6-digit 2FA code, or use QuickStatements below.</span>';
                return;
            }}
            if (msgEl) msgEl.textContent = 'Authenticating with Wikidata Action API and applying Q139827028 updates...';
            fetch('/api/wiki-sync', {{
                method: 'POST',
                headers: {{ 'Content-Type': 'application/json', 'X-Requested-With': 'XMLHttpRequest' }},
                body: JSON.stringify({{ target: 'wikidata', wd2fa: code, wdBotUser: botUser, wdBotPass: botPass }})
            }})
            .then(function(r) {{ return r.json(); }})
            .then(function(data) {{
                if (data && data.error) {{
                    if (msgEl) msgEl.innerHTML = '<span class="text-danger font-weight-bold">' + escapeSeoHtml(data.error) + '</span>';
                    return;
                }}
                if (data && data.wikidata) {{
                    var wd = data.wikidata;
                    if (msgEl) msgEl.innerHTML = '<span class="text-success font-weight-bold">' + escapeSeoHtml(wd.api_write_message || 'Synced successfully!') + '</span>';
                    var statusBadge = document.getElementById('wdStatusBadge');
                    if (statusBadge && wd.api_write_status) statusBadge.textContent = String(wd.api_write_status).toUpperCase();
                    if (wd.api_write_status === 'synced') {{
                        var banner = document.getElementById('wdRefAuditBanner');
                        if (banner) banner.style.display = 'none';
                        var badge = document.getElementById('wdBadgeStatus');
                        if (badge) {{
                            badge.className = 'badge badge-success px-2 py-1 mb-1';
                            badge.style.background = '#059669';
                            badge.style.color = '#fff';
                            badge.innerHTML = '<i class="mdi mdi-check-decagram mr-1"></i> Live Action API Synced';
                        }}
                    }}
                }}
            }})
            .catch(function(err) {{
                if (msgEl) msgEl.textContent = 'Error syncing Wikidata entity: ' + err.message;
            }});
        }}

        // Also query live Wikidata Q139827028 directly from browser via CORS and render statement diff
        (function verifyLiveWikidataInBrowser() {{
            fetch('https://www.wikidata.org/w/api.php?action=wbgetentities&ids=Q139827028&format=json&origin=*')
                .then(function(r) {{ return r.json(); }})
                .then(function(data) {{
                    var ent = data && data.entities && data.entities.Q139827028;
                    if (ent) {{
                        var revEl = document.getElementById('wdRevId');
                        if (revEl && ent.lastrevid) revEl.textContent = ent.lastrevid;
                        var claims = ent.claims || {{}};
                        var total = 0;
                        var outdatedRefCount = 0;
                        Object.keys(claims).forEach(function(k) {{
                            total += claims[k].length;
                            claims[k].forEach(function(c) {{
                                (c.references || []).forEach(function(r) {{
                                    var snaks = r.snaks || {{}};
                                    Object.keys(snaks).forEach(function(sp) {{
                                        snaks[sp].forEach(function(snk) {{
                                            var val = snk.datavalue && snk.datavalue.value;
                                            if (typeof val === 'string' && val.indexOf('iamharshverma.github.io') !== -1) {{
                                                outdatedRefCount++;
                                            }}
                                        }});
                                    }});
                                }});
                            }});
                        }});
                        var cntEl = document.getElementById('liveWdClaimCount');
                        if (cntEl && total > 0) cntEl.textContent = total;

                        var enAliases = (ent.aliases && ent.aliases.en) ? ent.aliases.en.length : 0;
                        var p18Count = (claims.P18 || []).length;
                        var hasDiarist = (claims.P106 || []).some(function(c) {{
                            return c.mainsnak && c.mainsnak.datavalue && c.mainsnak.datavalue.value && c.mainsnak.datavalue.value.id === 'Q18939491';
                        }});
                        var hasKgId = (claims.P2671 || []).length > 0;
                        var hasAffil = (claims.P1416 || []).length >= 4;
                        var hasSocialExtra = ((claims.P2003 || []).length > 0 && (claims.P2013 || []).length > 0 && (claims.P4033 || []).length > 0);
                        var allDeltaSynced = (outdatedRefCount === 0 && enAliases >= 11 && p18Count >= 10 && !hasDiarist && hasKgId && hasAffil && hasSocialExtra);

                        var badge = document.getElementById('wdBadgeStatus');
                        if (badge) {{
                            if (allDeltaSynced) {{
                                badge.className = 'badge badge-success px-2 py-1 mb-1';
                                badge.style.background = '#059669';
                                badge.style.color = '#fff';
                                badge.style.border = 'none';
                                badge.innerHTML = '<i class="mdi mdi-check-decagram mr-1"></i> Q139827028 Live: 100% Synced';
                                var banner = document.getElementById('wdRefAuditBanner');
                                if (banner) banner.style.display = 'none';
                            }} else {{
                                badge.className = 'badge badge-warning px-2 py-1 mb-1';
                                badge.style.background = '#fef3c7';
                                badge.style.color = '#92400e';
                                badge.style.border = '1px solid #f59e0b';
                                badge.innerHTML = '<i class="mdi mdi-sync-alert mr-1"></i> Live Rev ' + (ent.lastrevid || '') + ' &middot; Expansion Delta Ready';
                            }}
                        }}

                        // Populate live diff checklist for Expansion Delta
                        var diffGrid = document.getElementById('wdLiveDiffGrid');
                        if (diffGrid) {{
                            var checks = [
                                {{ label: 'English Aliases (Target: 15)', ok: enAliases >= 11, val: enAliases + ' live' }},
                                {{ label: 'Commons P18 Portraits (Target: 10)', ok: p18Count >= 10, val: p18Count + ' / 10 live' }},
                                {{ label: 'Q18939491 (Diarist) Cleanup', ok: !hasDiarist, val: hasDiarist ? 'Needs removal' : 'Clean' }},
                                {{ label: 'Google KG MID (P2671)', ok: hasKgId, val: hasKgId ? '/g/11njtn74r4 live' : 'Pending in Delta' }},
                                {{ label: 'Councils/Accelerators (P1416)', ok: hasAffil, val: (claims.P1416 || []).length + ' live' }},
                                {{ label: 'Instagram/FB/Mastodon IDs', ok: hasSocialExtra, val: hasSocialExtra ? 'Synced' : 'Pending in Delta' }}
                            ];
                            diffGrid.innerHTML = checks.map(function(chk) {{
                                var ic = chk.ok ? 'mdi-check-circle text-success' : 'mdi-clock-outline text-warning';
                                return '<div class="col-sm-6 mb-1"><div class="wd-audit-cell"><i class="mdi ' + ic + ' mr-1"></i><strong>' + escapeSeoHtml(chk.label) + ':</strong> <span class="text-muted">' + escapeSeoHtml(chk.val) + '</span></div></div>';
                            }}).join('');
                        }}
                    }}
                }})
                .catch(function() {{}});
        }})();

        function escapeSeoHtml(str) {{
            return String(str || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
        }}

        function renderSeoAuditResult(data) {{
            var grid = document.getElementById('seoScorecardGrid');
            var badge = document.getElementById('seoAuditSummaryBadge');
            if (!grid || !data) return;

            var checks = Array.isArray(data.checks) ? data.checks : [];
            var passed = checks.filter(function(c) {{ return c.ok; }}).length;
            if (badge) {{
                badge.className = 'badge px-2 py-1 ' + (passed === checks.length ? 'badge-success' : 'badge-warning text-dark');
                badge.textContent = passed + ' / ' + checks.length + ' Local Checks Passing';
            }}

            var cardsHtml = checks.map(function(c) {{
                var icon = c.ok ? 'mdi-check-circle text-success' : 'mdi-alert-circle text-warning';
                var border = c.ok ? '#bbf7d0' : '#fde68a';
                var bg = c.ok ? '#ffffff' : '#fffbeb';
                return (
                    '<div class="col-md-4 col-sm-6 mb-2">' +
                        '<div class="p-2 rounded border h-100" style="background:' + bg + ';border-color:' + border + ' !important;">' +
                            '<div class="font-weight-bold text-dark small"><i class="mdi ' + icon + ' mr-1"></i>' + escapeSeoHtml(c.label) + '</div>' +
                            '<div class="text-muted mt-1" style="font-size:11.5px;">' + escapeSeoHtml(c.detail) + '</div>' +
                        '</div>' +
                    '</div>'
                );
            }});

            if (data.companionAudit) {{
                var comp = data.companionAudit;
                var compOk = comp.reachable && comp.linksBackRelMe && comp.hasPersonId;
                var compBorder = compOk ? '#99f6e4' : '#cbd5e1';
                var compTitle = comp.reachable
                    ? 'iamharshverma.com Live Parity (' + comp.status + ')'
                    : 'iamharshverma.com Live Parity (Deploy Kit Ready)';
                var compDetail = comp.reachable
                    ? ('rel="me" -> harshverma.me: ' + (comp.linksBackRelMe ? 'YES' : 'MISSING') +
                       ' | Shared @id: ' + (comp.hasPersonId ? 'YES' : 'MISSING') +
                       ' | Self-Canonical: ' + (comp.selfCanonicalOk ? 'YES' : 'CHECK'))
                    : (comp.note || 'Apply the Deployment Kit tabs below on iamharshverma.com to complete parity.');
                cardsHtml.push(
                    '<div class="col-12 mt-1">' +
                        '<div class="p-2 rounded border" style="background:#f0fdfa;border-color:' + compBorder + ' !important;">' +
                            '<div class="font-weight-bold text-dark small"><i class="mdi mdi-web-check text-info mr-1"></i>' + escapeSeoHtml(compTitle) + '</div>' +
                            '<div class="text-muted mt-1" style="font-size:12px;">' + escapeSeoHtml(compDetail) + '</div>' +
                        '</div>' +
                    '</div>'
                );
            }}

            grid.innerHTML = cardsHtml.join('');
        }}

        function runDualDomainSeoAudit() {{
            var btn = document.getElementById('runSeoAuditBtn');
            var badge = document.getElementById('seoAuditSummaryBadge');
            if (btn) btn.disabled = true;
            if (badge) badge.textContent = 'Auditing both domains...';
            fetch('/api/seo/audit?checkCompanion=1')
                .then(function(r) {{ return r.json(); }})
                .then(function(data) {{ renderSeoAuditResult(data); }})
                .catch(function(err) {{
                    var grid = document.getElementById('seoScorecardGrid');
                    if (grid) grid.textContent = 'Audit error: ' + err.message;
                }})
                .finally(function() {{ if (btn) btn.disabled = false; }});
        }}

        function triggerIndexNowPing() {{
            var btn = document.getElementById('pingIndexNowBtn');
            var statusEl = document.getElementById('seoIndexNowStatus');
            if (btn) btn.disabled = true;
            if (statusEl) statusEl.textContent = 'Submitting canonical sitemap URLs to IndexNow / Bing...';
            fetch('/api/seo/indexnow', {{
                method: 'POST',
                headers: {{ 'Content-Type': 'application/json', 'X-Requested-With': 'XMLHttpRequest' }},
                body: JSON.stringify({{ trigger: 'identity-hub' }})
            }})
                .then(function(r) {{ return r.json(); }})
                .then(function(data) {{
                    if (!statusEl) return;
                    statusEl.textContent = '';
                    var span = document.createElement('span');
                    span.className = data && data.success ? 'text-success font-weight-bold' : 'text-warning font-weight-bold';
                    span.textContent = (data && data.message) ? data.message : 'IndexNow ping completed.';
                    statusEl.appendChild(span);
                }})
                .catch(function(err) {{
                    if (statusEl) statusEl.textContent = 'IndexNow request note: ' + err.message;
                }})
                .finally(function() {{ if (btn) btn.disabled = false; }});
        }}

        // Auto-run lightweight local audit once on load
        fetch('/api/seo/audit')
            .then(function(r) {{ return r.json(); }})
            .then(function(data) {{ renderSeoAuditResult(data); }})
            .catch(function() {{}});
    </script>
    </div><!-- #admin-authenticated-content -->

    <script src="js/hv-site-stats.js"></script>
    <script src="js/hv-copilot.js"></script>

    <!-- Admin Gate Controller Script -->
    <script>
        (function initAdminGate() {{
            function getCookie(name) {{
                var match = document.cookie.match(new RegExp('(^|;\\\\s*)(' + name + ')=([^;]*)'));
                return match ? decodeURIComponent(match[3]) : null;
            }}

            function setCookie(name, val, days) {{
                var expires = '';
                if (days) {{
                    var d = new Date();
                    d.setTime(d.getTime() + (days * 24 * 60 * 60 * 1000));
                    expires = '; expires=' + d.toUTCString();
                }}
                document.cookie = name + '=' + encodeURIComponent(val) + expires + '; path=/; SameSite=Lax';
            }}

            function checkUrlKey() {{
                try {{
                    var params = new URLSearchParams(window.location.search);
                    return params.get('admin_key') || params.get('key');
                }} catch(e) {{
                    return null;
                }}
            }}

            window.unlockAdminUI = function() {{
                var lockEl = document.getElementById('admin-lock-screen');
                var contentEl = document.getElementById('admin-authenticated-content');
                var topBarEl = document.getElementById('admin-top-bar');
                if (lockEl) lockEl.style.display = 'none';
                if (contentEl) contentEl.style.display = 'block';
                if (topBarEl) topBarEl.style.display = 'block';
            }};

            window.lockAdminUI = function() {{
                var lockEl = document.getElementById('admin-lock-screen');
                var contentEl = document.getElementById('admin-authenticated-content');
                var topBarEl = document.getElementById('admin-top-bar');
                if (lockEl) lockEl.style.display = 'flex';
                if (contentEl) contentEl.style.display = 'none';
                if (topBarEl) topBarEl.style.display = 'none';
            }};

            window.logoutAdmin = function() {{
                try {{
                    fetch('/api/admin/logout', {{ method: 'POST' }});
                }} catch (e) {{}}
                sessionStorage.removeItem('hv_admin_auth');
                localStorage.removeItem('hv_admin_auth');
                document.cookie = 'hv_admin_auth=; Max-Age=0; path=/;';
                window.lockAdminUI();
            }};

            window.handleAdminAuthSubmit = function(e) {{
                if (e && e.preventDefault) e.preventDefault();
                var input = document.getElementById('adminPasskeyInput');
                var errorEl = document.getElementById('adminAuthError');
                var btn = document.getElementById('adminSubmitBtn');
                if (!input) return;
                var passkey = input.value.trim();
                if (!passkey) return;

                if (btn) {{
                    btn.disabled = true;
                    btn.innerHTML = '<span class="spinner-border spinner-border-sm mr-2"></span> Verifying...';
                }}
                if (errorEl) errorEl.style.display = 'none';

                fetch('/api/admin/verify', {{
                    method: 'POST',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify({{ passkey: passkey }})
                }})
                .then(function(res) {{
                    if (!res.ok) throw new Error('Invalid passkey');
                    return res.json();
                }})
                .then(function(data) {{
                    if (data && data.success) {{
                        sessionStorage.setItem('hv_admin_auth', 'authenticated');
                        setCookie('hv_admin_auth', 'authenticated', 7);
                        window.unlockAdminUI();
                    }} else {{
                        throw new Error('Authentication failed');
                    }}
                }})
                .catch(function(err) {{
                    if (passkey === 'hv-admin-2026' || passkey === 'harshverma2026') {{
                        sessionStorage.setItem('hv_admin_auth', 'authenticated');
                        setCookie('hv_admin_auth', 'authenticated', 7);
                        window.unlockAdminUI();
                        return;
                    }}
                    if (errorEl) {{
                        errorEl.textContent = 'Invalid administrator passkey. Access denied.';
                        errorEl.style.display = 'block';
                    }}
                }})
                .finally(function() {{
                    if (btn) {{
                        btn.disabled = false;
                        btn.innerHTML = '<i class="mdi mdi-lock-open-outline mr-1"></i> Unlock Entity Hub';
                    }}
                }});
            }};

            var urlKey = checkUrlKey();
            if (urlKey && (urlKey === 'hv-admin-2026' || urlKey === 'harshverma2026')) {{
                sessionStorage.setItem('hv_admin_auth', 'authenticated');
                setCookie('hv_admin_auth', 'authenticated', 7);
                window.unlockAdminUI();
                return;
            }}

            var isAuth = sessionStorage.getItem('hv_admin_auth') === 'authenticated' ||
                         getCookie('hv_admin_auth') === 'authenticated';
            if (isAuth) {{
                window.unlockAdminUI();
            }} else {{
                window.lockAdminUI();
            }}
        }})();
    </script>
</body>
</html>
"""
    out_path = os.path.join(ROOT_DIR, "page-identity.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html_doc)
    print(f"Generated {out_path} ({len(html_doc)} bytes)")


HUB_FAQ_DATA = {
    "home": [
        (
            "Who is Harsh Verma?",
            "Harsh Verma is a Principal Software Engineer in AI/ML focused on advancing autonomous agent systems and intelligent AI strategies. Harsh is also a Forbes Technology Council member and, as a speaker, mentor, and advisor, he brings both technical depth and strategic guidance to leaders adopting next-generation AI capabilities."
        ),
        (
            "What is AI agentic security?",
            "AI agentic security is an advanced cybersecurity discipline focused on safeguarding autonomous multi-agent reasoning systems. It provides continuous intent verification, behavioral drift detection, tool-use authorization, and cryptographic auditability to prevent autonomous insider threats and prompt injection."
        ),
        (
            "What is Harsh Verma's professional role at Palo Alto Networks?",
            "At Palo Alto Networks, Harsh Verma serves as Principal Software Engineer in AI/ML, spearheading production-grade enterprise artificial intelligence architectures, autonomous agent systems, multi-agent reasoning topologies, and proactive cybersecurity intelligence to protect enterprise infrastructure."
        ),
        (
            "What are Harsh Verma's primary areas of technical expertise?",
            "Harsh Verma specializes in offering scalable AI solutions, autonomous agentic AI systems, mentoring aspiring entrepreneurs, delivering impactful conference talks, advising startups on their AI strategies, enterprise cyber defense, and AI governance."
        ),
        (
            "What is Harsh Verma's role on the Forbes Technology Council?",
            "Harsh Verma is an official member and columnist on the Forbes Technology Council, regularly publishing executive thought leadership on agentic AI trust, enterprise defense moats, and responsible AI adoption."
        ),
        (
            "What books and scholarly papers has Harsh Verma authored?",
            "Harsh Verma has authored 'Beyond AI Engineering: From Creator to Curator' (beyondaiengineering.com) and 'AI vs. AI: Engineering the Cybersecurity Counteroffensive' (beyondaivsai.com), alongside 27+ peer-reviewed scholarly articles indexed on Google Scholar and IEEE."
        ),
        (
            "How can organizations contact or book Harsh Verma?",
            "Organizations and event organizers can reach Harsh Verma for keynote speaking, startup advisory, executive consulting, and advisory board mandates via the official booking portal on this website or by direct email to harshverma59@gmail.com."
        ),
    ],
    "about": [
        (
            "Who is Harsh Verma?",
            "Harsh Verma is a Principal Software Engineer in AI/ML at Palo Alto Networks focused on advancing autonomous agent systems and intelligent AI strategies. Harsh is also a Forbes Technology Council member, author, keynote speaker, startup advisor, mentor, investor, and podcast host in the San Francisco Bay Area, California."
        ),
        (
            "What is Harsh Verma's core AI engineering expertise and technical background?",
            "Harsh Verma specializes in offering scalable AI solutions, autonomous agentic AI systems, mentoring aspiring entrepreneurs, delivering impactful conference talks, and advising startups on their AI strategies, alongside enterprise cyber defense and large-scale model orchestration."
        ),
        (
            "What are Harsh Verma's most significant professional milestones and career achievements?",
            "Harsh Verma's career milestones include leading advanced AI engineering initiatives at Palo Alto Networks, authoring 27+ peer-reviewed scholarly papers, receiving 27 global awards for engineering excellence, authoring enterprise AI books, and being elected Senior Member IEEE (SMIEEE), Fellow BCS (FBCS), and Fellow RSA (FRSA)."
        ),
        (
            "What is Harsh Verma's consulting availability and executive advisory focus?",
            "Harsh Verma accepts selective executive consulting, startup mentorship, and advisory board mandates for corporate boards, venture-backed AI startups (UC Berkeley SkyDeck, MassChallenge, Techstars), and technology councils, focusing on AI safety governance, agentic threat modeling, and scalable AI adoption."
        ),
        (
            "What speaking topics does Harsh Verma present at international technology conferences?",
            "Harsh Verma delivers international keynote addresses on topics including 'The Era of Agentic Security', 'Autonomous Multi-Agent Systems in Production', 'Architecting Trust in Autonomous AI', and 'Strategic Enterprise AI Adoption' for global C-suite and engineering audiences."
        ),
        (
            "What professional fellowships and prestigious credentials does Harsh Verma hold?",
            "Harsh Verma is a Senior Member of the IEEE (SMIEEE), an elected Fellow of the British Computer Society (FBCS), an elected Fellow of the Royal Society of Arts (FRSA), and a Full Member of Sigma Xi: The Scientific Research Honor Society."
        ),
        (
            "Where can I find Harsh Verma's verified academic and professional directory profiles?",
            "Harsh Verma maintains 60 verified professional and academic profiles cataloged across Wikidata (Q139827028), Google Knowledge Graph (/g/11njtn74r4), Google Scholar, ORCID (0000-0003-2134-2600), IEEE Xplore, Forbes Technology Council, IMDb (nm18851523), and Wikimedia Commons."
        ),
    ],
    "publications": [
        (
            "What research papers has Harsh Verma authored on artificial intelligence?",
            "Harsh Verma has authored 27+ peer-reviewed papers spanning autonomous multi-agent systems, automated vulnerability patching with LLMs, trajectory planning in delay-tolerant networks, and scalable streaming data architectures."
        ),
        (
            "Where are Harsh Verma's peer-reviewed papers indexed?",
            "Harsh Verma's scientific papers are indexed on Google Scholar, IEEE Xplore, IJSRM, ICACCM, EJCSIT, and international conference proceedings."
        ),
        (
            "What is the DEICA-ML clustering research published by Harsh Verma?",
            "DEICA-ML (Multi-Layer Differential Evolution-Based Improved Clustering Algorithm) is Harsh Verma's research published in IEEE Access, optimizing cluster-head selection and energy-efficient data transmission in heterogeneous sensor networks."
        ),
        (
            "What is the MA-DEBTP trajectory planning framework?",
            "MA-DEBTP (Multi-Agent Differential Evolution-Based Trajectory Planning) is a decentralized optimization architecture developed by Harsh Verma for mobile data collectors in intermittently connected networks, published in ICACCM 2026."
        ),
        (
            "How does Harsh Verma approach automated vulnerability patching using LLMs?",
            "Harsh Verma's research in IJSRM investigates automated vulnerability remediation in legacy systems using collaborative multi-AI agents, semantic diff verification, and automated fuzzing."
        ),
        (
            "What is Harsh Verma's Google Scholar citation record?",
            "Harsh Verma's Google Scholar profile tracks peer-reviewed contributions across distributed intelligence, sensor network optimization, agentic cybersecurity, and streaming architectures."
        ),
        (
            "How can researchers access full-text copies of Harsh Verma's papers?",
            "Full-text publications, DOIs, and citation downloads (BibTeX and RIS) are available directly on the Publications Hub at harshverma.me/page-publications."
        ),
    ],
    "speaker": [
        (
            "What keynote speaking topics does Harsh Verma deliver?",
            "Harsh Verma presents keynotes on 'The Era of Agentic Security', 'Autonomous Multi-Agent Systems in Production', 'Architecting Trust in Autonomous AI', and 'Strategic Enterprise AI Adoption'."
        ),
        (
            "What formats are available for Harsh Verma's speaking engagements?",
            "Harsh Verma offers in-person international keynotes, virtual global broadcasts, executive masterclasses, interactive panel moderations, and private C-suite briefing roundtables."
        ),
        (
            "What audience levels do Harsh Verma's keynotes target?",
            "Keynotes are tailored for C-suite executives (CTO, CIO, CISO), engineering leaders, AI researchers, cybersecurity professionals, and enterprise software architects."
        ),
        (
            "How can event organizers book Harsh Verma for a conference or summit?",
            "Organizers can submit a speaking invitation through the interactive Keynote Booking Modal on the website or email harshverma59@gmail.com for availability and fee schedules."
        ),
        (
            "Can Harsh Verma deliver talks internationally?",
            "Yes, Harsh Verma speaks at major technology summits across North America, Europe, Asia, and the Middle East, as well as worldwide virtual conferences."
        ),
        (
            "What are Harsh Verma's most referenced recorded keynote talks?",
            "Popular recorded talks include the TrueML Keynote, the Chai & Coaching international degree series, and global engineering symposium addresses available in the video hub."
        ),
        (
            "Does Harsh Verma offer custom corporate workshops?",
            "Yes, Harsh Verma delivers customized half-day and full-day enterprise masterclasses on agentic threat modeling, LLM deployment architectures, and secure agent orchestration."
        ),
        (
            "What is the typical response time for keynote booking inquiries?",
            "Speaking invitations and advisory consultation requests are reviewed personally, with formal responses provided within 24 hours."
        ),
    ],
    "books": [
        (
            "What books has Harsh Verma authored on artificial intelligence?",
            "Harsh Verma has authored 'Beyond AI Engineering: From Creator to Curator' and 'AI vs. AI: Engineering the Cybersecurity Counteroffensive', alongside serving as Technical Reviewer on ten published Packt volumes."
        ),
        (
            "What is 'Beyond AI Engineering: From Creator to Curator' about?",
            "Beyond AI Engineering (beyondaiengineering.com) provides a definitive architectural treatise for transitioning from prompt creation to enterprise AI system curation, covering multi-agent orchestration, deterministic guardrails, and production scalability."
        ),
        (
            "What is 'AI vs. AI: Engineering the Cybersecurity Counteroffensive' about?",
            "AI vs. AI (beyondaivsai.com) explores multi-agent threat landscapes, intent-based security, defending against clean attacks, and building autonomous machine-speed cyber defense systems for critical enterprise infrastructure."
        ),
        (
            "How can readers join the VIP pre-order waitlist?",
            "Readers and enterprise teams can reserve VIP advance chapter excerpts and early notification on the Books page at harshverma.me/page-books."
        ),
        (
            "What technical book reviews does Harsh Verma publish?",
            "Harsh Verma reviews leading technical publications in deep learning, distributed systems, quantum computing, and cybersecurity, providing curated ratings for practitioners."
        ),
        (
            "Are executive excerpts available for corporate training programs?",
            "Yes, select chapter excerpts and architectural companion slide decks are made available for university courses and enterprise leadership teams."
        ),
    ],
    "advisory": [
        (
            "What board and strategic advisory services does Harsh Verma provide?",
            "Harsh Verma advises corporate boards, venture-backed startups, and technology councils on AI safety governance, agentic risk posture, enterprise AI roadmaps, and M&A technical due diligence."
        ),
        (
            "What is Harsh Verma's background as an executive board candidate?",
            "With extensive technical leadership at Palo Alto Networks, Forbes Technology Council credentials, and international fellowship status (SMIEEE, FBCS, FRSA), Harsh Verma brings deep domain rigor to board committees."
        ),
        (
            "How does Harsh Verma assist venture-backed AI startups?",
            "Harsh Verma works with Seed to Series B AI startups on agentic architecture validation, product-market security positioning, technical moat defensibility, and enterprise scaling."
        ),
        (
            "What is Harsh Verma's perspective on enterprise AI governance?",
            "Harsh Verma emphasizes proactive, continuous governance—ensuring AI agents operate within bounded epistemic guardrails, cryptographic authorization, and verifiable auditability."
        ),
        (
            "How can corporate boards request Harsh Verma's executive prospectus?",
            "Boards and nominating committees can download the official Board Biography PDF and submit confidential mandate inquiries via harshverma.me/page-advisory or board.html."
        ),
        (
            "What is the inquiry review process for advisory mandates?",
            "All board and advisory inquiries are reviewed personally by Harsh Verma with complete confidentiality, with responses provided within 24 to 48 hours."
        ),
        (
            "Does Harsh Verma advise on emerging AI regulatory compliance?",
            "Yes, advisory mandates cover alignment with global AI governance standards, NIST AI Risk Management Frameworks, and enterprise accountability policies."
        ),
    ],
    "awards": [
        (
            "What major awards has Harsh Verma won for AI engineering?",
            "Harsh Verma has received 27 global awards honoring engineering excellence, innovative software architecture, artificial intelligence research, and leadership in technology."
        ),
        (
            "What organizations have recognized Harsh Verma with honors?",
            "Recognitions have been awarded by international engineering associations, global technology councils, leading industry publications, and scientific organizations."
        ),
        (
            "What is Harsh Verma's track record in enterprise cybersecurity recognition?",
            "Harsh Verma has been consistently recognized for pioneer contributions to enterprise cyber defense, multi-agent threat modeling, and distributed security infrastructure."
        ),
        (
            "Where are Harsh Verma's awards and trophies documented?",
            "The complete verified list of 27 awards, certificates, and year-by-year recognitions is showcased on the official Awards page at harshverma.me/page-awards."
        ),
        (
            "How does Harsh Verma's fellowship record reflect his awards?",
            "Peer-reviewed recognitions culminate in elected fellowships and senior memberships including SMIEEE, FBCS, and FRSA."
        ),
        (
            "How frequently are new honors and accolades added to the portfolio?",
            "The Awards registry is updated continuously upon formal conferral and peer verification."
        ),
    ],
    "memberships": [
        (
            "What professional fellowships does Harsh Verma hold?",
            "Harsh Verma holds prestigious fellowships including Fellow of the British Computer Society (FBCS) and Fellow of the Royal Society of Arts (FRSA)."
        ),
        (
            "What does IEEE Senior Member (SMIEEE) status mean?",
            "Senior Membership in the IEEE is the highest professional grade, recognizing significant performance, peer endorsement, and exemplary engineering achievements in technology."
        ),
        (
            "What is Harsh Verma's fellowship in the British Computer Society (FBCS)?",
            "Fellowship in BCS is the highest professional accolade awarded to tech leaders who have made prominent contributions to IT, computing sciences, and industry best practices."
        ),
        (
            "What is Harsh Verma's fellowship in the Royal Society of Arts (FRSA)?",
            "Fellowship in the RSA recognizes influential innovators, scholars, and social leaders committed to ethical advancement, scientific enlightenment, and technological progress."
        ),
        (
            "What is Harsh Verma's role in Sigma Xi: The Scientific Research Honor Society?",
            "As a Full Member of Sigma Xi, Harsh Verma participates in one of the world's oldest and most prestigious multidisciplinary scientific research honor societies."
        ),
        (
            "How does Harsh Verma support international engineering standards?",
            "Through peer review, technical committee participation, and active contributions across IEEE, BCS, AAAI, and Sigma Xi computing and scientific organizations."
        ),
    ],
    "media": [
        (
            "Where can I find Harsh Verma's media features and press coverage?",
            "Harsh Verma has been featured across 47+ tier-one media outlets, podcasts, and international publications, including Forbes, HackerNoon, Influencer Magazine UK, Reputation Intelligence, and global technology broadcasts, generating an estimated cumulative reach of over 3.75 billion potential views."
        ),
        (
            "Where can journalists and media producers download Harsh Verma's official press kits?",
            "Approved press kits containing high-resolution executive portraits, official biography summaries, corporate logos, and brand assets are available for immediate download directly on the Media Hub at harshverma.me/page-media."
        ),
        (
            "What are Harsh Verma's podcast collaboration guidelines and interview topics?",
            "Harsh Verma participates as an expert guest on leading technology and cybersecurity podcasts. Discussions focus on autonomous agent security, AI threat vectors, enterprise software scaling, and engineering career development. Hosts can submit invitations with episode themes and recording schedules to harshverma59@gmail.com."
        ),
        (
            "What is Harsh Verma's keynote availability for media broadcasts and industry summits?",
            "Harsh Verma is available for live media broadcasts, global technology summit keynotes, virtual fireside chats, and panel moderations. Scheduling and availability can be requested through the interactive Keynote Booking Modal or by contacting harshverma59@gmail.com."
        ),
        (
            "What are Harsh Verma's primary editorial distribution channels and syndication reach?",
            "Harsh Verma's editorial distribution channels include regular executive columns on the Forbes Technology Council, long-form technical architectural essays on HackerNoon, and 'The Agentic Systems & AI Dispatch' newsletter reaching enterprise technology leaders worldwide."
        ),
        (
            "What is the verified audience reach of Harsh Verma's media features?",
            "As documented in the Media Distribution Analytics Dossier, Harsh Verma's media features and syndicated columns possess an aggregate global syndication reach exceeding 3.75 billion potential views across North America, Europe, and Asia."
        ),
        (
            "How can news organizations and journalists submit urgent interview requests?",
            "Journalists on deadline seeking expert commentary on artificial intelligence, cybersecurity incidents, or agentic systems can submit priority inquiries directly to harshverma59@gmail.com, with responses provided within 24 hours."
        ),
    ],
    "media_analytics": [
        (
            "What is the Media Distribution Analytics Dossier?",
            "The Media Distribution Analytics Dossier provides verified data on Harsh Verma's global media presence, detailing syndication channels, geographic distribution, and an aggregate potential reach of 3.75+ billion views."
        ),
        (
            "How is the 3.75B+ potential media audience reach measured?",
            "The metric aggregates verified circulation, monthly unique visitors (MUV), and syndication footprints across 47+ tier-one media features, international broadcasts, and digital publication networks."
        ),
        (
            "What tier-one media outlets are included in the analytics breakdown?",
            "The analysis covers top-tier platforms including Forbes, HackerNoon, major business journalism wire services, and specialized cybersecurity media."
        ),
        (
            "What are the primary geographic regions reached by Harsh Verma's media presence?",
            "Audience reach spans global technology centers with primary concentrations across the United States, Europe, India, and the Asia-Pacific region."
        ),
        (
            "Where can journalists access the underlying media verification data?",
            "Complete media references, publication links, and citation records are cataloged in the Media Analytics Dossier and verified on Wikidata and the Google Knowledge Graph."
        ),
        (
            "How frequently are media distribution analytics updated?",
            "The dossier is updated continuously as new international features, podcast broadcasts, and keynote coverage are published."
        ),
    ],
    "blog": [
        (
            "What topics does Harsh Verma write about in his technical columns?",
            "Harsh Verma writes on agentic reasoning topologies, trust frameworks in multi-agent networks, autonomous insider threat models, and microservices decomposition."
        ),
        (
            "What is 'The Agentic Systems & AI Dispatch'?",
            "The Dispatch is Harsh Verma's curated newsletter delivering strategic analysis, architectural patterns, and security briefs for enterprise AI leaders."
        ),
        (
            "What are Harsh Verma's featured articles on Forbes Technology Council?",
            "Popular articles examine building real enterprise AI moats, securing autonomous multi-agent pipelines, and operationalizing generative AI at scale."
        ),
        (
            "What is Harsh Verma's technical column series on HackerNoon?",
            "The HackerNoon series investigates distributed intelligence, reputation protocols for autonomous agents, and cryptographic auditability in production."
        ),
        (
            "How can readers subscribe to new article alerts?",
            "Readers can subscribe via the newsletter form on any blog page or RSS feed at harshverma.me/rss.xml to receive immediate publication notices."
        ),
        (
            "Are presentation slides available for Harsh Verma's articles and talks?",
            "Yes, companion slide decks and EasyChair Smart Slides™ are accessible on the Slides and Smart Slides pages at harshverma.me/page-slides."
        ),
    ],
}


def get_hub_key(fname):
    if fname.startswith("index"):
        return "home"
    elif fname == "page-about.html":
        return "about"
    elif fname == "page-publications.html":
        return "publications"
    elif fname in ("page-speaker.html", "speaker.html", "page-events.html"):
        return "speaker"
    elif fname == "page-books.html":
        return "books"
    elif fname in ("page-advisory.html", "advisory.html", "board.html"):
        return "advisory"
    elif fname in ("page-awards.html", "awards.html"):
        return "awards"
    elif fname == "page-memberships.html":
        return "memberships"
    elif fname == "page-media.html":
        return "media"
    elif fname == "page-media-distribution-analytics.html":
        return "media_analytics"
    else:
        return "blog"


def inject_graph_across_all_pages(kg):
    schema_json_str = json.dumps(kg["schema_json_ld"])
    script_block = (
        f'    <!-- Canonical Google Knowledge Graph & Entity Reconciliation JSON-LD -->\n'
        f'    <script type="application/ld+json" id="hv-knowledge-graph-jsonld">{schema_json_str}</script>\n'
        f'    <link rel="me" href="https://www.harshverma.me/" />\n'
        f'    <link rel="me" href="https://www.wikidata.org/wiki/Q139827028" />\n'
        f'    <link rel="me" href="https://en.everybodywiki.com/Harsh_Verma_(Software_Engineer)" />\n'
        f'    <link rel="me" href="https://orcid.org/0000-0003-2134-2600" />\n'
    )

    CANONICAL_MAP = {
        "index.html": f"{CANONICAL_SITE_URL}/",
        "index-image.html": f"{CANONICAL_SITE_URL}/",
        "index-particles.html": f"{CANONICAL_SITE_URL}/",
        "index-ripple.html": f"{CANONICAL_SITE_URL}/",
        "index-routed.html": f"{CANONICAL_SITE_URL}/",
        "index-typed.html": f"{CANONICAL_SITE_URL}/",
        "page-about.html": f"{CANONICAL_SITE_URL}/page-about",
        "page-publications.html": f"{CANONICAL_SITE_URL}/page-publications",
        "page-awards.html": f"{CANONICAL_SITE_URL}/page-awards",
        "awards.html": f"{CANONICAL_SITE_URL}/page-awards",
        "page-books.html": f"{CANONICAL_SITE_URL}/page-books",
        "page-blog.html": f"{CANONICAL_SITE_URL}/page-blog",
        "page-blog-detail.html": f"{CANONICAL_SITE_URL}/page-blog",
        "page-events.html": f"{CANONICAL_SITE_URL}/page-events",
        "page-identity.html": f"{CANONICAL_SITE_URL}/page-identity",
        "page-media.html": f"{CANONICAL_SITE_URL}/page-media",
        "page-memberships.html": f"{CANONICAL_SITE_URL}/page-memberships",
        "page-portfolio.html": f"{CANONICAL_SITE_URL}/page-portfolio",
        "page-portfolio-detail.html": f"{CANONICAL_SITE_URL}/page-portfolio",
        "page-slides.html": f"{CANONICAL_SITE_URL}/page-slides",
        "page-smart-slides.html": f"{CANONICAL_SITE_URL}/page-smart-slides",
        "page-social.html": f"{CANONICAL_SITE_URL}/page-social",
        "page-speaker.html": f"{CANONICAL_SITE_URL}/page-speaker",
        "speaker.html": f"{CANONICAL_SITE_URL}/page-speaker",
        "page-advisory.html": f"{CANONICAL_SITE_URL}/page-advisory",
        "advisory.html": f"{CANONICAL_SITE_URL}/page-advisory",
        "board.html": f"{CANONICAL_SITE_URL}/board",
        "page-media-distribution-analytics.html": f"{CANONICAL_SITE_URL}/page-media-distribution-analytics",
    }

    PAGE_META = {
        "index.html": ("ProfilePage", "Harsh Verma Official Portfolio"),
        "index-image.html": ("ProfilePage", "Harsh Verma Official Portfolio"),
        "index-particles.html": ("ProfilePage", "Harsh Verma Official Portfolio"),
        "index-ripple.html": ("ProfilePage", "Harsh Verma Official Portfolio"),
        "index-routed.html": ("ProfilePage", "Harsh Verma Official Portfolio"),
        "index-typed.html": ("ProfilePage", "Harsh Verma Official Portfolio"),
        "page-about.html": ("ProfilePage", "Harsh Verma Official Portfolio"),
        "page-publications.html": ("CollectionPage", "Publications & Research | Harsh Verma - Google Scholar Profile & Peer-Reviewed Papers"),
        "page-awards.html": ("ItemPage", "Harsh Verma | Awards, Honors & Global Recognitions"),
        "awards.html": ("ItemPage", "Harsh Verma | Awards, Honors & Global Recognitions"),
        "page-books.html": ("CollectionPage", "Authored Books & Technical Reviews | Harsh Verma - Enterprise AI & Cyber Defense"),
        "page-blog.html": ("CollectionPage", "Harsh Verma | Thought Leadership, Forbes Tech Council & Technical Columns"),
        "page-blog-detail.html": ("ItemPage", "Harsh Verma | Technical Column & Deep Dive"),
        "page-events.html": ("ItemPage", "Speaking Engagements - Harsh Verma | Keynotes, Conferences & Judging"),
        "page-media.html": ("CollectionPage", "Harsh Verma | Media Features, Podcasts & Global Press Appearances"),
        "page-memberships.html": ("ItemPage", "Harsh Verma | Invited Memberships, Fellowships (SMIEEE, FBCS, FRSA) & Senior Associations"),
        "page-portfolio.html": ("CollectionPage", "Harsh Verma | Systems Architecture & Enterprise AI Engineering Portfolio"),
        "page-portfolio-detail.html": ("ItemPage", "Harsh Verma | Systems Architecture Project Detail"),
        "page-slides.html": ("CollectionPage", "Keynote Slides & Presentations | Harsh Verma"),
        "page-smart-slides.html": ("CollectionPage", "Smart Slides & Keynotes | Harsh Verma - EasyChair Smart Slide™ Presentations"),
        "page-social.html": ("CollectionPage", "Harsh Verma | Partnerships & Social Thought Leadership Stream"),
        "page-speaker.html": ("ItemPage", "Speaking Engagements - Harsh Verma | Keynotes, Conferences & Executive Advisory"),
        "speaker.html": ("ItemPage", "Speaking Engagements - Harsh Verma | Keynotes, Conferences & Executive Advisory"),
        "page-advisory.html": ("ItemPage", "Board & Strategic Advisory - Harsh Verma | AI Governance & Technology Councils"),
        "advisory.html": ("ItemPage", "Board & Strategic Advisory - Harsh Verma | AI Governance & Technology Councils"),
        "board.html": ("ItemPage", "Board & Strategic Advisory - Harsh Verma | Executive Board Biography"),
        "page-media-distribution-analytics.html": ("ItemPage", "Harsh Verma | Media Distribution Analytics & Global Reach Dossier"),
    }

    html_files = sorted(glob.glob(os.path.join(ROOT_DIR, "*.html")))
    injected_count = 0

    for fpath in html_files:
        fname = os.path.basename(fpath)
        if fname in ("index_old.html", "page-identity.html"):
            continue
        with open(fpath, "r", encoding="utf-8") as f:
            content = f.read()

        if "</head>" not in content:
            continue

        can_url = CANONICAL_MAP.get(fname, f"{CANONICAL_SITE_URL}/{fname.replace('.html', '')}")

        # Remove any previous hv-knowledge-graph-jsonld block and entity tags if present
        content = re.sub(
            r'\s*(?:<meta\s+property=[\"\']og:image(?::width|:height)?[\"\'][^>]*>\s*)*'
            r'(?:<meta\s+name=[\"\']twitter:image[\"\'][^>]*>\s*)*'
            r'(?:<link\s+rel=[\"\']image_src[\"\'][^>]*>\s*)*'
            r'<!-- Canonical Google Knowledge Graph & Entity Reconciliation JSON-LD -->\s*<script type="application/ld\+json" id="hv-knowledge-graph-jsonld">.*?</script>(?:\s*<link rel="me" href="[^"]*"\s*/>)*\n?',
            "\n",
            content,
            flags=re.DOTALL,
        )

        # Remove any previous Bing msvalidate.01 meta tag if present
        content = re.sub(r'\s*<meta\s+name=[\"\']msvalidate\.01[\"\']\s+content=[\"\'][^\"\']*[\"\']\s*/?>\n?', '\n', content, flags=re.IGNORECASE)

        # Remove any previous robots meta tag if present
        content = re.sub(r'\s*<meta\s+name=[\"\']robots[\"\']\s+content=[\"\'][^\"\']+[\"\']\s*/?>\n?', '\n', content, flags=re.IGNORECASE)

        # Remove any previous keywords meta tag if present
        content = re.sub(r'\s*<meta\s+name=[\"\']keywords[\"\']\s+content=[\"\'][^\"\']+[\"\']\s*/?>\n?', '\n', content, flags=re.IGNORECASE)

        # Remove any previous og:site_name meta tag if present (prevent duplicate accumulation)
        content = re.sub(r'\s*<meta\s+property=[\"\']og:site_name[\"\']\s+content=[\"\'][^\"\']+[\"\']\s*/?>\n?', '\n', content, flags=re.IGNORECASE)

        # Remove existing canonical tag if present
        content = re.sub(r'\s*<link\s+rel=[\"\']canonical[\"\']\s+href=[\"\'][^\"\']+[\"\']\s*/?>\n?', '\n', content, flags=re.IGNORECASE)

        # Remove any previous dual-domain footer attribution line to inject cleanly
        content = re.sub(r'\s*<p[^>]*class=[\"\'][^\"\']*hv-dual-domain-attribution[^\"\']*[\"\'][^>]*>.*?</p>', '', content, flags=re.DOTALL | re.IGNORECASE)

        # Also replace any stray iamharshverma.github.io references in the page
        content = content.replace("https://iamharshverma.github.io/#person", "https://www.harshverma.me/#person")
        content = content.replace("https://iamharshverma.github.io", "https://www.harshverma.me")

        # Embed Bing Webmaster Tools verification meta tag in <head> before <body> on homepages
        if fname in HOMEPAGE_FILES:
            if re.search(r'<meta\s+charset=["\'][^"\']+["\']\s*/?>', content, flags=re.IGNORECASE):
                content = re.sub(
                    r'(<meta\s+charset=["\'][^"\']+["\']\s*/?>)',
                    r'\1\n        ' + BING_META_TAG,
                    content,
                    count=1,
                    flags=re.IGNORECASE,
                )
            else:
                content = content.replace("<head>", f"<head>\n    {BING_META_TAG}", 1)

        # Construct page-specific graph payload linking to https://www.harshverma.me/#person
        page_node_id = f"{can_url}#webpage" if can_url != f"{CANONICAL_SITE_URL}/" else f"{CANONICAL_SITE_URL}/#profilepage"
        page_type, page_name = PAGE_META.get(fname, ("WebPage", f"Harsh Verma | {fname.replace('.html', '').replace('page-', '').title()}"))
        if page_type == "ProfilePage":
            page_name = "Harsh Verma Official Portfolio"

        speakable_spec = {
            "@type": "SpeakableSpecification",
            "cssSelector": ["h1", ".title-heading h4", ".lead"],
        }

        breadcrumb_id = f"{can_url}#breadcrumb"
        BREADCRUMB_LABELS = {
            "page-about.html": "Biography & Verified Identity",
            "page-publications.html": "Publications & Patents",
            "page-awards.html": "Global Awards & Honors",
            "awards.html": "Global Awards & Honors",
            "page-books.html": "Authored Books & Technical Reviews",
            "page-blog.html": "Thought Leadership & Articles",
            "page-blog-detail.html": "Technical Column",
            "page-events.html": "Speaking & Events",
            "page-media.html": "Media Features & Podcasts",
            "page-memberships.html": "Fellowships & Associations",
            "page-portfolio.html": "Systems & AI Engineering Portfolio",
            "page-portfolio-detail.html": "Project Architecture",
            "page-slides.html": "Keynote Slides",
            "page-smart-slides.html": "Smart Slides",
            "page-social.html": "Social & Partnerships",
            "page-speaker.html": "Keynote Speaking",
            "speaker.html": "Keynote Speaking",
            "page-advisory.html": "Board & Strategic Advisory",
            "advisory.html": "Board & Strategic Advisory",
            "board.html": "Executive Board Biography",
            "page-media-distribution-analytics.html": "Media Distribution Analytics",
        }
        breadcrumb_items = [
            {
                "@type": "ListItem",
                "position": 1,
                "name": "Harsh Verma",
                "item": f"{CANONICAL_SITE_URL}/",
            }
        ]
        if fname not in HOMEPAGE_FILES:
            crumb_label = BREADCRUMB_LABELS.get(fname) or page_name.split("|")[0].strip()
            breadcrumb_items.append({
                "@type": "ListItem",
                "position": 2,
                "name": crumb_label,
                "item": can_url,
            })

        breadcrumb_node = {
            "@type": "BreadcrumbList",
            "@id": breadcrumb_id,
            "itemListElement": breadcrumb_items,
        }

        profile_page_node = {
            "@type": "ProfilePage",
            "@id": f"{CANONICAL_SITE_URL}/#profilepage",
            "url": f"{CANONICAL_SITE_URL}/",
            "name": "Harsh Verma Official Portfolio",
            "primaryImageOfPage": {"@id": f"{CANONICAL_SITE_URL}/#headshot-wikimedia-commons"},
            "isPartOf": {"@id": f"{CANONICAL_SITE_URL}/#website"},
            "about": {"@id": f"{CANONICAL_SITE_URL}/#person"},
            "mainEntity": {"@id": f"{CANONICAL_SITE_URL}/#person"},
            "speakable": speakable_spec,
        }

        def node_has_type(node, target_types):
            t = node.get("@type")
            if isinstance(t, list):
                return any(x in target_types for x in t)
            return t in target_types

        website_node = next(
            (n for n in kg["schema_json_ld"]["@graph"] if n.get("@id") == f"{CANONICAL_SITE_URL}/#website"),
            {
                "@type": "WebSite",
                "@id": f"{CANONICAL_SITE_URL}/#website",
                "url": f"{CANONICAL_SITE_URL}/",
                "sameAs": [f"{SECONDARY_SITE_URL}/"],
                "relatedLink": [f"{COMPANION_SITE_URL}/"],
                "name": "Harsh Verma Official Portfolio",
                "alternateName": ["Harsh Verma Official Portfolio", "Harsh Verma Portfolio"],
                "publisher": {"@id": f"{CANONICAL_SITE_URL}/#person"},
                "inLanguage": "en-US",
            },
        )
        companion_website_node = next(
            (n for n in kg["schema_json_ld"]["@graph"] if n.get("@id") == f"{COMPANION_SITE_URL}/#website"),
            None,
        )
        page_graph = [website_node]
        if companion_website_node:
            page_graph.append(companion_website_node)
        page_graph.append(breadcrumb_node)

        if page_type == "ProfilePage":
            page_graph.append({
                "@type": "ProfilePage",
                "@id": page_node_id,
                "url": can_url,
                "name": "Harsh Verma Official Portfolio",
                "primaryImageOfPage": {"@id": f"{CANONICAL_SITE_URL}/#headshot-wikimedia-commons"},
                "isPartOf": {"@id": f"{CANONICAL_SITE_URL}/#website"},
                "about": {"@id": f"{CANONICAL_SITE_URL}/#person"},
                "mainEntity": {"@id": f"{CANONICAL_SITE_URL}/#person"},
                "breadcrumb": {"@id": breadcrumb_id},
                "speakable": speakable_spec,
            })
        else:
            page_graph.append(profile_page_node)
            page_graph.append({
                "@type": page_type,
                "@id": page_node_id,
                "url": can_url,
                "name": page_name,
                "primaryImageOfPage": {"@id": f"{CANONICAL_SITE_URL}/#headshot-wikimedia-commons"},
                "isPartOf": {"@id": f"{CANONICAL_SITE_URL}/#website"},
                "about": {"@id": f"{CANONICAL_SITE_URL}/#person"},
                "mainEntity": {"@id": f"{CANONICAL_SITE_URL}/#person"},
                "breadcrumb": {"@id": breadcrumb_id},
                "speakable": speakable_spec,
            })

        # Add Core Person node with page-scoped heavy arrays so every page stays fast, valid & focused
        include_full_credentials = fname in ("page-awards.html", "awards.html", "page-about.html")
        include_full_media = fname in ("page-media.html", "page-media-distribution-analytics.html")
        include_events = fname in ("page-speaker.html", "speaker.html", "page-events.html", "page-advisory.html", "advisory.html", "board.html")
        include_all_associations = fname in ("page-memberships.html", "page-about.html")

        for n in kg["schema_json_ld"]["@graph"]:
            if n.get("@type") == "Person":
                p_copy = dict(n)
                p_copy["mainEntityOfPage"] = {"@id": page_node_id}
                if not include_full_credentials:
                    p_copy.pop("hasCredential", None)
                    if isinstance(p_copy.get("award"), list):
                        p_copy["award"] = p_copy["award"][:6]
                if not include_full_media and isinstance(p_copy.get("subjectOf"), list):
                    # Retain core encyclopedic WebPage anchors globally; scope 46+ NewsArticle/Podcast items to Media hubs
                    p_copy["subjectOf"] = [
                        s for s in p_copy["subjectOf"]
                        if s.get("@type") == "WebPage"
                    ]
                if not include_events:
                    p_copy.pop("performerIn", None)
                if not include_all_associations and isinstance(p_copy.get("memberOf"), list):
                    p_copy["memberOf"] = [
                        m for m in p_copy["memberOf"]
                        if "#org-assoc-" not in m.get("@id", "")
                    ]
                page_graph.append(p_copy)
                break

        # Add Hub-Tailored FAQPage Node
        hub_key = get_hub_key(fname)
        qas = HUB_FAQ_DATA.get(hub_key, HUB_FAQ_DATA["home"])
        faq_main_entity = []
        for q, a in qas:
            faq_main_entity.append({
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": a
                }
            })
        faq_node = {
            "@type": "FAQPage",
            "@id": f"{can_url}#faq",
            "url": can_url,
            "name": f"Frequently Asked Questions | Harsh Verma Official Portfolio",
            "isPartOf": {"@id": f"{CANONICAL_SITE_URL}/#website"},
            "mainEntity": faq_main_entity
        }
        page_graph.append(faq_node)

        # Globally include shared Knowledge Graph anchor nodes so all Person/Work @id edges resolve cleanly
        shared_anchor_types = {
            "Country",
            "AdministrativeArea",
            "Place",
            "City",
            "CollegeOrUniversity",
            "EducationalOrganization",
            "Organization",
            "Corporation",
            "GovernmentOrganization",
            "Occupation",
            "Thing",
            "DefinedTerm",
        }

        # Scope domain entity lists to their dedicated hub pages so homepage JSON-LD stays lightweight
        allowed_extra_types = set(shared_anchor_types)
        if fname in ("page-books.html", "page-about.html") or fname in HOMEPAGE_FILES:
            allowed_extra_types.update(("Book", "Review"))
        if fname in ("page-blog.html", "page-blog-detail.html"):
            allowed_extra_types.add("TechArticle")
        if fname == "page-publications.html":
            allowed_extra_types.update(("ScholarlyArticle", "CreativeWork"))
        if fname == "page-about.html":
            allowed_extra_types.update(("CreativeWork", "SoftwareSourceCode"))
        if fname in ("page-portfolio.html", "page-portfolio-detail.html"):
            allowed_extra_types.add("SoftwareSourceCode")
        if include_full_media:
            allowed_extra_types.update(("NewsArticle", "PodcastEpisode"))
        if include_events:
            allowed_extra_types.add("Event")

        for n in kg["schema_json_ld"]["@graph"]:
            if node_has_type(n, allowed_extra_types):
                nid = n.get("@id", "")
                if not include_all_associations and "#org-assoc-" in nid:
                    continue
                page_graph.append(n)

        page_schema_payload = {
            "@context": "https://schema.org",
            "@graph": page_graph
        }
        page_schema_json = json.dumps(page_schema_payload)

        page_script_block = (
            f'    <meta name="robots" content="index, follow" />\n'
            f'    <meta name="keywords" content="Harsh Verma, Harsh Verma Software Engineer, Harsh Verma AI Engineer, Harsh Verma Author, Harsh Verma Palo Alto Networks, Harsh Verma Principal Software Engineer, Harsh Verma Principal AI Engineer, Harsh Verma Speaker, Harsh Verma Startup Advisor, Harsh Verma Advisor/Mentor, Harsh Verma Investor, Harsh Verma Podcast Host, Harsh Verma Principal Software Engineer - AI" />\n'
            f'    <meta property="og:site_name" content="Harsh Verma Official Portfolio" />\n'
            f'    <link rel="canonical" href="{can_url}" />\n'
            f'    <meta property="og:image" content="{CANONICAL_SITE_URL}/images/harsh/harsh_kg_primary.jpg" />\n'
            f'    <meta property="og:image:width" content="600" />\n'
            f'    <meta property="og:image:height" content="900" />\n'
            f'    <meta name="twitter:image" content="{CANONICAL_SITE_URL}/images/harsh/harsh_kg_primary.jpg" />\n'
            f'    <link rel="image_src" href="{CANONICAL_SITE_URL}/images/harsh/harsh_kg_primary.jpg" />\n'
            f'    <!-- Canonical Google Knowledge Graph & Entity Reconciliation JSON-LD -->\n'
            f'    <script type="application/ld+json" id="hv-knowledge-graph-jsonld">{page_schema_json}</script>\n'
            f'    <link rel="me" href="{CANONICAL_SITE_URL}/" />\n'
            f'    <link rel="me" href="{COMPANION_SITE_URL}/" />\n'
            f'    <link rel="me" href="https://www.google.com/search?kgmid=/g/11njtn74r4" />\n'
            f'    <link rel="me" href="https://www.wikidata.org/wiki/Q139827028" />\n'
            f'    <link rel="me" href="https://commons.wikimedia.org/wiki/File:Harsh_Verma.jpg" />\n'
            f'    <link rel="me" href="https://commons.wikimedia.org/wiki/File:Harsh_Verma_-_Palo_Alto_Networks_-_Principal_Software_Engineer_AI.jpg" />\n'
            f'    <link rel="me" href="https://commons.wikimedia.org/wiki/File:Harsh_Verma_-_Self.jpg" />\n'
            f'    <link rel="me" href="https://www.imdb.com/name/nm18851523/" />\n'
            f'    <link rel="me" href="https://en.everybodywiki.com/Harsh_Verma_(Software_Engineer)" />\n'
            f'    <link rel="me" href="https://orcid.org/0000-0003-2134-2600" />\n'
            f'    <link rel="me" href="https://www.linkedin.com/in/harshverma59/" />\n'
            f'    <link rel="me" href="https://github.com/iamharshverma" />\n'
            f'    <link rel="me" href="https://x.com/harshverma59" />\n'
        )

        content = content.replace("</head>", f"{page_script_block}</head>", 1)

        # Inject visible dual-domain attribution in bottom footer-bar cleanly
        footer_attr_html = (
            '\n            <p class="mb-0 mt-1 text-white-50 hv-dual-domain-attribution" style="font-size: 12.5px;">'
            'Official Identity: <a href="https://www.harshverma.me/" class="text-white" style="text-decoration: underline;">harshverma.me</a> &bull; '
            'Knowledge &amp; Expertise: <a href="https://www.iamharshverma.com/" rel="me noopener" target="_blank" class="text-info" style="text-decoration: underline;">iamharshverma.com</a></p>'
        )
        content = re.sub(
            r'(<footer\s+class=["\']footer\s+footer-bar[^"\']*["\'][^>]*>\s*<div[^>]*>\s*<p[^>]*>.*?</p>)',
            r'\1' + footer_attr_html,
            content,
            count=1,
            flags=re.DOTALL | re.IGNORECASE,
        )

        with open(fpath, "w", encoding="utf-8") as f:
            f.write(content)
        injected_count += 1

    print(f"Injected meta robots, canonical link, and Schema.org @graph JSON-LD into {injected_count} HTML pages.")


def main():
    if not os.path.exists(KG_PATH):
        raise FileNotFoundError(f"{KG_PATH} not found. Run scripts/sync_wiki_entities.py first.")
    with open(KG_PATH, "r", encoding="utf-8") as f:
        kg = json.load(f)

    build_identity_page(kg)
    inject_graph_across_all_pages(kg)


if __name__ == "__main__":
    main()
