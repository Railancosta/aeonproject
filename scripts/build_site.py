#!/usr/bin/env python3
"""Build AEON Project static site: home + library + 1000 hypothesis pages (200 flagship + 800 focused)."""
import html, json, re
from collections import Counter, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://aeonproject.onrender.com"
DISCLAIMER = ("Research and education only. Not medical advice. No therapy, immortality, "
              "or lifespan outcome is promised. <em>Homo Aeternus</em> is a long-term research "
              "horizon, not an existing species, product, or clinical claim.")

def esc(x): return html.escape(str(x), quote=True)

def load():
    items = []
    for i in range(1, 6):
        p = ROOT / "data" / f"batch{i}.json"
        items += json.loads(p.read_text(encoding="utf-8"))
    items.sort(key=lambda x: x["id"])
    assert len(items) == 200, f"expected 200 hypotheses, got {len(items)}"
    assert [x["id"] for x in items] == list(range(1, 201)), "ids must be 1..200"
    slugs = [x["slug"] for x in items]
    assert len(set(slugs)) == 200, "duplicate slugs"
    for x in items:
        assert re.fullmatch(r"[a-z0-9-]+", x["slug"]), x["slug"]
        assert len(x["title"].strip()) > 3 and len(x["domain"].strip()) > 3, x["id"]
        for k in ["hypothesis","mechanism","evidence","counterevidence",
                  "experiment","falsification","risks"]:
            assert len(str(x[k]).strip()) > 20, (x["id"], k)
        assert x["evidence_grade"] in {
            "A — human causal",
            "B — human observational + animal causal",
            "C — animal/cell causal",
            "D — early/speculative"}, (x["id"], x["evidence_grade"])
        assert len(x["predictions"]) == 3 and len(x["endpoints"]) == 3, x["id"]
        assert 2 <= len(x["references"]) <= 4, x["id"]
    return items

