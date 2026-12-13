"""Build the public MechOS overview page.

Run from this folder: python build.py <path to the MechOS repository>
It copies the MechOS logo into the page inline, so the logo uses the page's Lato font.
It also copies the public explainers and their films into explainers/.
"""
import re
import shutil
import subprocess
import sys
from html import escape
from pathlib import Path

MECHOS = Path(sys.argv[1])
HERE = Path(__file__).parent
CONTACT = "contact@mechanicalrock.io"
MAILTO = f"mailto:{CONTACT}?subject=MechOS"
MAILTO_SIM = f"mailto:{CONTACT}?subject=MechOS%20live%20simulation"

logo = (MECHOS / "docs" / "images" / "mechos-logo-dark.svg").read_text(encoding="utf-8")
logo = logo.replace('<rect width="500" height="200" rx="16" fill="#333132"/>', "")
logo = logo.replace("<svg ", '<svg class="logo" ', 1)
icon = (MECHOS / "docs" / "images" / "mechos-mark.svg").read_text(encoding="utf-8")
(HERE / "mechos-mark.svg").write_text(icon, encoding="utf-8")

outcomes = [
    ("Sponsor", "Measured value", "Today's position written down with sources and dates. One measure that should move, one that must not get worse, and a weekly read of both."),
    ("Product or business owner", "Faster decisions", "The choice on one page with its evidence, and examples of the right behaviour that you agree before anything is built."),
    ("Founder in a Labs engagement", "A prototype you can judge", "A small test of the idea against agreed examples, and a planned handover to an engineering team when it becomes a product."),
    ("Accountable for go-live", "A safer go-live", "A named person's yes before release. An independent go-live check for when no engineering team is involved, built and tested on an invented prototype."),
]
outcomes_html = "".join(
    f'<div class="card"><p class="who">{escape(who)}</p><h3>{escape(h)}</h3><p>{escape(p)}</p></div>'
    for who, h, p in outcomes)

steps = [
    ("A seat drafts", "Each agent has one job, the skills it follows and only the tools it needs."),
    ("Claims are checked", "Flagged wording is checked by a person against a register of evidence. The tool does not open the evidence itself."),
    ("A second model reviews", "A model from a different provider checks the work read-only, against the same acceptance."),
    ("A named person decides", "Nothing leaves until its approver says yes. Agents never send."),
]

ENG = "Engineering IP, below the line. "

groups = [
    ("Delivery", "Get engagements done faster, and the same way every time.", [
        ("Requirements to acceptance", "A request turned into examples and checks the team can build to."),
        ("Product discovery", "A testable bet, an experiment plan and a pilot before anyone builds."),
        ("Agentic delivery line", ENG + "Changes built by agents with a signed-off spec and merge, and review set by risk."),
        ("Proposal to SOW", "Reader-specific proposals and statements of work, with every claim checked."),
        ("Handover that sticks", "Your team runs a full cycle without us, with the runbook to prove it."),
    ]),
    ("Client access", "How your team adopts MechOS on its own tenant.", [
        ("Leadership rhythm", "A morning digest, a weekly brief and decision briefs drafted from your own records."),
        ("Trust and claims", "Claims checked and sensitive data caught before anything is shared."),
        ("People enablement", "An onboarding or new-workflow practice run with a clear owner, and a plan for the next team."),
        ("Customer success", "Accounts handed from sales to delivery with the accepted terms."),
        ("Records and filing", "Folders tidied, duplicates caught by content, and every bulk change reconciled first."),
    ]),
    ("Multi-agent orchestration", "Run many agents safely.", [
        ("Seat design", "Agents with one job each, a named approver and only the tools they need."),
        ("Multi-model review", "A model from a different provider reviews against the same acceptance."),
        ("Research and context", "One agent researches while another holds the decision and the context."),
        ("The factory", "Repeat work run in batches, after a three-item pilot."),
        ("Supervised parallel work", "Parallel workers under a supervisor with worker and time limits."),
        ("Autonomy ladder", "How much agents may do alone on each class of change, earned when the measures hold."),
    ]),
]

