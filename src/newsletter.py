from jinja2 import Template
from datetime import datetime, timedelta
from src.models import SessionLocal, Article
from src.tagging import is_guideline

NEWSLETTER_TEMPLATE = """<!doctype html>
<html><head><meta charset="utf-8"><title>{{ subject }}</title>
<style>body{font-family:Arial} .header{background:#003366;color:#fff;padding:20px;text-align:center}</style>
</head><body>
<div class="header"><h1>{{ header_title }}</h1><p>{{ header_subtitle }}</p></div>
{% if guidelines %}
<h2>Wytyczne ESC/PTK i rekomendacje</h2>
{% for g in guidelines %}
<div><a href="{{ g.link }}">{{ g.title }}</a><div>{{ g.abstract[:350] }}{% if g.abstract|length>350 %}...{% endif %}</div></div>
{% endfor %}
{% endif %}
<h2>Top 5 artykułów tygodnia</h2>
{% for a in top_articles %}
<div><a href="{{ a.link }}">{{ a.title }}</a><div>{{ a.abstract[:500] }}{% if a.abstract|length>500 %}...{% endif %}</div><div><small>{{ a.source }}</small></div></div>
{% endfor %}
</body></html>"""

def score_article(article):
    score = 0
    if article.published_at:
        days = (datetime.utcnow() - article.published_at).days
        score += max(0, 100 - days)
    tag_names = [t.name for t in article.tags]
    if "badanie kliniczne" in tag_names:
        score += 30
    if "wytyczne" in tag_names:
        score += 50
    if "przegląd" in tag_names:
        score += 10
    return score

def generate_newsletter_html(subject: str = None, header_title="CardioDigest", header_subtitle="Najważniejsze artykuły kardiologiczne - tydzień"):
    session = SessionLocal()
    try:
        cutoff = datetime.utcnow() - timedelta(days=30)
        articles = session.query(Article).filter(Article.published_at >= cutoff).all()
        for a in articles:
            a.score = score_article(a)
        articles_sorted = sorted(articles, key=lambda x: x.score or 0, reverse=True)
        top5 = articles_sorted[:5]
        guidelines = [a for a in articles if is_guideline(a.abstract or a.title or "", a.source)]
        def simplify(a):
            return {"title": a.title, "abstract": a.abstract or "", "link": a.link, "source": a.source or "", "published_at": a.published_at, "tags":[t.name for t in a.tags]}
        tpl = Template(NEWSLETTER_TEMPLATE)
        html = tpl.render(
            subject=subject or f"CardioDigest - {datetime.utcnow().strftime('%Y-%m-%d')}",
            header_title=header_title,
            header_subtitle=header_subtitle,
            top_articles=[simplify(a) for a in top5],
            guidelines=[simplify(a) for a in guidelines],
        )
        return html
    finally:
        session.close()