ANGLES = [
 ("causal-mechanism", "Causal mechanism test",
  "targeted perturbation of the proposed mechanism will move the primary endpoint in the predicted direction, an inactive matched perturbation will not, and rescue of the mechanism will reverse the effect",
  "This focused sub-hypothesis separates causation from correlation. Aging tissues change in thousands of correlated ways; a mechanism that merely tracks age will fail a perturbation-and-rescue test, while a causal driver should show dose-response, temporal precedence, and reversibility when the perturbation is withdrawn or rescued.",
  "The strongest alternative explanation is reverse causation or confounding: the proposed mechanism may change because the tissue is already aged or diseased, not the other way round. A perturbation that changes a biomarker without changing function would expose that weakness.",
  ["Perturbation changes {e0} in the predicted direction with a dose-response relationship.",
   "Rescue or withdrawal reverses at least part of the change in {e0}.",
   "An inactive matched control perturbation leaves {e0} unchanged."],
  "Add a perturbation-and-rescue arm to the parent design: randomised allocation to active perturbation, inactive matched control, and perturbation plus rescue, with blinded assessment of {e0}. Prespecify the minimum effect size that would count as causal support before unblinding."),
 ("biomarker-validation", "Biomarker validation test",
  "a prespecified measurement of the proposed mechanism will predict future functional decline better than chronological age and standard clinical variables alone, in an external validation cohort",
  "This focused sub-hypothesis tests measurement, not treatment. A mechanism that cannot be measured reliably, or whose measurement adds no predictive value beyond age and routine variables, cannot guide trials or medicine however elegant the underlying biology may be.",
  "Biomarkers frequently fail through overfitting, batch effects, cohort-specific confounding, and surrogate drift: a marker can predict risk in the discovery cohort and add nothing elsewhere. Prediction also does not prove that changing the marker changes the outcome.",
  ["The prespecified marker improves prediction of {e0} beyond age and standard variables in external validation.",
   "The marker shows acceptable test-retest reliability across laboratories and batches.",
   "Marker change precedes, rather than follows, change in {e0}."],
  "Run a prospective external-validation study with the assay, cut-offs, and analysis locked before outcomes are known. Compare a base model of age plus standard variables against the same model plus the marker, reporting discrimination, calibration, and reclassification for {e0}."),
 ("intervention-response", "Intervention response test",
  "an intervention that engages the proposed mechanism will improve the primary functional endpoint, and the size of improvement will track the degree of target engagement",
  "This focused sub-hypothesis tests whether engaging the mechanism is sufficient to help. Target engagement without functional benefit would mean the mechanism is a bystander, is engaged too late, or is compensated by redundant pathways — each a decisive scientific answer.",
  "Interventions often have off-target effects, so benefit without target engagement, or engagement without benefit, both undermine the parent claim. Short trials also risk mistaking transient biomarker movement for durable healthspan gain.",
  ["Greater target engagement predicts greater improvement in {e0}.",
   "Benefit persists beyond the immediate treatment window rather than vanishing at washout.",
   "Participants or animals without target engagement show no improvement in {e0}."],
  "Use a randomised, controlled design with measured target engagement as a prespecified mediator. Analyse whether change in the mechanism statistically mediates change in {e0}, and include a washout phase to test durability rather than transient effects."),
 ("safety-translation", "Safety and translation test",
  "the proposed mechanism can be modulated within a therapeutic window that improves function without unacceptable harm, in the population and tissue where benefit is claimed",
  "This focused sub-hypothesis tests the window between benefit and harm. Aging mechanisms are usually pleiotropic: the same pathway that repairs one tissue may promote cancer, impair immunity, or disturb metabolism in another. A benefit with no safe window is not a medicine.",
  "Harms may be rare, delayed, or confined to subgroups that small studies miss. Animal safety does not guarantee human safety, and suppressing a damage response can trade short-term function for long-term disease.",
  ["A dose or exposure range exists where {e0} improves without prespecified serious harms rising.",
   "Harms, if any, are detectable early by prespecified monitoring markers.",
   "The benefit-harm balance holds in older and comorbid subgroups, not only in the healthiest subjects."],
  "Prespecify harm endpoints with the same rigour as benefit endpoints, power the study to detect them, and stratify by age and comorbidity. Include long follow-up for delayed harms and an independent safety review with stopping rules tied to {e0} and adverse events."),
]

def expand(flagship):
    """200 flagship hypotheses + 4 focused sub-hypotheses each = 1000 pages."""
    items = []
    for x in flagship:
        y = dict(x); y["kind"] = "Flagship hypothesis"; y["parent"] = None
        items.append(y)
    next_id = 201
    for x in flagship:
        for suffix, label, claim, mech_extra, counter_extra, preds, exp_extra in ANGLES:
            e0 = x["endpoints"][0]
            items.append({
                "id": next_id, "slug": f'{x["slug"]}-{suffix}',
                "title": f'{x["title"]} — {label.lower()}',
                "domain": x["domain"], "kind": f'Focused sub-hypothesis · {label}',
                "parent": x["id"],
                "hypothesis": (f'Focused test of flagship H-{x["id"]:03d}: {claim}. '
                               f'Parent claim: {x["hypothesis"]}'),
                "mechanism": x["mechanism"] + " " + mech_extra,
                "evidence": x["evidence"] + (f' This sub-hypothesis inherits that evidence base from H-{x["id"]:03d}; '
                    "it adds no new claim of fact, only a sharper test of one part of the parent claim."),
                "counterevidence": x["counterevidence"] + " " + counter_extra,
                "predictions": [p.format(e0=e0) for p in preds],
                "experiment": x["experiment"] + " " + exp_extra.format(e0=e0),
                "endpoints": x["endpoints"],
                "falsification": (f'This sub-hypothesis is falsified if its prespecified test fails: {claim.split(",")[0]} '
                                  f'does not hold under the design above. Parent falsification criterion: {x["falsification"]}'),
                "risks": x["risks"],
                "evidence_grade": x["evidence_grade"],
                "references": x["references"],
            })
            next_id += 1
    assert len(items) == 1000, len(items)
    assert len(set(i["slug"] for i in items)) == 1000
    return items


