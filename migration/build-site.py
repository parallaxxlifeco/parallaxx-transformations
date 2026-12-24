#!/usr/bin/env python3
"""
build-site.py — assemble the Cloudflare Pages site into dist/.

WHY THIS EXISTS
---------------
Until now every page in this repo was a Wix Custom Element: a .js bundle that
Wix loaded into a widget, with the <head> (title, description, canonical, OG)
supplied by Wix page settings. Moving off Wix means nobody supplies the <head>
any more. If we deployed the preview harnesses as-is, every page would ship the
title "… (preview)", no description, no canonical and no share image, and the
site would lose the SEO it currently has on all nine URLs.

So this script owns the <head> that Wix used to own. The metadata in ROUTES was
harvested verbatim from the live Wix pages before cancellation — it is not
rewritten copy, it is the existing SEO carried across intact.

WHAT IT DOES
------------
  1. Emits dist/<route>/index.html for every page: real <head>, then the
     custom-element tag and its bundle. Same rendering path as today.
  2. Copies the bundles and static assets across.
  3. Rewrites absolute https://www.parallaxxtransformations.com/... links to
     root-relative. Without this, every nav link on a vercel.app preview jumps
     back to the live Wix site and the deploy cannot be tested honestly.
  4. Localises Wix-hosted images and video IF wix-assets/ is present, so the
     site stops depending on a CDN we are about to stop paying for.
  5. Writes sitemap.xml and robots.txt.

Deployed by Cloudflare Pages with build command:
    python3 migration/build-site.py --local     (output directory: dist)

Run:  python3 build-site.py          (Wix asset URLs left intact — works today)
      python3 build-site.py --local  (rewrite to local assets; needs wix-assets/)
"""

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

# This script lives in migration/ but builds the repo that contains it. HERE is
# where the migration's own files sit (asset map, downloaded assets); REPO is
# where the page bundles live and where dist/ is written. Cloudflare Pages takes
# its config from _redirects and _headers inside the output directory, so there
# is nothing to write at the repository root.
import articles
import landing
import podcast
import audio_series

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DIST = REPO / "dist"
# Markdown articles. See migration/articles.py for why they are static
# HTML rather than another .dc.html bundle.
CONTENT = REPO / "content" / "insights"
ORIGIN = "https://www.parallaxxtransformations.com"

# The Reconnected Woman bundle pulls its nav and footer from GitHub Pages by
# absolute URL. Left alone, the new site would still be reaching across to
# github.io for its chrome on every load — a cross-origin dependency on a host
# we are supposedly migrating off, and one that goes stale the moment a bundle
# is rebuilt here but not pushed there. Made root-relative instead.
GH_PAGES = "https://parallaxxlifeco.github.io/parallaxx-transformations/"

# ── GOOGLE ANALYTICS 4 ──────────────────────────────────────────────────
# Added 14 Sep 2026. The tag lives here, in the <head> this script owns,
# rather than inside any bundle: the bundles are Custom Elements that mount
# into a shadow root, and a tag inside one is invisible to the page it is
# meant to measure. One place, every route, no exceptions.
GA4_ID = "G-VZR17C21QY"

# How consent is handled. CHANGE THIS ONE STRING to change the policy --
# everything else keys off it, so switching stance is not a rewrite.
#   "opt-out"  visitors are measured until they decline (Daniel's choice,
#              14 Sep 2026). Note this is NOT valid consent under GDPR/
#              ePrivacy for UK/EU visitors, who were ~27% of traffic when
#              this was set. The decision is recorded, not endorsed.
#   "opt-in"   nothing is stored until the visitor accepts.
CONSENT_MODE = "opt-out"

# Anything leaving for one of these hosts is a conversion step, and the whole
# reason GA4 is here rather than Cloudflare's cookieless counter: the money
# events happen off-site, so a pageview report can never answer "which page
# produced an enquiry".
OUTBOUND_EVENTS = [
    (r"(^|\.)leadconnectorhq\.com$|(^|\.)msgsndr\.com$|(^|\.)giveitallevent\.com$", "lead_click"),
    (r"(^|\.)stripe\.com$", "checkout_click"),
    (r"^members\.parallaxxtransformations\.com$", "vault_click"),
]


def analytics_head() -> str:
    """The tag, with consent defaults pushed BEFORE gtag.js is fetched.

    Order matters and is easy to get wrong: the consent default has to be in
    dataLayer before the Google tag reads it. The inline block runs first and
    the library loads async, so the queue is already correct when it arrives.
    """
    default = "'denied'" if CONSENT_MODE == "opt-in" else "'granted'"
    return (
        "\n<!-- Google Analytics 4 -- consent mode v2, policy: " + CONSENT_MODE + " -->\n"
        "<script>\n"
        "window.dataLayer = window.dataLayer || [];\n"
        "function gtag(){dataLayer.push(arguments);}\n"
        "(function(){\n"
        "  var stored = null;\n"
        "  try { stored = localStorage.getItem('px-analytics-consent'); } catch (e) {}\n"
        "  var analytics = " + default + ";\n"
        "  if (stored === 'denied') { analytics = 'denied'; }\n"
        "  if (stored === 'granted') { analytics = 'granted'; }\n"
        "  gtag('consent', 'default', {\n"
        "    'ad_storage': 'denied',\n"
        "    'ad_user_data': 'denied',\n"
        "    'ad_personalization': 'denied',\n"
        "    'analytics_storage': analytics\n"
        "  });\n"
        "})();\n"
        # Daniel's own visits. GA4's IP-based internal-traffic filter is no use
        # to someone who moves between countries, so the opt-out is per
        # browser instead: open any page once with ?px-me=on and that browser
        # stops sending to GA4 for good (?px-me=off undoes it). The ga-disable
        # flag is Google's own kill switch -- no hits at all, outbound click
        # events included -- and it must be set before gtag('config').
        "(function(){\n"
        "  var q = location.search, msg = '';\n"
        "  try {\n"
        "    if (/[?&]px-me=on\\b/.test(q)) { localStorage.setItem('px-me', '1'); msg = 'Analytics OFF for this browser'; }\n"
        "    if (/[?&]px-me=off\\b/.test(q)) { localStorage.removeItem('px-me'); msg = 'Analytics back ON for this browser'; }\n"
        "    if (localStorage.getItem('px-me') === '1') { window['ga-disable-" + GA4_ID + "'] = true; }\n"
        "  } catch (e) {}\n"
        "  if (msg) { document.addEventListener('DOMContentLoaded', function(){\n"
        "    var d = document.createElement('div'); d.textContent = msg;\n"
        "    d.style.cssText = 'position:fixed;top:12px;left:50%;transform:translateX(-50%);z-index:2147483647;background:#111;color:#fff;font:600 14px/1.2 system-ui,sans-serif;padding:10px 16px;border-radius:8px';\n"
        "    document.body.appendChild(d); setTimeout(function(){ d.remove(); }, 5000);\n"
        "  }); }\n"
        "})();\n"
        "gtag('js', new Date());\n"
        "gtag('config', '" + GA4_ID + "');\n"
        "</script>\n"
        '<script async src="https://www.googletagmanager.com/gtag/js?id=' + GA4_ID + '"></script>\n'
    )


def analytics_body() -> str:
    """The notice, and the outbound-click listener.

    SHADOW DOM IS THE WHOLE DIFFICULTY HERE. Every page except The Reconnected
    Woman mounts inside a shadow root. Click events do cross that boundary, but
    the browser retargets event.target to the host element -- so the obvious
    `e.target.closest('a')` finds the custom element, never the link, and the
    listener silently records nothing. composedPath() is the only way to see
    the anchor that was actually clicked. GA4's own enhanced measurement has
    exactly this blind spot, which is why these events are named rather than
    left to its automatic outbound tracking.
    """
    rules = ",\n".join(
        "      {re: /%s/, name: '%s'}" % (pattern, name)
        for pattern, name in OUTBOUND_EVENTS
    )
    asks = CONSENT_MODE == "opt-in"
    message = (
        "We use Google Analytics to understand which pages are useful. "
        + ("Nothing is stored until you agree." if asks
           else "You can turn it off, and your choice is remembered on this device.")
    )
    yes = "Accept" if asks else "Got it"
    return (
        "\n<style>\n"
        "#px-consent{position:fixed;left:0;right:0;bottom:0;z-index:2147483000;"
        "background:#061938;color:#F3EDE3;font:400 14px/1.5 system-ui,-apple-system,'Segoe UI',sans-serif;"
        "padding:16px 20px;display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center;"
        "justify-content:center;box-shadow:0 -2px 18px rgba(0,0,0,.25)}\n"
        "#px-consent[hidden]{display:none}\n"
        "#px-consent p{margin:0;max-width:62ch}\n"
        "#px-consent a{color:#F3EDE3;text-decoration:underline}\n"
        "#px-consent button{font:inherit;cursor:pointer;border-radius:999px;padding:8px 18px;"
        "border:1px solid #F3EDE3;background:transparent;color:#F3EDE3}\n"
        "#px-consent button.px-yes{background:#F3EDE3;color:#061938;border-color:#F3EDE3}\n"
        "@media (max-width:520px){#px-consent{justify-content:flex-start}}\n"
        "</style>\n"
        '<div id="px-consent" hidden>\n'
        "  <p>" + message + " <a href=\"/privacy-policy\">Privacy Policy</a></p>\n"
        '  <button type="button" class="px-yes" data-px="granted">' + yes + "</button>\n"
        '  <button type="button" data-px="denied">Turn it off</button>\n'
        "</div>\n"
        "<script>\n"
        # First-visit tracking (WS22, 30 Nov 2026): the first page of a visit keeps where
        # the visit came in (the landing page with its utm_* tags, and the site before it)
        # in this tab's sessionStorage as px_first. No cookie, nothing sent: the engine's
        # forms read it and send it with a sign-up. Turn it off removes it. A copy of
        # firstTouchScript() in parallaxx-engine packages/forms/src/firstTouch.ts.
        "(function () {\n"
        "  var K = 'px_first', " + ("ASK = true" if asks else "ASK = false") + ";\n"
        "  try {\n"
        "    var choice = null;\n"
        "    try { choice = localStorage.getItem('px-analytics-consent'); } catch (e) {}\n"
        "    if (choice === 'denied' || (ASK && choice !== 'granted')) { sessionStorage.removeItem(K); return; }\n"
        "    if (sessionStorage.getItem(K)) return;\n"
        "    var bare = function (h) { return String(h).toLowerCase().replace(/^www\\./, ''); };\n"
        "    var ref = '';\n"
        "    if (document.referrer) {\n"
        "      var r = new URL(document.referrer);\n"
        "      if (bare(r.hostname) !== bare(location.hostname)) ref = document.referrer.split(/[?#]/)[0].slice(0, 300);\n"
        "    }\n"
        "    var tags = [];\n"
        "    new URLSearchParams(location.search).forEach(function (v, k) {\n"
        "      if (/^utm_(source|medium|campaign|term|content)$/.test(k) && v) tags.push(k + '=' + encodeURIComponent(v.slice(0, 100)));\n"
        "    });\n"
        "    sessionStorage.setItem(K, JSON.stringify({ page: (location.origin + location.pathname).slice(0, 300) + (tags.length ? '?' + tags.join('&') : ''), ref: ref }));\n"
        "  } catch (e) {}\n"
        "})();\n"
        "(function(){\n"
        # The page the visitor is on, kept for the session so a thank-you page
        # can report which page its form was on (source_page on generate_lead).
        # Thank-you pages are skipped so they read the page before them.
        "  if (!/^\\/(thanks\\/|three-toxic-lies\\/thank-you)/.test(location.pathname)) {\n"
        "    try { sessionStorage.setItem('px-src', location.pathname); } catch (e) {}\n"
        "  }\n"
        "  var KEY = 'px-analytics-consent';\n"
        "  function read(){ try { return localStorage.getItem(KEY); } catch (e) { return null; } }\n"
        "  function write(v){ try { localStorage.setItem(KEY, v); } catch (e) {} }\n"
        "  var bar = document.getElementById('px-consent');\n"
        "  if (bar && !read()) { bar.hidden = false; }\n"
        "  if (bar) {\n"
        "    bar.addEventListener('click', function(e){\n"
        "      var b = e.target.closest('button[data-px]');\n"
        "      if (!b) return;\n"
        "      var choice = b.getAttribute('data-px');\n"
        "      write(choice);\n"
        "      if (choice === 'denied') { try { sessionStorage.removeItem('px_first'); } catch (e) {} }\n"
        "      gtag('consent', 'update', {'analytics_storage': choice});\n"
        "      bar.hidden = true;\n"
        "    });\n"
        "  }\n"
        "  var RULES = [\n" + rules + "\n  ];\n"
        "  document.addEventListener('click', function(e){\n"
        "    var path = e.composedPath ? e.composedPath() : [e.target];\n"
        "    var a = null;\n"
        "    for (var i = 0; i < path.length; i++) {\n"
        "      var n = path[i];\n"
        "      if (n && n.tagName === 'A' && n.getAttribute && n.getAttribute('href')) { a = n; break; }\n"
        "    }\n"
        "    if (!a) return;\n"
        "    var host;\n"
        "    try { host = new URL(a.href, location.href).hostname; } catch (err) { return; }\n"
        "    if (host === location.hostname) return;\n"
        "    for (var j = 0; j < RULES.length; j++) {\n"
        "      if (RULES[j].re.test(host)) {\n"
        "        gtag('event', RULES[j].name, {\n"
        "          link_url: a.href,\n"
        "          link_domain: host,\n"
        "          source_page: location.pathname\n"
        "        });\n"
        "        return;\n"
        "      }\n"
        "    }\n"
        "  }, true);\n"
        "})();\n"
        "</script>\n"
    )


