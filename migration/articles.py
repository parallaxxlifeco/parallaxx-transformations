"""
Articles: markdown in, static HTML out.

Added 16 Sep 2026. Imported and called by build-site.py, which is the only
script Cloudflare Pages runs — so everything here is inside the deploy path,
including the confidentiality guard. A guard outside the deploy path is
documentation, not a guard.

WHY THIS IS NOT A .dc.html BUNDLE
---------------------------------
Every other route on this site is a hand-designed visual document: a .dc.html
compiled by a build-*-bundle.py into a ~100KB custom-element bundle, with the
copy lifted back out at build time so crawlers can read it. That is the right
shape for a page whose layout IS the message.

An article is text. Routing it through that pipeline would ship 100KB of
JavaScript to render three thousand words, and put the body behind a script
again — the exact problem the 14 Sep pre-render work existed to fix. Articles
are therefore plain static HTML with inline CSS. They are the fastest and most
crawlable pages on the site, and they need no bundle at all.

WHY THE MARKDOWN RENDERER IS HAND-WRITTEN
-----------------------------------------
`python-markdown` is installed on Daniel's Mac. Whether it is installed in the
Cloudflare Pages build image is not something this repo controls, and finding
out by way of a failed deploy is the wrong way to find out. So this renders a
deliberately small subset with no dependencies at all, and RAISES on anything
it does not understand rather than silently mangling it. If a writer needs a
construct that is not here, add it here — do not work around it in the content.

Supported: ## and ### headings, paragraphs, - bullets, 1. numbered lists,
> blockquotes, | tables |, **bold**, *italic*, [links](url), --- rules.
"""

import html
import re
from datetime import date, datetime, timezone
from email.utils import format_datetime
from pathlib import Path

# ── THE CONFIDENTIALITY GUARD ──────────────────────────────────────────
# The rooms are recorded "internal use only, confidential". The precedent is
# commit 4879c42: nothing said in a room goes public without the person who
# said it agreeing. AND THIS REPO IS PUBLIC — anything committed is visible
# forever, in history, even if deleted later.
#
# Articles draw on patterns observed across several people. They never carry
# one person's identifiable arc: stripping a name off one person's story does
# not make it not their story. They will recognise it, and so will their spouse.
#
# These patterns fail the build. They are deliberately blunt and will sometimes
# catch an innocent sentence — rewrite the sentence. A guard that is argued
# with is a guard that stops working.
# Each entry is (pattern, why, flags). Most are case-insensitive. Two are NOT,
# and that is the point of carrying flags per pattern rather than passing re.I
# to all of them:
#
#   - The location rule keys off a CAPITALISED place name. Compiled with re.I,
#     its `[A-Z]` matches any letter, so "a man in the group" fires as though it
#     said "a man in Melbourne". That happened on the first article written
#     through this guard. A rule that fires on ordinary sentences gets worked
#     around rather than obeyed, which is worse than not having it.
#   - Job titles are capitalised in real life. Case-insensitively, "Head of"
#     catches "head of steam" and "head of the queue".
#
# The rest stay blunt on purpose and will sometimes catch an innocent sentence.
# Rewrite the sentence.
CONFIDENTIALITY_PATTERNS = [
    (r"\b(?:aged?|he'?s|she'?s|he is|she is)\s+(?:2[0-9]|[3-7][0-9])\b",
     "an age attached to a person", re.I),
    (r"\b(?:2[0-9]|[3-7][0-9])[- ]year[- ]old\b", "an age attached to a person", re.I),
    (r"(?i:\b(?:a|one|this)\s+(?:client|man|woman|member|participant)\s+(?:in|from)\s+)[A-Z]",
     "a person placed in a named location", 0),
    (r"\b(?:his|her|their)\s+(?:wife|husband|partner)\s+(?:of|works|is a)\b",
     "an identifying detail about a named person's spouse", re.I),
    (r"\b(?:CFO|CTO|CEO|COO|VP of|Head of|Director of|Partner at)\b",
     "a job title specific enough to identify someone", 0),
    (r"\b(?:two|three|four|2|3|4)\s+(?:kids|children|daughters|sons)\b",
     "a child count", re.I),
]

# Verbatim quotes are permitted only from material already cleared for public
# use: the three Reconnected Man testimonials and the 16 blockquotes already
# live across the five main bundles. Anything else in a blockquote must be
# Daniel's own words. A quote in an article must carry an attribution line so
# this is checkable by eye; an unattributed blockquote fails.
QUOTE_ATTRIB_RE = re.compile(r"^>\s*—\s*\S", re.M)


def guard(text: str, where: str) -> list:
    """Every reason this file must not ship. Empty list means it may."""
    problems = []
    for pattern, why, flags in CONFIDENTIALITY_PATTERNS:
        for m in re.finditer(pattern, text, flags):
            problems.append(f"{where}: {why} — {m.group(0)!r}")

    # A blockquote run must end with an attribution line.
    lines = text.split("\n")
    run = []
    for line in lines + [""]:
        if line.startswith(">"):
            run.append(line)
            continue
        if run:
            if not QUOTE_ATTRIB_RE.search("\n".join(run)):
                problems.append(
                    f"{where}: a blockquote with no '> — attribution' line. "
                    f"Quotes are cleared material or Daniel's own words, and "
                    f"either way they say whose they are.")
            run = []
    return problems


# ── FRONT MATTER ───────────────────────────────────────────────────────
# Flat `key: value` only. No nested YAML, no lists-of-dicts, because this
# parser is twelve lines and a real YAML parser is another dependency this
# repo does not need. The FAQ is derived from the body instead (see below),
# which also means the on-page questions and the FAQPage schema cannot drift
# apart — they are the same text.
# Session numbers are open-ended: the rooms run weekly and the archive was at
# six men's sessions and four women's when this was written. It was never
# widened, so by 23 October 2026 RM-S7..S11 and RW-W5..W9 — 1,697 corpus rows,
# and 12 queue rows that seed them — could not be cited at all. The guard is
# here to stop NAME-keyed ids (PM-SHRI, PW-JULIA) reaching this public repo, and
# a digit after RM-S or RW-W is already opaque, so the session count is matched
# with \d{1,2} rather than an allowlist that goes stale every week. Letters
# after the prefix still fail, which is the leak this exists to catch.
SOURCE_ID = re.compile(r"(?:RM-S\d{1,2}|RW-W\d{1,2}|PM-\d{2}|PW-\d{2}|DL)-\d{3}")

REQUIRED_KEYS = ("title", "pillar", "intent", "question", "answer", "description",
                 "published", "updated", "sources", "offer")