def read_pack(path):
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    name = lines[0].lstrip("# ").strip()
    lead = next(l for l in lines if l.startswith("**") and ".**" in l)
    kind, what = lead[2:].split(".**", 1)
    sees = next(l for l in lines if l.startswith("- **What they see:**")).split(":**", 1)[1].strip()

    def section(title):
        i = lines.index(f"## {title}")
        out = []
        for l in lines[i + 1:]:
            if l.startswith("## "):
                break
            if l.startswith("- "):
                out.append(l[2:])
        return out

    return dict(slug=path.stem, name=name, kind=kind.strip(), what=what.strip(), sees=sees,
                gets=section("What the client gets"), worked=section("How we know it worked"))


# Business-facing lines come first. Engineering-only lines are labelled and come last.
ENGINEERING = ["integration-risk-scan", "devops-kickstart", "well-architected-review"]
PART_ENGINEERING = ["ai-kickstarter", "bdd-kickstart", "assess"]
PACK_ORDER = ["ai-kickstarter", "delivery-signal-scan", "maturity-review", "measure-what-matters",
              "ai-ways-of-working", "bdd-kickstart", "assess"] + ENGINEERING
ENG_LABEL = "Engineering IP, below the line"
packs = [read_pack(MECHOS / "mechos" / "accelerators" / f"{slug}.md") for slug in PACK_ORDER]
for k in packs:
    if k["slug"] == "delivery-signal-scan":
        k["what"] += " It has run read-only on public repositories with years of history."
    elif k["slug"] == "maturity-review":
        k["name"] = "Maturity assessment"
        k["what"] = (
            "A report of where delivery stands in five areas, and which three things to fix first. "
            "The one run so far was a desk review of our own records, without interviews."
        )
        k["gets"] = [
            "A level for each of five areas, or \"too little evidence\" where evidence is thin",
            "Three moves to make first, with a named owner",
            "A flag where two roles answered two or more levels apart",
        ]
    elif k["slug"] == "well-architected-review":
        k["what"] = (
            "An AWS Well-Architected review written to run on each AWS build, "
            "so risks are found while they're cheap to fix. It has not run as a line."
        )


def pack_card(k):
    gets = "".join(f"<li>{escape(g)}</li>" for g in k["gets"])
    kind = "Grew from a discovery offer" if k["kind"].startswith("Discovery") else "Grew from a kickstart"
    label = ENG_LABEL if k["slug"] in ENGINEERING else f"Part {ENG_LABEL}" if k["slug"] in PART_ENGINEERING else ""
    eng = f'<span class="eng">{label}</span>' if label else ""
    return (f'<article class="pack"><div class="tags"><span class="kind">{escape(kind)}</span>{eng}</div>'
            f'<h3>{escape(k["name"])}</h3><p>{escape(k["what"])}</p>'
            f'<h4>The simulation is designed to show</h4><p class="sees">{escape(k["sees"])}</p>'
            f'<h4>When it runs, you get</h4><ul>{gets}</ul></article>')


packs_html = "".join(pack_card(k) for k in packs)

parts = [
    ("Runtimes", "The one your team works in leads. A model from another provider reviews read-only, where the data rules allow."),
    ("Seats", "Agents with one job each, the tools that job needs and nothing more."),
    ("Skills", "The written method each seat follows, so the work is done the same way every time."),
    ("Gates", "Acceptance agreed first, every claim checked, a second-model review and a named person's yes."),
    ("Records", "A Claims block at the end of every step, and a baseline every result is measured against."),
]
parts_html = "".join(f'<div class="part"><h3>{escape(h)}</h3><p>{escape(t)}</p></div>' for h, t in parts)

