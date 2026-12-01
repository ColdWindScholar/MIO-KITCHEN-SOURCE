"""Publish a release link to the Actions summary and optional Telegram chat."""

import json
import os
import sys
from urllib.parse import urlencode, quote
from urllib.request import Request, urlopen

repository = os.environ["GITHUB_REPOSITORY"]
release_tag = os.environ["RELEASE_TAG"]
release_kind = os.environ.get("RELEASE_KIND", "Release")
release_url = f"https://github.com/{repository}/releases/tag/{quote(release_tag, safe='')}"
summary_path = os.environ["GITHUB_STEP_SUMMARY"]
token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
chat_id = os.environ.get("TELEGRAM_CHAT_ID", "")

if token and chat_id:
    payload = urlencode({
        "chat_id": chat_id,
        "text": f"MIO Kitchen {release_kind}: {release_url}",
        "disable_web_page_preview": "true",
    }).encode("utf-8")
    request = Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=20) as response:
            result = json.loads(response.read().decode("utf-8"))
        if not result.get("ok"):
            raise RuntimeError("Telegram API rejected the notification")
        telegram_status = "Telegram notification sent."
    except Exception as error:
        telegram_status = f"Telegram notification failed ({type(error).__name__})."
        with open(summary_path, "a", encoding="utf-8") as summary:
            summary.write(f"### {release_kind} release\n\n[Open release]({release_url})\n\n{telegram_status}\n")
        print(telegram_status, file=sys.stderr)
        raise SystemExit(1) from None
else:
    telegram_status = "Telegram notification skipped; configure TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID repository secrets."

with open(summary_path, "a", encoding="utf-8") as summary:
    summary.write(f"### {release_kind} release\n\n[Open release]({release_url})\n\n{telegram_status}\n")
print(f"Release link added to the Actions summary. {telegram_status}")