def head(title, desc, prefix=""):
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ccircle cx='50' cy='50' r='42' fill='none' stroke='%237dd3fc' stroke-width='6'/%3E%3Cpath d='M30 25 C70 40 30 60 70 75 M70 25 C30 40 70 60 30 75' stroke='%23a7f3d0' stroke-width='5' fill='none'/%3E%3C/svg%3E">
<link rel="stylesheet" href="{prefix}styles.css"></head><body>"""

def nav(prefix=""):
    return f"""<header class="nav">
<a class="brand" href="{prefix}index.html"><span class="mark">Æ</span> AEON <small>PROJECT</small></a>
<nav><a href="{prefix}index.html#thesis">Thesis</a><a href="{prefix}library.html">1,000 Hypotheses</a>
<a href="{prefix}index.html#methods">Methods</a><a href="{prefix}index.html#roadmap">Roadmap</a>
<a href="{prefix}index.html#principles">Principles</a></nav>
<a class="btn small" href="https://github.com/Railancosta/aeonproject" target="_blank" rel="noopener">GitHub ↗</a>
</header>"""

def footer(prefix=""):
    return f"""<footer><strong>Æ AEON PROJECT</strong>
<p>From <em>Homo sapiens</em> toward <em>Homo Aeternus</em> — through evidence, safety, and open science.</p>
<p class="fine">{DISCLAIMER}</p>
<p class="fine"><a href="{prefix}library.html">Hypothesis library</a> · <a href="{prefix}sitemap.xml">Sitemap</a></p>
</footer><script src="{prefix}script.js"></script></body></html>"""

def grade_class(g): return "grade-" + g.strip()[0].lower()

def hypothesis_page(x, items):
    pos = items.index(x)
    prev = items[pos-1] if pos > 0 else None
    nxt = items[pos+1] if pos < len(items)-1 else None
    related = [y for y in items if y["domain"] == x["domain"] and y["id"] != x["id"]][:4]
    if len(related) < 4:
        related += [y for y in items if y not in related and y["id"] != x["id"]][:4-len(related)]
    preds = "".join(f"<li>{esc(p)}</li>" for p in x["predictions"])
    ends = "".join(f"<li>{esc(p)}</li>" for p in x["endpoints"])
    refs = "".join(f"<li>{esc(r)}</li>" for r in x["references"])
    rel = "".join(f'<a class="rel" href="{y["slug"]}.html"><b>H-{y["id"]:03d}</b> {esc(y["title"])}</a>' for y in related)
    prevnext = '<div class="prevnext">'
    prevnext += f'<a href="{prev["slug"]}.html">← H-{prev["id"]:03d} {esc(prev["title"])}</a>' if prev else '<a href="../library.html">← Library</a>'
    prevnext += f'<a href="{nxt["slug"]}.html">H-{nxt["id"]:03d} {esc(nxt["title"])} →</a>' if nxt else '<a href="../library.html">Library →</a>'
    prevnext += "</div>"
    by_id = {y["id"]: y for y in items}
    parent_link = ""
    if x.get("parent"):
        par = by_id[x["parent"]]
        parent_link = (f'<section class="cite"><h2>Flagship hypothesis</h2><p>This page is a focused test of '
                       f'<a href="{par["slug"]}.html">H-{par["id"]:03d}: {esc(par["title"])}</a>.</p></section>')
    sub_links = ""
    if not x.get("parent"):
        subs = [y for y in items if y.get("parent") == x["id"]]
        if subs:
            links = "".join(f'<a class="rel" href="{y["slug"]}.html"><b>H-{y["id"]:03d}</b> {esc(y["kind"].split("· ")[-1])}</a>' for y in subs)
            sub_links = f'<section><h2>Four focused tests of this hypothesis</h2><div class="related">{links}</div></section>'
    return head(f'H-{x["id"]:03d} {x["title"]} — AEON Project',
                x["hypothesis"][:180], "../") + nav("../") + f"""