def parse_front_matter(raw: str, where: str) -> tuple:
    if not raw.startswith("---\n"):
        raise ValueError(f"{where}: no front matter — the file must open with ---")
    _, fm, body = raw.split("---\n", 2)
    meta = {}
    for line in fm.strip().split("\n"):
        if not line.strip():
            continue
        if ":" not in line:
            raise ValueError(f"{where}: front matter line is not key: value — {line!r}")
        k, v = line.split(":", 1)
        meta[k.strip()] = v.strip()
    missing = [k for k in REQUIRED_KEYS if k not in meta or not meta[k]]
    if missing:
        raise ValueError(f"{where}: front matter missing {', '.join(missing)}")

    # `sources` is the whole point of the engine. An article with no source id
    # is an article invented out of nothing, which is the thing this pipeline
    # exists NOT to publish at scale.
    meta["sources"] = [s.strip() for s in meta["sources"].split(",") if s.strip()]
    if not meta["sources"]:
        raise ValueError(f"{where}: sources is empty. Every article cites at "
                         f"least one id from the corpus index.")

    # THIS REPO IS PUBLIC AND `sources` IS COMMITTED IN PLAIN TEXT.
    # The corpus originally keyed participant profiles by first name — PM-SHRI,
    # PW-JULIA — and two of those ids reached article front matter before anyone
    # noticed. The rendered page never shows `sources`, but the .md does, on
    # GitHub, to anyone. The corpus prefixes are opaque now (PM-06, PW-04) and
    # the only mapping lives in the private corpus folder. This keeps it that
    # way: an id shape that is not on the list fails the build.
    for sid in meta["sources"]:
        if not SOURCE_ID.fullmatch(sid):
            raise ValueError(
                f"{where}: source id {sid!r} is not a recognised shape. Valid: "
                f"RM-Sn-nnn, RW-Wn-nnn, PM-nn-nnn, PW-nn-nnn, DL-nnn. "
                f"If that is a name-keyed id, it must NOT be committed — this "
                f"repo is public. Look it up in corpus-index/people-map.json "
                f"and cite the opaque id instead.")

    # The lede is what an answer engine extracts. The studies converge on the
    # first 50-80 words carrying disproportionate weight, so this is a hard
    # limit rather than a style note.
    words = len(meta["answer"].split())
    if not 25 <= words <= 80:
        raise ValueError(f"{where}: `answer` is {words} words. It is the first "
                         f"thing a model reads and the thing it quotes — keep "
                         f"it between 25 and 80, and make it a complete answer "
                         f"on its own.")
    if len(meta["description"]) > 158:
        raise ValueError(f"{where}: description is {len(meta['description'])} "
                         f"chars; Google truncates past ~158.")
    # The description is the snippet a stranger reads on Google. They do not
    # know the name yet, so opening on it spends the first words on nothing
    # they searched for. Ruled 17 Dec 2026: open on the reader's problem in
    # their own words. Enforced for articles published after that date; the
    # older ones are rewritten by hand, not failed retroactively.
    if (str(meta.get("published", "")) > "2026-12-17"
            and meta["description"].lower().startswith("daniel lawson")):
        raise ValueError(f"{where}: description opens on 'Daniel Lawson'. "
                         f"Open on the reader's problem in their own words; "
                         f"the name can come later or not at all.")
    return meta, body


# ── THE MARKDOWN SUBSET ────────────────────────────────────────────────
INLINE = [
    (re.compile(r"\[([^\]]+)\]\(([^)]+)\)"), r'<a href="\2">\1</a>'),
    (re.compile(r"\*\*([^*]+)\*\*"), r"<strong>\1</strong>"),
    (re.compile(r"(?<!\*)\*([^*]+)\*(?!\*)"), r"<em>\1</em>"),
]


def inline(text: str) -> str:
    out = html.escape(text, quote=False)
    for pattern, repl in INLINE:
        out = pattern.sub(repl, out)
    return out


# The FAQPage schema answer is the same source line as the paragraph on the
# page, which is the point — they cannot drift. But the schema field is plain
# text, not markup, so the markdown has to come off rather than be rendered.
# Without this, an FAQ answer carrying a cross-link to a sibling article put
# the raw "[label](/insights/...)" into the JSON-LD, where a model reading the
# answer gets the brackets and the URL in the middle of a sentence. Caught
# 30 October 2026, on the second article to link a sibling from inside an FAQ
# answer; the first one is live with it.
PLAIN_INLINE = [
    (re.compile(r"\[([^\]]+)\]\(([^)]+)\)"), r"\1"),
    (re.compile(r"\*\*([^*]+)\*\*"), r"\1"),
    (re.compile(r"(?<!\*)\*([^*]+)\*(?!\*)"), r"\1"),
]


def plain(text: str) -> str:
    """Markdown inline stripped to the words, for schema fields."""
    out = text
    for pattern, repl in PLAIN_INLINE:
        out = pattern.sub(repl, out)
    return out


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:80]


def render_body(body: str, where: str) -> tuple:
    """Returns (html, faq) where faq is [(question, answer_text), ...]."""
    out, faq = [], []
    lines = body.split("\n")
    i = 0
    in_faq = False
    pending_q = None

    def close_para(buf):
        if buf:
            out.append(f"<p>{inline(' '.join(buf))}</p>")
            buf.clear()

    para = []
    while i < len(lines):
        line = lines[i].rstrip()

        if not line.strip():
            close_para(para)
            i += 1
            continue

        if line.startswith("## "):
            close_para(para)
            heading = line[3:].strip()
            in_faq = heading.lower() in ("common questions", "questions people ask")
            out.append(f'<h2 id="{slugify(heading)}">{inline(heading)}</h2>')
            i += 1
            continue

        if line.startswith("### "):
            close_para(para)
            heading = line[4:].strip()
            out.append(f'<h3 id="{slugify(heading)}">{inline(heading)}</h3>')
            # Inside the FAQ section an H3 is a question and the paragraph that
            # follows is its answer. That is the whole FAQPage schema — no
            # second copy of the text to fall out of sync with the page.
            pending_q = heading if in_faq else None
            i += 1
            continue

        if line.startswith(">"):
            close_para(para)
            quote, attrib = [], None
            while i < len(lines) and lines[i].startswith(">"):
                t = lines[i].lstrip(">").strip()
                if t.startswith("—"):
                    attrib = t.lstrip("—").strip()
                elif t:
                    quote.append(t)
                i += 1
            cite = f"<cite>{inline(attrib)}</cite>" if attrib else ""
            out.append(f"<blockquote><p>{inline(' '.join(quote))}</p>{cite}</blockquote>")
            continue

        if line.startswith("|"):
            close_para(para)
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            if rows:
                head = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
                body_rows = "".join(
                    "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>"
                    for r in rows[1:])
                out.append(f"<table><thead><tr>{head}</tr></thead>"
                           f"<tbody>{body_rows}</tbody></table>")
            continue

        m_ul = re.match(r"^[-*]\s+(.*)", line)
        m_ol = re.match(r"^\d+\.\s+(.*)", line)
        if m_ul or m_ol:
            close_para(para)
            tag = "ul" if m_ul else "ol"
            items = []
            while i < len(lines):
                mm = (re.match(r"^[-*]\s+(.*)", lines[i]) if tag == "ul"
                      else re.match(r"^\d+\.\s+(.*)", lines[i]))
                if not mm:
                    break
                items.append(f"<li>{inline(mm.group(1))}</li>")
                i += 1
            out.append(f"<{tag}>{''.join(items)}</{tag}>")
            continue

        if line.startswith("---"):
            close_para(para)
            i += 1
            continue

        if line[0] in "#`<=+~":
            raise ValueError(
                f"{where}: line {i + 1} starts with {line[0]!r}, which this "
                f"renderer does not support: {line[:60]!r}. Add it to "
                f"migration/articles.py rather than working around it.")

        para.append(line.strip())
        if pending_q:
            faq.append((plain(pending_q), plain(line.strip())))
            pending_q = None
        i += 1

    close_para(para)
    return "\n".join(out), faq


# ── PILLARS ────────────────────────────────────────────────────────────
# Four clusters, matching the two doors and the two mechanics underneath them.
# Every article belongs to exactly one and links up to its hub. The hub copy
# here is a placeholder headline only — the hub BODY is hand-written by Daniel
# in content/insights/<pillar>/_hub.md, because the four hubs are the anchor
# pages and should be the best writing on the site, not generated.
PILLARS = {
    # Decided 16 Sep 2026 by reading all 153 question rows in the corpus index
    # against what people actually search. The rationale, and what was killed
    # and why, is in the index's POSITIONING.md. Four provisional pillars died:
    # "self-trust" and "asking for what you want" are internal language (the
    # second is the method, so it is the answer nearly every article lands on,
    # not a bucket); "the distant husband" is a crowded lane searched by HER,
    # not him; "the insecure overachiever" maps to "high-functioning burnout",
    # which is saturated and is not her word anyway -- she says trade-off.
    #
    # All five carry both doors. Hub copy uses plain "you" and the articles
    # beneath each commit to one door, because a man and a woman described in
    # one breath reads as couples work and loses both buyers.
    #
    # Internal language is kept OUT of pillar names, slugs, h1s, titles and
    # descriptions -- those have to match what a person types -- and is welcome
    # IN the body, where a coined concept is what makes a piece memorable rather
    # than interchangeable. Found in their words, remembered in his.
    "knowing-and-not-doing": dict(
        name="Knowing your pattern and still running it",
        blurb="You can describe your pattern, but it doesn't change it and you do it anyway.",
        offer="/the-archetype-quiz",
    ),
    "being-the-capable-one": dict(
        name="Being the one who can handle it",
        blurb="From the outside, it just looks like being good at life.",
        offer="/women",
    ),
    "not-knowing-what-you-want": dict(
        name="Not knowing what you want",
        blurb="Somebody asks what you want, but you're still vague on the detail.",
        offer="/priority-audit",
    ),
    "getting-what-you-wanted": dict(
        name="Getting what you wanted and feeling nothing",
        blurb="You've achieved the goals and live the life. But it isn't what you imagined.",
        offer="/men",
    ),
    "what-the-work-costs": dict(
        name="What personal development requires",
        blurb="When you grow, some will leave, and it gets lonely for a while.",
        offer="/women",
    ),
}

