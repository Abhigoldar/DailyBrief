import json
import os
import re
import time
import urllib.parse
import urllib.request
from datetime import date, timedelta


def call(method, token, **params):
    request = urllib.request.Request(
        f"https://slack.com/api/{method}?{urllib.parse.urlencode(params)}",
        headers={"Authorization": f"Bearer {token}"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        result = json.load(response)
    if not result.get("ok"):
        raise ValueError(result.get("error", "unknown error"))
    return result


def get_slack(limit=5):
    token = os.getenv("SLACK_TOKEN")
    if not token:
        return ["Slack is not set up."]

    try:
        me = call("auth.test", token)["user_id"]
        since = date.today() - timedelta(days=2)
        found = {}

        for query in ("to:me", f"<@{me}>"):
            result = call("search.messages", token, query=f"{query} after:{since}",
                          sort="timestamp", count=20)
            for match in result["messages"]["matches"]:
                if match.get("user") != me and float(match["ts"]) > time.time() - 86400:
                    found[match["permalink"]] = match

        newest = sorted(found.values(), key=lambda m: float(m["ts"]), reverse=True)
        items = []

        seen = set()

        for match in newest:
            if match.get("username") in ("slack", "slackbot"):
                continue
            channel = match.get("channel", {})
            key = (match.get("username"), channel.get("name"))
            if key in seen:
                continue
            seen.add(key)
            place = "DM" if channel.get("is_im") else "#" + channel.get("name", "?")
            text = re.sub(r"<@[^>]+>", "@someone", match.get("text", ""))
            text = re.sub(r"<https?:[^>|]*\|([^>]*)>", r"\1", text)
            text = re.sub(r"<?https?:\S+", "[link]", text)
            text = " ".join(text.split())[:100] or "(attachment)"
            items.append(f"- {match.get('username', '?')} ({place}): {text}")
            if len(items) == limit:
                break

        return items or ["No new messages."]
    except (OSError, ValueError, KeyError) as error:
        print(f"Slack error: {error}")
        return ["Could not check Slack."]
