import requests
from src.config import MAILERLITE_API_KEY, MAILERLITE_GROUP_ID, BREVO_API_KEY, FROM_EMAIL, FROM_NAME

def send_via_mailerlite(html: str, subject: str, group_id: str = None):
    if not MAILERLITE_API_KEY:
        raise RuntimeError("MailerLite API key not set")
    group_id = group_id or MAILERLITE_GROUP_ID
    create_url = "https://api.mailerlite.com/api/v2/campaigns"
    headers = {"X-MailerLite-ApiKey": MAILERLITE_API_KEY, "Content-Type": "application/json"}
    payload = {
        "subject": subject,
        "from": FROM_EMAIL,
        "from_name": FROM_NAME,
        "groups": [group_id] if group_id else [],
        "html": html,
    }
    r = requests.post(create_url, json=payload, headers=headers, timeout=20)
    r.raise_for_status()
    campaign = r.json()
    campaign_id = campaign.get("id")
    send_url = f"https://api.mailerlite.com/api/v2/campaigns/{campaign_id}/actions/send"
    r2 = requests.post(send_url, headers=headers, json={}, timeout=20)
    r2.raise_for_status()
    return campaign

def send_via_brevo(html: str, subject: str, sender=None, list_ids=None):
    if not BREVO_API_KEY:
        raise RuntimeError("Brevo API key not set")
    sender = sender or {"name": FROM_NAME, "email": FROM_EMAIL}
    list_ids = list_ids or []
    url = "https://api.brevo.com/v3/emailCampaigns"
    headers = {"api-key": BREVO_API_KEY, "Content-Type": "application/json"}
    payload = {
        "sender": sender,
        "name": subject,
        "subject": subject,
        "htmlContent": html,
        "listIds": list_ids,
        "scheduledAt": None,
    }
    r = requests.post(url, json=payload, headers=headers, timeout=20)
    r.raise_for_status()
    camp = r.json()
    campaign_id = camp.get("id")
    if campaign_id:
        send_now = f"https://api.brevo.com/v3/emailCampaigns/{campaign_id}/sendNow"
        r2 = requests.post(send_now, headers=headers, timeout=20)
        r2.raise_for_status()
    return camp