# An article's `offer` may name one destination or two, comma-separated. Two is
# the door-neutral close: both rooms named, neither characterised. Naming them
# is safe; *describing* a man and a woman in the same breath is the thing that
# makes a piece read as couples work, and a bare pair of links does not.
OFFER_LABELS = {
    "/the-reconnected-man": "The Reconnected Man",
    "/the-reconnected-woman": "The Reconnected Woman",
    "/men": "Coaching for men",
    "/women": "Coaching for women",
    "/priority-audit": "Take the Priority Audit",
    "/the-archetype-quiz": "Take the archetype quiz",
}

BG = "#04122A"
CSS = """
:root{
 /* BODY: navy ink on cream. Flipped 17 Sep 2026. Light-on-dark is fine for the
    hero and the room pages, which are short and looked at; an article is 1,500
    words that somebody actually reads, and the bright glyphs bleed into a dark
    ground at that length. */
 --ink:#04122A;--dim:#3C4C68;--mute:#5A6B85;--bg:#F1ECE1;
 /* ACCENTS ON CREAM. The brand gold #E8C65F measures about 1.6:1 here and is
    not a colour on this ground. Rules take #C9A227, link text #8A6A17. */
 --rule:#C9A227;--gold:#8A6A17;
 /* THE DARK CONTEXTS: the masthead and the index cards, where the real brand
    gold survives untouched. The two greys below were built for a dark ground
    and wash out completely on cream, which is why they only appear here. */
 --deep:#04122A;--panel:#061938;--on-deep:#F1ECE1;--on-deep-dim:#B1BFD7;
 --on-deep-mute:#7C89A3;--brand-gold:#E8C65F;
}
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:var(--bg);color:var(--ink)}
body{font:400 17px/1.7 system-ui,-apple-system,"Segoe UI",sans-serif;
 -webkit-font-smoothing:antialiased}
/* 42rem puts a 17px line at ~66 characters. It was 46rem, which measured 73 --
   readable, but at the top of the comfortable band rather than in it.
   The 7rem top clears the fixed nav, which is 76px tall. */
.wrap{max-width:42rem;margin:0 auto;padding:7rem 1.25rem 6rem}

/* THE MASTHEAD. The nav is NOT changed for these pages -- it stays transparent
   until you scroll 40px and then goes solid navy, same as every other route.
   On a flat cream page its cream links would sit on cream for that first 40px
   and vanish. So the page gives it something to be transparent over: navy from
   the top through the end of the lede, cream for the body.
   Full-bleed by shadow rather than by negative margin, because a -50vw margin
   overflows the document horizontally and this does not. */
.masthead{background:var(--deep);color:var(--on-deep);
 margin:-7rem 0 2.75rem;padding:7rem 0 2.5rem;
 clip-path:inset(0 -100vmax);box-shadow:0 0 0 100vmax var(--deep)}
.masthead h1{color:var(--on-deep)}
.masthead .meta{color:var(--on-deep-mute)}
.masthead .lede{color:var(--on-deep);border-left-color:var(--brand-gold);margin-bottom:0}

h1,h2,h3{font-family:'Montserrat',system-ui,sans-serif;line-height:1.25;
 letter-spacing:-.01em;margin:0}
h1{font-size:clamp(1.9rem,5vw,2.75rem);font-weight:700;margin-bottom:1.25rem}
/* Not gold. Saturated yellow at heading size vibrates against its ground even
   where the contrast ratio is fine. Gold is kept for the small accents. */
h2{font-size:1.45rem;font-weight:600;margin:3rem 0 .85rem;color:var(--ink)}
h3{font-size:1.12rem;font-weight:600;margin:2rem 0 .6rem}
p{margin:0 0 1.15rem}
a{color:var(--gold);text-underline-offset:.18em}
.meta{font-size:.82rem;color:var(--mute);letter-spacing:.06em;
 text-transform:uppercase;margin-bottom:1.5rem}
.lede{font-size:1.2rem;line-height:1.6;border-left:3px solid var(--rule);
 padding:.1rem 0 .1rem 1.15rem;margin:0 0 2.5rem}
ul,ol{margin:0 0 1.15rem;padding-left:1.3rem}li{margin-bottom:.45rem}
blockquote{margin:2rem 0;padding:1.1rem 1.3rem;background:rgba(201,162,39,.11);
 border-left:3px solid var(--rule)}
blockquote p{margin:0 0 .5rem;font-style:italic;color:var(--ink)}
blockquote cite{font-style:normal;font-size:.85rem;color:var(--mute)}
table{width:100%;border-collapse:collapse;margin:1.75rem 0;font-size:.94rem}
th,td{text-align:left;padding:.65rem .7rem;border-bottom:1px solid rgba(4,18,42,.14)}
th{color:var(--gold);font-weight:600;font-size:.82rem;letter-spacing:.05em;
 text-transform:uppercase}
.next{margin-top:3.5rem;padding-top:1.75rem;border-top:1px solid rgba(4,18,42,.14);
 font-size:.95rem;color:var(--dim)}
.next a{display:block;margin-top:.6rem}
/* These are links, and they were not reading as links. Same colour and weight
   as the blurb sitting directly above them, no marker, no underline -- the only
   signal was the hover colour, which a phone never shows at all. So three
   persistent ones: a marker, a weight and colour step away from the blurb, and
   an underline. The marker is a chevron built from a border-top and a
   border-right pair, which is the same construction as the card's corner
   bracket rather than a second unrelated shape. */
.cards{list-style:none;margin:2rem 0 0;padding:0}
.cards li{position:relative;margin-bottom:1.4rem;padding-left:1.2rem}
.cards li::before{content:"";position:absolute;left:1px;top:.5em;width:6px;height:6px;
 transform:rotate(45deg);border-top:2px solid var(--rule);border-right:2px solid var(--rule)}
.cards a{font-family:'Montserrat',system-ui,sans-serif;font-size:1.08rem;
 font-weight:600;text-underline-offset:.2em;
 text-decoration-color:rgba(201,162,39,.45)}
.cards a:hover,.cards a:focus-visible{text-decoration-color:var(--gold)}
.cards p{margin:.35rem 0 0;color:var(--dim);font-size:.95rem}
/* Index pillar cards. Navy panels on the cream ground, which is the second
   place the real brand gold keeps its full value: the hairline, the corner
   bracket and the tick down the left of the heading. Same furniture as the og
   share cards. */
/* The index is a directory, not a column of prose, so it gets a wider
   container and lays the pillars out as a grid. Stacked full width, the fifth
   pillar sits most of a screen below the fold, and that only gets worse as the
   pillars fill up. The masthead text stays at reading width inside it -- a
   60rem lede runs to about 96 characters, which is no width to read at.
   auto-FILL rather than auto-fit: with five cards the last row holds one, and
   auto-fit would stretch it across the full width as though something were
   missing. auto-fill leaves the empty cell empty, which reads as a grid. */
.wrap--wide{max-width:68rem}
.wrap--wide .masthead>*{max-width:42rem}
.pillars{display:flex;flex-wrap:wrap;justify-content:center;gap:1.5rem;
 margin-top:2.5rem}
/* Three across, and a short last row CENTRED under them rather than left-hung.
   Flex does that by itself at any count -- five gives 3 then 2 in the middle,
   four gives 3 then 1 -- where a grid needs nth-child rules that have to be
   rewritten every time a pillar is added. No grow, so the last row stays
   card-width instead of stretching to fill.
   min-width does the responsive work down to tablet: the basis shrinks with
   the container until 17rem stops it, and the row wraps to two. On a phone the
   media query below drops min-width to fit a 320px screen, which also removes
   that floor -- so it must set the basis to 100% as well, or the cards stay
   three across at a third of the screen each, one word to a line. */
.pillar{position:relative;margin:0;flex:0 1 calc((100% - 3rem)/3);min-width:17rem;
 padding:1.4rem 1.35rem 1.25rem;
 background:var(--panel);color:var(--on-deep);border:1px solid rgba(232,198,95,.16)}
.pillar::after{content:"";position:absolute;top:11px;right:11px;width:24px;height:24px;
 border-top:1px solid rgba(232,198,95,.4);border-right:1px solid rgba(232,198,95,.4)}
.pillar h2{margin:0;font-size:1.08rem;line-height:1.3;color:var(--on-deep);
 border-left:2px solid var(--brand-gold);padding-left:.75rem;padding-right:2rem}
.pillar h2 a{color:inherit;text-decoration:none}
.pillar h2 a:hover{color:var(--brand-gold)}
.pillar>p{margin:.5rem 0 0 .75rem;color:var(--on-deep-dim);font-size:.88rem;line-height:1.5}
.pillar .cards{margin:1rem 0 0 .75rem}
.pillar .cards li{margin-bottom:.55rem;padding-left:1.05rem}
.pillar .cards li::before{top:.42em;width:5px;height:5px;
 border-top-color:var(--brand-gold);border-right-color:var(--brand-gold)}
.pillar .cards a{font-size:.93rem;line-height:1.35;display:inline-block;
 font-weight:600;color:var(--on-deep);
 text-decoration-color:rgba(232,198,95,.4)}
.pillar .cards a:hover,.pillar .cards a:focus-visible{color:var(--brand-gold);
 text-decoration-color:var(--brand-gold)}
/* LISTEN, 16 Oct 2026. A play button under the lede on every article. Two
   modes, chosen per article at build time: if assets/audio/<slug>.mp3 exists
   the button plays that file (narrate_articles.py makes them); otherwise it
   reads the page aloud with the browser's own speech voice, which costs
   nothing and needs no file. The bar stays hidden until the script has
   checked the browser can do either, so nobody gets a dead button. Once
   started, a small pause pill follows the reader down the page. Every play
   is counted in GA4: listen_start, listen_progress (25/50/75), listen_complete. */
.listen{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1rem;margin:1.6rem 0 0}
.listen[hidden]{display:none}
.listen-btn,.listen-fab{display:inline-flex;align-items:center;gap:.6rem;cursor:pointer;
 font:600 .82rem/1 'Montserrat',system-ui,sans-serif;letter-spacing:.08em;text-transform:uppercase;
 color:var(--deep);background:var(--brand-gold);border:0;border-radius:999px;padding:.7rem 1.15rem .7rem .8rem}
.listen-btn:hover,.listen-fab:hover{background:#F3DD93}
.listen-btn:focus-visible,.listen-fab:focus-visible{outline:2px solid var(--on-deep);outline-offset:3px}
.listen .ico,.listen-fab .ico{position:relative;width:1.35rem;height:1.35rem;border-radius:50%;
 background:var(--deep);flex:0 0 auto}
.listen .ico::before,.listen-fab .ico::before{content:"";position:absolute;left:52%;top:50%;
 transform:translate(-40%,-50%);border-style:solid;border-width:.3rem 0 .3rem .48rem;
 border-color:transparent transparent transparent var(--brand-gold)}
.on .ico::before{left:50%;transform:translate(-50%,-50%);width:.42rem;height:.5rem;
 border-width:0 .14rem;border-color:var(--brand-gold)}
.listen-note{font-size:.82rem;color:var(--on-deep-mute)}
.listen-fab{position:fixed;right:1rem;bottom:1rem;z-index:60;
 box-shadow:0 10px 28px -10px rgba(4,18,42,.55)}
.listen-fab[hidden]{display:none}
article .reading{background:rgba(201,162,39,.16);box-shadow:0 0 0 .35rem rgba(201,162,39,.16);
 border-radius:2px}
.masthead .reading{background:rgba(232,198,95,.12);box-shadow:0 0 0 .35rem rgba(232,198,95,.12)}
/* THE SUBSCRIBE BOX, 4 Oct 2026. Sits after the body on every insights page.
   The heading and line are ours, so they set in the article type; only the
   two fields and the button come from GHL, in a transparent iframe. Since
   5 Oct 2026 the form's Custom CSS in GHL (Styles > Advanced > Custom CSS)
   lays the two fields and the button on one line with no labels, wrapping
   the button under the fields below 540px wide. The heights here leave room
   for a "required" note under a field and for the thank-you message. loading=lazy and no form_embed.js, so the
   page still ships no script of its own and the iframe costs nothing until a
   reader scrolls to it. */
.subscribe{margin:3.5rem 0 0;padding:1.75rem 0 0;border-top:2px solid var(--rule)}
.wrap--wide .subscribe{max-width:42rem;margin-left:auto;margin-right:auto}
.subscribe h2{margin:0 0 .6rem}
.subscribe p{color:var(--dim);margin:0 0 1rem}
.subscribe iframe{display:block;height:84px;border:0;width:100%;
 color-scheme:normal}
@media(max-width:34rem){.subscribe iframe{height:140px}}
@media(max-width:34rem){.wrap{padding:5.5rem 1.1rem 4rem}body{font-size:16px}
 .masthead{margin:-5.5rem 0 2rem;padding:5.5rem 0 2rem}
 .pillar{min-width:0;flex-basis:100%;padding:1.3rem 1.15rem 1.15rem}}
"""