# 'Lumios Marker' was never uploaded, so this @font-face has always pointed at
# the literal placeholder string and 404'd on seven pages. The font stack already
# falls through to Permanent Marker, so dropping the rule changes nothing on
# screen and removes a failed request per page. Fixed in the built copy only —
# the sources keep the TODO, so uploading the real .woff2 stays a one-line job.
FONTFACE_RE = re.compile(
    r"@font-face\s*\{[^}]*LUMIOS_MARKER_WOFF2_URL[^}]*\}", re.IGNORECASE
)

# ── ROUTES ──────────────────────────────────────────────────────────────
# path, custom element tag, bundle, and the <head> harvested from live Wix.
# `bg` matches the page's own background so there is no white flash before
# the bundle boots — the harnesses each set this and it must not be lost.
ROUTES = [
    dict(
        path="/",
        tag="parallaxx-home",
        bundle="parallaxx-home.js",
        bg="#061938",
        title="Daniel Lawson, Reconnection Coach | Parallaxx Transformations",
        desc="Ask how you're doing and you say fine. Or busy. Same answer for years. "
             "Coaching for people who handle it all on their own.",
        og_title="Coaching for people who handle it all on their own.",
        og_desc="Ask how you're doing and you say fine. Or busy. Same answer for years.",
        og_img="img/og-home.jpg",
    ),
    dict(
        path="/men",
        tag="parallaxx-home-men",
        bundle="parallaxx-home-men.js",
        bg="#04122A",
        title="Coaching for Married Men Who Feel Distant | Parallaxx",
        desc="You handle everything at home and still feel unreachable. Coaching for men in "
             "long term relationships who stopped asking for anything. Find the pattern you are running.",
        og_title="You handled it all yourself. That's the distance.",
        og_desc="A husband who sorts everything. And a man she never feels. "
                "Find which of the five patterns you are running.",
        og_img="img/og-men.jpg",
    ),
    dict(
        path="/women",
        tag="parallaxx-home-women",
        bundle="parallaxx-home-women.js",
        bg="#04122A",
        title="Coaching for Professional Women | Parallaxx Transformations",
        desc="You've hit every target and you're still behind. Take the Priority Audit. "
             "Ninety seconds to find out your most important focus. Free results emailed for your reference.",
        og_title="You've hit every target. And you still feel behind.",
        og_desc="What is your most important focus? Priority Audit for an ordinary week. "
                "Ninety seconds. Free results emailed for your reference.",
        og_img="img/og-women.jpg",
    ),
    dict(
        path="/the-reconnected-man",
        tag="parallaxx-reconnected-man",
        bundle="parallaxx-reconnected-man.js",
        bg="#04122A",
        title="RECONNECTED MAN | Parallaxx Transformations",
        # The old text described a page that no longer exists. It priced the
        # membership at €59 when the page says €89, and sold "weekly group
        # containers" and "deep love, true intimacy", none of which are words
        # the page uses. Both lines below are the page's own: the promise band
        # and the offer for desc, the hero sub and the VSL line for og_desc.
        # WS35, 6 Dec 2026: the last line now points at the sample episode in
        # #listen. Was: "...facilitated by Daniel Lawson. The first session of
        # every month is free." (the free session is still in the FAQ schema).
        desc="Decide what you want, ask for it, and see what happens. Weekly online sessions "
             "for men with Daniel Lawson. Listen to a recent session before you join.",
        og_title="RECONNECTED MAN | Parallaxx Transformations",
        og_desc="For the men who take care of everyone else, and want more for themselves. Decide what you want, ask "
                "for it, and see what happens — among brothers who hold you to a higher "
                "standard.",
        og_img="img/og-reconnected-man-v2.png",
    ),
    dict(
        path="/the-reconnected-woman",
        tag="parallaxx-reconnected-woman",
        bundle="parallaxx-reconnected-woman.js",
        bg="#04122A",
        title="RECONNECTED WOMAN | Parallaxx Transformations",
        # "By application only" was the old offer. The page now leads with a
        # free open session on the first Tuesday of each month, and the
        # application is a short form behind it rather than the gate.
        # "A room of high-performing women" was mine, not the page's -- the
        # phrase appears nowhere on it. Both lines below are the page's own
        # words now: the promise from the promise band, the og line from the
        # hero sub.
        # WS35, 6 Dec 2026: the last line now points at the sample episode in
        # #listen. Was: "...without slowing down or doing less. A weekly online
        # circle held by Daniel Lawson. The first session of every month is free."
        desc="Figure out what you want, and ask for it in four weeks. Weekly online sessions "
             "for women with Daniel Lawson. Listen to a recent session before you join.",
        og_title="RECONNECTED WOMAN | Parallaxx Transformations",
        og_desc="You've competed with men. Led men. Carried men. The masculine is provided, and "
                "you don't have to, for a change. Work out what you want, and ask for it in "
                "four weeks.",
        og_img="img/og-reconnected-woman.png",
    ),
    dict(
        path="/priority-audit",
        tag="parallaxx-priority-audit",
        bundle="parallaxx-priority-audit.js",
        bg="#04122A",
        title="Free Priority Audit | Parallaxx Transformations",
        desc="Fifteen statements, ninety seconds. Find the one thing feeding everything else "
             "in an ordinary week. Free results emailed for your reference.",
        og_title="Free Priority Audit | Parallaxx Transformations",
        og_desc="Fifteen statements, ninety seconds. Free results emailed for your reference.",
        og_img="img/og-priority-audit.jpg",
    ),
    dict(
        path="/about-daniel-lawson",
        tag="parallaxx-about-page",
        bundle="parallaxx-about-page.js",
        bg="#04122A",
        title="Daniel Lawson | Reconnection Coach | Parallaxx",
        desc="Daniel Lawson coaches men and women who got really good at not needing "
             "anything. How he got there himself, what changed, and how he works now.",
        og_title="About Daniel Lawson | Parallaxx Transformations",
        og_desc="Daniel Lawson on the years he spent handling everything on his own, what changed, "
                "and how he coaches people who've done the same.",
        og_img="img/og-about.png",
    ),
    dict(
        path="/testimonials-daniel-lawson",
        tag="parallaxx-testimonials",
        bundle="parallaxx-testimonials.js",
        bg="#04122A",
        title="Reconnect You Testimonials | Client Stories | Daniel Lawson",
        desc="Written and filmed stories from Reconnect You clients across Europe, the US and "
             "Australia. Every word is theirs.",
        og_title="They all tried to do it on their own first.",
        og_desc="Written and filmed stories from Reconnect clients across Europe, the US and "
                "Australia. Every word is theirs.",
        og_img="img/og-testimonials-page.jpg",
    ),
    dict(
        path="/contact-daniel-lawson",
        tag="parallaxx-contact",
        bundle="parallaxx-contact.js",
        bg="#04122A",
        # THE ONLY ROUTE WHOSE METADATA IS NOT THE HARVESTED WIX COPY.
        # Wix served "Book Now - Contact Daniel Lawson" with a description
        # promising "Schedule a call today". There is no call to schedule on
        # this page and no form to submit; it hands over an address. Carrying
        # that description across intact would carry a lie across intact, and
        # a description that misdescribes the page costs more in click-through
        # than the rewrite costs in rankings. The URL is unchanged, so the
        # link equity is kept either way.
        title="Contact Daniel Lawson | Parallaxx Transformations",
        desc="Reach Daniel Lawson through your preferred channel -- email, Instagram, "
             "LinkedIn or YouTube. Tell him what you have in mind and start a "
             "conversation about it.",
        og_title="Contact Daniel Lawson",
        og_desc="Reach out through your preferred channel. Email, Instagram, LinkedIn "
                "or YouTube.",
        og_img="img/og-contact.jpg",
    ),
    dict(
        path="/privacy-policy",
        tag="parallaxx-privacy",
        bundle="parallaxx-privacy.js",
        bg="#04122A",
        # Wix served this page with an EMPTY meta description, so there is no
        # existing SEO to carry across and these words are written rather than
        # harvested. Both legal pages stay indexable on purpose: Meta and Google
        # fetch them during an ad account review, and a noindex on a privacy
        # policy is a flag rather than a tidy-up.
        title="Privacy Policy | Parallaxx Transformations",
        desc="How Parallaxx Transformations collects, uses and safeguards your "
             "information, and the rights you have over it. Written to the "
             "Australian Privacy Principles and the GDPR.",
        og_title="Privacy Policy | Parallaxx Transformations",
        og_desc="How we collect, use and safeguard your information, and the rights "
                "you have over it.",
        og_img="img/og-home.jpg",
    ),
    dict(
        path="/terms-of-use",
        tag="parallaxx-terms",
        bundle="parallaxx-terms.js",
        bg="#04122A",
        # Wix's title was truncated mid-word -- "Terms of Use | Parallaxx
        # Transforma" -- and the description was empty. Nothing worth keeping.
        title="Terms of Use | Parallaxx Transformations",
        desc="The terms that govern use of the Parallaxx Transformations website "
             "and services, and the law they are read under.",
        og_title="Terms of Use | Parallaxx Transformations",
        og_desc="The terms that govern use of the website and services.",
        og_img="img/og-home.jpg",
    ),
    dict(
        path="/daniel-lawson-speaking",
        tag="parallaxx-speaking",
        bundle="parallaxx-speaking.js",
        bg="#04122A",
        # The TITLE is the harvested Wix one and stays: it is accurate, and it
        # is the ranking signal on a URL that has one. The DESCRIPTION does not
        # survive. Wix's read "Collaborate with Daniel Lawson, a renowned
        # Personal Leadership Retreat Facilitator, to transform your life ...
        # Book now" -- it described an attendee's experience, on a page for
        # organisers, and pointed at a booking that no longer exists. A
        # description that misdescribes the page costs more in click-through
        # than a rewrite costs in rankings.
        # 23 Dec 2026: repositioned around the showreel. Live facilitator and
        # speaker for premium speaker events, not a retreat-only facilitator.
        # 24 Dec 2026: SEO for event host, MC and facilitator searches, with
        # Bali as his base. The site stays coaching-led; this page carries the
        # hosting terms, so 'MC' sits in the title and the description.
        title="Event Host, MC and Facilitator | Daniel Lawson, Bali",
        desc="Daniel Lawson is an event host, MC, facilitator and speaker "
             "based in Bali. He turns your audience into participants at "
             "conferences, offsites and retreats.",
        og_title="Turn your audience into participants.",
        og_desc="Daniel Lawson, live facilitator and speaker. Watch the showreel.",
        og_img="img/og-speaking-live.jpg",
    ),
    dict(
        path="/daniel-lawson-as-seen-in",
        tag="parallaxx-as-seen-in",
        bundle="parallaxx-as-seen-in.js",
        bg="#04122A",
        # Wix's title was truncated mid-word -- "AS SEEN IN | Parallaxx
        # Transforma" -- which is what a Wix page-settings field does when
        # nobody counts the characters. Its description is kept almost intact,
        # because it was accurate: this page really is podcast appearances.
        # "Peak Performance coach" is dropped from it, since that is the old
        # positioning and every other page on the site now says facilitator.
        title="As Seen In | Podcast Appearances | Daniel Lawson",
        desc="Eight podcast appearances by Daniel Lawson, every one of them linked. "
             "Mornings, how we spend time, and what hustle culture actually costs.",
        og_title="Other people's shows.",
        og_desc="Eight conversations Daniel Lawson has been a guest on. Every one of "
                "them linked, so you can check rather than take his word for it.",
        og_img="img/og-as-seen-in.jpg",
    ),
    dict(
        path="/your-identity-challenge",
        tag="parallaxx-identity",
        bundle="parallaxx-identity.js",
        bg="#04122A",
        # Built here rather than at /identity-2-0 because this is the URL the
        # footer already links and the one any old inbound link points at.
        # Nothing to redirect and nothing to repoint.
        title="Identity 2.0 Challenge | Free Challenge | Parallaxx",
        desc="A free challenge with Daniel Lawson. Short guided practices at your own "
             "pace, and action worksheets.",
        og_title="Identity 2.0 Challenge",
        og_desc="Because the version of you that got you here is not yet the one to "
                "lead you to your meaning-driven impact. A free challenge.",
        # [OPEN] Borrowing the home card. This page wants one of its own before
        # it is used in an ad or shared deliberately.
        og_img="img/og-home.jpg",
    ),
    dict(
        path="/the-archetype-quiz",
        tag="parallaxx-quiz",
        bundle="parallaxx-quiz.js",
        bg="#04122A",
        title="The Protection Archetype Quiz | Parallaxx Transformations",
        desc="Five patterns. Find which one you are running, and what it is costing the people "
             "closest to you.",
        og_title="Which of the five patterns are you running?",
        og_desc="The Protection Archetype Quiz. A few minutes. Free results emailed for your reference.",
        og_img="og-quiz.jpg",
    ),
    dict(
        path="/three-toxic-lies",
        tag="parallaxx-toxic-lies",
        bundle="parallaxx-toxic-lies.js",
        bg="#04122A",
        # The Wix page carried no meta description at all, so there is nothing
        # to carry across here and nothing lost by writing one. The title on
        # Wix was "Three Toxic Lies  | Parallaxx Transformations", with the
        # double space.
        title="Three Toxic Lies That Keep You Busy | Parallaxx",
        desc="Three lies that keep you busy, stressed and unfulfilled. A free short book "
             "by Daniel Lawson, about an hour to read, with three action steps to write "
             "your own answers into.",
        og_title="You probably believe at least one of these.",
        og_desc="Three Toxic Lies. What if the busyness was never about time?",
        og_img="img/og-toxic-lies.png",
    ),
    dict(
        path="/ptjournal",
        tag="parallaxx-progress-journal",
        bundle="parallaxx-progress-journal.js",
        bg="#04122A",
        # The harvested Wix metadata read "Accelerate Your Momentum Parallaxx
        # Progress Journal - your 90-day guide to becoming a 'serial winner'.
        # The worlds most valuable personal journal guaranteed!" Two things were
        # wrong with it: "worlds" had no apostrophe, and the guarantee claim was
        # attached to the wrong noun -- the guarantee on the page is that Daniel
        # coaches you through it himself if ninety days move nothing, which is a
        # promise he can keep, not a property of the book. The superlative
        # itself is Daniel's claim about his own product and it leads the page,
        # so it leads the metadata too.
        title="The World\u2019s Most Valuable Journal | Parallaxx Transformations",
        desc="The world\u2019s most valuable journal. One page a day for ninety days, built "
             "on eight daily rituals, with twelve focused intentions, goal pages and two "
             "video modules included. \u20ac24.99, shipped anywhere in the world.",
        og_title="The world\u2019s most valuable journal.",
        og_desc="The Parallaxx Progress Journal. One page a day, ninety days, and eight "
                "rituals reverse engineered out of the years things moved.",
        og_img="img/og-progress-journal.png",
    ),
    dict(
        path="/wheel-of-reconnect",
        tag="parallaxx-wheel-of-reconnect",
        bundle="parallaxx-wheel-of-reconnect.js",
        bg="#04122A",
        title="The Wheel of Reconnect | Parallaxx Transformations",
        desc="An interactive look at the areas of life that hold each other up — and the one "
             "that is carrying the rest.",
        og_title="The Wheel of Reconnect",
        og_desc="The areas of life that hold each other up, and the one carrying the rest.",
        og_img="img/og-home.jpg",
        noindex=False,
    ),
]

