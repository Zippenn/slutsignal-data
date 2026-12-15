"""Hämtar lagstatistik för NHL-matcher från NHL:s öppna API och skriver data/nhl-extra.json.

Nyckeln är samma som i data/matcher.json: nhl:HEMMA-BORTA:datum (UTC).
Varje värde är en lista med [namn, hemma, borta] som sidan lägger till i matchstatistiken.
Körs av GitHub Actions (.github/workflows/nhl-extra.yml).
"""
import json
import os
import urllib.request
from datetime import datetime, timedelta, timezone

API = "https://api-web.nhle.com/v1"
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "nhl-extra.json")
# NHL:s förkortningar som Sportsikt skriver annorlunda
AB = {"LAK": "LA", "SJS": "SJ", "NJD": "NJ", "TBL": "TB"}
KEEP_DAYS = 14


def get(path):
    req = urllib.request.Request(API + path, headers={"User-Agent": "Sportsikt/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def pct(x):
    return round(float(x) * 100, 1)


def stats(gid):
    rr = get(f"/gamecenter/{gid}/right-rail")
    t = {s["category"]: (s["homeValue"], s["awayValue"]) for s in rr.get("teamGameStats", [])}
    if not t:
        return None
    out = []

    def add(name, key, f=lambda v: v):
        if key in t:
            out.append([name, f(t[key][0]), f(t[key][1])])

    add("Skott på mål", "sog", int)
    add("Tacklingar", "hits", int)
    add("Blockerade skott", "blockedShots", int)
    add("Puckförluster", "giveaways", int)
    add("Puckerövringar", "takeaways", int)
    add("Utvisningsminuter", "pim", int)
    add("Vunna tekningar %", "faceoffWinningPctg", pct)
    if "powerPlay" in t:
        (hg, ho), (ag, ao) = [tuple(int(n) for n in str(v).split("/")) for v in t["powerPlay"]]
        out.append(["Powerplay %", round(100 * hg / ho, 1) if ho else 0, round(100 * ag / ao, 1) if ao else 0])
        # Boxplay: andel av motståndarens powerplay som laget klarade utan insläppt mål
        out.append(["Boxplay %", round(100 * (ao - ag) / ao, 1) if ao else 100, round(100 * (ho - hg) / ho, 1) if ho else 100])
    return out


def main():
    try:
        with open(OUT, encoding="utf-8") as f:
            old = json.load(f).get("m", {})
    except (OSError, ValueError):
        old = {}
    now = datetime.now(timezone.utc)
    m = {}
    cutoff = (now - timedelta(days=KEEP_DAYS)).strftime("%Y-%m-%d")
    for k, v in old.items():
        if k.rsplit(":", 1)[-1] >= cutoff:
            m[k] = v
    # NHL:s dagar följer nordamerikansk tid, så titta några dagar bakåt och på imorgon
    for d in (-3, -2, -1, 0, 1):
        day = (now + timedelta(days=d)).strftime("%Y-%m-%d")
        try:
            games = get(f"/score/{day}").get("games", [])
        except Exception as e:  # noqa: BLE001
            print("score", day, e)
            continue
        for g in games:
            if g.get("gameState") not in ("LIVE", "CRIT", "FINAL", "OFF"):
                continue
            h = AB.get(g["homeTeam"]["abbrev"], g["homeTeam"]["abbrev"])
            a = AB.get(g["awayTeam"]["abbrev"], g["awayTeam"]["abbrev"])
            key = f"nhl:{h}-{a}:{g['startTimeUTC'][:10]}"
            if g["gameState"] == "OFF" and key in m:
                continue  # klar sedan tidigare
            try:
                s = stats(g["id"])
            except Exception as e:  # noqa: BLE001
                print("stats", g["id"], e)
                continue
            if s:
                m[key] = s
    data = {"updated": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "source": "NHL", "m": dict(sorted(m.items()))}
    if old == data["m"]:
        print("Inget nytt")
        return
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print(len(m), "matcher")


if __name__ == "__main__":
    main()