# ── THE SUBSCRIBE BOX ──────────────────────────────────────────────────
# The new system's form "insights-subscribe". Submitting starts its double
# opt-in; only confirmed contacts get the weekly roundup. To change the two
# lines below, edit them here. To change the fields, the button or the
# message shown after signing up, change the form in the engine repo
# (content/forms/insights-subscribe.yaml), rebuild its snippet and paste the
# new packages/forms/snippets/insights-subscribe.html below.
# A plain string, not an f-string: the style has braces.
SUBSCRIBE_SNIPPET = """<!-- Parallaxx engine form: Insights subscribe -->
<style>.px-form[data-px-form="insights-subscribe"]{--bg:#061938;--bg-deep:#061938;--surface:#FFFFFF;--surface-raised:#FFFFFF;--surface-tint:#FFFFFF;--surface-radius:6px;--surface-pad:32px;--surface-shadow:none;--text:#F4F6FB;--text-body:#C4CEE0;--text-muted:#B1BFD7;--on-surface:#1E2A3D;--on-surface-muted:#5E6B85;--on-surface-faint:#6E7B94;--action:#FF501F;--on-action:#FFFFFF;--action-radius:5px;--badge-radius:4px;--action-pad:10px 20px;--action-font:Montserrat, system-ui, -apple-system, "Segoe UI", sans-serif;--action-weight:700;--action-size:14px;--accent:#E8C65F;--font-heading:Poppins, Montserrat, system-ui, -apple-system, "Segoe UI", sans-serif;--heading-weight:300;--heading-tracking:-0.02em;--font-body:Montserrat, system-ui, -apple-system, "Segoe UI", sans-serif;--body-weight:400;--body-size:16.5px;--line-height:1.65;--font-script:"Lumios Marker", "Permanent Marker", "Comic Sans MS", cursive;--script-weight:400;--label-font:Montserrat, system-ui, -apple-system, "Segoe UI", sans-serif;--label-weight:600;--label-size:14px;--label-color:#B1BFD7;--label-tracking:0.06em;--admin-page:#F4F6FB}.px-form[data-px-form="insights-subscribe"]{position:relative;display:flex;flex-direction:column;gap:18px;text-align:left;color:var(--on-surface);font-family:var(--font-body);font-size:var(--body-size);line-height:var(--line-height)}.px-form[data-px-form="insights-subscribe"] *,.px-form[data-px-form="insights-subscribe"] *::before,.px-form[data-px-form="insights-subscribe"] *::after{box-sizing:border-box}.px-form[data-px-form="insights-subscribe"] [hidden]{display:none!important}.px-form[data-px-form="insights-subscribe"] .px-title{margin:0;font-family:var(--font-heading);font-weight:var(--heading-weight);letter-spacing:var(--heading-tracking);font-size:clamp(24px,6vw,30px);line-height:1.2;color:var(--on-surface)}.px-form[data-px-form="insights-subscribe"] .px-intro p,.px-form[data-px-form="insights-subscribe"] .px-note p{margin:0 0 10px}.px-form[data-px-form="insights-subscribe"] .px-intro p:last-child,.px-form[data-px-form="insights-subscribe"] .px-note p:last-child{margin:0}.px-form[data-px-form="insights-subscribe"] .px-note{padding:14px 0 0;border-top:1px solid color-mix(in srgb,var(--on-surface-muted) 35%,transparent)}.px-form[data-px-form="insights-subscribe"] .px-field{margin:0;padding:0;border:0;min-width:0}.px-form[data-px-form="insights-subscribe"] .px-field>label,.px-form[data-px-form="insights-subscribe"] legend{display:block;margin:0 0 6px;padding:0;font-family:var(--label-font);font-weight:var(--label-weight);font-size:15px;line-height:1.4;color:var(--on-surface)}.px-form[data-px-form="insights-subscribe"] .px-required{color:var(--on-surface-muted)}.px-form[data-px-form="insights-subscribe"] .px-help{display:block;margin:-2px 0 8px;color:var(--on-surface-muted);font-size:14px;line-height:1.45}.px-form[data-px-form="insights-subscribe"] input[type=text],.px-form[data-px-form="insights-subscribe"] input[type=email],.px-form[data-px-form="insights-subscribe"] input[type=tel],.px-form[data-px-form="insights-subscribe"] input[type=file],.px-form[data-px-form="insights-subscribe"] select,.px-form[data-px-form="insights-subscribe"] textarea{display:block;width:100%;min-height:48px;margin:0;padding:11px 14px;background:transparent;color:var(--on-surface);border:1px solid color-mix(in srgb,var(--on-surface-muted) 70%,transparent);border-radius:var(--surface-radius);font:inherit;font-size:16px;box-shadow:none}.px-form[data-px-form="insights-subscribe"] input[type=file]{padding:10px}.px-form[data-px-form="insights-subscribe"] select{appearance:auto}.px-form[data-px-form="insights-subscribe"] textarea{min-height:132px;resize:vertical}.px-form[data-px-form="insights-subscribe"] input::placeholder,.px-form[data-px-form="insights-subscribe"] textarea::placeholder{color:var(--on-surface-muted);opacity:1}.px-form[data-px-form="insights-subscribe"] input:focus,.px-form[data-px-form="insights-subscribe"] select:focus,.px-form[data-px-form="insights-subscribe"] textarea:focus{outline:2px solid var(--action);outline-offset:1px;border-color:var(--action)}.px-form[data-px-form="insights-subscribe"] input[type=checkbox],.px-form[data-px-form="insights-subscribe"] input[type=radio]{width:20px;height:20px;margin:2px 0 0;flex:0 0 auto;accent-color:var(--action)}.px-form[data-px-form="insights-subscribe"] .px-field>.px-option,.px-form[data-px-form="insights-subscribe"] .px-field-checkbox>label{display:flex;gap:12px;align-items:flex-start;min-height:44px;padding:4px 0;font-family:var(--font-body);font-weight:var(--body-weight);font-size:16px;color:var(--on-surface)}.px-form[data-px-form="insights-subscribe"] .px-error,.px-form[data-px-form="insights-subscribe"] .px-form-error{display:block;margin:8px 0 0;padding-left:10px;border-left:3px solid var(--action);color:var(--on-surface);font-weight:600;font-size:14px}.px-form[data-px-form="insights-subscribe"] .px-consent{order:2;margin:0;font-size:14px;color:var(--on-surface-muted)}.px-form[data-px-form="insights-subscribe"] .px-consent a{color:var(--on-surface)}.px-form[data-px-form="insights-subscribe"] .px-submit{order:1;display:inline-flex;align-items:center;justify-content:center;gap:8px;align-self:flex-start;min-height:48px;padding:var(--action-pad);padding-left:26px;padding-right:26px;border:0;border-radius:var(--action-radius);background:var(--action);color:var(--on-action);font-family:var(--action-font);font-weight:var(--action-weight);font-size:var(--action-size);line-height:1.2;cursor:pointer}.px-form[data-px-form="insights-subscribe"] .px-submit::after{content:"→"}.px-form[data-px-form="insights-subscribe"] .px-submit:disabled{opacity:.6;cursor:wait}.px-form[data-px-form="insights-subscribe"] .px-submit:focus-visible{outline:2px solid var(--on-surface);outline-offset:3px}.px-form[data-px-form="insights-subscribe"] .px-form-done{color:var(--on-surface)}@media (max-width:480px){.px-form[data-px-form="insights-subscribe"] .px-submit{align-self:stretch}}.px-form[data-px-form="insights-subscribe"]{flex-direction:row;flex-wrap:wrap;gap:10px;align-items:flex-start}.px-form[data-px-form="insights-subscribe"] .px-field{flex:1 1 170px}.px-form[data-px-form="insights-subscribe"] .px-field>label{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}.px-form[data-px-form="insights-subscribe"] .px-field-checkbox{flex:1 1 100%}.px-form[data-px-form="insights-subscribe"] .px-field-checkbox>label{position:static;width:auto;height:auto;overflow:visible;clip:auto;white-space:normal}.px-form[data-px-form="insights-subscribe"] .px-submit{align-self:auto;flex:0 0 auto}.px-form[data-px-form="insights-subscribe"] .px-form-error,.px-form[data-px-form="insights-subscribe"] .px-consent{flex:1 1 100%}.px-form[data-px-form="insights-subscribe"] .px-form-error{order:3}@media (max-width:540px){.px-form[data-px-form="insights-subscribe"] .px-submit{flex:1 1 100%}}</style>
<form class="px-form" data-px-form="insights-subscribe" action="https://app.parallaxxtransformations.com/forms/insights-subscribe" method="post" accept-charset="utf-8" novalidate>
<div class="px-field px-field-text"><label for="px-insights-subscribe-first_name">First Name <span class="px-required" aria-hidden="true">*</span></label><input type="text" id="px-insights-subscribe-first_name" name="first_name" value="" maxlength="300" required placeholder="First name" autocomplete="given-name"><small class="px-error" id="px-insights-subscribe-first_name-error" data-for="first_name" hidden></small></div>
<div class="px-field px-field-email"><label for="px-insights-subscribe-email">Email <span class="px-required" aria-hidden="true">*</span></label><input type="email" id="px-insights-subscribe-email" name="email" value="" maxlength="300" required placeholder="Email" autocomplete="email"><small class="px-error" id="px-insights-subscribe-email-error" data-for="email" hidden></small></div>
<input type="hidden" name="utm_source" value=""><input type="hidden" name="utm_medium" value=""><input type="hidden" name="utm_campaign" value=""><input type="hidden" name="utm_term" value=""><input type="hidden" name="utm_content" value=""><input type="hidden" name="page_url" value=""><input type="hidden" name="referrer" value=""><div aria-hidden="true" style="position:absolute;left:-10000px;top:auto;width:1px;height:1px;overflow:hidden"><label>Leave this empty<input type="text" name="company_website" tabindex="-1" autocomplete="off" value=""></label></div><p class="px-consent">I&#39;ll send you the new articles once a week.</p><p class="px-form-error" role="alert" hidden></p>
<button type="submit" class="px-submit">Keep me posted</button>
</form>
<script src="https://app.parallaxxtransformations.com/forms/embed.js" defer></script>
"""
SUBSCRIBE_HEADING = "Want the next one?"
SUBSCRIBE_LINE = ("Every article is written from real conversations and questions "
                  "from our groups. Never miss an insight with the weekly roundup.")