# ── LEGACY URL REDIRECTS ────────────────────────────────────────────────
# Every URL in the live Wix sitemap that has no home on the new site. Left to
# 404, these lose their Google rankings and break every old link in show notes,
# emails and social posts. A 301 keeps the link equity and the visitor.
REDIRECTS = {
    "/home": "/",
    "/about-daniel": "/about-daniel-lawson",
    "/what-is-your-archetype": "/the-archetype-quiz",
    "/archetype-quiz-form-follow": "/the-archetype-quiz",
    "/assesment-page": "/the-archetype-quiz",
    # The Teachable vault closed years ago and vault.* no longer resolves
    # (checked 22 Oct 2026), so old /vault links go home rather than to a dead host.
    "/vault": "/",
    # Offers and funnels that no longer have a page of their own.
    "/reconnect": "/",
    "/programs": "/",
    "/coaching-experiences": "/",
    "/digital-coaching-products": "/",
    "/limitless-potential": "/",
    "/application-form-limitless-potential": "/",
    "/elite-life-challenge": "/",
    "/copy-of-elite-life-challenge": "/",
    "/i-want-intimacy-and-challenge": "/",
    "/morning-mastery-club": "/",
    "/peakperformance-community": "/",
    "/reconnect-facebook-community": "/",
    "/members": "/",
    "/free-guide": "/",
    "/free-gift-tmg": "/",
    # /three-toxic-lies is a real page again as of 13 Sep -- see ROUTES above.
    # /free-ebook-three-toxic-lies was the digital edition's own page; it points
    # at the book rather than at home, because anyone arriving on it came
    # looking for this exact thing and the home page is a poor answer for them.
    "/free-ebook-three-toxic-lies": "/three-toxic-lies",
    "/personal-leadership-resources": "/",
    # Content pages.
    "/blog": "/insights",
    # /ptjournal is a real page again as of 13 Sep -- see ROUTES above. It was
    # parked at "/" only because the Wix page had not been rebuilt yet; the
    # journal never stopped selling, and the footer has linked here throughout.
    "/parallaxx-perspectives-podcast": "/reconnect-you-podcast-with-daniel-lawson",
    # /reconnect-you-podcast-with-daniel-lawson is a real page again as of
    # 30 Nov 2026 -- built by migration/podcast.py, not redirected.
    "/facilitating": "/daniel-lawson-speaking",
    # Contact is a real page again as of 24 Aug -- see ROUTES above. The old
    # form-and-redirect version is superseded by 'Parallaxx Contact v4.dc.html'.
    # Booking still has nowhere to go: point it at the calendar URL when there
    # is one, rather than at the contact page, or the two CTAs collapse into one.
    "/contact-form-start-today": "/contact-daniel-lawson",
    "/book-a-call-with-daniel-lawson": "/contact-daniel-lawson",
    # Legal is real again as of 24 Aug -- see ROUTES above.
    # Thank-you pages, which only ever had meaning mid-funnel.
    "/thankyou": "/",
    "/giveitallthankyou": "/",
    "/speaker-thankyou": "/",
    "/appreciation": "/",
    # Old Wix pages still linked from Facebook posts and groups, reported as
    # 404s by Search Console on 29 Nov 2026. Both forms are listed because the
    # links in the wild carry the trailing slash and Pages matches exactly.
    "/who-are-you-becoming-in-order-to-live-the-success-you-desire": "/your-identity-challenge",
    "/who-are-you-becoming-in-order-to-live-the-success-you-desire/": "/your-identity-challenge",
    "/who-are-you-": "/your-identity-challenge",
    "/who-are-you-/": "/your-identity-challenge",
    "/creating-an-adventure-lifestyle-business": "/about-daniel-lawson",
    "/creating-an-adventure-lifestyle-business/": "/about-daniel-lawson",
}

