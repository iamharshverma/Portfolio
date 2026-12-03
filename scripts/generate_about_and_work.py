#!/usr/bin/env python3
"""
scripts/generate_about_and_work.py
==================================
Generates comprehensive, authoritative JSON files for:
1. data/about.json
2. data/professional_work.json
"""

import os
import json

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

def _count_json(rel_path, default_val):
    p = os.path.join(ROOT_DIR, rel_path)
    if os.path.exists(p):
        try:
            with open(p, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                return len(data)
        except Exception:
            pass
    return default_val


def generate_about_json():
    awards_count = _count_json("awards_data.json", 27)
    papers_count = _count_json("papers_data.json", 27)
    media_count = _count_json("media_data.json", 46)
    profiles_count = _count_json("data/verified_profiles.json", 57)
    assocs_count = _count_json("data/memberships_and_associations.json", 28)
    judging_count = _count_json("data/judging_engagements.json", 25)
    speaking_count = _count_json("data/speaking_engagements.json", 12)
    keynotes_count = _count_json("data/keynote_engagements.json", 12)
    blogs_count = _count_json("data/blog_articles.json", 31)
    social_posts_count = _count_json("data/social_posts.json", 12)

    projects_count, certs_count = 13, 24
    pc_path = os.path.join(DATA_DIR, "projects_certification.json")
    if os.path.exists(pc_path):
        try:
            pc_data = json.load(open(pc_path, "r", encoding="utf-8"))
            projects_count = pc_data.get("summary_stats", {}).get("total_projects", 13)
            certs_count = pc_data.get("summary_stats", {}).get("total_certifications", 24)
        except Exception:
            pass

    slides_decks, slides_total = 10, 169
    sl_path = os.path.join(DATA_DIR, "slides.json")
    if os.path.exists(sl_path):
        try:
            sl_data = json.load(open(sl_path, "r", encoding="utf-8"))
            slides_decks = sl_data.get("total_decks", 10)
            slides_total = sl_data.get("total_slides", 169)
        except Exception:
            pass

    about_data = {
        "metadata": {
            "document_title": "Harsh Verma - Official Executive Profile & About Dossier",
            "version": "2026.2",
            "canonical_url": "https://www.harshverma.me/page-about",
            "last_updated": "2026"
        },
        "person": {
            "name": "Harsh Verma",
            "post_nominals": "FBCS, SMIEEE, FRSA",
            "full_name": "Harsh Verma, FBCS, SMIEEE, FRSA",
            "headline": "Principal Software Engineer in AI | Author | International Keynote Speaker | Forbes Tech Council | Fellow (FBCS) | Senior Member (SMIEEE)",
            "current_role": "Principal Software Engineer (AI)",
            "current_organization": "Palo Alto Networks",
            "organization_url": "https://www.paloaltonetworks.com/",
            "location": "Silicon Valley, California, United States",
            "official_website": "https://www.harshverma.me",
            "email_contact": "contact@harshverma.me",
            "short_bio": f"Harsh Verma is a Principal Software Engineer in AI at Palo Alto Networks, an elected Fellow of the British Computer Society (FBCS), Senior Member of IEEE (SMIEEE), and Forbes Technology Council member. With {papers_count} peer-reviewed papers, 7 patents, 2 authored books, and {awards_count} global awards, he pioneers autonomous agent architectures and enterprise AI cyber defense."
        },
        "authority_identifiers": {
            "wikidata_id": "Q139827028",
            "wikidata_url": "https://www.wikidata.org/wiki/Q139827028",
            "google_knowledge_graph_id": "/g/11njtn74r4",
            "google_kg_url": "https://www.google.com/search?kgmid=/g/11njtn74r4",
            "everybodywiki_url": "https://en.everybodywiki.com/Harsh_Verma_(Software_Engineer)",
            "orcid": "0000-0003-2134-2600",
            "orcid_url": "https://orcid.org/0000-0003-2134-2600",
            "ieee_author_id": "37089143797",
            "ieee_author_url": "https://ieeexplore.ieee.org/author/37089143797",
            "google_scholar_url": "https://scholar.google.com/citations?user=zSt9oRMAAAAJ&hl=en",
            "crunchbase_url": "https://www.crunchbase.com/person/harsh-verma-f153",
            "forbes_profile": "https://www.forbes.com/councils/forbestechcouncil/people/harshverma/",
            "forbes_council_url": "https://councils.forbes.com/profile/Harsh-Verma-Principal-Software-Engineer-AI-Palo-Alto-Networks/2a1e2c7a-5541-4c49-acee-0ec37da532a5",
            "forbes_council_alt_url": "https://councils.forbes.com/profile/Harsh-Verma-Principal-Software-Engineer-Palo-Alto-Networks/30528e57-2e1a-4f51-8664-16a7a0368b6b",
            "bcs_profile": "https://www.bcs.org/membership-and-registrations/our-members/harsh-verma-fbcs",
            "semantic_scholar": "https://www.semanticscholar.org/author/H.-Verma/145004805",
            "researchgate": "https://www.researchgate.net/profile/Harsh-Verma-43",
            "academia_edu": "https://mygsb.academia.edu/harshverma",
            "github": "https://github.com/iamharshverma",
            "linkedin": "https://www.linkedin.com/in/harshverma59/",
            "instagram_aiwithharsh": "https://www.instagram.com/aiwithharsh/",
            "instagram_personal": "https://www.instagram.com/iamharshverma/",
            "easychair_slides": "https://easychair.org/smart-slide/author/v5zJ",
            "links": [
                {"label": "Official Portfolio", "url": "https://www.harshverma.me"},
                {"label": "Wikidata Q139827028", "url": "https://www.wikidata.org/wiki/Q139827028"},
                {"label": "Google Knowledge Graph", "url": "https://www.google.com/search?kgmid=/g/11njtn74r4"},
                {"label": "EverybodyWiki Biography", "url": "https://en.everybodywiki.com/Harsh_Verma_(Software_Engineer)"},
                {"label": "ORCID", "url": "https://orcid.org/0000-0003-2134-2600"},
                {"label": "IEEE Xplore Author", "url": "https://ieeexplore.ieee.org/author/37089143797"},
                {"label": "Google Scholar", "url": "https://scholar.google.com/citations?user=zSt9oRMAAAAJ&hl=en"},
                {"label": "Semantic Scholar", "url": "https://www.semanticscholar.org/author/H.-Verma/145004805"},
                {"label": "ResearchGate", "url": "https://www.researchgate.net/profile/Harsh-Verma-43"},
                {"label": "Academia.edu", "url": "https://mygsb.academia.edu/harshverma"},
                {"label": "Crunchbase", "url": "https://www.crunchbase.com/person/harsh-verma-f153"},
                {"label": "Forbes Technology Council", "url": "https://www.forbes.com/councils/forbestechcouncil/people/harshverma/"},
                {"label": "Forbes Technology Council Executive Profile", "url": "https://councils.forbes.com/profile/Harsh-Verma-Principal-Software-Engineer-Palo-Alto-Networks/30528e57-2e1a-4f51-8664-16a7a0368b6b"},
                {"label": "British Computer Society (FBCS)", "url": "https://www.bcs.org/membership-and-registrations/our-members/harsh-verma-fbcs"},
                {"label": "IFGICT Official Federation", "url": "https://www.ifgict.org"},
                {"label": "Stanford GSB LEAD Executive Program", "url": "https://www.gsb.stanford.edu/exec-ed/programs/stanford-lead"},
                {"label": "GitHub", "url": "https://github.com/iamharshverma"},
                {"label": "LinkedIn", "url": "https://www.linkedin.com/in/harshverma59/"},
                {"label": "Instagram (@aiwithharsh)", "url": "https://www.instagram.com/aiwithharsh/"},
                {"label": "Instagram (@iamharshverma)", "url": "https://www.instagram.com/iamharshverma/"},
                {"label": "EasyChair Smart Slides", "url": "https://easychair.org/smart-slide/author/v5zJ"},
                {"label": "Board Biography PDF", "url": "https://www.harshverma.me/files/Harsh_Verma_Board_Biography.pdf"},
                {"label": "Location (San Francisco Bay Area)", "url": "https://maps.google.com/?q=San+Francisco+Bay+Area+California"}
            ]
        },
        "executive_biographies": {
            "comprehensive_bio": (
                f"Harsh Verma is a Principal Software Engineer in AI at Palo Alto Networks, focused on advancing autonomous "
                f"agent systems, multi-agent reasoning topologies, and intelligent AI defense strategies. As an elected Fellow of "
                f"the British Computer Society (FBCS), Senior Member of the IEEE (SMIEEE), Fellow of the Royal Society of Arts (FRSA), "
                f"and official Forbes Technology Council member, he brings deep technical rigor and strategic guidance to enterprise "
                f"leaders adopting next-generation AI capabilities. Harsh leads the operationalization of responsible, deterministic AI "
                f"systems across Fortune 500 environments, architecting high-scale telemetry ingestion platforms, intelligent multi-agent "
                f"guardrails, and real-time copilot navigation engines. Over his decade-long career spanning ISRO, Hike Messenger, "
                f"Reliance Jio, Worlds, and Hypergiant, he has published {papers_count} peer-reviewed papers across IEEE, Springer, and Oxford University "
                f"Press venues, authored 2 landmark books on autonomous agents and AI cyber defense, and developed an intellectual property "
                f"portfolio of 7 patents (2 granted, 5 filed-pending at Palo Alto Networks)."
            ),
            "speaking_and_event_bio": (
                "Harsh Verma is a Silicon Valley AI systems architect, author, and keynote speaker serving as Principal AI Engineer at "
                "Palo Alto Networks. Recognized globally as an IEEE Senior Member, BCS Fellow, and Forbes Technology Council columnist, "
                "Harsh speaks internationally on autonomous multi-agent systems, machine-speed cybersecurity counteroffensives, and the "
                "evolution from AI creator to AI curator. His work has reached over 3.75 billion people worldwide through tier-1 media "
                "features, Times Square broadcasts, and leading technical conferences."
            ),
            "board_and_governance_bio": (
                "Harsh Verma advises corporate boards, sovereign entities, and high-growth venture ecosystems on artificial intelligence "
                "governance, algorithmic risk mitigation, and enterprise technical transformation. A global advisor at UC Berkeley "
                "SkyDeck, Stanford GSB LEAD alumnus, and MS Computer Science graduate from UT Dallas, Harsh combines deep architectural "
                "fluency in distributed cloud infrastructure with proven governance frameworks for mission-critical, highly regulated deployments."
            )
        },
        "strategic_expertise_pillars": [
            {
                "pillar_id": "pillar-autonomous-agents",
                "title": "Autonomous Agent Systems & Multi-Agent Workflows",
                "description": "Architecting resilient, deterministic multi-agent topologies where autonomous AI entities execute complex reasoning, tool calling, and self-healing remediation loops without human intervention.",
                "core_competencies": [
                    "Multi-Agent Orchestration",
                    "Deterministic Tool Execution",
                    "Self-Healing State Machines",
                    "Context Window Management",
                    "Dynamic Consensus Protocols"
                ]
            },
            {
                "pillar_id": "pillar-enterprise-cyber-defense",
                "title": "Enterprise AI Security & Cyber Defense",
                "description": "Formulating machine-speed counteroffensives against sophisticated adversarial attacks, including prompt provenance verification, behavioral sandboxing, and trust-graph vulnerability modeling.",
                "core_competencies": [
                    "Adversarial AI Mitigation",
                    "Prompt Injection Containment",
                    "Trust Graph Modeling",
                    "Machine-Speed Incident Response",
                    "Zero-Trust Agent Governance"
                ]
            },
            {
                "pillar_id": "pillar-distributed-cloud-infrastructure",
                "title": "Distributed Cloud Systems & Real-Time AI Infrastructure",
                "description": "Engineering high-throughput streaming fabrics capable of ingesting millions of telemetry events per second across distributed Apache Spark, Kafka, and GCP/AWS cloud architectures.",
                "core_competencies": [
                    "Real-Time Telemetry Ingestion",
                    "High-Throughput Load Simulation",
                    "Distributed Feature Stores",
                    "Low-Latency Vector Search (FAISS)",
                    "Cloud Security Fabric Integration"
                ]
            },
            {
                "pillar_id": "pillar-executive-advisory-mentorship",
                "title": "Executive Advisory & UC Berkeley SkyDeck Mentorship",
                "description": "Guiding venture-backed startups, enterprise CTOs, and global founders through technical roadmapping, AI monetization, and scalable organizational governance.",
                "core_competencies": [
                    "Venture Advisory & Pitch Evaluation",
                    "Enterprise AI Adoption Strategy",
                    "Startup Architecture Due Diligence",
                    "Board-Level AI Governance",
                    "Global Ecosystem Mentorship"
                ]
            }
        ],
        "career_trajectory_milestones": [
            {
                "phase": "Phase 01: Satellite Geospatial Computing & Space R&D",
                "period": "2015",
                "organization": "Indian Space Research Organisation (ISRO) · IIRS",
                "role": "Research & Development Intern",
                "location": "Dehradun, India",
                "description": "Engineered advanced geospatial algorithms, satellite remote sensing pipelines, and high-performance raster data processing systems analyzing Earth observation data.",
                "technologies": ["Spatial Computing", "Satellite Remote Sensing", "Python", "C++", "GIS Algorithms", "Raster Processing"],
                "highlight": "Processed satellite imagery at national aerospace scale."
            },
            {
                "phase": "Phase 02: High-Scale Distributed Messaging & Load Simulation",
                "period": "2015 – 2018",
                "organization": "Hike Messenger",
                "role": "Software Development Engineer",
                "location": "New Delhi, India",
                "description": "Architected low-latency distributed messaging backend services supporting over 100M registered users. Invented novel automated high-throughput load testing and performance stress simulation architecture resulting in Granted Patent 555747.",
                "technologies": ["Distributed Systems", "Load Simulation", "Java", "Akka", "Netty", "Redis", "Performance Benchmarking"],
                "highlight": "Granted Patent 555747 for distributed load testing architecture."
            },
            {
                "phase": "Phase 03: Telecom-Scale Real-Time Data Streaming",
                "period": "2018 – 2019",
                "organization": "Reliance Jio",
                "role": "Senior Software Engineer - Distributed Systems",
                "location": "Navi Mumbai, India",
                "description": "Spearheaded petabyte-scale real-time telemetry streaming platforms across 400M+ mobile subscribers. Implemented distributed Kafka clusters and Apache Spark streaming jobs with microsecond latency tolerances.",
                "technologies": ["Apache Spark", "Apache Kafka", "Cassandra", "Distributed Streaming", "Big Data Analytics", "High Concurrency"],
                "highlight": "Processed telecom event streams for 400M+ nationwide subscribers."
            },
            {
                "phase": "Phase 04: Advanced Computer Science & Cloud Security Research",
                "period": "2019 – 2020",
                "organization": "The University of Texas at Dallas & Palo Alto Networks",
                "role": "Graduate Researcher & Cloud Security Engineer",
                "location": "Richardson & Santa Clara, USA",
                "description": "Conducted graduate research in Intelligent Systems and Cognitive Machine Learning at UT Dallas. Formulated secure heterogeneous data management tools and load scaling architectures presented at IEEE CogML.",
                "technologies": ["Intelligent Systems", "Cognitive ML", "Cloud Security", "Distributed Data Management", "Python", "TensorFlow"],
                "highlight": "Published foundational IEEE CogML research on heterogeneous data management."
            },
            {
                "phase": "Phase 05: Spatial AI, Computer Vision & High-Speed Vector Retrieval",
                "period": "2019 – 2020",
                "organization": "Worlds Enterprises Inc. & Hypergiant Sensory Science",
                "role": "Machine Learning Engineer",
                "location": "Dallas & Austin, TX, USA",
                "description": "Engineered real-time Multi-Object Tracking (MOT) and spatial analytics ML pipelines. Designed million-scale visual similarity search modules powered by FAISS vector embeddings and ResNet-50 deep neural representations.",
                "technologies": ["FAISS Vector Search", "PyTorch", "ResNet-50", "YOLO-v3", "DeepSORT", "Apache Spark", "Computer Vision"],
                "highlight": "Delivered sub-10ms million-scale vector retrieval and enhanced MOTA tracking."
            },
            {
                "phase": "Phase 06: Flagship AI Systems Leadership & Autonomous Defense",
                "period": "2020 – Present",
                "organization": "Palo Alto Networks",
                "role": "Principal Software Engineer (AI | ML)",
                "location": "Santa Clara, California, USA",
                "description": "Spearheading flagship enterprise AI security architectures protecting Global 2000 organizations. Architecting autonomous agentic AI perimeters, enterprise copilot reasoning loops, copilot navigation architectures (5 patents filed-pending), and real-time firewall machine learning engines.",
                "technologies": ["Autonomous Agent Systems", "Copilot Navigation", "Apache Spark", "Apache Kafka", "GCP Cloud Infrastructure", "Zero-Trust Guardrails"],
                "highlight": "Invented 5 proprietary filed-pending Copilot Navigation and Agentic AI architectures."
            }
        ],
        "education_and_executive_credentials": [
            {
                "institution": "Stanford University Graduate School of Business",
                "credential": "Executive Program - Stanford LEAD: Corporate Innovation & Technology Strategy",
                "period": "Executive Education",
                "location": "Stanford, California, USA",
                "focus": "Corporate Innovation, Disruption Strategy, Enterprise Technology Leadership, Venture Economics"
            },
            {
                "institution": "The University of Texas at Dallas",
                "credential": "Master of Science in Computer Science (MS CS)",
                "period": "Graduate Studies",
                "location": "Richardson, Texas, USA",
                "focus": "Intelligent Systems, Cognitive Machine Learning, Distributed Systems, High-Performance Computing"
            }
        ],
        "verified_metrics": {
            "peer_reviewed_publications": papers_count,
            "patents_total": 7,
            "patents_granted": 2,
            "patents_in_process": 5,
            "patents_filed_pending": 5,
            "prestigious_awards_and_honors": awards_count,
            "tier1_media_features": media_count,
            "verified_directory_profiles": profiles_count,
            "fellowships_and_councils": assocs_count,
            "global_audience_reach": "3.75B+",
            "keynote_addresses_delivered": keynotes_count,
            "speaking_and_panel_engagements": speaking_count,
            "judging_appointments": judging_count,
            "total_event_engagements": f"{judging_count + speaking_count + 10}+",
            "authored_books": 2,
            "technical_peer_reviewed_volumes": 10,
            "thought_leadership_articles": blogs_count,
            "portfolio_projects": projects_count,
            "verified_certifications": certs_count,
            "smart_slides_decks": slides_decks,
            "smart_slides_total": slides_total,
            "social_posts": social_posts_count
        },
        "domain_reference_links": [
            {"label": "Artificial Intelligence Reference", "url": "https://builtin.com/artificial-intelligence"},
            {"label": "Computer Vision Reference", "url": "https://machinelearningmastery.com/what-is-computer-vision/"},
            {"label": "Software Development Reference", "url": "https://www.ibm.com/topics/software-development"},
            {"label": "Project Management Reference", "url": "https://www.pmi.org/about/learn-about-pmi/what-is-project-management"},
            {"label": "Big Data Analytics Reference", "url": "https://www.sas.com/en_us/insights/big-data/what-is-big-data.html"},
            {"label": "Systems Design Reference", "url": "https://en.wikipedia.org/wiki/Systems_design#:~:text=Systems%20design%20is%20the%20process,systems%20theory%20to%20product%20development."}
        ],
        "speaking_and_advisory_guidelines": {
            "keynote_topics": [
                "Beyond AI Engineering: Curation, Autonomous Agents, and the Future of Software Systems",
                "AI vs. AI: Architecting Machine-Speed Cybersecurity Counteroffensives",
                "The Anatomy of Clean Attacks: Neutralizing Semantically Valid Adversarial AI",
                "Autonomous Multi-Agent Topologies for Fortune 500 Enterprise Operations",
                "Physical AI & Embodied Intelligence: When AI Starts Acting in the Real World"
            ],
            "advisory_scope": [
                "Enterprise AI Strategy & Architecture Due Diligence",
                "Venture-Backed Startup Mentorship & Product Roadmapping",
                "CISO & Executive Board Cybersecurity Threat Briefings",
                "Global Hackathon & Innovation Challenge Judging"
            ],
            "booking_terms": "Engagements are accepted selectively based on strategic alignment, technical depth, and executive relevance. Requests can be submitted via contact@harshverma.me or the official portfolio contact form."
        }
    }

    output_path = os.path.join(DATA_DIR, "about.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(about_data, f, indent=2, ensure_ascii=False)
    print(f"Exported comprehensive about.json to {output_path}")
    return about_data

if __name__ == "__main__":
    generate_about_json()
