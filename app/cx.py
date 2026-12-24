import random
from datetime import date

QUEUES = ["Sales", "Support", "Billing"]
AGENTS = ["Ali", "Sara", "Usman", "Hina", "Bilal", "Ayesha"]
SL_SECONDS = 20
HOURS = list(range(9, 18))
WEIGHTS = [3, 5, 7, 8, 6, 6, 8, 7, 4]


def _calls():
    rnd = random.Random(date.today().toordinal())
    calls = []
    for _ in range(600):
        ok = rnd.random() > 0.12
        handle = max(30, round(rnd.gauss(240, 70)))
        calls.append(
            {
                "queue": rnd.choice(QUEUES),
                "agent": rnd.choice(AGENTS) if ok else None,
                "hour": rnd.choices(HOURS, weights=WEIGHTS)[0],
                "wait": round(rnd.expovariate(1 / 18)),
                "handle": handle if ok else 0,
                "answered": ok,
            }
        )
    return calls


def _stats(calls):
    offered = len(calls)
    ans = [c for c in calls if c["answered"]]
    in_sl = [c for c in ans if c["wait"] <= SL_SECONDS]
    if not offered:
        return {"offered": 0}
    return {
        "offered": offered,
        "answered": len(ans),
        "abandoned": offered - len(ans),
        "abandon_rate": round(100 * (offered - len(ans)) / offered, 1),
        "service_level": round(100 * len(in_sl) / offered, 1),
        "avg_wait": round(sum(c["wait"] for c in calls) / offered, 1),
        "avg_handle": round(sum(c["handle"] for c in ans) / len(ans), 1)
        if ans
        else 0,
    }


def summary():
    return _stats(_calls())


def queues():
    calls = _calls()
    return [
        dict(name=q, **_stats([c for c in calls if c["queue"] == q]))
        for q in QUEUES
    ]


def agents():
    calls = [c for c in _calls() if c["answered"]]
    out = []
    for a in AGENTS:
        mine = [c for c in calls if c["agent"] == a]
        out.append(
            {
                "name": a,
                "calls": len(mine),
                "avg_handle": round(
                    sum(c["handle"] for c in mine) / len(mine), 1
                )
                if mine
                else 0,
            }
        )
    return sorted(out, key=lambda x: -x["calls"])


def hourly():
    calls = _calls()
    return [
        {"hour": h, "calls": len([c for c in calls if c["hour"] == h])}
        for h in HOURS
    ]