# The 15 Wix blog posts, all under /post/. Handled with one wildcard rather
# than fifteen entries.
# DEAD CONSTANT, left in place rather than deleted so a search for
# "/post/" finds this note. main() writes the /post/* splat itself, in
# Cloudflare _redirects syntax. Editing the dict below changes nothing.
WILDCARD_REDIRECTS = [{"source": "/post/:slug*", "destination": "/", "permanent": True}]

STATIC_FILES = [
    "support.js",
    "og-home-men.jpg",
    "og-priority-audit.jpg",
    "og-quiz.jpg",
]
STATIC_DIRS = ["covers", "audio", "media"]


# ── STRUCTURED DATA (JSON-LD) ───────────────────────────────────────────
# Google reported "URL has no enhancements" for every page: there was no
# structured data anywhere on the site, on Wix or here. This adds it.
#
# WHAT IS DELIBERATELY ABSENT
# No aggregateRating and no Review markup, despite the testimonials page being
# full of real client stories. Google requires ratings to be genuine, collected
# from real users, and visible on the page. There are no star ratings anywhere
# on this site to reflect, so inventing a rating value would be fabricated
# markup — a manual-action risk, not a clever shortcut. If star ratings are ever
# collected properly, that is the moment to add it.
#
# No `offers.price` either. The €89/month figure is on the Reconnected Man page
# in prose, but Daniel is raising prices incrementally, and a published price in
# structured data is a public commitment that is awkward to walk back. The offer
# is declared without a figure, which is valid and honest.
#
# No hasCredential. It drives no rich result; it only feeds entity
# understanding, which is speculative at this size.

ORG_ID = f"{ORIGIN}/#organization"
PERSON_ID = f"{ORIGIN}/#daniel"

SAME_AS = [
    "https://www.linkedin.com/in/daniel-reconnect-you",
    "https://www.instagram.com/daniel.lawson__",
    "https://www.facebook.com/Kiwi.Daniel",
    "https://www.youtube.com/@ReconnectYou1",
]

ORGANIZATION = {
    "@type": "Organization",
    "@id": ORG_ID,
    "name": "Parallaxx Transformations",
    "legalName": "Parallaxx Life Co Pty Ltd",
    "url": ORIGIN + "/",
    "logo": {"@type": "ImageObject", "url": f"{ORIGIN}/favicon.png"},
    "foundingDate": "2019",
    "address": {"@type": "PostalAddress", "addressCountry": "AU"},
    "founder": {"@id": PERSON_ID},
    "sameAs": SAME_AS,
}

PERSON = {
    "@type": "Person",
    "@id": PERSON_ID,
    "name": "Daniel Lawson",
    "jobTitle": "Reconnection Coach",
    "worksFor": {"@id": ORG_ID},
    "url": f"{ORIGIN}/about-daniel-lawson",
    "sameAs": SAME_AS,
}


# ── SAMPLE EPISODES (WS35, 6 Dec 2026) ─────────────────────────────────
# Each programme page has a public sample in #listen: a summary of one recent
# session, played from /audio/. The player is drawn by the bundle and the
# <audio> tag is stripped from the pre-render (PRERENDER_STRIP_TAGS), so a
# crawler that does not run JavaScript gets the player's title line and no
# file. This node names the recording, what it covers, its length and its URL.
# Markup only: nothing on the page changes.
#
# Summaries are written from the session itself (RM: RM-S13 transcript; RW: the
# summary's own Drive transcript, "Reconnected Woman Summary-.mp4"). No member
# names. To swap an episode: replace the file in audio/, then update its entry
# here (name, description, topics, duration, size, date) and rebuild.
SAMPLE_EPISODES = {
    "/the-reconnected-man": dict(
        file="audio/reconnected-man-summary.mp3",
        name="Why You Use Productivity to Hide: a summary of a recent "
             "Reconnected Man session",
        description="A summary of a recent Reconnected Man session with Daniel "
                    "Lawson. Why busy men hide in productivity, what it covers "
                    "up, making time for yourself, starting a new practice with "
                    "the smallest rep, and noticing where your attention goes. "
                    "Daniel shares the week he spent alone in his room, and the "
                    "conversations he started in the elevator.",
        topics=["Addiction to productivity", "Making time for yourself",
                "Building a habit with the smallest rep", "Where your attention goes",
                "Connection for men"],
        duration="PT18M10S",
        size="5.5 MB",
        uploaded="2026-12-04",
    ),
    "/the-reconnected-woman": dict(
        file="audio/reconnected-woman-summary.mp3",
        name="Putting Your Own Needs First: a summary of a recent "
             "Reconnected Woman session",
        description="A summary of a recent Reconnected Woman session with Daniel "
                    "Lawson. How high-achieving women lose touch with their own "
                    "needs by managing everyone else's, how busyness numbs what "
                    "you feel, what happens when there is nothing left to fix, "
                    "the loneliness of setting boundaries, and why "
                    "self-acknowledgement built on evidence works where "
                    "affirmations do not.",
        topics=["Emotional needs", "Caretaking and people-pleasing",
                "High-achieving women", "Busyness and emotional suppression",
                "Boundaries", "Self-acknowledgement"],
        duration="PT10M45S",
        size="5.2 MB",
        uploaded="2026-09-07",
    ),
}


def programme_id(path: str) -> str:
    return route_url(path) + "#programme"


def episode_entity(r: dict):
    """AudioObject for the page's public sample episode, or None."""
    ep = SAMPLE_EPISODES.get(r["path"])
    if not ep:
        return None
    if not (REPO / ep["file"]).exists():
        raise SystemExit("SAMPLE EPISODE: %s is missing for %s"
                         % (ep["file"], r["path"]))
    return {
        "@type": "AudioObject",
        "@id": route_url(r["path"]) + "#sample-episode",
        "name": ep["name"],
        "description": ep["description"],
        # The programme first, then the topics. Not isPartOf: that takes a
        # CreativeWork, and the programme is a Service.
        "about": [{"@id": programme_id(r["path"])}]
                 + [{"@type": "Thing", "name": t} for t in ep["topics"]],
        "duration": ep["duration"],
        "contentUrl": f"{ORIGIN}/{ep['file']}",
        "encodingFormat": "audio/mpeg",
        "contentSize": ep["size"],
        "inLanguage": "en",
        "isAccessibleForFree": True,
        "uploadDate": ep["uploaded"],
        "author": {"@id": PERSON_ID},
        "publisher": {"@id": ORG_ID},
        "isPartOf": {"@id": route_url(r["path"]) + "#webpage"},
    }


def page_entity(r: dict):
    """The page-specific node, if the page is more than a plain WebPage."""
    path = r["path"]
    if path in ("/the-reconnected-man", "/the-reconnected-woman"):
        return {
            "@type": "Service",
            "@id": programme_id(path),
            "name": r["og_title"].split("|")[0].strip(),
            "serviceType": "Group coaching programme",
            "provider": {"@id": ORG_ID},
            "description": r["desc"],
            "url": ORIGIN + path,
            # No price: see the note above.
            "offers": {"@type": "Offer", "availability": "https://schema.org/InStock"},
        }
    if path in ("/priority-audit", "/the-archetype-quiz", "/wheel-of-reconnect"):
        return {
            "@type": "WebApplication",
            "name": r["og_title"].split("|")[0].strip(),
            "applicationCategory": "LifestyleApplication",
            "operatingSystem": "Any",
            "url": ORIGIN + path,
            "description": r["desc"],
            "publisher": {"@id": ORG_ID},
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
        }
    if path == "/daniel-lawson-speaking":
        return {
            "@type": "Service",
            "name": "Event hosting, MC, facilitation and keynote speaking",
            "serviceType": ["Event host", "MC", "Panel moderator",
                            "Event facilitator", "Keynote speaker"],
            "provider": {"@id": ORG_ID},
            "description": r["desc"],
            "url": ORIGIN + path,
            "areaServed": [
                {"@type": "AdministrativeArea", "name": "Bali, Indonesia"},
                {"@type": "Place", "name": "Worldwide"},
            ],
        }
    return None


# ── THE SHOWREEL AS A VideoObject ───────────────────────────────────────
# Added 24 Dec 2026. The Speaking page carries the showreel behind a
# click-to-load cover, so crawlers see no player. This names the video for
# video search. Title and upload date are YouTube's own (oEmbed and the
# watch page, 24 Dec 2026): change them here if the video is retitled.
SHOWREEL = {
    "/daniel-lawson-speaking": dict(
        yt="lb1kSVjent8",
        name="Event Host, MC & Live Facilitator | Daniel Lawson Showreel",
        upload="2026-12-23",
        thumb="img/speaking-showreel-cover.jpg",
    ),
}


def video_entity(r: dict):
    v = SHOWREEL.get(r["path"])
    if not v:
        return None
    return {
        "@type": "VideoObject",
        "@id": route_url(r["path"]) + "#showreel",
        "name": v["name"],
        "description": r["desc"],
        "thumbnailUrl": f"{ORIGIN}/assets/{v['thumb']}",
        "uploadDate": v["upload"],
        "embedUrl": f"https://www.youtube-nocookie.com/embed/{v['yt']}",
        "contentUrl": f"https://www.youtube.com/watch?v={v['yt']}",
        "publisher": {"@id": ORG_ID},
        "actor": {"@id": PERSON_ID},
    }


def route_url(path: str) -> str:
    """The absolute URL the server actually serves for a route.

    Cloudflare Pages serves dist/<path>/index.html at "<path>/" and 301s the
    slashless form. So a canonical, og:url or sitemap <loc> written without the
    trailing slash points at a REDIRECT -- and Google, crawling "/men/", read
    canonical "/men", followed it, and landed back on "/men/". That round trip
    is what it reported as Redirect error on /men, /insights and
    /the-reconnected-man; the validation started 14 Sep failed on 5 Oct 2026.
    """
    p = path if path.startswith("/") else "/" + path
    if not p.endswith("/"):
        p += "/"
    return ORIGIN + p


# ── FAQPage FROM THE PAGE'S OWN FAQ ─────────────────────────────────────
# Added 7 Nov 2026. The Reconnected Man and Woman pages each carry a full
# Common Questions block, but only the articles emitted FAQPage schema. The
# questions and answers are lifted from the SAME pre-rendered markup crawlers
# read (`.faq` > <details><summary>Q</summary><div class="ans">A</div>), so the
# schema cannot drift from the visible copy -- edit the FAQ on the page and the
# schema follows on the next build. Google no longer shows FAQ rich results for
# most sites; the value is AI answer engines lifting question/answer pairs.
# The build FAILS if a route in FAQ_REQUIRED yields fewer than FAQ_MIN pairs,
# so a markup change can't silently drop the schema.
FAQ_REQUIRED = ("/the-reconnected-man", "/the-reconnected-woman")
FAQ_MIN = 5
_FAQ_ITEM = re.compile(
    r"<details\b[^>]*>\s*<summary\b[^>]*>(.*?)</summary>\s*"
    r"<div\s+class=\"ans\"[^>]*>(.*?)</div>\s*</details>", re.S | re.I)


