```markdown
# kardio_news — CardioDigest

Projekt: cotygodniowy agregator artykułów kardiologicznych + generator newslettera.

Funkcje:
- Pobieranie RSS + PubMed raz w tygodniu.
- Filtracja, tagowanie i zapis do bazy danych (SQLAlchemy).
- Generowanie HTML newslettera z sekcją Wytyczne ESC/PTK i Top 5.
- Integracje z MailerLite i Brevo (przykładowe wywołania).
- Prosty formularz zapisu do osadzenia na stronie.

Szybki start:
1. Skopiuj pliki do folderu projektu.
2. Stwórz i wypełnij `.env` z podanymi zmiennymi.
3. Zainstaluj zależności: `pip install -r requirements.txt`
4. Inicjalizuj DB i uruchom scraper:
   `python -m src.cli scrape`
5. Wygeneruj newsletter:
   `python -m src.cli generate --out newsletter.html`
6. Aby uruchamiać automatycznie: skonfiguruj GitHub Actions (jest workflow .github/workflows/weekly.yml).

Konfiguracja i sekrety:
- Najważniejsze secrets (w GitHub repo → Settings → Secrets):
  - DATABASE_URL
  - MAILERLITE_API_KEY
  - MAILERLITE_GROUP_ID
  - BREVO_API_KEY
  - FROM_EMAIL
  - FROM_NAME
  - PUBMED_EMAIL

Deployment:
- Możesz wdrożyć jako cron job na serwerze, uruchomić workflow GitHub Actions (scheduler) lub deployować jako aplikację (np. FastAPI) na Render/Railway/Docker Cloud.

Bezpieczeństwo:
- Trzymaj klucze API tylko w sekretach (nie w repo).
```