def subscribe_box() -> str:
    return (f'<aside class="subscribe" aria-labelledby="subscribe-h">'
            f'<h2 id="subscribe-h">{html.escape(SUBSCRIBE_HEADING)}</h2>'
            f'<p>{html.escape(SUBSCRIBE_LINE)}</p>'
            + SUBSCRIBE_SNIPPET +
            '</aside>')


# ── LISTEN ─────────────────────────────────────────────────────────────
# The play button's script, inlined on article pages only. Plain ES5, no
# dependencies. Device-voice mode reads sentence by sentence (one long
# utterance gets cut off after ~15s in Chrome) and treats pause as "stop and
# remember the sentence", because speechSynthesis.pause() is unreliable on
# Android and Chrome. The GA4 events fall silent on their own wherever gtag is
# missing or switched off (?px-me=on).
LISTEN_JS = r"""<script>
(function(){
  var box = document.querySelector('.listen'); if (!box) return;
  var src = box.getAttribute('data-src'), synth = window.speechSynthesis;
  if (!src && !(synth && window.SpeechSynthesisUtterance)) return;
  box.hidden = false;
  var btn = box.querySelector('.listen-btn'), page = location.pathname;
  var kind = src ? 'audio_file' : 'device', started = false, playing = false, marks = {};
  var fab = btn.cloneNode(true); fab.className = 'listen-fab'; fab.hidden = true;
  document.body.appendChild(fab);
  var inView = true;
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function(es){ inView = es[0].isIntersecting; paint(); }).observe(btn);
  }
  function ev(name, extra){
    if (typeof gtag !== 'function') return;
    var p = { source_page: page, voice_type: kind };
    for (var k in extra) p[k] = extra[k];
    gtag('event', name, p);
  }
  function progress(f){
    [25, 50, 75].forEach(function(m){
      if (f * 100 >= m && !marks[m]) { marks[m] = 1; ev('listen_progress', { percent: m }); }
    });
    if (f >= 0.98 && !marks[100]) { marks[100] = 1; ev('listen_complete', {}); }
  }
  function paint(){
    var t = playing ? 'Pause' : (started ? 'Resume' : 'Listen to this article');
    [btn, fab].forEach(function(b){
      b.querySelector('.lbl').textContent = t;
      b.setAttribute('aria-pressed', playing ? 'true' : 'false');
      b.classList.toggle('on', playing);
    });
    fab.hidden = !(started && !inView);
    // Sit above the analytics notice bar while it is still showing.
    var bar = document.getElementById('px-consent'), r = bar && bar.getBoundingClientRect();
    fab.style.bottom = (r && r.height && getComputedStyle(bar).display !== 'none')
      ? (window.innerHeight - r.top + 16) + 'px' : '';
  }
  function begin(){ if (!started) { started = true; marks = {}; ev('listen_start', {}); } }

  if (src) {
    var au = new Audio(); au.preload = 'none'; au.src = src;
    var toggle = function(){ if (au.paused) { begin(); au.play(); } else au.pause(); };
    btn.onclick = fab.onclick = toggle;
    au.onplay = function(){ playing = true; paint(); };
    au.onpause = function(){ playing = false; paint(); };
    au.ontimeupdate = function(){ if (au.duration) progress(au.currentTime / au.duration); };
    au.onended = function(){ progress(1); started = false; playing = false; paint(); };
    return;
  }

  var sel = 'article .masthead h1, article .masthead .lede, article > p, article > h2,' +
            ' article > h3, article > ul > li, article > ol > li, article > blockquote > p,' +
            ' article > table tbody tr';
  var q = [], total = 0;
  [].slice.call(document.querySelectorAll(sel)).forEach(function(n){
    var t = n.textContent || '';
    if (n.tagName === 'TR') {  // a table row reads as "Heading: cell. Heading: cell."
      var hs = [].slice.call(n.closest('table').querySelectorAll('thead th'));
      t = [].slice.call(n.cells).map(function(c, k){
        var h = hs[k] ? hs[k].textContent.trim() : '';
        return (h ? h.charAt(0) + h.slice(1).toLowerCase() + ': ' : '') + c.textContent.trim().replace(/[.]?$/, '.');
      }).join(' ');
    }
    t = t.replace(/\s+/g, ' ').trim(); if (!t) return;
    (t.match(/[^.!?]+[.!?]+["'’”)\]]*\s*|[^.!?]+$/g) || [t]).forEach(function(x){
      x = x.trim(); if (x) { q.push({ n: n, t: x, at: total }); total += x.length; }
    });
  });
  if (!q.length) { box.hidden = true; return; }
  var voice = null;
  function pick(){
    var vs = synth.getVoices().filter(function(v){ return /^en/i.test(v.lang); });
    var score = function(v){
      var s = 0;
      if (/natural|neural|premium|enhanced|online/i.test(v.name)) s += 8;
      if (/^en[-_]GB/i.test(v.lang)) s += 4; else if (/^en[-_](AU|IE|NZ)/i.test(v.lang)) s += 3;
      else if (/^en[-_]US/i.test(v.lang)) s += 2;
      if (/google/i.test(v.name)) s += 1;
      return s;
    };
    vs.sort(function(a, b){ return score(b) - score(a); });
    voice = vs[0] || null;
  }
  pick(); if (synth.onvoiceschanged !== undefined) synth.onvoiceschanged = pick;
  var i = 0, cur = null, lit = null;
  function light(n){ if (lit) lit.classList.remove('reading'); lit = n; if (n) n.classList.add('reading'); }
  function say(){
    if (i >= q.length) {
      progress(1); started = false; playing = false; i = 0; light(null); paint(); return;
    }
    var item = q[i], u = new SpeechSynthesisUtterance(item.t);
    if (voice) { u.voice = voice; u.lang = voice.lang; } else u.lang = 'en-GB';
    u.rate = 1;
    u.onend = function(){ if (cur !== u || !playing) return; i++; progress((q[i] ? q[i].at : total) / total); say(); };
    u.onerror = function(e){ if (cur !== u || !playing) return;
      if (e.error === 'interrupted' || e.error === 'canceled') return; i++; say(); };
    cur = u; light(item.n); synth.speak(u);
  }
  function toggle(){
    if (playing) { playing = false; cur = null; synth.cancel(); paint(); return; }
    begin(); playing = true; paint(); synth.cancel(); say();
  }
  btn.onclick = fab.onclick = toggle;
  window.addEventListener('pagehide', function(){ synth.cancel(); });
})();
</script>"""


