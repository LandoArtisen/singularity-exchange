"""Daily digest of this repository's public activity, emailed to the maintainer.

Env: GITHUB_TOKEN, GITHUB_REPOSITORY, STATE_FILE, DIGEST_TO (secret), DIGEST_FROM,
     CF_ACCOUNT_ID + CF_EMAIL_TOKEN (Cloudflare Email Service, tried first) and/or RESEND_API_KEY (fallback).
The recipient address and keys are never printed. Exit 0 only when a provider accepted the email.
"""
import datetime as dt
import html
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

DEN = ZoneInfo("America/Denver")
TO = os.environ.get("DIGEST_TO", "").strip()
if TO:
    print("::add-mask::" + TO)


def clean(s):
    s = str(s)
    return s.replace(TO, "<DIGEST_TO>") if TO else s


def fail(msg):
    print("DIGEST FAILED: " + clean(msg))
    summary("**Digest not sent:** " + clean(msg))
    sys.exit(1)


def summary(text):
    p = os.environ.get("GITHUB_STEP_SUMMARY")
    if p:
        with open(p, "a", encoding="utf-8") as f:
            f.write(text + "\n")


def gh(path, params):
    out, url = [], "https://api.github.com" + path + "?" + urllib.parse.urlencode({**params, "per_page": 100})
    for _ in range(10):
        req = urllib.request.Request(url, headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
                                                   "Accept": "application/vnd.github+json",
                                                   "User-Agent": "singularity-exchange-digest"})
        with urllib.request.urlopen(req, timeout=30) as r:
            out += json.load(r)
            link = r.headers.get("Link", "")
        nxt = [p.split(";")[0].strip(" <>") for p in link.split(",") if 'rel="next"' in p]
        if not nxt:
            break
        url = nxt[0]
    return out


def post(url, key, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), method="POST",
                                 headers={"Authorization": "Bearer " + key, "Content-Type": "application/json",
                                          "User-Agent": "singularity-exchange-digest"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode("utf-8", "replace"))
        except ValueError:
            return e.code, {}
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        return 0, {"error": str(e)}


