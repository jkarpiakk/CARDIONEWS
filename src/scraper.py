import feedparser
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Dict, Optional
import time
from urllib.parse import urlencode

from src.tagging import tag_text, is_guideline
from src.models import Article, Tag, SessionLocal

RSS_SOURCES = [
    {"name": "Kardiologia Polska", "url": "https://kardiologiapolska.pl/feed/"},
    {"name": "Kardiochirurgia i Torakochirurgia Polska", "url": "https://kardiochirurgia.org.pl/feed/"},
    {"name": "Nature Reviews Cardiology", "url": "https://www.nature.com/nrcardio.rss"},
    {"name": "Circulation", "url": "https://www.ahajournals.org/rss/feed/circ.xml"},
    {"name": "European Heart Journal", "url": "https://academic.oup.com/rss/current.xml?journal=ehj"},
    {"name": "JACC", "url": "https://www.jacc.org/rss/current.xml"},
]

PUBMED_BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
PUBMED_QUERY = "cardiology OR cardiovascular OR heart disease"

def parse_rss_item(entry) -> Dict:
    title = entry.get("title", "")
    link = entry.get("link") or entry.get("id")
    summary = entry.get("summary") or entry.get("description") or ""
    published = None
    if "published_parsed" in entry and entry.published_parsed:
        published = datetime(*entry.published_parsed[:6])
    return {"title": title, "abstract": BeautifulSoup(summary, "html.parser").get_text(), "link": link, "published_at": published}

def fetch_rss_sources() -> List[Dict]:
    out = []
    for src in RSS_SOURCES:
        print(f"Fetching RSS: {src['name']} -> {src['url']}")
        feed = feedparser.parse(src["url"])
        for entry in feed.entries:
            item = parse_rss_item(entry)
            item["source"] = src["name"]
            out.append(item)
        time.sleep(0.5)
    return out

def fetch_pubmed(query: str = PUBMED_QUERY, retmax: int = 20, email: Optional[str] = None) -> List[Dict]:
    params = {"db": "pubmed", "term": query, "retmax": retmax, "retmode": "json"}
    if email:
        params["email"] = email
    url = f"{PUBMED_BASE}/esearch.fcgi?" + urlencode(params)
    print("PubMed esearch:", url)
    r = requests.get(url, timeout=15)
    r.raise_for_status()
    data = r.json()
    ids = data.get("esearchresult", {}).get("idlist", [])
    if not ids:
        return []
    efetch_params = {"db": "pubmed", "retmode": "xml", "id": ",".join(ids)}
    efetch_url = f"{PUBMED_BASE}/efetch.fcgi"
    r2 = requests.get(efetch_url, params=efetch_params, timeout=20)
    r2.raise_for_status()
    soup = BeautifulSoup(r2.text, "lxml")
    results = []
    for article in soup.find_all("pubmedarticle"):
        title_tag = article.find("articletitle")
        title = title_tag.get_text() if title_tag else "No title"
        abstract_tag = article.find("abstracttext")
        abstract = abstract_tag.get_text(separator=" ") if abstract_tag else ""
        pmid_tag = article.find("pmid")
        pmid = pmid_tag.get_text() if pmid_tag else None
        link = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else ""
        journal = ""
        journ = article.find("title")
        if journ:
            journal = journ.get_text()
        results.append({"title": title, "abstract": abstract, "link": link, "source": journal})
    return results

def store_articles(items: List[Dict]):
    session = SessionLocal()
    added = 0
    try:
        for it in items:
            exists = session.query(Article).filter(Article.link == it["link"]).first()
            if exists:
                continue
            article = Article(
                title=it.get("title")[:1024],
                abstract=it.get("abstract"),
                link=it.get("link"),
                source=it.get("source"),
                published_at=it.get("published_at") or datetime.utcnow(),
            )
            tags = tag_text((article.title or "") + " " + (article.abstract or ""))
            for t in tags:
                tag_obj = session.query(Tag).filter_by(name=t).first()
                if not tag_obj:
                    tag_obj = Tag(name=t)
                article.tags.append(tag_obj)
            session.add(article)
            added += 1
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
    print(f"Stored {added} new articles.")
    return added