motions = [
    ("1", "Simulate", "Watch MechOS run one line of your work end to end. First on a fictional scenario, then on one of your own processes with sample data, on your tenant. Your people are the approvers. You see a false claim caught, a boundary held and a second model push back.", "Embed"),
    ("2", "Implement", "We build that line around your real workflow: your tools, your approvers, your risk classes and your baseline. Your team runs full cycles until it can run them without us.", "Build and Equip"),
    ("3", "Run", "Your team runs it, and MechOps can run it with you. Agents take on more one class of change at a time, only when the measures hold and your approver agrees in writing.", "Run and improve"),
]
motions_html = "".join(
    f'<div class="motion"><span class="num">{n}</span><h3>{escape(h)}</h3><p>{escape(t)}</p><span class="map">Mechanical Rock: {escape(m)}</span></div>'
    for n, h, t, m in motions)

functions = ["Business and strategy", "Business analysis", "Requirements", "Product", "HR and people", "Operations"]


def cards(items):
    return "".join(f'<div class="card"><h4>{escape(n)}</h4><p>{escape(d)}</p></div>' for n, d in items)


steps_html = "".join(
    f'<div class="step"><span class="num">{i}</span><h3>{escape(h)}</h3><p>{escape(p)}</p></div>'
    for i, (h, p) in enumerate(steps, 1))
groups_html = "".join(
    f'<section class="group"><h3>{escape(t)}</h3><p class="lead">{escape(s)}</p><div class="cards">{cards(items)}</div></section>'
    for t, s, items in groups)
chips = "".join(f"<span>{escape(f)}</span>" for f in functions)

FILMS = [
    "what-mechos-is",
    "maturity-assessment",
    "delivery-signal-scan",
    "delivery-forecasting",
    "weekly-read-back",
    "go-live-gate",
    "ai-security-simulation",
    "bdd-simulation",
    "claims-checker",
    "end-to-end-demo",
]
LEAKS = ("mechos/", "scripts/", "../examples/", "C:\\", "Users/", "<code>mechos")
ENG_CONTACT = (
    "<p>The files sit in the private MechOS repository. "
    "Ask Mechanical Rock for a walkthrough, or "
    '<a href="mailto:contact@mechanicalrock.io?subject=MechOS">get in touch</a>.</p>'
)
BDD_LINKS = (
    ("../examples/bdd-simulation/mechos-bdd-written-explainer.html", "../simulation/mechos-bdd-written-explainer.html"),
    ("../examples/bdd-simulation/pay-station-prototype.html", "../simulation/pay-station-prototype.html"),
)


def assert_public(name, html):
    for needle in LEAKS:
        if needle in html:
            raise RuntimeError(f"{name} still contains {needle!r}")


def rewrite_engineers(name, html):
    if html.count('<div class="eng">') != 1:
        raise RuntimeError(f"{name} should have one engineers block")
    match = re.search(r'<div class="eng">(.*?)</div>', html, re.S)
    inner = match.group(1)
    first = re.search(r"<p>.*?</p>", inner, re.S)
    kept = first.group(0) if first and "<code" not in first.group(0) else ""
    return html[:match.start(1)] + kept + ENG_CONTACT + html[match.end(1):]


def public_explainer(name, html):
    if name == "index.html":
        html, removed = re.subn(
            r' and <a href="scripts/[^"]+">the video script</a>',
            "",
            html,
        )
        if removed != len(FILMS):
            raise RuntimeError(f"expected {len(FILMS)} script links removed, got {removed}")
        private = "The working tools sit in the folders named on the pages, under <code>mechos/</code>."
        if private not in html:
            raise RuntimeError("set index footer sentence missing")
        html = html.replace(private, '<a href="../index.html">The MechOS overview</a>.', 1)
    else:
        html = rewrite_engineers(name, html)
        if name == "bdd-simulation.html":
            for old, new in BDD_LINKS:
                if html.count(old) != 1:
                    raise RuntimeError(f"{name} missing {old}")
                html = html.replace(old, new, 1)
        back = '<a href="index.html">Back to the full set</a>'
        if html.count(back) != 1:
            raise RuntimeError(f"{name} back link count is {html.count(back)}")
        html = html.replace(
            back,
            back + ' or <a href="../index.html">the MechOS overview</a>',
            1,
        )
    if html.count("</head>") != 1:
        raise RuntimeError(f"{name} head count is {html.count('</head>')}")
    if 'name="robots"' not in html:
        html = html.replace("</head>", '<meta name="robots" content="noindex">\n</head>', 1)
    assert_public(name, html)
    return html