def listen_bar(slug: str, body_html: str, lede: str, dist: Path) -> str:
    """The bar under the lede. A recorded file wins over the device voice."""
    has_file = (dist / "assets" / "audio" / f"{slug}.mp3").exists()
    words = len(re.sub(r"<[^>]+>", " ", body_html + " " + lede).split())
    mins = max(1, round(words / 155))
    note = (f"{mins} min · AI narration in Daniel's voice" if has_file
            else f"{mins} min · read aloud by your device")
    src = f' data-src="/assets/audio/{slug}.mp3"' if has_file else ""
    return (f'<div class="listen"{src} hidden>'
            f'<button type="button" class="listen-btn" aria-pressed="false">'
            f'<span class="ico" aria-hidden="true"></span><span class="lbl">Listen to this article</span>'
            f'</button><span class="listen-note">{note}</span></div>')


def _page(ctx, canonical, title, desc, og_title, og_desc, schema, inner,
          og_type="website", og_img=None, extra="", wrap_class="", tail=""):
    """One shell for articles, hubs and the index. No bundle, no page JS.

    `og_desc` is the SHORT description, not the lede. It was the lede until
    16 Sep 2026, which meant a 279-character og:description on a card that
    LinkedIn truncates around 150 — so every share cut off mid-sentence. The
    `description` field is capped at 158 by the front-matter check and is
    written for exactly this job.
    """
    og_img = og_img or f"{ctx['origin']}/assets/img/og-home.jpg"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<link rel="canonical" href="{canonical}">