<main class="paper">
<p class="crumb"><a href="../index.html">AEON Project</a> / <a href="../library.html">1,000 Hypotheses</a> / H-{x["id"]:03d}</p>
<p class="eyebrow">{esc(x["domain"]).upper()}</p>
<h1 class="paper-title">{esc(x["title"])}</h1>
<div class="meta"><span class="badge">Hypothesis H-{x["id"]:03d} of 1,000</span><span class="badge">{esc(x.get("kind","Flagship hypothesis"))}</span>
<span class="badge {grade_class(x["evidence_grade"])}">Evidence grade {esc(x["evidence_grade"])}</span>
<span class="badge">Status: open for rigorous analysis</span></div>

<section class="callout"><h2>Hypothesis</h2><p class="hyp">{esc(x["hypothesis"])}</p>
<p class="fine">A hypothesis is a testable claim, not a conclusion. This page states what would support it, what counts against it, and what would falsify it.</p></section>

<section><h2>1 · Biological mechanism</h2><p>{esc(x["mechanism"])}</p></section>
<section><h2>2 · Evidence in favour</h2><p>{esc(x["evidence"])}</p></section>
<section class="counter"><h2>3 · Counterevidence and limits</h2><p>{esc(x["counterevidence"])}</p></section>
<section><h2>4 · Testable predictions</h2><ol>{preds}</ol>
<p>If these predictions fail under well-powered, preregistered tests, confidence in the hypothesis must fall — regardless of how attractive the idea is.</p></section>
<section><h2>5 · Rigorous test design</h2><p>{esc(x["experiment"])}</p>
<h3>Primary endpoints</h3><ul>{ends}</ul>
<p><strong>Analysis standard:</strong> preregistration, blinded outcome assessment where feasible, prespecified primary endpoint, correction for multiple comparisons, full reporting of negative results, and independent replication before any translational claim.</p></section>
<section class="falsify"><h2>6 · Falsification criterion</h2><p>{esc(x["falsification"])}</p></section>
<section><h2>7 · Risks, ethics, and translation barriers</h2><p>{esc(x["risks"])}</p>
<p>No human application follows from this page. Any future translation would require replicated causal evidence, formal safety testing, ethics review, and regulatory approval.</p></section>
<section><h2>8 · References</h2><ol class="refs">{refs}</ol>
<p class="fine">References are starting points for critical reading, not endorsements of this hypothesis. Check whether each study was in cells, animals, or humans, and whether its endpoint was a surrogate or a clinical outcome.</p></section>
<section class="cite"><h2>How to cite this hypothesis</h2>
<p>AEON Project. <em>H-{x["id"]:03d}: {esc(x["title"])}.</em> From <em>Homo sapiens</em> toward <em>Homo Aeternus</em> — 1,000 Hypotheses (200 flagship + 800 focused). {BASE}/research/{x["slug"]}.html</p></section>
{parent_link}{sub_links}<section><h2>Related hypotheses</h2><div class="related">{rel}</div></section>
{prevnext}
</main>""" + footer("../")

def library_page(items):
    domains = OrderedDict()
    for x in items: domains.setdefault(x["domain"], []).append(x)
    options = "".join(f'<option value="{esc(d)}">{esc(d)} ({len(v)})</option>' for d, v in domains.items())
    cards = ""
    for x in items:
        search = esc((x["title"] + " " + x["domain"] + " " + x["hypothesis"]).lower())
        cards += f"""<a class="hcard" href="research/{x["slug"]}.html" data-domain="{esc(x["domain"])}" data-search="{search}">
<b>H-{x["id"]:03d}</b><span class="badge {grade_class(x["evidence_grade"])}">{esc(x["evidence_grade"].split(" —")[0])}</span>
<h3>{esc(x["title"])}</h3><p>{esc(x["hypothesis"])}</p><small>{esc(x["domain"])}</small></a>"""
    return head("1,000 Hypotheses — AEON Project",
                "One thousand falsifiable hypotheses (200 flagship plus 800 focused sub-hypotheses) on aging, healthspan extension, and the path from Homo sapiens toward Homo Aeternus, each with evidence, counterevidence, and a rigorous test design.") + nav() + f"""