def film_title(page_html, name):
    match = re.search(r"<h1>(.*?)</h1>", page_html, re.S)
    if not match:
        raise RuntimeError(f"{name} has no h1")
    return re.sub(r"<[^>]+>", "", match.group(1)).strip()


def film_summary(index_html, name):
    match = re.search(rf'id="tile-{name}".*?</h2>\s*<p>(.*?)</p>', index_html, re.S)
    if not match:
        raise RuntimeError(f"{name} has no tile summary")
    return re.sub(r"<[^>]+>", "", match.group(1)).strip()


def ensure_poster(mp4, jpg):
    if jpg.is_file():
        return
    jpg.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(
        ["ffmpeg", "-y", "-ss", "6", "-i", str(mp4), "-frames:v", "1", "-q:v", "3", str(jpg)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0 or not jpg.is_file():
        detail = (proc.stderr or "").strip().splitlines()
        tail = " ".join(detail[-4:])
        raise RuntimeError(f"ffmpeg failed for {mp4.name}: {tail}")


def publish_explainers():
    src = MECHOS / "mechos" / "explainers"
    out = HERE / "explainers"
    out.mkdir(parents=True, exist_ok=True)
    index_html = (src / "index.html").read_text(encoding="utf-8")
    pages = {name: (src / f"{name}.html").read_text(encoding="utf-8") for name in FILMS}
    written = {"index.html": public_explainer("index.html", index_html)}
    for name in FILMS:
        written[f"{name}.html"] = public_explainer(f"{name}.html", pages[name])
    for filename, html in written.items():
        (out / filename).write_text(html, encoding="utf-8")
    video_out = out / "video"
    video_out.mkdir(parents=True, exist_ok=True)
    for name in FILMS:
        for ext in (".mp4", ".vtt"):
            source = src / "video" / f"{name}{ext}"
            if not source.is_file():
                raise FileNotFoundError(source)
            shutil.copyfile(source, video_out / source.name)
        ensure_poster(src / "video" / f"{name}.mp4", video_out / f"{name}.jpg")
    cards_html = []
    for name in FILMS:
        title = escape(film_title(pages[name], name))
        summary = escape(film_summary(index_html, name))
        cards_html.append(
            f'<article class="film"><h3>{title}</h3>'
            f'<video controls preload="metadata" poster="explainers/video/{name}.jpg">'
            f'<source src="explainers/video/{name}.mp4" type="video/mp4">'
            f'<track kind="captions" src="explainers/video/{name}.vtt" srclang="en" label="English" default>'
            f'</video><p>{summary}</p>'
            f'<p><a href="explainers/{name}.html">Read the page</a></p></article>'
        )
    return (
        '<section id="films">'
        '<h2>Watch how each part works</h2>'
        '<p class="lead">Ten short silent films with captions, one for each part of MechOS. '
        'The people, firms and data in the examples are invented. Each film\'s page says what has run, on what, '
        'and what has not yet been used on a client.</p>'
        f'<div class="films">{"".join(cards_html)}</div>'
        '<div class="simlinks"><a href="explainers/index.html">See all ten explainers</a></div>'
        '</section>'
    )


films_html = publish_explainers()

page = f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>MechOS by Mechanical Rock</title>
<meta name="description" content="MechOS is for business leaders who answer for software: faster decisions, safer go-live and measured value. By Mechanical Rock.">
<link rel="icon" href="mechos-mark.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Lato:wght@400;700;900&display=swap" rel="stylesheet">
<style>
:root{{--ch:#333132;--ch2:#3d3b3c;--teal:#40BEB4;--teald:#00645C;--tint:#E3F5F3;--gold:#F2A93B;--goldd:#9A5B00;--grey:#5A5A5A;--line:#DADADA;--lg:#F7F7F7}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:Lato,Arial,Helvetica,sans-serif;color:var(--ch);background:#fff;line-height:1.5}}
a{{color:var(--teald)}}
.wrap{{max-width:1120px;margin:0 auto;padding:0 24px}}
header{{background:var(--ch);color:#fff;padding:40px 0 56px;position:relative;overflow:hidden}}
header .logo{{width:min(460px,90%);height:auto;display:block}}
header h1{{font-size:clamp(34px,5vw,54px);line-height:1.1;margin:28px 0 12px;color:var(--gold);font-weight:900}}
header p{{font-size:20px;max-width:720px;margin:0 0 28px;color:#f2f2f2}}
.btn{{display:inline-block;background:var(--gold);color:var(--ch);font-weight:900;text-decoration:none;padding:14px 26px;border-radius:999px}}
.btn:focus-visible,.btn:hover{{background:#fff}}
.btn.alt{{background:transparent;color:#fff;border:2px solid var(--teal);margin-left:10px}}
main section{{padding:56px 0 8px}}
h2{{font-size:32px;margin:0 0 8px}}
h3{{font-size:24px;margin:0 0 4px;color:var(--teald)}}
.lead{{color:var(--grey);margin:0 0 20px;font-size:18px}}
.steps{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;margin-top:20px}}
.step{{border:2px solid var(--teal);background:var(--tint);border-radius:14px;padding:20px}}
.step:last-child{{background:var(--ch);border-color:var(--ch);color:#fff}}
.step:last-child .num{{color:var(--gold)}}
.num{{font-weight:900;font-size:26px;color:var(--teald)}}
.step h3,.card h3,.step h4,.card h4{{margin:6px 0 6px;font-size:18px;color:inherit}}
.step p,.card p{{margin:0;font-size:15px}}
.note{{background:var(--lg);border-left:6px solid var(--gold);padding:16px 20px;border-radius:8px;margin-top:20px}}
.group{{padding-top:36px}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px}}
.card{{border:1px solid var(--line);border-top:4px solid var(--teal);border-radius:12px;padding:16px 18px;background:#fff}}
.chips{{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}}
.works{{margin:22px 0 0;font-weight:700;color:var(--teal);letter-spacing:.04em}}
.packsteps{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:8px 0 24px}}
.pstep{{background:var(--lg);border-top:4px solid var(--teal);border-radius:12px;padding:14px 16px}}
.pstep:last-child{{border-top-color:var(--gold)}}
.pstep h4{{margin:4px 0 4px;font-size:17px}}
.pstep p{{margin:0;font-size:14px}}
.packs{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px}}
.pack{{border:1px solid var(--line);border-radius:14px;padding:18px 20px;background:#fff;border-top:5px solid var(--teal)}}
.pack h3{{margin:8px 0 6px;font-size:20px;color:inherit}}
.pack p{{margin:0 0 10px;font-size:15px}}
.pack h4{{margin:10px 0 4px;font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:var(--teald)}}
.pack ul{{margin:0;padding-left:18px;font-size:14px}}
.tags{{display:flex;gap:8px;flex-wrap:wrap}}
.kind{{background:var(--ch);color:#fff;font-size:12px;font-weight:700;padding:3px 10px;border-radius:999px}}
.eng{{background:#FDF1DD;color:var(--goldd);font-size:12px;font-weight:700;padding:3px 10px;border-radius:999px}}
.who{{font-size:13px!important;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--teald)}}
.layers{{display:grid;gap:12px;margin-top:16px}}
.layer{{border:2px solid var(--teal);background:var(--tint);border-radius:14px;padding:18px 22px}}
.layer.below{{border-color:var(--line);background:var(--lg)}}
.layer h3{{margin:0 0 6px;font-size:20px;color:inherit}}
.layer p,.pass p{{margin:0;font-size:15px}}
.pass{{border-top:3px dashed var(--gold);border-bottom:3px dashed var(--gold);padding:12px 22px}}
.len{{background:#FDF1DD;color:var(--goldd);font-size:12px;font-weight:700;padding:3px 10px;border-radius:999px}}
.parts{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin-top:16px}}
.part{{background:var(--lg);border-left:5px solid var(--teal);border-radius:10px;padding:14px 16px}}
.part h3{{margin:0 0 4px;font-size:18px;color:inherit}}
.part p{{margin:0;font-size:14px}}
.motions{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px;margin-top:20px}}
.motion{{border:2px solid var(--teal);background:var(--tint);border-radius:16px;padding:22px}}
.motion:nth-child(3){{background:var(--ch);border-color:var(--ch);color:#fff}}
.motion:nth-child(3) .num{{color:var(--gold)}}
.motion h3{{font-size:24px;margin:4px 0 8px;color:inherit}}
.motion p{{margin:0 0 12px;font-size:15px}}
.map{{display:inline-block;font-size:12px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;opacity:.8}}
.sees{{font-size:14px;background:var(--lg);border-radius:8px;padding:8px 10px}}
.chips span{{background:var(--tint);color:var(--teald);font-weight:700;padding:8px 14px;border-radius:999px}}
.sim{{display:grid;grid-template-columns:minmax(0,3fr) minmax(0,2fr);gap:24px;align-items:start;margin-top:20px}}
.sim video{{width:100%;border-radius:14px;background:var(--ch);display:block}}
.sim ol{{margin:0;padding-left:20px;font-size:15px}}
.sim li{{margin:0 0 8px}}
.simlinks{{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}}
.simlinks a{{background:var(--tint);color:var(--teald);font-weight:700;padding:8px 14px;border-radius:999px;text-decoration:none}}
.films{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px;margin-top:20px}}
.film{{border:1px solid var(--line);border-top:4px solid var(--teal);border-radius:12px;padding:16px 18px;background:#fff}}
.film h3{{margin:0 0 10px;font-size:20px;color:var(--teald)}}
.film video{{width:100%;border-radius:14px;background:var(--ch);display:block}}
.film p{{margin:10px 0 0;font-size:15px}}
@media (max-width:800px){{.sim{{grid-template-columns:1fr}}}}
.cta{{background:var(--ch);color:#fff;border-radius:20px;padding:40px;margin:56px 0}}
.cta h2{{color:var(--gold)}}
footer{{color:var(--grey);font-size:14px;padding:0 0 40px}}
@media (max-width:600px){{.btn.alt{{margin:12px 0 0}}.cta{{padding:28px}}}}
</style>
</head>
<body>
<header>
  <div class="wrap">
    {logo}
    <h1>Decide sooner. Go live safely. Know what it was worth.</h1>
    <p>MechOS is for the business leaders who answer for software. It helps you agree what to build, check it before it goes out and measure whether it worked. Agents draft. People decide.</p>
    <a class="btn" href="{MAILTO_SIM}">Book a live simulation</a>
    <a class="btn alt" href="#layers">Where it sits</a>
  </div>
</header>
<main class="wrap">
  <section id="outcomes">
    <h2>What you're after</h2>
    <p class="lead">These are what MechOS is for. No client engagement has run it yet, so they are aims and not proven results.</p>
    <div class="cards">{outcomes_html}</div>
  </section>
  <section id="layers">
    <h2>Above the line and below it</h2>
    <p class="lead">MechOS isn't a tool for engineering teams. It sits above their workflow. This is how the two are designed to meet. The link between them has not been run yet, and a person passes the information across.</p>
    <div class="layers">
      <div class="layer"><h3>Above the line: MechOS</h3><p>What to build and why. The measure that should move and the one that must not get worse. Examples of what right looks like. Who says yes. Whether to keep, change or stop.</p></div>
      <div class="pass"><p><strong>Down:</strong> the brief, the metric, the counter-metric and the agreed examples.</p><p><strong>Up:</strong> a weekly measure of what shipped, how the work moved and what went wrong.</p></div>
      <div class="layer below"><h3>Below the line: an engineering workflow</h3><p>The engineering team's own enforced steps: brief, spec, slices, gated review, bug hunt and testing, release with a go-live audit, and a weekly measure.</p></div>
    </div>
    <div class="note"><strong>When no engineering team is in the loop,</strong> whoever built it shouldn't be the only one to check it. A go-live gate covering tests, security, cost, data and the way back is that second authority. It is built and tested on an invented prototype, and has run on our own work, with no result accepted yet. The accountable person still decides.</div>
    <div class="note"><strong>When a prototype becomes a product,</strong> with real users, real data or money, it should move onto an engineering workflow. The brief, measures and agreed examples go with it.</div>
  </section>
  <section id="motions">
    <h2>Simulate, Implement, Run</h2>
    <p class="lead">Working with us runs in three motions. How long each takes depends on your work, not on a workshop agenda.</p>
    <div class="motions">{motions_html}</div>
  </section>
  <section id="simulation">
    <h2>Watch a simulation</h2>
    <p class="lead">One request, a car park pay station that gives no change, taken to working software that passes its scenarios by three models from three providers, ready for a person to accept. The scenario is invented, so you can see the whole method in under three minutes.</p>
    <div class="sim">
      <video controls preload="metadata" poster="simulation/poster.jpg">
        <source src="simulation/mechos-bdd-simulation.mp4" type="video/mp4">
        <track kind="captions" src="simulation/mechos-bdd-simulation.vtt" srclang="en" label="English" default>
      </video>
      <div>
        <ol>
          <li>The owner asks for a pay station that gives no change.</li>
          <li>Claude writes the acceptance: rules and examples.</li>
          <li>Grok reviews it cold and finds 23 issues, including a wrong sum.</li>
          <li>Claude settles each one: 28 scenarios in one file.</li>
          <li>Codex writes the tests first, then the engine, until all 28 pass.</li>
          <li>Claude reads it back and re-runs every scenario.</li>
          <li>The owner accepts. Only a person can.</li>
        </ol>
        <div class="simlinks">
          <a href="simulation/pay-station-prototype.html">Try the pay station</a>
          <a href="simulation/mechos-bdd-written-explainer.html">Read how it works</a>
        </div>
      </div>
    </div>
  </section>
  {films_html}
  <section id="standup">
    <h2>From a standup to agreed scenarios</h2>
    <p class="lead">Most requirements start as a conversation, not a ticket. Here a team holds a standup of about five minutes and the product owner raises a feature. MechOS turns the recording into notes, rules and examples in that organisation's own context, a second model reviews them, and a third builds the change test-first. We ran it three times: a retailer, a mobile network and a building society. Every organisation and person is invented.</p>
    <div class="cards">
      <div class="card"><h3>Retail</h3><p>Collection slot limits for click and collect, with the next best slot offered when one is full. 45 scenarios, all passing.</p></div>
      <div class="card"><h3>Telco</h3><p>One offer before a customer hits their spend cap, never a list, with emergency calls never blocked. 45 scenarios, all passing.</p></div>
      <div class="card"><h3>Building society</h3><p>A nudge to cover a payment from the member's own savings. Service, not sales, with a case handler for members who need support. 43 scenarios, all passing.</p></div>
    </div>
    <div class="note">In telco, one bug got past the first scenarios, so a scenario was added after the build and labelled as such. We had planted deliberate bugs in each build. The finished tests then caught the planted bugs.</div>
    <div class="simlinks"><a href="standup/index.html">Play a standup and click through the scenarios</a></div>
  </section>
  <section>
    <h2>Every step goes through the same gates</h2>
    <p class="lead">Whoever runs a line, agent work is designed to follow this loop.</p>
    <div class="steps">{steps_html}</div>
    <div class="note"><strong>Autonomy is earned, not assumed.</strong> The risk of each change sets how much a person checks. A change that touches money, personal data, security or production gets a second reviewer and a tested way back. A person is meant to sign off the spec and the merge.</div>
  </section>
  <section id="lines">
    <h2>Lines you can start with</h2>
    <p class="lead">A line is MechOS pointed at one kind of work. These ten grew from Mechanical Rock's kickstarts and discovery offers, and each is written to start with a live simulation. None has been run as a line yet. Those marked engineering IP are build-side work, below the line.</p>
    <div class="packs">{packs_html}</div>
  </section>
  <section id="accelerators">
    <h2>More lines, described but not yet run</h2>
    <p class="lead">The same system is designed to work across delivery, client teams and multi-agent work. Some of these are proposals.</p>
    {groups_html}
  </section>
  <section>
    <h2>Works with Anthropic, OpenAI and xAI</h2>
    <p class="lead">MechOS isn't tied to one model. Whichever one your team works in leads. The names below are our defaults. Where it can, the reviewer comes from a different provider to the one that did the work.</p>
    <div class="steps">
      <div class="step"><span class="num">Anthropic</span><h3>Claude leads by default</h3><p>Claude scopes, drafts and checks its own work against the agreed acceptance.</p></div>
      <div class="step"><span class="num">OpenAI</span><h3>Codex reviews</h3><p>Codex reviews read-only, so the review stays independent of the build.</p></div>
      <div class="step"><span class="num">xAI</span><h3>Grok adds a third view</h3><p>Grok joins as an optional third reviewer or worker, where the data rules allow it.</p></div>
    </div>
    <div class="chips"><span>Built with your team, not just for them</span><span>Small expert teams</span><span>Proof before claims</span><span>Community first</span><span>Honest numbers</span></div>
  </section>
  <section>
    <h2>The working parts</h2>
    <p class="lead">Under the outcomes sit five parts. Every line of work uses all five.</p>
    <div class="parts">{parts_html}</div>
  </section>
  <section>
    <h2>Across the business</h2>
    <p class="lead">The same rules work wherever people and agents share the work.</p>
    <div class="chips">{chips}</div>
  </section>
  <section>
    <h2>Where it stands</h2>
    <p class="lead">We hold ourselves to the rule we ask of agents: claim only what you can show.</p>
    <p>We're proving MechOS on our own work first. The lines grew from Mechanical Rock's kickstarts and discovery offers, and they're being set up on MechOS now. The worked examples have run on invented data. A delivery signal scan has also run read-only on public repositories with years of history. A forecast backtest has run once on one real public history. A maturity desk review of our own records has run once, without interviews. The go-live gate has run on two pieces of our own work, with no result accepted yet. The claims checker has run on our own pages and on the public overview. None of these has been used on a client.</p>
  </section>
  <div class="cta">
    <h2>See it run on your work</h2>
    <p>Get in touch with Mechanical Rock to book a live simulation, or to talk about implementing a line with your team.</p>
    <a class="btn" href="{MAILTO}">{CONTACT}</a>
  </div>
</main>
<footer class="wrap"><p>Developed by Mechanical Rock UK. &copy; 2026 Mechanical Rock UK. MechOS is closed source. This overview is public; MechOS itself is not.</p><p>Anthropic, Claude, OpenAI, Codex, xAI and Grok are trade marks of their owners. "Works with" means MechOS runs on their models. It doesn't mean a partnership.</p></footer>
</body>
</html>
"""
(HERE / "index.html").write_text(page, encoding="utf-8")
(HERE / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
(HERE / ".nojekyll").write_text("", encoding="utf-8")
print("built index.html")