def _plain(fragment: str) -> str:
    import html as _html
    # Inline tags vanish without a gap ("the <a>Audit</a>." stays "the Audit.");
    # anything else becomes a space so words never run together.
    text = re.sub(r"</?(a|em|strong|b|i|span)\b[^>]*>", "", fragment, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", _html.unescape(text)).strip()


def faq_entity(r: dict):
    """FAQPage node built from the route's own FAQ, or None."""
    markup = prerender_markup(r["bundle"])
    # Only <details> inside a .faq block count -- other pages use <details>
    # for things that are not questions (e.g. testimonials).
    blocks = re.findall(r'<div\s+class="faq"[^>]*>(.*?)(?=<div\s+class="faq"|</section>)',
                        markup, re.S | re.I)
    pairs = []
    for block in blocks:
        for q, a in _FAQ_ITEM.findall(block):
            q, a = _plain(q), _plain(a)
            if q and a:
                pairs.append((q, a))
    if r["path"] in FAQ_REQUIRED and len(pairs) < FAQ_MIN:
        raise SystemExit("FAQ SCHEMA: %s yielded %d question(s), expected at "
                         "least %d. Did the FAQ markup change?"
                         % (r["path"], len(pairs), FAQ_MIN))
    if not pairs:
        return None
    return {
        "@type": "FAQPage",
        "@id": route_url(r["path"]) + "#faq",
        "isPartOf": {"@id": route_url(r["path"]) + "#webpage"},
        "mainEntity": [{
            "@type": "Question", "name": q,
            "acceptedAnswer": {"@type": "Answer", "text": a},
        } for q, a in pairs],
    }


def jsonld(r: dict) -> str:
    canonical = route_url(r["path"])
    page_type = "WebPage"
    if r["path"] == "/":
        page_type = "WebPage"
    elif r["path"] == "/about-daniel-lawson":
        page_type = "AboutPage"
    elif r["path"] == "/contact-daniel-lawson":
        page_type = "ContactPage"

    graph = [ORGANIZATION, PERSON, {
        "@type": page_type,
        "@id": canonical + "#webpage",
        "url": canonical,
        "name": r["title"],
        "description": r["desc"],
        "isPartOf": {"@id": ORG_ID},
        "about": {"@id": PERSON_ID} if r["path"] == "/about-daniel-lawson" else {"@id": ORG_ID},
        "primaryImageOfPage": {"@type": "ImageObject", "url": f"{ORIGIN}/assets/{r['og_img']}"}
        if not r["og_img"].startswith("http") else None,
    }]
    graph[-1] = {k: v for k, v in graph[-1].items() if v is not None}

    episode = episode_entity(r)
    if episode:
        # The page is about the programme, by Daniel, and carries the sample.
        graph[-1]["about"] = {"@id": programme_id(r["path"])}
        graph[-1]["author"] = {"@id": PERSON_ID}
        graph[-1]["publisher"] = {"@id": ORG_ID}
        graph[-1]["associatedMedia"] = {"@id": episode["@id"]}

    extra = page_entity(r)
    if extra:
        graph.append(extra)
    video = video_entity(r)
    if video:
        graph[2]["video"] = {"@id": video["@id"]}
        graph.append(video)
    if episode:
        graph.append(episode)

    faq = faq_entity(r)
    if faq:
        graph.append(faq)

    payload = {"@context": "https://schema.org", "@graph": graph}
    return ('<script type="application/ld+json">'
            + json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
            + "</script>")


# ── SERVER-RENDERED COPY, FOR CRAWLERS THAT DO NOT RUN JAVASCRIPT ──────
# Added 14 Sep 2026. Measured first: fetching any route without executing JS
# returned ~7KB of head and ZERO words of the page's own copy, and no <h1>.
# Googlebot renders JS but on a deferred queue, which is the likeliest reason
# 16 pages sat in "crawled/discovered - currently not indexed". AI search
# crawlers (OAI-SearchBot, PerplexityBot, Claude-SearchBot, Applebot) generally
# do not execute JS at all, so to them the entire site was four lines of
# metadata.
#
# Every bundle is `var CSS = ...` followed by `var HTML = ...` as template
# literals, so the markup can be lifted at build time and emitted inside the
# custom-element tag. It CANNOT drift from what the page renders, because it is
# extracted from the very bundle the page then loads.
#
# WHY THIS IS SAFE IN BOTH MOUNT STYLES -- checked against all 20 bundles:
#   shadow DOM (13, via attachShadow + appendChild): a shadow root suppresses
#     rendering of the host's light-DOM children entirely. Crawlers read them,
#     visitors never see them.
#   light DOM (the Reconnected Man and Woman, and the two held-back pages):
#     connectedCallback does `this.innerHTML = HTML`, which REPLACES children.
#     The pre-rendered copy is wiped the moment the bundle boots. It is wrapped
#     in [hidden] so there is no flash of unstyled text in the gap.
PRERENDER_STRIP_TAGS = ("script", "style", "noscript", "iframe", "svg",
                        "canvas", "video", "audio", "picture", "template")

# Media is deliberately dropped rather than carried across. A browser will
# fetch an <img> even when it is not rendered, so leaving them in would make
# every visitor download every image twice -- paying a real performance cost to
# feed a copy that only non-rendering crawlers ever read. Those crawlers do not
# want the pictures anyway, and Googlebot still sees them in the rendered page.
PRERENDER_VOID_TAGS = ("img", "source", "track", "embed", "object")

PRERENDER_MIN_WORDS = 20

# The pre-render is lifted from the bundle in the REPO, which still carries the
# original Wix CDN URLs -- the rewrite to /assets/ happens on the copy written
# into dist/. Without running that same rewrite here, the pre-rendered markup
# ships URLs the rest of the build has already migrated away from. It did
# exactly that on 14 Sep 2026: six /men video URLs survived in data-clip
# attributes, which the <video> strip never touches because they sit on a div.
# Set in main() once the map is loaded.
ASSET_MAP = []


def extract_bundle_html(bundle: str) -> str:
    """Lift the HTML template literal out of a bundle. None if not found."""
    src = (REPO / bundle).read_text(encoding="utf-8", errors="replace")
    m = re.search(r"var\s+HTML\s*=\s*`", src)
    if not m:
        return None
    i, out = m.end(), []
    while i < len(src):
        c = src[i]
        if c == "\\":                  # keep escapes intact, skip the pair
            out.append(src[i:i + 2])
            i += 2
            continue
        if c == "`":
            raw = "".join(out)
            # unescape what the template literal escaped
            return raw.replace("\\`", "`").replace("\\$", "$").replace("\\\\", "\\")
        out.append(c)
        i += 1
    return None


# Nav and footer are the same markup on every route that uses them, so they
# are pre-rendered once and cached.
_CHROME_CACHE = {}

CHROME_PLACEHOLDERS = (
    ("parallaxx-nav", "parallaxx-nav.js"),
    ("parallaxx-footer", "parallaxx-footer.js"),
)


def prerender_markup(bundle: str, min_words: int = PRERENDER_MIN_WORDS) -> str:
    """A bundle's copy as plain markup, rewritten exactly as the shipped bundle
    is. Used for route bundles and for the nav/footer fragments alike."""
    html = extract_bundle_html(bundle)
    if html is None:
        raise SystemExit("PRERENDER: no HTML template found in %s" % bundle)

    # THE PRE-RENDER MUST RUN THE SAME REWRITES AS THE BUNDLE, IN THE SAME
    # ORDER. It is lifted from the bundle in the REPO, which is the state
    # before any of main()'s transforms; only the copy written into dist/ gets
    # them. Skip them and crawlers read a different site from the one visitors
    # get. Found twice: Wix CDN URLs on 14 Sep, and on 3 Oct a pre-render whose
    # nav had NO link to /insights at all, still pointed at the dead /blog, and
    # carried ~38 absolute self-links per page. The human nav was correct the
    # whole time, so nothing looked broken in a browser -- only the copy
    # crawlers read was wrong. That is the worst shape an SEO bug can take.
    html, _ = add_insights_nav(html)
    html, _ = add_speaking_nav(html)
    html, _, _, _ = detach(html)
    html, _ = relink_blog(html)

    for tag in PRERENDER_STRIP_TAGS:
        html = re.sub(r"<%s\b[^>]*>.*?</%s\s*>" % (tag, tag), "", html,
                      flags=re.S | re.I)
        html = re.sub(r"<%s\b[^>]*/?>" % tag, "", html, flags=re.I)
    for tag in PRERENDER_VOID_TAGS:
        html = re.sub(r"<%s\b[^>]*/?>" % tag, "", html, flags=re.I)
    html = re.sub(r"<!--.*?-->", "", html, flags=re.S)
    html = re.sub(r"\n{3,}", "\n\n", html).strip()

    # Guards. A silently empty pre-render is worse than none: it would look
    # like the job was done while the page stayed invisible.
    words = len(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip().split())
    if words < min_words:
        raise SystemExit("PRERENDER: %s yielded only %d words" % (bundle, words))
    if re.search(r"<script\b|<style\b", html, re.I):
        raise SystemExit("PRERENDER: %s still carries script/style" % bundle)
    if "${" in html:
        raise SystemExit("PRERENDER: %s carries an un-evaluated ${} expression"
                         % bundle)

    html, _ = localise(html, ASSET_MAP)
    if ASSET_MAP and re.search(r"(static|video)\.wixstatic\.com", html):
        stale = sorted(set(re.findall(
            r"https://(?:static|video)\.wixstatic\.com/[^\"')\s]+", html)))
        raise SystemExit(
            "PRERENDER: %s would ship %d Wix CDN URL(s) the bundle no longer "
            "uses. Add them to asset-map.json.\n  %s"
            % (bundle, len(stale), "\n  ".join(stale[:6])))
    if ORIGIN in html:
        raise SystemExit(
            "PRERENDER: %s would ship %d absolute %s link(s) -- detach() did "
            "not run over the pre-render." % (bundle, html.count(ORIGIN), ORIGIN))
    if BLOG_LINK in html or '"/blog"' in html:
        raise SystemExit(
            "PRERENDER: %s still links to /blog -- relink_blog() did not run "
            "over the pre-render." % bundle)
    return html


def chrome_markup(bundle: str) -> str:
    """Nav is ~20 words and footer ~70. They are chrome, not copy, so the route
    word floor does not apply to them."""
    if bundle not in _CHROME_CACHE:
        _CHROME_CACHE[bundle] = prerender_markup(bundle, min_words=5)
    return _CHROME_CACHE[bundle]


def prerender(r: dict) -> str:
    """The route's copy as plain markup, for crawlers only."""
    html = prerender_markup(r["bundle"])

    # FILL THE CHROME PLACEHOLDERS. The Reconnected Man and Woman pages carry
    # <parallaxx-nav></parallaxx-nav> and <parallaxx-footer></parallaxx-footer>
    # and load those two bundles at runtime, so a VISITOR gets the full nav and
    # footer. The pre-render only ever contained the route's own bundle, so a
    # CRAWLER got those pages with no site navigation at all -- including
    # /the-reconnected-woman, the most visited page on the site. Filling the
    # placeholders makes the crawler's copy match the visitor's.
    #
    # Routes with no placeholder are left alone ON PURPOSE. The archetype quiz,
    # wheel-of-reconnect and identity pages carry no nav or footer for anyone,
    # so injecting one would make the crawler's copy differ from the visitor's
    # in the other direction. Match the page; do not improve on it.
    for tag, bundle in CHROME_PLACEHOLDERS:
        pattern = re.compile(r"<%s\b[^>]*>\s*</%s\s*>" % (tag, tag), re.I)
        if not pattern.search(html):
            continue
        if not (REPO / bundle).exists():
            raise SystemExit("PRERENDER: %s has a <%s> placeholder but %s is "
                             "missing." % (r["bundle"], tag, bundle))
        markup = chrome_markup(bundle)
        html = pattern.sub(lambda m: markup, html)

    shadow = "attachShadow" in (REPO / r["bundle"]).read_text(
        encoding="utf-8", errors="replace")
    if shadow:
        # Never rendered by the browser; no wrapper needed.
        return "\n" + html + "\n"
    # Light DOM: hidden until connectedCallback replaces it.
    return '\n<div data-prerender hidden>\n' + html + '\n</div>\n'


def head_html(r: dict) -> str:
    canonical = route_url(r["path"])
    # Resolve the share image against what actually shipped. Localised assets
    # land under /assets/, but a few OG images are repo-root files copied to the
    # root of dist — so a single hardcoded prefix gets one of the two wrong.
    # Getting it wrong is invisible on the site and only shows up as a blank
    # thumbnail when someone shares the link, which is the worst place to find
    # out. Warn loudly rather than emit a URL that 404s.
    og_img = r["og_img"]
    if og_img.startswith("http"):
        og_abs = og_img
    elif (DIST / "assets" / og_img).exists():
        og_abs = f"{ORIGIN}/assets/{og_img}"
    elif (DIST / og_img).exists():
        og_abs = f"{ORIGIN}/{og_img}"
    else:
        og_abs = f"{ORIGIN}/{og_img}"
        print(f"WARNING: og:image for {r['path']} not found in dist — {og_img}")
    robots = "noindex,nofollow" if r.get("noindex") else "index,follow,max-image-preview:large"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{r['title']}</title>
<meta name="description" content="{r['desc']}">
<link rel="canonical" href="{canonical}">
<meta name="robots" content="{robots}">

<meta property="og:type" content="website">
<meta property="og:site_name" content="Parallaxx Transformations">
<meta property="og:url" content="{canonical}">
<meta property="og:title" content="{r['og_title']}">
<meta property="og:description" content="{r['og_desc']}">
<meta property="og:image" content="{og_abs}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">

<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{r['og_title']}">
<meta name="twitter:description" content="{r['og_desc']}">
<meta name="twitter:image" content="{og_abs}">

<link rel="icon" href="/favicon.png">
<link rel="apple-touch-icon" href="/favicon.png">
<meta name="theme-color" content="{r['bg']}">

{jsonld(r)}

<style>html,body{{margin:0;padding:0;background:{r['bg']}}} {r['tag']}{{display:block}}</style>
{analytics_head()}
</head>
<body>
<{r['tag']}>{prerender(r)}</{r['tag']}>
<script src="/{r['bundle']}?v={bundle_stamp(r['bundle'])}"></script>
{analytics_body()}
</body>
</html>
"""


# ── CACHE BUSTING, BECAUSE THE HEADER IS NOT OURS TO SET ────────────────
# The bundle IS the body of every route, so a cached copy is a stale page.
# _headers asks for max-age=0 on each bundle and something above Cloudflare
# Pages overrides it to 14400: everything _headers does not mention comes
# back max-age=0, /assets/* keeps the immutable rule this file sets, and only
# the JavaScript is rewritten -- so the file is being applied and the override
# is happening above it, where this repo cannot reach.
#
# A content hash in the query sidesteps the argument. Change the bundle and
# the URL changes, so every browser fetches it whatever TTL it was given.
# Leave it unchanged and the URL is stable, so it stays cached and costs
# nothing -- which is better than max-age=0, not a workaround for it.
def bundle_stamp(name: str) -> str:
    import hashlib
    f = REPO / name
    if not f.exists():
        return "0"
    return hashlib.sha256(f.read_bytes()).hexdigest()[:8]


# ── THE PLACEHOLDER GUARD ───────────────────────────────────────────────
# Added 25 Aug, after /daniel-lawson-speaking went live carrying four dashed
# boxes that printed their own photo briefs, addressed to Daniel in the second
# person, on the public site.
#
# The guard for that already existed -- build-speaking-bundle.py --ship, which
# refuses while any slot is empty. It never fired, because it is opt-in and
# nobody runs it. THE ONLY SCRIPT GUARANTEED TO RUN BEFORE A DEPLOY IS THIS
# ONE: Cloudflare Pages calls it on every push. So the check belongs here, not
# beside the thing it is checking.
#
# The lesson generalises past this page. A guard that sits outside the deploy
# path is documentation, not a guard.
# NOT 'LUMIOS_MARKER_WOFF2_URL'. That string is in every bundle on purpose --
# the sources keep the TODO and FONTFACE_RE strips the rule a few lines below,
# so it never reaches a browser. Listing it here failed every build on the
# first attempt, which is a fair reminder that a guard broad enough to catch
# everything catches the things it should not.
#
# Only markers that would RENDER go here.
PLACEHOLDER_MARKERS = (
    "IMAGE_SLOT_",        # an unfilled slot token that survived a build
    'class="sp-slot"',    # a rendered slot box, which is what actually shipped
    'class="ph"',         # the dashed photo-brief box used while a page is
                          # being designed. Same shape of mistake as sp-slot:
                          # it renders a coral box printing a brief addressed
                          # to Daniel. Added 8 Sep with the v10 Reconnected
                          # Woman port, which carried six of them.
    'class="note"',       # the build-time annotation layer on the v10 source.
                          # Hidden by CSS, which is exactly why it would ship
                          # unnoticed if that CSS ever changed.
    "[CLIENT]",           # a note to Daniel, in visible copy. The Speaking
                          # page shipped one under its audience photograph
                          # reading 'Name the event and the year here'.
)


def check_placeholders(name: str, text: str) -> list:
    """Return the placeholder markers found in a bundle's RENDERED markup.

    Scoped to the HTML template rather than the whole file on purpose. Every
    bundle is `var CSS = \`...\`` followed by `var HTML = \`...\``, and the
    CSS carries long authoring comments -- including, on the Speaking page,
    a comment explaining the slot mechanism and naming the token. Checking the
    whole file flagged that comment and failed the build over a sentence
    nobody can see.

    A guard should fire on what a visitor would read. Anything outside the
    HTML template is not that. Where the template cannot be located -- the
    Reconnected Woman ships into the light DOM and is shaped differently --
    it falls back to the whole file, which is the safe direction to fail.
    """
    start = text.find("var HTML = `")
    if start != -1:
        end = text.find("`;", start)
        if end != -1:
            text = text[start:end]
    # HTML comments are stripped before the check. '[CLIENT]' appears inside
    # <!-- --> in the nav and footer markup as a note to whoever maintains
    # them, and those are invisible to a visitor -- it is the same string in
    # visible copy that is the defect.
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    return [m for m in PLACEHOLDER_MARKERS if m in text]


# ── THE UNMAPPED-WIX WARNING ────────────────────────────────────────────
# localise() only rewrites URLs it finds in asset-map.json. Anything a newer
# page introduces is left pointing at Wix and keeps working perfectly right up
# until the subscription lapses, at which point the image or video vanishes
# and nothing in the build ever said a word about it.
#
# That is how the Identity 2.0 page arrived: a 1080p VSL and its poster, both
# served from Wix, neither in the map, on a page that had never been through
# this script. A warning rather than an error, because it is currently true of
# a page we want to ship -- but a loud one, listed by file, so it cannot sit
# unnoticed the way it did.
WIX_HOST_RE = re.compile(r"https://(?:static|video)\.wixstatic\.com/[^\"'\s)]+")


def unmapped_wix(text: str) -> list:
    """Wix URLs still in a bundle after localisation. Each one dies with the
    subscription."""
    return sorted(set(WIX_HOST_RE.findall(text)))


# ── THE FOOTER'S BLOG LINK ─────────────────────────────────────────────
# The footer carries `<a href="/blog">Blog</a>` and the footer markup is
# duplicated into TWELVE bundles, so this cannot be fixed in one .dc.html
# without rebuilding all twelve. It is a text rewrite at build time instead,
# in the same spirit as detach() and localise().
#
# It matters more than it looks. /blog 301s to / (see REDIRECTS), so until
# 16 Sep 2026 every page on the site carried a footer link that dumped the
# visitor on the home page. And the footer's own comment notes that Blog is
# one of seven pages linked from nowhere else at all.
#
# The redirect now points at /insights too, so any external link to /blog
# lands somewhere real rather than on the front door.
BLOG_LINK = '<a href="/blog">Blog</a>'
INSIGHTS_LINK = '<a href="/insights">Insights</a>'


# PODCAST LINKS (30 Nov 2026). Reconnect You has its own page now
# (migration/podcast.py). The footer copy baked into every bundle linked the
# podcast straight to YouTube, and listed a "Perspectives Podcast" whose page
# never came back (its old address 301'd home). Same build-time rewrite as the
# Blog link above: the footer item points at the new page, the dead
# Perspectives item comes out, and any other link to the old Perspectives
# address (the home page's "The podcast") goes to the new page.
PODCAST_PATH = "/reconnect-you-podcast-with-daniel-lawson/"
PODCAST_FOOTER_YT = ('<a class="ext" href="https://www.youtube.com/@ReconnectYou1/featured" target="_blank" '
                     'rel="noopener">Reconnect You Podcast<span class="mk" aria-hidden="true">&#8599;</span></a>')
PERSPECTIVES_ITEM_RE = re.compile(
    r'\n?[ \t]*<a href="(?:https://www\.parallaxxtransformations\.com)?/parallaxx-perspectives-podcast/?">'
    r'Perspectives Podcast</a>')
PERSPECTIVES_HREF_RE = re.compile(
    r'href="(?:https://www\.parallaxxtransformations\.com)?/parallaxx-perspectives-podcast/?"')


def relink_blog(text: str) -> tuple:
    n = text.count(BLOG_LINK)
    text = text.replace(BLOG_LINK, INSIGHTS_LINK)
    text = text.replace(PODCAST_FOOTER_YT, '<a href="' + PODCAST_PATH + '">Reconnect You Podcast</a>')
    text = PERSPECTIVES_ITEM_RE.sub("", text)
    text = PERSPECTIVES_HREF_RE.sub('href="' + PODCAST_PATH + '"', text)
    return text, n


# The nav has the same shape of problem as the footer above, for the same
# reason: PtNav v3.dc.html is the source, but its markup is ALSO duplicated
# into twelve page bundles, each built from its own .dc.html. Editing the nav
# in one place therefore reaches only the pages that load parallaxx-nav.js --
# /insights, and the man and woman pages, which pull the bundle in at runtime.
# Every other page carries its own baked copy and would keep the old nav.
#
# Adding the item to twelve design files and rebuilding twelve bundles would
# work once and drift on the next nav change, so this follows the footer's
# precedent instead: one rewrite here, applied to every bundle at build time.
NAV_TESTIMONIALS = (
    '      <div class="pt-item" data-nav="testimonials">\n'
    '        <a class="pt-link" href="' + ORIGIN + '/testimonials-daniel-lawson">Testimonials</a>\n'
    '      </div>\n'
)
NAV_INSIGHTS = (
    '\n      <div class="pt-item" data-nav="insights">\n'
    '        <a class="pt-link" href="' + ORIGIN + '/insights">Insights</a>\n'
    '      </div>\n'
)


# Speaking joined the header on 24 Dec 2026 (Daniel), before About. Same method
# as Insights: one rewrite here reaches every bundle that bakes its own nav.
# The second replacement makes the speaking page underline Speaking, where the
# baked copies still send it to About.
NAV_ABOUT = (
    '      <div class="pt-item" data-nav="about">\n'
    '        <a class="pt-link" href="' + ORIGIN + '/about-daniel-lawson">About</a>\n'
    '      </div>\n'
)
NAV_SPEAKING = (
    '      <div class="pt-item" data-nav="speaking">\n'
    '        <a class="pt-link" href="' + ORIGIN + '/daniel-lawson-speaking">Speaking</a>\n'
    '      </div>\n\n'
)
NAV_SPEAKING_PATH = re.compile(
    r"(\(daniel-lawson-speaking\|facilitating\)\\b/,\s*)'about'")


def add_speaking_nav(text: str) -> tuple:
    """Put Speaking in the primary nav, before About. Idempotent."""
    if 'data-nav="speaking"' in text or NAV_ABOUT not in text:
        return text, 0
    text = text.replace(NAV_ABOUT, NAV_SPEAKING + NAV_ABOUT)
    return NAV_SPEAKING_PATH.sub(r"\1'speaking'", text), 1


def add_insights_nav(text: str) -> tuple:
    """Put Insights in the primary nav, after Testimonials. Idempotent, so the
    bundle built straight from PtNav v3 -- which already has it -- is left
    alone rather than given a second copy."""
    if 'data-nav="insights"' in text or NAV_TESTIMONIALS not in text:
        return text, 0
    return text.replace(NAV_TESTIMONIALS, NAV_TESTIMONIALS + NAV_INSIGHTS), 1


def detach(text: str) -> tuple:
    """Cut every tie to the hosts we are leaving: Wix for the domain, GitHub
    Pages for the chrome. Returns the text plus the counts, so the build says
    out loud how many ties it cut rather than claiming success silently."""
    n_wix = text.count(ORIGIN)
    text = text.replace(ORIGIN + "/", "/").replace(ORIGIN, "/")
    n_gh = text.count(GH_PAGES)
    text = text.replace(GH_PAGES, "/")
    text, n_font = FONTFACE_RE.subn("", text)
    return text, n_wix, n_gh, n_font


# ── SITEMAP lastmod ─────────────────────────────────────────────────────
# Google leans on <lastmod> to decide what is worth recrawling. Articles have
# carried one since 16 Sep; the sixteen ROUTE pages shipped with changefreq
# only. So a route could change materially -- as every single one did on
# 3 Oct 2026, when the pre-render was rewritten -- and the sitemap would still
# tell Google nothing had happened.
#
# THE DATE COMES FROM GIT, NOT THE FILESYSTEM. `git clone` resets mtimes, so an
# mtime-derived date reads "today" for all 33 URLs on every deploy -- exactly
# the always-fresh signal Google learns to ignore, which is worse than having
# no lastmod at all.
#
# A route's served HTML depends on two things, so its date is the later of:
#   - its bundle, which is the body, and
#   - migration/build-site.py, which owns the <head> and the pre-render.
#
# If git cannot answer -- not installed, or a shallow clone where every file
# reports the same commit -- lastmod is OMITTED rather than guessed.
_GIT_DATE_CACHE = {}
_GIT_USABLE = None


def git_available() -> bool:
    global _GIT_USABLE
    if _GIT_USABLE is None:
        try:
            r = subprocess.run(["git", "rev-parse", "--is-shallow-repository"],
                               cwd=str(REPO), capture_output=True,
                               text=True, timeout=10)
            _GIT_USABLE = (r.returncode == 0 and r.stdout.strip() == "false")
        except Exception:
            _GIT_USABLE = False
        if not _GIT_USABLE:
            print("sitemap  git unavailable or shallow clone -- route lastmod omitted")
    return _GIT_USABLE


def git_date(rel: str):
    """Last commit date of a tracked file, YYYY-MM-DD, or None."""
    if not git_available():
        return None
    if rel not in _GIT_DATE_CACHE:
        try:
            r = subprocess.run(["git", "log", "-1", "--format=%cs", "--", rel],
                               cwd=str(REPO), capture_output=True,
                               text=True, timeout=10)
            _GIT_DATE_CACHE[rel] = r.stdout.strip() or None
        except Exception:
            _GIT_DATE_CACHE[rel] = None
    return _GIT_DATE_CACHE[rel]


def route_lastmod(r: dict):
    dates = [d for d in (git_date(r["bundle"]),
                         git_date("migration/build-site.py")) if d]
    return max(dates) if dates else None


def localise(text: str, asset_map: list) -> tuple:
    """Point Wix CDN URLs at our own copies. Longest URL first, so a transform
    variant is never clipped by the bare media URL that is its own prefix."""
    hits = 0
    for row in sorted(asset_map, key=lambda r: -len(r["url"])):
        if row["url"] in text:
            hits += text.count(row["url"])
            text = text.replace(row["url"], "/assets/" + row["file"])
    return text, hits


# ── INTERNAL LINKS: ONE HOP ─────────────────────────────────────────────
# Pages serves every page at /path/ and 301s /path to it. The bundles, chrome
# and articles all link to the slashless form, so every internal click and
# every link Googlebot follows costs a redirect first. This pass runs over the
# finished dist/ and points each internal link straight at its final URL:
#   - a link to a page that exists gets the trailing slash;
#   - a link to a legacy URL in REDIRECTS goes to where that redirect ends up.
# It decides "a page exists" by looking in dist/, not by a list, so a page
# added later is covered without touching this. Fragments and queries are kept.
INTERNAL_LINK = re.compile(
    r"""((?:href=|[A-Za-z]Url:\s*)(['"]))(/[^'"#?\s]*)([#?][^'"]*)?\2""")


def final_path(path: str):
    """Where an internal path actually lands, or None to leave it alone."""
    if path == "/" or path.endswith("/"):
        return None
    dest = REDIRECTS.get(path)
    if dest is not None:
        if not dest.startswith("/"):
            return dest                      # off-site: send it straight there
        path = dest
        if path == "/":
            return "/"
    if (DIST / path.strip("/") / "index.html").exists():
        return path + "/"
    return None


def slash_internal_links() -> tuple:
    changed = 0
    left = set()
    files = list(DIST.glob("*.js")) + list(DIST.rglob("*.html"))
    for f in files:
        text = f.read_text(encoding="utf-8")

        def fix(m):
            nonlocal changed
            new = final_path(m.group(3))
            if new is None:
                return m.group(0)
            changed += 1
            return f"{m.group(1)}{new}{m.group(4) or ''}{m.group(2)}"

        out = INTERNAL_LINK.sub(fix, text)
        if out != text:
            f.write_text(out, encoding="utf-8")
        for m in INTERNAL_LINK.finditer(out):
            if final_path(m.group(3)) is not None:
                left.add(m.group(3))
    return changed, sorted(left)


def main() -> int:
    local = "--local" in sys.argv

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()

    asset_map = []
    if local:
        mp = HERE / "asset-map.json"
        src = HERE / "wix-assets"
        if not mp.exists():
            print("ERROR: --local needs asset-map.json beside this script, in migration/.")
            return 1
        if not src.exists():
            print("ERROR: --local needs migration/wix-assets/ — run download-wix-assets.sh first.")
            return 1
        asset_map = json.loads(mp.read_text())
        globals()["ASSET_MAP"] = asset_map
        # Note: r["url"] is what the bundles reference and r.get("src") is where
        # the bytes came from. Only "url" is ever matched against bundle text —
        # rewriting that to a different resolution silently un-links four videos.
        missing = [r["file"] for r in asset_map if not (src / r["file"]).exists()]
        if missing:
            print(f"ERROR: {len(missing)} assets missing from wix-assets/, first few:")
            for m in missing[:8]:
                print("  " + m)
            print("Re-run download-wix-assets.sh — it skips what it already has.")
            return 1
        shutil.copytree(src, DIST / "assets")
        print(f"assets   copied {len(asset_map)} files into dist/assets/")

    # Bundles: cut the host ties, optionally localise assets.
    total_links = total_gh = total_font = total_assets = total_blog = 0
    total_nav = 0
    total_spk = 0
    still_on_wix = []
    bundles = [r["bundle"] for r in ROUTES] + ["parallaxx-nav.js", "parallaxx-footer.js"]
    for name in dict.fromkeys(bundles):
        b = REPO / name
        if not b.exists():
            if name in ("parallaxx-nav.js", "parallaxx-footer.js"):
                continue
            print(f"ERROR: missing bundle {name}")
            return 1
        raw = b.read_text(encoding="utf-8")
        # Check BEFORE detach(), which strips the font-face placeholder and
        # would hide one of the three markers from us.
        found = check_placeholders(name, raw)
        if found:
            print(f"ERROR: {name} still contains placeholder content: "
                  f"{', '.join(found)}")
            print("       A page with a visible placeholder on it must not")
            print("       deploy. Fill it, or drop the route from ROUTES.")
            return 1
        raw, n_nav = add_insights_nav(raw)
        total_nav += n_nav
        raw, n_spk = add_speaking_nav(raw)
        total_spk += n_spk
        text, n_wix, n_gh, n_font = detach(raw)
        text, n_blog = relink_blog(text)
        total_blog += n_blog
        total_links += n_wix
        total_gh += n_gh
        total_font += n_font
        if local:
            text, n = localise(text, asset_map)
            total_assets += n
            left = unmapped_wix(text)
            if left:
                still_on_wix.append((name, left))
        (DIST / name).write_text(text, encoding="utf-8")

    # A guard, not a nicety: if a footer rebuild changes this markup the link
    # silently reverts to /blog on every page and nothing else notices.
    if total_blog == 0:
        print("ERROR: no bundle contained the footer's Blog link. The markup "
              "has changed, so the /insights link is NOT on the site. Update "
              "BLOG_LINK in this file to match the new markup.")
        return 1
    print(f"insights {total_blog} footer Blog links repointed at /insights")

    # Same guard as above, for the same reason: if the nav markup shifts, the
    # Insights tab silently vanishes from every page that bakes its own nav,
    # and only /insights keeps it. Better to fail the build than ship that.
    if total_nav == 0:
        print("ERROR: no bundle took the Insights nav item. The nav markup "
              "has changed, so Insights is NOT in the nav on the pages that "
              "carry their own copy. Update NAV_TESTIMONIALS in this file.")
        return 1
    print(f"nav      {total_nav} bundles given the Insights tab")
    if total_spk == 0:
        print("ERROR: no bundle took the Speaking nav item. Update NAV_ABOUT.")
        return 1
    print(f"nav      {total_spk} bundles given the Speaking tab")

    for f in STATIC_FILES:
        if (REPO / f).exists():
            shutil.copy2(REPO / f, DIST / f)
    for d in STATIC_DIRS:
        if (REPO / d).is_dir():
            shutil.copytree(REPO / d, DIST / d)

    # Every page's <head> asks for /favicon.png, so it has to be produced rather
    # than assumed. Resolved from the asset map rather than a hardcoded filename:
    # the name is derived from the Wix media ID, and guessing it wrong fails
    # silently — the build succeeds and every browser tab shows a blank icon.
    # Prefer an uncropped logo, then the largest: the asset set contains a
    # stray 8KB crop that sorts first alphabetically and makes an unusable icon.
    cands = [
        DIST / "assets" / row["file"]
        for row in asset_map
        if "logo" in row["file"].lower() and (DIST / "assets" / row["file"]).exists()
    ]
    cands.sort(key=lambda p: ("crop" in p.name.lower(), -p.stat().st_size))
    logo = cands[0] if cands else None
    if logo:
        shutil.copy2(logo, DIST / "favicon.png")
        print(f"favicon  from {logo.name}")
    elif local:
        print("WARNING: no logo in the asset map — /favicon.png will 404")

    # Pages.
    for r in ROUTES:
        out = DIST / "index.html" if r["path"] == "/" else DIST / r["path"].strip("/") / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(head_html(r), encoding="utf-8")

    # Articles. Built after the routes so they land in the same dist/, and
    # before the sitemap so their URLs are in it. Any error here is fatal:
    # the confidentiality guard lives in this call, and a guard that warns
    # and carries on is a guard that ships the thing it was built to stop.
    article_urls, article_errors = articles.build(
        dict(
            origin=ORIGIN,
            org_id=ORG_ID,
            person_id=PERSON_ID,
            analytics_head=analytics_head(),
            analytics_body=analytics_body(),
            dump_schema=lambda graph: (
                '<script type="application/ld+json">'
                + json.dumps({"@context": "https://schema.org",
                              "@graph": [ORGANIZATION, PERSON] + graph},
                             ensure_ascii=False, separators=(",", ":"))
                + "</script>"),
        ),
        CONTENT, DIST,
    )
    if article_errors:
        print(f"ERROR: {len(article_errors)} problem(s) in content/insights/ — "
              f"nothing was written:")
        for e in article_errors:
            print("  " + e)
        return 1
    if article_urls:
        print(f"articles {len(article_urls)} pages from content/insights/")

    # Landing pages: one-job pages Daniel sends people to. noindex, and left
    # out of the sitemap -- see landing.py for why.
    landing_paths = landing.build(
        dict(origin=ORIGIN, analytics_head=analytics_head(),
             analytics_body=analytics_body()),
        DIST,
        (lambda t: localise(t, asset_map)[0]) if local else None,
    )
    print(f"landing  {len(landing_paths)} page(s): {', '.join(landing_paths)}")

    # The Reconnect You podcast page (30 Nov 2026). Indexed, in the sitemap.
    podcast_url, thumbs_missing = podcast.build(
        dict(origin=ORIGIN, org_id=ORG_ID, person_id=PERSON_ID,
             analytics_head=analytics_head(), analytics_body=analytics_body(),
             dump_schema=lambda graph: (
                 '<script type="application/ld+json">'
                 + json.dumps({"@context": "https://schema.org",
                               "@graph": [ORGANIZATION, PERSON] + graph},
                              ensure_ascii=False, separators=(",", ":"))
                 + "</script>")),
        DIST)
    print(f"podcast  {podcast_url}" + (f" ({thumbs_missing} thumbnail(s) left on YouTube's CDN)" if thumbs_missing else ""))

    # The two audio-series pages (WS14, 12 Dec 2026). Indexed, in the sitemap.
    series_urls = audio_series.build(
        dict(origin=ORIGIN, org_id=ORG_ID, person_id=PERSON_ID,
             analytics_head=analytics_head(), analytics_body=analytics_body(),
             dump_schema=lambda graph: (
                 '<script type="application/ld+json">'
                 + json.dumps({"@context": "https://schema.org",
                               "@graph": [ORGANIZATION, PERSON] + graph},
                              ensure_ascii=False, separators=(",", ":"))
                 + "</script>")),
        DIST)
    print(f"series   {', '.join(series_urls)}")

    n_links, left = slash_internal_links()
    if left:
        print(f"ERROR: internal links still one redirect from their page: {left}")
        return 1
    print(f"links    {n_links} internal links pointed at their final URL")

    # sitemap + robots.
    route_urls = [
        (("/" if r["path"] == "/" else r["path"] + "/"), route_lastmod(r))
        for r in ROUTES if not r.get("noindex")
    ]
    dated = sum(1 for _, d in route_urls if d)
    print(f"sitemap  {dated} of {len(route_urls)} routes carry a lastmod")
    urls = "\n".join(
        f"  <url><loc>{ORIGIN}{path}</loc>"
        + (f"<lastmod>{lastmod}</lastmod>" if lastmod else "")
        + "<changefreq>weekly</changefreq></url>"
        for path, lastmod in route_urls + article_urls + [(podcast_url, None)] + [(u, None) for u in series_urls]
    )
    (DIST / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n',
        encoding="utf-8",
    )
    (DIST / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {ORIGIN}/sitemap.xml\n", encoding="utf-8"
    )

    # Cloudflare Pages configures redirects and headers with two plain-text files
    # inside the output directory, not a JSON file at the repo root. Pages serves
    # /about from /about/index.html on its own, so no cleanUrls equivalent is
    # needed. Order matters in _redirects: the first match wins, so the /post/*
    # wildcard goes last or it would swallow nothing but is safer at the end.
    # DO NOT try to fix the apex/www split here. Cloudflare Pages matches
    # _redirects on PATH ONLY -- domain-level redirects are listed as
    # unsupported in its own docs. A rule like
    #     /*  https://www.parallaxxtransformations.com/:splat  301
    # would therefore match on www as well as on the apex, and loop every
    # request on the site until it errors. It looks like a two-line fix and it
    # is a way to take the site off the internet.
    #
    # The apex -> www 301 belongs in a Cloudflare Single Redirect rule
    # (Rules -> URL forwarding), which runs at the edge before Pages and can
    # match on hostname. See README, "The apex/www split".
    lines = [
        "# Legacy Wix URLs. 301 so Google moves the ranking rather than dropping it,",
        "# and so old links in show notes, emails and social posts still land.",
        "# Generated by migration/build-site.py — edit REDIRECTS there, not here.",
        "",
    ]
    width = max(len(s) for s in REDIRECTS) + 2
    for src, dest in REDIRECTS.items():
        # Internal destinations get the trailing slash Pages serves them at,
        # so a legacy URL lands in one hop rather than 301 -> 301.
        if dest.startswith("/") and not dest.endswith("/"):
            dest += "/"
        lines.append(f"{src.ljust(width)}{dest}  301")
    lines += ["", "# The 15 Wix blog posts, caught by one splat rather than fifteen rules.",
              "/post/*".ljust(width) + "/  301"]
    (DIST / "_redirects").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Every root-level bundle, listed by name rather than matched by a glob.
    bundle_paths = sorted("/" + f.name for f in REPO.glob("*.js"))
    bundle_rules = "".join(
        "%s\n  Cache-Control: public, max-age=0, must-revalidate\n\n" % b
        for b in bundle_paths
    )
    (DIST / "_headers").write_text(
        "# Generated by migration/build-site.py\n\n"
        "/*\n"
        "  X-Content-Type-Options: nosniff\n"
        "  Referrer-Policy: strict-origin-when-cross-origin\n"
        "  X-Frame-Options: SAMEORIGIN\n"
        "\n"
        "# Asset filenames carry a Wix media hash, so they are safe to cache forever.\n"
        "/assets/*\n"
        "  Cache-Control: public, max-age=31536000, immutable\n"
        "\n"
        "# Bundles keep their names across deploys, so a cached copy is a stale\n"
        "# PAGE, not a stale asset -- the bundle IS the body of every route. At\n"
        "# max-age=3600 a push did not reach anyone for up to an hour, including\n"
        "# whoever was looking at it when the fix went out. max-age=0 means every\n"
        "# load asks; the answer is a 304 of a few hundred bytes off the edge.\n"
        "#\n"
        "# LISTED ONE BY ONE ON PURPOSE. This rule used to be /*.js, which reads\n"
        "# like it should match and does not -- the bundles kept coming back with\n"
        "# max-age=14400 while the /assets/* rule directly above was applied, so\n"
        "# the file was being read and the pattern was the thing at fault. A splat\n"
        "# in Pages matches a path prefix, not a file extension.\n"
        + bundle_rules,
        encoding="utf-8",
    )
    print("headers  %d bundles pinned to max-age=0" % len(bundle_paths))
    redirects = list(REDIRECTS) + ["/post/*"]

    # vercel.json is no longer used. Left behind it would be dead config that
    # reads as live, so it goes.
    stale = REPO / "vercel.json"
    if stale.exists():
        stale.unlink()
        print("removed  vercel.json (superseded by dist/_redirects and dist/_headers)")

    print(f"pages    {len(ROUTES)} written")
    print(f"links    {total_links} absolute Wix-domain links made root-relative")
    print(f"ghpages  {total_gh} GitHub Pages references cut")
    print(f"fonts    {total_font} broken Lumios @font-face rules removed")
    if local:
        print(f"assets   {total_assets} Wix CDN references repointed at /assets/")
    if still_on_wix:
        n = sum(len(v) for _, v in still_on_wix)
        print()
        print(f"WARNING  {n} asset(s) are STILL SERVED FROM WIX and will die with")
        print( "         the subscription. They are not in asset-map.json:")
        for name, urls in still_on_wix:
            print(f"           {name}")
            for u in urls:
                print(f"             {u}")
        print( "         Download them, then: python3 migration/map-new-assets.py <source> --apply")
        print()
    else:
        print("assets   left on the Wix CDN (run with --local once wix-assets/ exists)")
    print(f"redirect {len(redirects)} rules written to dist/_redirects")
    print(f"output   {DIST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
