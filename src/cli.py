import argparse
from src.scraper import fetch_rss_sources, fetch_pubmed, store_articles
from src.models import init_db
from src.newsletter import generate_newsletter_html
from src.mailer import send_via_mailerlite, send_via_brevo
from apscheduler.schedulers.blocking import BlockingScheduler
from datetime import datetime
import os

def cmd_scrape():
    print("Initializing DB...")
    init_db()
    print("Fetching RSS...")
    rss_items = fetch_rss_sources()
    print(f"Found {len(rss_items)} items from RSS.")
    print("Fetching PubMed...")
    pubmed = fetch_pubmed(email=os.getenv("PUBMED_EMAIL", None))
    print(f"Found {len(pubmed)} items from PubMed.")
    all_items = rss_items + pubmed
    added = store_articles(all_items)
    print(f"Scrape complete. Added {added} articles.")

def cmd_generate(out=None):
    init_db()
    html = generate_newsletter_html()
    if out:
        with open(out, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"Wygenerowano newsletter do {out}")
    else:
        print(html)

def cmd_send(provider, html_file, subject):
    init_db()
    with open(html_file, "r", encoding="utf-8") as f:
        html = f.read()
    if provider == "mailerlite":
        r = send_via_mailerlite(html, subject)
        print("Sent via MailerLite:", r)
    elif provider == "brevo":
        r = send_via_brevo(html, subject)
        print("Sent via Brevo:", r)
    else:
        raise ValueError("Nieznany provider")

def run_scheduler_job():
    print(f"Scheduler job running at {datetime.utcnow().isoformat()} - scraping and generating newsletter")
    cmd_scrape()
    fname = "newsletter_week.html"
    cmd_generate(out=fname)
    # opcjonalnie: auto-send (wymaga sekretów)
    # provider = os.getenv("DEFAULT_MAIL_PROVIDER", "")
    # if provider:
    #     cmd_send(provider, fname, f"CardioDigest - {datetime.utcnow().strftime('%Y-%m-%d')}")

def cmd_run_scheduler():
    init_db()
    scheduler = BlockingScheduler(timezone="UTC")
    scheduler.add_job(run_scheduler_job, "cron", day_of_week="mon", hour=8, minute=0)
    print("Scheduler started (will run weekly).")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        print("Scheduler stopped.")

def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd")
    sub.add_parser("scrape")
    pgen = sub.add_parser("generate")
    pgen.add_argument("--out", help="Plik wyjściowy HTML")
    psend = sub.add_parser("send")
    psend.add_argument("--provider", required=True, choices=["mailerlite", "brevo"])
    psend.add_argument("--html", dest="html", required=True, help="Plik HTML z newsletterem")
    psend.add_argument("--subject", required=True)
    sub.add_parser("run-scheduler")
    args = parser.parse_args()
    if args.cmd == "scrape":
        cmd_scrape()
    elif args.cmd == "generate":
        cmd_generate(out=getattr(args, "out", None))
    elif args.cmd == "send":
        cmd_send(args.provider, args.html, args.subject)
    elif args.cmd == "run-scheduler":
        cmd_run_scheduler()
    else:
        parser.print_help()

if __name__ == "__main__":
    main()