def main():
    now = dt.datetime.now(dt.timezone.utc)
    sf = Path(os.environ.get("STATE_FILE", ".digest-state/last_sent.txt"))
    try:
        since = dt.datetime.fromisoformat(sf.read_text(encoding="utf-8").strip())
        origin = "the last digest"
    except (OSError, ValueError):
        since, origin = now - dt.timedelta(hours=24), "the last 24 hours; no earlier digest is on record"
    iso = since.strftime("%Y-%m-%dT%H:%M:%SZ")
    repo = os.environ["GITHUB_REPOSITORY"]

    items = gh(f"/repos/{repo}/issues", {"state": "all", "since": iso, "sort": "updated", "direction": "desc"})
    prs = [i for i in items if "pull_request" in i]
    iss = [i for i in items if "pull_request" not in i]
    commits = gh(f"/repos/{repo}/commits", {"since": iso})
    tri = gh(f"/repos/{repo}/commits", {"since": iso, "path": "triage.json"})

    day = now.astimezone(DEN).strftime("%a %d %b %Y")
    since_l = since.astimezone(DEN).strftime("%d %b %Y %H:%M %Z")
    parts = [f"{len(iss)} issue{'s' * (len(iss) != 1)}", f"{len(prs)} PR{'s' * (len(prs) != 1)}",
             f"{len(commits)} commit{'s' * (len(commits) != 1)}"] + (["triage.json changed"] if tri else [])
    subject = f"Singularity exchange digest, {day}: " + ", ".join(parts)

    def row(i):
        new = i.get("created_at", "") >= iso
        return (("NEW " if new else "updated ") + f"#{i['number']} [{i['state']}] {i['title']}", i["html_url"])

    sections = [("Issues", [row(i) for i in iss]), ("Pull requests", [row(i) for i in prs]),
                ("Commits", [(c["sha"][:7] + " " + c["commit"]["message"].splitlines()[0], c["html_url"]) for c in commits]),
                ("triage.json changes", [(c["sha"][:7] + " " + c["commit"]["message"].splitlines()[0], c["html_url"]) for c in tri])]
    text = [f"Activity in {repo} since {since_l} ({origin}).", ""]
    htm = [f"<p>Activity in <a href=\"https://github.com/{html.escape(repo)}\">{html.escape(repo)}</a> since {html.escape(since_l)} ({html.escape(origin)}).</p>"]
    if not any(rows for _, rows in sections):
        text.append("Nothing new.")
        htm.append("<p>Nothing new.</p>")
    for name, rows in sections:
        if not rows:
            continue
        text.append(f"{name} ({len(rows)})")
        htm.append(f"<h3>{html.escape(name)} ({len(rows)})</h3><ul>")
        for t, u in rows:
            text.append(f"  - {t}\n    {u}")
            htm.append(f"<li><a href=\"{html.escape(u)}\">{html.escape(t)}</a></li>")
        htm.append("</ul>")
        text.append("")
    text.append("Live clock: https://s.areost.com/  (not a validated prediction)")
    htm.append("<p>Live clock: <a href=\"https://s.areost.com/\">s.areost.com</a> (not a validated prediction)</p>")
    text, htm = "\n".join(text), "".join(htm)
    summary(f"**{clean(subject)}**\n\nWindow: since {since_l} ({origin}).")
    print(clean(subject))

    frm = os.environ.get("DIGEST_FROM", "").strip()
    if not TO or not frm:
        fail("DIGEST_TO (secret) or DIGEST_FROM (variable) is not set")
    tried = []
    acct, tok = os.environ.get("CF_ACCOUNT_ID", "").strip(), os.environ.get("CF_EMAIL_TOKEN", "").strip()
    if acct and tok:
        st, j = post(f"https://api.cloudflare.com/client/v4/accounts/{acct}/email/sending/send", tok,
                     {"to": TO, "from": frm, "subject": subject, "text": text, "html": htm})
        res = j.get("result") or {}
        got = len(res.get("delivered") or []) + len(res.get("queued") or [])
        if st == 200 and j.get("success") is True and got > 0:
            return done(now, sf, f"Cloudflare Email Service accepted it (message_id {res.get('message_id')}, "
                                  f"delivered {len(res.get('delivered') or [])}, queued {len(res.get('queued') or [])})")
        errs = "; ".join(f"{e.get('code')} {e.get('message')}" for e in (j.get("errors") or []) if isinstance(e, dict))
        tried.append(f"Cloudflare HTTP {st}: {errs or 'success=' + str(j.get('success'))}, accepted {got}, "
                     f"bounced {len(res.get('permanent_bounces') or [])}, suppressed {len(res.get('suppressed_recipients') or [])}")
    rk = os.environ.get("RESEND_API_KEY", "").strip()
    if rk:
        st, j = post("https://api.resend.com/emails", rk, {"from": frm, "to": [TO], "subject": subject, "text": text, "html": htm})
        if 200 <= st < 300 and j.get("id"):
            return done(now, sf, f"Resend accepted it (id {j['id']})" + (" after Cloudflare failed: " + tried[0] if tried else ""))
        tried.append(f"Resend HTTP {st}: {j.get('name') or ''} {j.get('message') or ''}".strip())
    fail(" | ".join(tried) if tried else "no mail provider is set (CF_ACCOUNT_ID + CF_EMAIL_TOKEN, or RESEND_API_KEY)")


def done(now, sf, how):
    sf.parent.mkdir(parents=True, exist_ok=True)
    sf.write_text(now.strftime("%Y-%m-%dT%H:%M:%S+00:00"), encoding="utf-8")
    print("SENT: " + clean(how))
    summary("**Sent:** " + clean(how))
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