<meta name="robots" content="index,follow,max-image-preview:large">

<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Parallaxx Transformations">
<meta property="og:url" content="{canonical}">
<meta property="og:title" content="{html.escape(og_title, quote=True)}">
<meta property="og:description" content="{html.escape(og_desc, quote=True)}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
{extra}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(og_title, quote=True)}">
<meta name="twitter:description" content="{html.escape(og_desc, quote=True)}">
<meta name="twitter:image" content="{og_img}">

<link rel="icon" href="/favicon.png">
<link rel="alternate" type="application/rss+xml" title="Parallaxx Insights" href="{ctx['origin']}/insights/feed.xml">
<meta name="theme-color" content="{BG}">

{schema}

<style>{CSS}</style>
{ctx['analytics_head']}
</head>
<body>
<parallaxx-nav active="insights"></parallaxx-nav>
<main class="wrap{wrap_class}">
{inner}
</main>
<parallaxx-footer></parallaxx-footer>
<script src="/parallaxx-nav.js"></script>
<script src="/parallaxx-footer.js"></script>
{tail}
{ctx['analytics_body']}
</body>
</html>
"""


def article_schema(ctx, a) -> str:
    """Article + FAQPage + BreadcrumbList, all pointing at the one #daniel node.

    The author is a reference, not a copy: every article reinforces the same
    Person entity rather than creating a new one. That is the whole reason the
    build emits stable @ids.
    """
    origin = ctx["origin"]
    url = a["url"]
    graph = [{
        "@type": "Article",
        "@id": url + "#article",
        "headline": a["meta"]["title"],
        "description": a["meta"]["description"],
        "url": url,
        "datePublished": a["meta"]["published"],
        "dateModified": a["meta"]["updated"],
        "author": {"@id": ctx["person_id"]},
        "publisher": {"@id": ctx["org_id"]},
        "isPartOf": {"@id": ctx["org_id"]},
        "mainEntityOfPage": url,
        "inLanguage": "en",
    }, {
        "@type": "BreadcrumbList",
        "@id": url + "#crumbs",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Insights",
             "item": f"{origin}/insights"},
            {"@type": "ListItem", "position": 2, "name": a["pillar"]["name"],
             "item": f"{origin}/insights/{a['meta']['pillar']}"},
            {"@type": "ListItem", "position": 3, "name": a["meta"]["title"]},
        ],
    }]
    if a["faq"]:
        graph.append({
            "@type": "FAQPage",
            "@id": url + "#faq",
            "mainEntity": [
                {"@type": "Question", "name": q,
                 "acceptedAnswer": {"@type": "Answer", "text": ans}}
                for q, ans in a["faq"]
            ],
        })
    return ctx["dump_schema"](graph)


def render_article(ctx, a) -> str:
    m = a["meta"]
    pillar_url = f"/insights/{m['pillar']}/"
    published = date.fromisoformat(m["published"]).strftime("%-d %B %Y")
    updated = date.fromisoformat(m["updated"]).strftime("%-d %B %Y")
    stamp = published if m["published"] == m["updated"] else f"{published} · updated {updated}"
    # Siblings carry each other's full question as the anchor text. Two pages in
    # one cluster linking to each other with their DIFFERENCE spelled out is how
    # the pair tells a crawler they are distinct rather than duplicate.
    siblings = "".join(
        f'<a href="{sib["path"]}">{inline(sib["meta"]["title"])}</a>\n'
        for sib in a.get("siblings", []))
    offers = "\n".join(
        f'<a href="{o}">{html.escape(OFFER_LABELS.get(o, "See how the work is done"))}</a>'
        for o in [x.strip() for x in m["offer"].split(",") if x.strip()])
    inner = f"""<article>
