"""Research tools on OpenAlex (250M+ works, free, no key)."""
from __future__ import annotations

import datetime as dt
import httpx
from .. import config

API = "https://api.openalex.org/works"


def _params(**kw):
    if "per_page" in kw:
        kw["per-page"] = kw.pop("per_page")   # OpenAlex spells it with a hyphen
    if config.OPENALEX_MAILTO:
        kw["mailto"] = config.OPENALEX_MAILTO
    return kw


def _abstract(inv: dict | None) -> str:
    if not inv:
        return ""
    pos = sorted((p, w) for w, ps in inv.items() for p in ps)
    return " ".join(w for _, w in pos)


def _paper(w: dict, abstract_chars: int = 0) -> dict:
    p = {"title": w.get("display_name"), "year": w.get("publication_year"),
         "citations": w.get("cited_by_count"), "doi": w.get("doi"),
         "venue": ((w.get("primary_location") or {}).get("source") or {}).get("display_name")}
    if abstract_chars:
        p["abstract"] = _abstract(w.get("abstract_inverted_index"))[:abstract_chars]
    return p


async def paper_stats(topic: str, from_year: int = 2010) -> dict:
    """Total papers, papers per year, top-cited papers for a topic."""
    async with httpx.AsyncClient(timeout=30) as c:
        f = f"from_publication_date:{from_year}-01-01"
        total = (await c.get(API, params=_params(search=topic, per_page=1))).json()["meta"]["count"]
        grp = (await c.get(API, params=_params(search=topic, filter=f, group_by="publication_year", per_page=200))).json()
        top = (await c.get(API, params=_params(search=topic, sort="cited_by_count:desc", per_page=8))).json()
        oa = (await c.get(API, params=_params(search=topic, filter=f"{f},is_oa:true", per_page=1))).json()["meta"]["count"]
    years = sorted(((int(g["key"]), g["count"]) for g in grp.get("group_by", []) if str(g["key"]).isdigit()))
    this_year = dt.date.today().year
    years = [(y, n) for y, n in years if from_year <= y <= this_year]
    last5 = sum(n for y, n in years if y >= this_year - 5)
    res = {"topic": topic, "total_all_time": total, f"since_{from_year}": sum(n for _, n in years),
           "last_5_years": last5, "open_access_since_from_year": oa,
           "per_year": dict(years), "top_cited": [_paper(w) for w in top.get("results", [])],
           "note": f"OpenAlex keyword search; counts are approximate and include loosely related works. "
                   f"{this_year} is a partial year."}
    res["_ui"] = [{"kind": "chart", "payload": {
        "title": f"Papers per year — “{topic}”", "type": "bar",
        "labels": [str(y) for y, _ in years],
        "datasets": [{"label": "papers", "data": [n for _, n in years]}],
        "subtitle": f"{total:,} total all-time · {last5:,} in last 5 yrs · source: OpenAlex"}},
        {"kind": "papers", "payload": {"title": "Most-cited", "papers": res["top_cited"]}}]
    return res


async def novelty_scan(topic: str, idea: str = "", n_recent: int = 12) -> dict:
    """Pull recent + most-cited papers WITH abstracts so the brain can find gaps."""
    since = f"{dt.date.today().year - 2}-01-01"
    q = f"{topic} {idea}".strip()
    async with httpx.AsyncClient(timeout=30) as c:
        recent = (await c.get(API, params=_params(search=q, filter=f"from_publication_date:{since}",
                                                  sort="relevance_score:desc", per_page=n_recent))).json()
        classic = (await c.get(API, params=_params(search=topic, sort="cited_by_count:desc", per_page=6))).json()
    rec = [_paper(w, 700) for w in recent.get("results", [])]
    cla = [_paper(w, 500) for w in classic.get("results", [])]
    return {"topic": topic, "idea": idea, "recent_relevant": rec, "foundational": cla,
            "instructions": "Identify what these papers do NOT cover (data, modality, population/language, "
                            "leakage-aware evaluation, efficiency, explainability, robustness, quantum/graph/Mamba "
                            "variants, deployment). Propose concrete novelty angles and name the closest prior work.",
            "_ui": [{"kind": "papers", "payload": {"title": f"Recent work near “{q}”", "papers": rec}}]}