<main>
<section class="hero compact"><p class="eyebrow">THE AEON HYPOTHESIS LIBRARY</p>
<h1>1,000 hypotheses.<br><span>Zero promises.</span></h1>
<p class="lead">200 flagship hypotheses, each with four focused sub-hypotheses — causal mechanism, biomarker validation, intervention response, and safety/translation — for 1,000 complete pages. Every hypothesis below is stated so it can fail. Each page gives the mechanism, the evidence for and against, three testable predictions, a rigorous experiment, primary endpoints, a falsification criterion, risks, and references.</p>
<div class="stats"><div><strong>1,000</strong><span>complete research pages</span></div>
<div><strong>{len(domains)}</strong><span>scientific domains</span></div>
<div><strong>0</strong><span>claims of immortality</span></div></div></section>
<section class="section">
<div class="filters"><input id="q" type="search" placeholder="Search hypotheses, mechanisms, diseases…" aria-label="Search hypotheses">
<select id="domain" aria-label="Filter by domain"><option value="">All domains (1,000)</option>{options}</select></div>
<p class="sub" id="count">Showing 1,000 of 1,000 hypotheses.</p>
<div class="hgrid" id="hgrid">{cards}</div>
<p class="note" id="empty" hidden>No hypothesis matches that search. Try a shorter term.</p>
</section></main>""" + footer()

def home_page(items):
    domains = OrderedDict()
    for x in items: domains.setdefault(x["domain"], []).append(x)
    grades = Counter(x["evidence_grade"].split(" —")[0] for x in items)
    dcards = ""
    for d, v in domains.items():
        first = v[0]
        dcards += f"""<article><h3>{esc(d)}</h3><p>{len(v)} hypotheses ({len(v)//5} flagship + {len(v)-len(v)//5} focused)</p>
<p><a href="research/{first["slug"]}.html">Start with H-{first["id"]:03d}: {esc(first["title"])} →</a></p></article>"""
    featured_ids = [1, 41, 81, 121, 161, 200]
    feat = ""
    for i in featured_ids:
        x = items[i-1]
        feat += f"""<a class="hcard" href="research/{x["slug"]}.html"><b>H-{x["id"]:03d}</b>
<span class="badge {grade_class(x["evidence_grade"])}">{esc(x["evidence_grade"].split(" —")[0])}</span>
<h3>{esc(x["title"])}</h3><p>{esc(x["hypothesis"])}</p><small>{esc(x["domain"])}</small></a>"""
    return head("AEON Project — From Homo sapiens toward Homo Aeternus",
                "AEON Project: 1,000 falsifiable hypotheses (200 flagship + 800 focused) on aging biology and healthspan extension, with evidence, counterevidence, rigorous test designs, and honest limits.") + nav() + f"""
<main id="top">
<section class="hero"><div class="glow"></div>
<p class="eyebrow">OPEN BIOTECHNOLOGY · LONGEVITY SCIENCE · HUMAN FUTURE</p>
<h1>From <em>Homo sapiens</em><br>toward <span>Homo Aeternus.</span></h1>
<p class="lead">AEON Project asks whether aging — a measurable biological process — can be slowed, repaired, or partially reversed. This edition states the programme as <strong>1,000 falsifiable hypotheses</strong> — 200 flagship claims, each broken into four focused tests, each with evidence, counterevidence, and the experiment that could prove it wrong.</p>
<div class="actions"><a class="btn primary" href="library.html">Explore all 1,000 hypotheses</a>
<a class="btn" href="#methods">How to judge the evidence</a></div>
<div class="stats"><div><strong>1,000</strong><span>complete hypothesis pages</span></div>
<div><strong>{len(domains)}</strong><span>scientific domains</span></div>
<div><strong>0</strong><span>promises of immortality.<br>Evidence first.</span></div></div>
<p class="note"><em>Homo Aeternus</em> is our long-term research horizon — not an existing species, product, or medical claim.</p>
</section>

<section id="thesis" class="section two"><div><p class="eyebrow">THE THESIS</p>
<h2>Aging is biology.<br>Biology can be understood.</h2></div>
<div class="prose"><p>Modern humans did not evolve for a century of healthy life. Molecular damage accumulates, repair weakens, senescent cells persist, mitochondria lose efficiency, stem-cell reserves narrow, and tissues lose regenerative capacity. The result is not one disease but rising vulnerability to many.</p>
<p>AEON's claim is deliberately narrow and testable: <strong>at least some drivers of aging are causal, measurable, and modifiable</strong> — first in cells and model organisms, then, only with replicated evidence and regulatory approval, in medicine.</p>
<p>The goal is not merely more years. It is more <strong>healthy years</strong>: cognition, strength, immunity, mobility, and independence preserved for longer.</p></div></section>

<section class="section band"><h2>What “Homo Aeternus” means here</h2>
<div class="cards three">
<article><h3>It means</h3><ul><li>Radically extended healthspan</li><li>Repair of age-related damage</li><li>Prevention before disease</li><li>Human flourishing across a longer life</li></ul></article>
<article><h3>It does not mean</h3><ul><li>Guaranteed immortality</li><li>Untested self-experimentation</li><li>Germline editing of children</li><li>Replacing humanity or human dignity</li></ul></article>
<article><h3>The standard</h3><ul><li>Falsifiable hypotheses</li><li>Independent replication</li><li>Safety before speed</li><li>Open methods and honest limits</li></ul></article>
</div></section>

<section class="section"><p class="eyebrow">START HERE</p><h2>Six doors into the library.</h2>
<div class="hgrid">{feat}</div>
<div class="actions"><a class="btn primary" href="library.html">Open the full library of 1,000 →</a></div></section>

<section class="section"><p class="eyebrow">THE MAP</p><h2>{len(domains)} domains, one aging organism.</h2>
<p class="sub">Aging is not a single switch. The library is organised so each domain can be attacked, replicated, or refuted on its own evidence.</p>
<div class="cards three">{dcards}</div></section>

<section id="methods" class="section band"><p class="eyebrow">METHODS</p>
<h2>Built for demanding scientific analysis.</h2>
<div class="cards three">
<article><h3>Evidence grades</h3><p><strong>A</strong> — human causal evidence ({grades.get("A",0)} hypotheses). <strong>B</strong> — human observational plus animal causal ({grades.get("B",0)}). <strong>C</strong> — animal or cell causal ({grades.get("C",0)}). <strong>D</strong> — early or speculative ({grades.get("D",0)}). A grade describes today's evidence, not the size of the dream.</p></article>
<article><h3>Every page can fail</h3><p>Each hypothesis carries three predictions, a controlled test design, primary endpoints, and an explicit falsification criterion. If the test fails, the hypothesis loses — publicly.</p></article>
<article><h3>Surrogates are not outcomes</h3><p>A younger epigenetic clock, a cleared senescent cell, or a longer-lived mouse is not proof of longer healthy human life. Pages distinguish surrogate endpoints from clinical outcomes throughout.</p></article>
</div>
<div class="prose"><p><strong>How to read critically:</strong> ask whether the evidence is human, animal, or cellular; whether the endpoint was lifespan, healthspan, or a biomarker; whether the effect replicated; what the absolute effect size was; and what harm was looked for. The counterevidence section of every page is there to make that reading unavoidable.</p></div>
</section>

<section id="roadmap" class="section"><p class="eyebrow">ROADMAP</p><h2>From knowledge to proof.</h2>
<div class="roadmap">
<article><span>Phase 0 · Now</span><h3>Open foundation</h3><p>Public website, 1,000-hypothesis library (200 flagship + 800 focused), literature-grounded research map. No clinical claims.</p></article>
<article><span>Phase 1</span><h3>Measure aging</h3><p>Validate biomarkers and aging clocks against hard outcomes; build open, reproducible analysis pipelines.</p></article>
<article><span>Phase 2</span><h3>Test in models</h3><p>Partner with qualified laboratories to test the strongest hypotheses in cells and model organisms under approved protocols.</p></article>
<article><span>Phase 3</span><h3>Translate safely</h3><p>Only candidates with replicated benefit and acceptable safety move toward regulated preclinical development.</p></article>
<article><span>Phase 4</span><h3>Medicine, if proven</h3><p>Human studies only through ethics review, regulators, and clinical-trial standards. Nothing reaches people on hype.</p></article>
</div></section>

<section id="principles" class="section band"><p class="eyebrow">NON-NEGOTIABLES</p>
<h2>Longer life must remain a human life.</h2>
<div class="cards three">
<article><h3>Science</h3><p>Claims follow data. Negative results are published. Correlation is never sold as rejuvenation.</p></article>
<article><h3>Safety &amp; ethics</h3><p>No DIY gene editing, no unapproved human experiments, no enhancement that endangers others or future generations.</p></article>
<article><h3>Access</h3><p>A longer healthy life should not belong only to the rich. Open knowledge is part of the mission.</p></article>
</div></section>

<section class="section faq"><p class="eyebrow">QUESTIONS</p><h2>Honest answers.</h2>
<details><summary>Is AEON claiming humans can become immortal?</summary><p>No. Immortality is unproven. AEON studies whether healthy lifespan can be substantially extended through biotechnology, hypothesis by hypothesis.</p></details>
<details><summary>Why 1,000 hypotheses instead of one answer?</summary><p>Because aging has many interacting drivers and no single proven master switch in humans. The library states 200 flagship claims and breaks each into four focused tests — causal mechanism, biomarker validation, intervention response, and safety/translation — so each idea earns or loses credibility on its own evidence.</p></details>
<details><summary>Is this medical advice or a treatment?</summary><p>No. This is a research initiative and educational website. It does not diagnose, treat, or recommend therapies, supplements, or doses.</p></details>
<details><summary>Why “Homo Aeternus”?</summary><p>It names the horizon: a future human condition defined less by inevitable decline and more by maintained repair, resilience, and health.</p></details>
<details><summary>How can researchers collaborate or refute a hypothesis?</summary><p>Open an issue on GitHub naming the hypothesis (for example H-041), your field, and the evidence or experiment you propose. Refutations are welcome contributions.</p></details>
</section>

<section id="join" class="section join"><p class="eyebrow">BUILD THE FUTURE OF AGING SCIENCE</p>
<h2>Help humanity outlive decline.</h2>
<p>Biologists, physicians, data scientists, engineers, ethicists, and curious independent researchers are welcome.</p>
<div class="actions center"><a class="btn primary" href="library.html">Read the 1,000 hypotheses</a>
<a class="btn" href="https://github.com/Railancosta/aeonproject/issues" target="_blank" rel="noopener">Collaborate on GitHub</a></div>
</section></main>""" + footer()

def main():
    items = expand(load())
    (ROOT / "research").mkdir(exist_ok=True)
    for old in (ROOT / "research").glob("*.html"): old.unlink()
    for x in items:
        (ROOT / "research" / f'{x["slug"]}.html').write_text(hypothesis_page(x, items), encoding="utf-8")
    (ROOT / "library.html").write_text(library_page(items), encoding="utf-8")
    (ROOT / "index.html").write_text(home_page(items), encoding="utf-8")
    urls = [f"{BASE}/", f"{BASE}/library.html"] + [f'{BASE}/research/{x["slug"]}.html' for x in items]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"<url><loc>{u}</loc></url>" for u in urls] + ["</urlset>"]
    (ROOT / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    words = sum(len((ROOT / "research" / f'{x["slug"]}.html').read_text(encoding="utf-8").split()) for x in items)
    print(f"built home + library + {len(items)} hypothesis pages (200 flagship + 800 focused); research words={words}; "
          f"domains={len(set(x['domain'] for x in items))}")

if __name__ == "__main__":
    main()