<div class="masthead">
<div class="meta">{html.escape(a['pillar']['name'])} · {stamp}</div>
<h1>{inline(m['title'])}</h1>
<p class="lede">{inline(m['answer'])}</p>
{a['listen']}
</div>
{a['body']}
{subscribe_box()}
<div class="next">
Written by Daniel Lawson, Reconnection Coach.
{siblings}<a href="{pillar_url}">More on {html.escape(a['pillar']['name'].lower())}</a>
{offers}
</div>
</article>"""
    return _page(ctx, a["url"], f"{m['title']} | Parallaxx Transformations",
                 m["description"], m["title"], m["description"],
                 article_schema(ctx, a), inner,
                 og_type="article",
                 og_img=a.get("og_img"),
                 extra=f'<meta property="article:published_time" content="{m["published"]}">\n'
                       f'<meta property="article:modified_time" content="{m["updated"]}">',
                 tail=LISTEN_JS)


def render_hub(ctx, slug, pillar, articles, hub_body) -> str:
    url = f"{ctx['origin']}/insights/{slug}/"
    cards = "".join(
        f'<li><a href="{a["path"]}">{inline(a["meta"]["title"])}</a>'
        f'<p>{inline(a["meta"]["answer"][:150])}…</p></li>'
        for a in articles)
    graph = [{
        "@type": "CollectionPage",
        "@id": url + "#webpage",
        "url": url,
        "name": pillar["name"],
        "description": pillar["blurb"],
        "isPartOf": {"@id": ctx["org_id"]},
        "about": {"@id": ctx["person_id"]},
    }]
    inner = (f'<div class="masthead">'
             f'<div class="meta">Insights</div><h1>{html.escape(pillar["name"])}</h1>'
             f'<p class="lede">{html.escape(pillar["blurb"])}</p></div>'
             f'{hub_body}<ul class="cards">{cards}</ul>{subscribe_box()}'
             f'<div class="next"><a href="{pillar["offer"]}">See how the work is done</a></div>')
    return _page(ctx, url, f"{pillar['name']} | Parallaxx Transformations",
                 pillar["blurb"], pillar["name"], pillar["blurb"],
                 ctx["dump_schema"](graph), inner)


def render_index(ctx, by_pillar) -> str:
    url = f"{ctx['origin']}/insights/"
    blocks = []
    # A pillar with no articles is SKIPPED, not rendered unlinked. Its hub
    # does not exist yet either -- render_hub holds a hub back until it has
    # children -- so linking one served the homepage at that URL, which is the
    # soft-404 pattern Google penalises. Three of the five did exactly that.
    for slug, pillar in PILLARS.items():
        items = by_pillar.get(slug, [])
        if not items:
            continue
        cards = "".join(
            f'<li><a href="{a["path"]}">{inline(a["meta"]["title"])}</a></li>'
            for a in items[:6])
        blocks.append(
            f'<section class="pillar">'
            f'<h2><a href="/insights/{slug}">{html.escape(pillar["name"])}</a></h2>'
            f'<p>{html.escape(pillar["blurb"])}</p>'
            f'<ul class="cards">{cards}</ul></section>')
    graph = [{
        "@type": "CollectionPage", "@id": url + "#webpage", "url": url,
        "name": "Insights", "isPartOf": {"@id": ctx["org_id"]},
        "about": {"@id": ctx["person_id"]},
    }]
    inner = ('<div class="masthead"><h1>Insights</h1>'
             '<p class="lede">Questions and discussion topics with '
             'responses from my groups.</p></div>'
             '<div class="pillars">' + "".join(blocks) + '</div>' + subscribe_box())
    return _page(ctx, url, "Insights | Parallaxx Transformations",
                 "Questions and discussion topics with responses from my "
                 "groups.", "Insights",
                 "Questions and discussion topics with responses from my groups.",
                 ctx["dump_schema"](graph), inner, wrap_class=" wrap--wide")


# ── THE RSS FEED ───────────────────────────────────────────────────────
# /insights/feed.xml exists for ONE reader: the GHL RSS campaign that emails
# each new article to people who subscribed on the site. Added 4 Oct 2026.
#
# GHL decides what is "new" by comparing items against what it already sent,
# so <guid> must never change for an article that has shipped. It is the
# canonical URL, which means RENAMING A SLUG RE-SENDS THAT ARTICLE to every
# subscriber. Do not rename a published slug.
#
# <description> is the `answer` lede: 25-80 words, written to stand on its
# own, which is exactly what an email teaser needs. The full body is NOT in
# the feed on purpose: the email is a pointer to the page, not a copy of it.
FEED_ITEMS = 20


def _rfc822(day: str) -> str:
    d = date.fromisoformat(day)
    return format_datetime(datetime(d.year, d.month, d.day, 8, 0, tzinfo=timezone.utc))


def render_feed(ctx, by_pillar) -> str:
    origin = ctx["origin"]
    esc = lambda t: html.escape(t, quote=False)
    flat = sorted((a for items in by_pillar.values() for a in items),
                  key=lambda a: (a["meta"]["published"], a["path"]), reverse=True)
    items = []
    for a in flat[:FEED_ITEMS]:
        m = a["meta"]
        items.append(
            "<item>"
            f"<title>{esc(m['title'])}</title>"
            f"<link>{a['url']}</link>"
            f'<guid isPermaLink="true">{a["url"]}</guid>'
            f"<pubDate>{_rfc822(m['published'])}</pubDate>"
            f"<category>{esc(a['pillar']['name'])}</category>"
            f"<description>{esc(m['answer'])}</description>"
            "</item>")
    newest = _rfc822(flat[0]["meta"]["published"]) if flat else ""
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>\n'
            '<title>Parallaxx Insights</title>\n'
            f'<link>{origin}/insights</link>\n'
            f'<atom:link href="{origin}/insights/feed.xml" rel="self" type="application/rss+xml"/>\n'
            '<description>Questions and discussion topics with responses from my '
            'groups.</description>\n'
            '<language>en</language>\n'
            f'<lastBuildDate>{newest}</lastBuildDate>\n'
            + "\n".join(items) + "\n</channel></rss>\n")


# ── ENTRY POINT ────────────────────────────────────────────────────────
def build(ctx, content_dir: Path, dist: Path) -> tuple:
    """Writes every article, hub and the index. Returns (urls, errors).

    urls feed the sitemap. A non-empty errors list must fail the build —
    build-site.py is responsible for making that so.
    """
    errors, by_pillar = [], {}
    if not content_dir.is_dir():
        return [], []

    for path in sorted(content_dir.rglob("*.md")):
        where = str(path.relative_to(content_dir.parent))
        raw = path.read_text(encoding="utf-8")
        if path.name == "_hub.md":
            # Guarded and parsed HERE, not in the pillar loop below, because a
            # hub only renders once its pillar has articles. Checking it only
            # at render time means a hub intro written months earlier gets its
            # first confidentiality check on the day it silently goes live.
            errors.extend(guard(raw, where))
            try:
                render_body(raw, where)
            except ValueError as e:
                errors.append(str(e))
            continue
        errors.extend(guard(raw, where))
        try:
            meta, body_md = parse_front_matter(raw, where)
            body, faq = render_body(body_md, where)
        except ValueError as e:
            errors.append(str(e))
            continue
        if meta["pillar"] not in PILLARS:
            errors.append(f"{where}: unknown pillar {meta['pillar']!r}. "
                          f"Known: {', '.join(PILLARS)}")
            continue
        slug = meta.get("slug") or path.stem
        # TRAILING SLASH IS NOT COSMETIC. Pages serves dist/<path>/index.html
        # at "<path>/" and 301s the slashless form, so a canonical, og:url,
        # sitemap <loc> or internal link without it points at a REDIRECT.
        # Google read canonical "/men", followed it, got a 301 back to
        # "/men/", and reported Redirect error on 3 URLs (validation failed
        # 5 Oct 2026). Every self-URL carries the slash.
        rel = f"/insights/{meta['pillar']}/{slug}/"
        by_pillar.setdefault(meta["pillar"], []).append(dict(
            meta=meta, body=body, faq=faq, path=rel, slug=slug,
            url=ctx["origin"] + rel, pillar=PILLARS[meta["pillar"]]))

    # ── THE CANNIBALISATION GUARD ──────────────────────────────────────
    # Two pages answering the same question is the failure this pipeline is
    # most likely to produce at volume, because the keyword map counts QUERIES
    # and a query is not an intent. Pillar 1's four winnable rows turned out to
    # be two intents, and two of the first three articles argued the same thing
    # in different words. Google picks one, both underperform, and a model
    # choosing which page of yours to quote has no reason to prefer either.
    #
    # `intent` is declared per article and must be unique across the whole site.
    # The test for whether two pages may coexist is not whether their queries
    # differ. It is: WOULD THE CORRECT ANSWER BE DIFFERENT? Same answer, same
    # intent, one page — and the other phrasings become headings inside it.
    seen = {}
    for items in by_pillar.values():
        for a in items:
            key = a["meta"]["intent"].strip().lower()
            if key in seen:
                errors.append(
                    f"{a['path']}: intent {key!r} is already claimed by "
                    f"{seen[key]}. Two pages answering the same question compete "
                    f"with each other. Fold one into the other and make its "
                    f"phrasing a heading, or change the claim so the answers "
                    f"genuinely differ.")
            seen[key] = a["path"]

    # A softer signal for the near-misses a declared intent will not catch:
    # two ledes made of the same words are usually two versions of one page.
    def words(t):
        return {w for w in re.findall(r"[a-z']{4,}", t.lower())}
    flat = [a for items in by_pillar.values() for a in items]
    for i, a in enumerate(flat):
        for b in flat[i + 1:]:
            wa, wb = words(a["meta"]["answer"]), words(b["meta"]["answer"])
            if wa and wb:
                j = len(wa & wb) / len(wa | wb)
                if j > 0.42:
                    print(f"WARNING: {a['path']} and {b['path']} have ledes "
                          f"{j:.0%} alike. Check they answer different questions.")

    if errors:
        return [], errors

    # Resolve each article's share card against what is actually in dist/, the
    # same way head_html() resolves the routes' og images. A card declared in
    # front matter with no PNG behind it would otherwise emit a URL that 404s,
    # and a blank thumbnail is only ever discovered by someone sharing the link.
    urls = []
    for slug, items in by_pillar.items():
        items.sort(key=lambda a: a["meta"]["published"], reverse=True)
        for a in items:
            rel = f"img/og-{a['meta'].get('slug') or ''}.png"
            if (dist / "assets" / rel).exists():
                a["og_img"] = f"{ctx['origin']}/assets/{rel}"
            elif a["meta"].get("card"):
                print(f"WARNING: {a['path']} declares a card line but "
                      f"assets/{rel} is missing. Run og_card_articles.py and "
                      f"commit the PNG. Falling back to the site's default "
                      f"share image.")
            a["siblings"] = [x for x in items if x is not a][:3]
            a["listen"] = listen_bar(a["slug"], a["body"], a["meta"]["answer"], dist)
            out = dist / a["path"].strip("/") / "index.html"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(render_article(ctx, a), encoding="utf-8")
            urls.append((a["path"], a["meta"]["updated"]))

    for slug, pillar in PILLARS.items():
        items = by_pillar.get(slug, [])
        if not items:
            continue  # An empty hub is a thin page. It ships when it has children.
        hub_md = content_dir / slug / "_hub.md"
        hub_body = ""
        if hub_md.exists():  # already guarded and parsed in the loop above
            hub_body, _ = render_body(hub_md.read_text(encoding="utf-8"),
                                      f"{slug}/_hub.md")
        out = dist / "insights" / slug / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_hub(ctx, slug, pillar, items, hub_body), encoding="utf-8")
        urls.append((f"/insights/{slug}/", max(a["meta"]["updated"] for a in items)))

    if by_pillar:
        out = dist / "insights" / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_index(ctx, by_pillar), encoding="utf-8")
        urls.append(("/insights/", max(u[1] for u in urls)))
        # Not added to `urls`: a feed is not a page and has no place in the sitemap.
        (dist / "insights" / "feed.xml").write_text(render_feed(ctx, by_pillar),
                                                    encoding="utf-8")

    return urls, errors
