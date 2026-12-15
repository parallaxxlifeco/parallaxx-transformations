"""
video_page.py -- the page the LinkedIn video openers send people to (15 Dec 2026).

    /video/?v=MA   /video/?v=MB   (men: Daniel's account, A and B openers)
    /video/?v=WA   /video/?v=WB   (women: Daniel's account)
    /video/?v=LMA  /video/?v=LWA  (Luiza's account)

One job: watch the video, then register for the free open session. The version
in the link decides which door the page is for (M = The Reconnected Man,
W = The Reconnected Woman) and rides on to the register button as utm tags:

    utm_source=linkedin  utm_medium=dm  utm_campaign=video-opener  utm_content=<v>

The circle page's form (app.parallaxxtransformations.com/forms/embed.js) reads
those from its address, so every registration in the engine carries the opener
version it came from. That is what the opener test is judged on
(LinkedIn/Strategy/Video openers - LOCKED (15 Dec 2026).md in the Avatar folder).

With no v, or one it doesn't know, the page shows both doors.

TO PUT THE VIDEO IN: set YOUTUBE_ID below to the video's id (the part after
watch?v= in its YouTube address), push, done. Until then the frame shows
PLACEHOLDER. Plays of an embedded YouTube video count as views on YouTube.

Wording: the headings are the openers' own topic lines, so the page answers the
message that sent them here. Daniel's words; change them here only.
"""

YOUTUBE_ID = ""  # e.g. "dQw4w9WgXcQ" -- empty shows the placeholder

PLACEHOLDER = "The video is in the edit and will be here very soon."

SUB = "It's about 18 minutes. Grab a pen and some paper before you start."

DOORS = {
    "M": dict(
        heading="Why so many of us feel selfish doing anything just for ourselves",
        page="/the-reconnected-man/",
        button="Register For The Open Session",
        note="Free and online. The Reconnected Man.",
    ),
    "W": dict(
        heading="Why it can feel easier to do it all on your own than to ask for help",
        page="/the-reconnected-woman/",
        button="Register For The Open Session",
        note="Free and online. The Reconnected Woman.",
    ),
}
BOTH_HEADING = "Why we stop asking for what we want"

UTM = "utm_source=linkedin&utm_medium=dm&utm_campaign=video-opener&utm_content="


def check(live: bool) -> list:
    # An empty YOUTUBE_ID is allowed on the live site on purpose (Daniel, 15 Dec
    # 2026: placeholder until the edit is done). Nothing else to check.
    return []


CSS = """
.vp{width:100%;max-width:820px;text-align:center}
.vp h1{margin:0 0 12px;font:500 clamp(1.55rem,4.2vw,2.4rem)/1.22 'Poppins',system-ui,sans-serif;
 letter-spacing:-.01em;color:var(--cream);text-wrap:balance}
.vp .sub{margin:0 auto 26px;max-width:46ch;color:var(--mist);font-size:1.02rem}
.vp .vid iframe{display:block;width:100%;height:100%;border:0}
.vp .ph{display:flex;align-items:center;justify-content:center;height:100%;padding:24px;
 color:var(--mist);font-size:1rem;background:radial-gradient(ellipse at 50% 40%,#0F2448 0%,#04122A 70%)}
.vp .note{margin:2px 0 0;color:var(--slate);font-size:.9rem}
.vp .both{display:none;flex-wrap:wrap;justify-content:center;gap:12px}
.vp[data-door=""] .both{display:flex}
.vp[data-door=""] .one{display:none}
"""


def _frame(e) -> str:
    if YOUTUBE_ID:
        src = f"https://www.youtube-nocookie.com/embed/{YOUTUBE_ID}?rel=0&modestbranding=1&playsinline=1"
        return (f'<iframe src="{e(src)}" title="Video" loading="lazy" '
                'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; '
                'picture-in-picture; web-share" allowfullscreen></iframe>')
    return f'<div class="ph">{e(PLACEHOLDER)}</div>'


def inner(e) -> str:
    m, w = DOORS["M"], DOORS["W"]
    return f"""  <div class="vp" data-door="">
    <h1 class="js-h" data-m="{e(m['heading'])}" data-w="{e(w['heading'])}">{e(BOTH_HEADING)}</h1>
    <p class="sub">{e(SUB)}</p>
    <div class="vid">{_frame(e)}</div>
    <div class="cta">
      <div class="one">
        <a class="btn js-go" href="{e(m['page'])}" data-m="{e(m['page'])}" data-w="{e(w['page'])}">{e(m['button'])} <span aria-hidden="true">&rarr;</span></a>
        <p class="note js-note" data-m="{e(m['note'])}" data-w="{e(w['note'])}">{e(m['note'])}</p>
      </div>
      <div class="both">
        <a class="btn" href="{e(m['page'])}">For men <span aria-hidden="true">&rarr;</span></a>
        <a class="btn" href="{e(w['page'])}">For women <span aria-hidden="true">&rarr;</span></a>
      </div>
    </div>
  </div>"""


def script() -> str:
    # No backticks and no dollar-brace: the site's build refuses both.
    return """<script>
(function(){
  var v = '';
  try { v = (new URLSearchParams(location.search).get('v') || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 8); } catch (e) {}
  var door = /^L?M/.test(v) ? 'm' : (/^L?W/.test(v) ? 'w' : '');
  var box = document.querySelector('.vp');
  if (!box || !door) return;
  box.setAttribute('data-door', door);
  var h = box.querySelector('.js-h'); if (h) h.textContent = h.getAttribute('data-' + door);
  var n = box.querySelector('.js-note'); if (n) n.textContent = n.getAttribute('data-' + door);
  var go = box.querySelector('.js-go');
  if (go) go.href = go.getAttribute('data-' + door) + '?""" + UTM + """' + encodeURIComponent(v);
})();
</script>"""
