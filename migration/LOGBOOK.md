# Site logbook

What was changed on the site, and how to update it later. Newest first.

## 30 Dec 2026 · Contact email is dan@ everywhere

- **daniel@parallaxxtransformations.com replaced with dan@** (Daniel) on Contact, As Seen In, Privacy and Terms, and in the Contact share card (`og-contact.jpg`, redrawn from `migration/og-contact-card.html`). Speaking and About already used dan@. Privacy date moved to 30 December 2026.
- If the address changes again: search the repo for the old one, change the `.dc.html` sources, `MAIL` in `build-contact-bundle.py` and the share card, then run `build-contact-bundle.py`, `build-as-seen-in-bundle.py`, `build-legal-bundles.py`, `build-about-bundle.py` and `build-speaking-bundle.py`.

## 30 Dec 2026 · Terms: rejoin after three months

- **Memberships, Rejoining** (section 10 of the Terms, covers both The Reconnected Woman and The Reconnected Man): someone who cancels can rejoin after three months, was six. Still at the price for new members at that time. Terms date moved to 30 December 2026.
- To change it: edit `Parallaxx Legal.dc.html`, move the "Last updated" date there and in the guard inside `build-legal-bundles.py`, then run that script.

## 24 Dec 2026 · Speaking page SEO: event host, MC and facilitator, Bali (PR #14)

- **Why:** rank Daniel for event host, MC, facilitator and speaker searches while the rest of the site stays coaching-led. Before this the page had "MC" 0 times, "moderator" 0, "Bali" twice; now 2, 1 and 3.
- **Title and description** (`migration/build-site.py`, Speaking route): "Event Host, MC and Facilitator | Daniel Lawson, Bali" and "Daniel Lawson is an event host, MC, facilitator and speaker based in Bali. He turns your audience into participants at conferences, offsites and retreats." Share title and description unchanged.
- **Copy, Daniel's wording as written:** under the H1 "Based in Bali, and I host, speak and facilitate at conferences, company offsites and retreats globally." New first line under Hosting: "Often booked as MC, host or panel moderator, I bring more than the running order, because I believe an event comes to life through its audience." No other copy changed. `.sp-three p + p` adds a small gap between paragraphs in those columns.
- **Schema:** `page_entity()` Service is now "Event hosting, MC, facilitation and keynote speaking" with serviceType and areaServed (Bali, Worldwide). New `SHOWREEL` dict and `video_entity()` add a VideoObject for the showreel, linked from the WebPage. **If the YouTube video is retitled or replaced, update `SHOWREEL`** (name, upload date, id) as well as `data-yt` in the page.
- **Alt text** on the showreel cover and the Harlan Ryker and Closer House video covers. Headshots stay empty on purpose.
- The YouTube title and description are left to Daniel.

## 24 Dec 2026 · Speaking in the header, About page revised, motion on the speaking page

- **Header:** Speaking added before About on every page. Source is `PtNav v3.dc.html`; pages that bake their own nav get it from `add_speaking_nav()` in `migration/build-site.py`. The speaking page now underlines Speaking (was About). Footer unchanged: Speaking and Facilitating both stay (Daniel).
- **About page:** his story kept in his sentences, the hut added with his own meaning (he never had to ask to JOIN anyone else's). Removed: numbered labels, handwriting lines, his own words in quote marks, the numbers strip (it is on the home page), the Confucius line, "between Bali and Bulgaria". Added: links to The Reconnected Man, The Reconnected Woman and Speaking, using the live headline of each page. If one of those is reworded, change it on About too.
- **About photos:** `about-daniel-lawson.jpg` (Photo Exports DSC05029), `about-feeling-more.jpg` (DSC06606), `about-door-men.jpg` (IMG_3465-Edit), `about-door-women.jpg` (brightened from rw-hero-circle), `about-door-speaking.jpg`.
- **Speaking motion:** sections ease in once on scroll, hero photo settles, and an 11 second silent clip (`speaking-showreel-loop.mp4`, 1.5 MB) plays behind the showreel play button while it is on screen. Off for visitors who ask for reduced motion; the clip is also off in data saver. All of it sits under the MOTION markers in `Parallaxx Speaking.dc.html`.
- Previous About: `_working/Parallaxx About v4.before-24-dec.dc.html`.

## 24 Dec 2026 · Speaking page revised (v5, replaces several v4 choices below)

- **Showreel cover:** a clean still from the 28 May 2026 footage (`B087`, 2.9 s), `speaking-showreel-cover.jpg`. The YouTube thumbnail is no longer used on this page.
- **Eyebrow labels and 01/02/03 numbers removed.** Don't bring them back: Daniel reads them as a generic AI look.
- **Videos:** Harlan Ryker (`harlan-ryker-nomadic-closer.mp4`, from `Downloads/Haylan.mp4`) and the new widescreen Closer House cut, 0:43 (`closer-house-nomadic-closer.mp4`, 1080p, 14 MB, with its own cover). Both were made in the Live Facilitator Reel folder; its logbook says how to rebuild them.
- **Quotes:** Jonas out. Pele Weber in (SpeakerHub email, 21 Oct 2024). Maria's line was a condensed one, now a verbatim sentence. Julian's now comes from his original testimonial doc. All quotes are whole sentences as written.
- **List of events removed**, replaced by one sentence and the logos. My Solar Claim logo added (from resources.mysolarclaim.com).
- **Copy** rewritten from his own podcast lines and the "Why book me" text on the old Wix page.
- **Hero photo:** `speaking-hero-participants.jpg` (Photo Exports `DSC06184-Mejorado-NR.jpg`, guests playing rock paper scissors). No dark overlay; the headline sits under it. The share image is cut from the same photo. The poolside retreat photo moved to the photo row and replaced the branded "Speaker event" one.
- **Keynote photo** in the photo row: `speaking-keynote-stage.jpg` (Photo Exports `DSC05946.jpg`, blazer, stage light, close up).
- **Headline** is now "Turn your audience into participants." (also the share title and description). The section under it is written through the guests and speakers, and doesn't say "audience" or "show" (Daniel, 24 Dec).
- Previous version: `_working/Parallaxx Speaking.v4-before-revision.dc.html`.

## 23 Dec 2026 · Speaking page rebuilt around the showreel
- `/daniel-lawson-speaking/` repositioned: live facilitator and speaker for premium speaker events, conferences, offsites and retreats (was retreat-only). Hero line: "The event happens with the audience, not in front of them."
- New sections: stats row (28 events, 3 countries, 50-70 a month, #1 in Medellin), showreel (click-to-load youtube-nocookie `lb1kSVjent8`, poster `speaking-showreel-poster.jpg` from his thumbnail), "More than an MC", testimonials (Jody, Matthew, Joe Moose, Amy, Mij, verbatim), photo strip, where I get brought in, logos, enquiry card.
- Contact email fixed: was daniel@ (does not exist), now dan@parallaxxtransformations.com.
- New images in `migration/wix-assets/img/`: speaking-room-wide, -ovation, -hands, -connect, -floor, -daniel, -showreel-poster, og-speaking-live (stills from the reel's trimmed originals).
- Meta title/description/og updated in `migration/build-site.py` ROUTES.
- To change the reel: swap the `data-yt` id on `.sp-vid` in `Parallaxx Speaking.dc.html`, rerun `build-speaking-bundle.py`.
- Backup of the old page: `_working/Parallaxx Speaking.before-reel-redesign.dc.html`.
- v3 (same day, Daniel's notes): less GIVE IT ALL, more settings. Testimonials now hosts only (Josh King, Joe Moose, Maria Alejandra Piedrahita, Julian Santa Maria, Jonas), restored from the Google Doc "Raw Copy - Personal Leadership" (the Wix migration had kept only Joe). No heading over the quotes. Closer House video back (self-hosted, click to play: wix-assets/video/video-a6961c80d0-720p.mp4, poster speaking-closer-house.jpg). "Where I've been booked" list. The numbers row under the hero was removed at Daniel's call (didn't add value). New photos from Photo Exports: speaking-hero-retreat, -portrait-keynote, -ted-circles, -workshop, -talk, -room-point.
- The old Wix site is still published at luizasammarova.wixsite.com/parallaxx-transforma (useful for recovering copy).
- v4 layout pass (Daniel: "more intentional space"): showreel heading removed; host quotes as cards with headshots (Josh from the old Wix home page; Maria Alejandra and Julian headshots from the old Wix testimonial slider (editor draft, 4 slides: Joe, Julian, Josh, Maria); Jonas has no photo on Wix so he shows an initial); Closer House video sits inside the testimonials grid; "Where I've been booked" is a two-column list under a full-width heading, now with My Solar Claim (Cancun) and ProTrader X Platinum Partners (Bangkok); logos forced white on navy; darker hero veil for contrast; Founders Breakfast photo (Drive "Founders Breakfast Photos", IMG_9600) and a stage-host photo in the strip; TED Circles recropped on Daniel.
- Then: TED Circles removed everywhere (Daniel didn't host it); Founders Breakfast photo is founders-breakfast-hero.jpg from the Founders Breakfast webpage (Drive), cropped 4:5 on Daniel; the raw Drive shoot photos were rejected. Strip is now four photos.

## 16 Dec 2026 · RM and RW pages: client-language copy, January open sessions, registration open again

Daniel approved all of it on 16 Dec 2026.

- **Copy** (commit "headline and first quotes in the openers' words", applied from his
  patch word for word): RM headline and og_desc first sentence "For the men who take care
  of everyone else, and want more for themselves."; new first RM "Sounds like you?" quote;
  RW headline "For strong, independent women / who find it easier to do it all on their
  own / than to ask for help."; RW quote "I always try to do everything by my own." (his
  grammar, kept); "You keep it all going, at work and at home."
- **RW date:** `#rw-open` in `reconnected-woman-v10-preview.html` now
  `data-open-at="2027-01-12T08:30:00+01:00"` (Tue 12 Jan, 08:30 CET / 15:30 Bali),
  `data-closed` and `data-next-month` removed, so the page is in open-registration mode
  again; fallbacks read "Tuesday 12 January". Theme Emotional Space for Clarity on What
  Matters (December's theme moved to January because there was no December cycle;
  Daniel, 16 Dec). The month list now starts at January: Emotional Space, then Clear
  Boundaries for Certainty Under Pressure in February, then "More coming".
- **RM date:** `#rm-open` in `reconnected-man-v2-preview.html` now
  `data-open-at="2027-01-13T08:30:00+01:00"` (Wed 13 Jan, 8:30am Berlin / 3:30pm Bali),
  theme Emotions for Feeling Alive Again, fallbacks "Wed 13 Jan". The December row is out
  of the month list (it starts at January). The Americas row (Wed 13 Jan, 7pm LA / 10pm
  New York) is PARKED (Daniel, 16 Dec): no engine date, so it reads "Next date coming
  soon" and a man who picks it goes on the waitlist. Set the rm_us date on the engine's
  Session dates page to bring it back; nothing on the site needs changing.
- **RM form intro** (in the page's embedded form): "A brotherhood for the men who take
  care of everyone else, and want more for themselves." to match the new headline.
  The engine's own copy of the form (content/forms/rm-open-session.yaml and its
  snippet) carries the same line.
- **Engine:** the session dates are set on app.parallaxxtransformations.com,
  admin, Session dates (RW 2027-01-12 15:30 Bali, RM Europe / Asia 2027-01-13 15:30
  Bali; the Americas is parked). The RM Europe / Asia price on that page is €119 a
  month, which the day-before email quotes. No price on the RM page itself: it serves
  both sessions, so the price lives only in each session's emails. The forms, confirmation emails,
  reminders and calendar invites read those values. Setting the RM Europe / Asia date
  releases anyone on the RM waitlist into the live sequence.
- **To change it later:** run the rw-new-date steps (site attributes above, then the
  engine Session dates page), rebuild with `python3 build_bundle_v10.py` and
  `python3 build_bundle_man_v2.py`, push.

## 6 Dec 2026 · WS35 · Sample episodes: meta descriptions and structured data

Daniel approved a meta description for each programme page, and structured data that
describes each page's sample episode. No visible change to either page.

- **Where:** `migration/build-site.py`, not Wix. The site is built by that script and served
  from Cloudflare Pages, so a Wix SEO field would not reach the live page. Review copy:
  `WIX SEO — Sample episodes.md`. Publishes when merged to `main`.
- **Meta descriptions:** both `desc` lines in `ROUTES` now end "Listen to a recent session
  before you join." (RM 150 characters, RW 152). The old lines are in a comment above each.
  7 Dec: Daniel approved, with RW's opening changed to "Figure out what you want".
- **Structured data:** new `SAMPLE_EPISODES` table and `episode_entity()`. Each page now has
  an `AudioObject` (title, summary, topics, length, file URL, size, date, Daniel as author,
  Parallaxx as publisher, `about` the programme). The `WebPage` is now `about` the programme,
  with `author`, `publisher` and `associatedMedia`. The `Service` node got an `@id`
  (`…#programme`).
- **Summaries from:** RM-S13 transcript (Drive); the RW summary's own transcript on Drive
  ("Reconnected Woman Summary-.mp4"). No member names.
- **Checked:** both pages build; only these two pages change; JSON-LD parses; all `@id` links
  resolve; all types and properties exist on schema.org. Rich Results Test not run (blocked
  from the session).
- **To swap an episode:** replace the file in `audio/`, then update its entry in
  `SAMPLE_EPISODES` (name, description, topics, duration, size, date) and push.

## 2 Dec 2026 · Reconnected Man FAQ: four standards

Daniel's wording, approved by him.

- **Where:** `reconnected-man-v2-preview.html`, FAQ "What do you ask of me in the sessions?"
  → `python3 build_bundle_man_v2.py` → `parallaxx-reconnected-man.js`.
- **Was:** "Three standards we keep together" (Dedication, Punctuality, Raw vulnerability).
- **Now:** "Four standards we keep together": Punctuality, Curiosity, Make it your space,
  Your truth is your contribution. Written as "Name: text." like the other FAQ answers and
  the women's page (his dashes became colons). The closing "And one intention out of every
  session: your ask..." is unchanged.
- **Unchanged on purpose:** the "What this isn't" list (Seen, Heard, Witnessed, A higher
  standard).
- **Schema:** the FAQPage markup reads the FAQ at build time (`faq_entity()` in
  `build-site.py`), so it updated itself. Nothing to edit there.
- **To change it later:** edit that one `<div class="ans">` in the preview HTML and rerun the
  bundle script.

## 30 Nov 2026 · WS24 · Reconnected Man US session + first-visit tracking

Both approved by Daniel, both carried over from parallaxx-engine `main`
(`docs/ws23/WEBSITE.md` and `docs/ws22/parallaxx-site-first-touch.patch`).
**Publish only after the engine deploy carrying them (WS14, main 97e1907,
migration 0401) is live** and `GET https://app.parallaxxtransformations.com/forms/rm-open-session/options`
answers JSON, not "Not found".

### Reconnected Man (`reconnected-man-v2-preview.html` → `build_bundle_man_v2.py`)

- **Form.** The engine form block in the pop-up (from
  `<!-- Parallaxx engine form: The Reconnected Man -->` to `</form>`) is replaced
  with `packages/forms/snippets/rm-open-session.html` from the engine, verbatim. It
  adds "Which session time works for you?" (CET / US). To update it later: paste the
  engine's snippet over that same block again and rerun the build.
- **US line.** In the hero and the open-session card, Daniel's line "Online weekly with men across Europe, Asia and Australia" stays (only his "· US time zone session opening soon" is dropped), under it
  is the US line, **Wednesdays 9pm ET / 8pm CT** · date. The CET line above both is
  untouched and stays the main one. No new button.
- **FAQ** "When do sessions run?" now names both times.
- **US date.** Comes from the engine, not the page: a small script (search
  "THE US SESSION DATE") reads `/forms/rm-open-session/options` and fills `.js-us-date`.
  Open with a date → "Wednesday 9 December" (year dropped). Closed or no date →
  "Next date coming soon". Endpoint unreachable (preview deploys, or before the engine
  deploy) → the line shows the time only. **To change the US date, set it in the
  engine admin; nothing on the site needs editing.** The CET date is still set on
  the page as before (`data-open-date`).
- **`?session=us`.** Nothing on the site sets it; the engine's embed.js ticks the
  option. Checked: the live slashless URL 308s to `/the-reconnected-man/?session=us`
  (query kept), and `dist/_redirects` has no rule for this page.

### First-visit tracking + Privacy Policy

- `migration/build-site.py` `analytics_body()`: the WS22 script that keeps the
  visit's first page (with utm tags) and referrer in `sessionStorage.px_first`, on
  every page; "Turn it off" deletes it. It is a copy of `firstTouchScript()` in the
  engine (`packages/forms/src/firstTouch.ts`): change that one, then copy it here.
- Privacy Policy (`Parallaxx Legal.dc.html` → `build-legal-bundles.py`): new
  paragraph on that note, "the thank-you page passes" → "the form passes", date to
  30 November 2026 (the build's date guard moved with it).

Screenshots were sent to the coordinator (RM with the engine answer mocked to the doc's
example, and the engine's new embed.js served locally). They are not kept in the repo.

### Follow-up, same day (12:45 pm Bali): "Next open sessions", no time-zone codes

Daniel found CET / ET / CT confusing. The page now shows, in the hero and the
session card, a gold heading **Next open sessions** and two rows:
- **Europe / Asia** · date · 8:30am Berlin / 3:30pm Bali · countdown
- **Americas** · date · 10pm New York / 7pm Los Angeles · countdown

Under each row, "Your time: Thursday 10:00am" is worked out in the visitor's
browser. It is left out when the visitor's clock already matches one of the two
cities named. "Online weekly with men across Europe, Asia and Australia" stays
under the rows. No CET / ET / CT anywhere on the page: the FAQ, `#rm-open`'s
`data-open-tz` / `data-open-times` (also read by /thanks/reconnected-man) and the
form's two option labels were all reworded. The form values (`cet`, `us`) are unchanged.

**How it works (search "NEXT OPEN SESSIONS" in the page script):**
- Both dates come from the engine's `/forms/rm-open-session/options`.
- Until the engine answers, or if it can't be reached, Europe / Asia is drawn
  from `#rm-open`'s `data-open-at`, and Americas shows its times only.
- A closed session shows "Next date coming soon", with no countdown and no
  local line.
- Session times. If the engine's answer gives a session a `startsAt` (an ISO
  instant, e.g. `"us": {"open": true, "date": "...", "startsAt": "2026-12-10T03:00:00Z"}`),
  the row's city times and the "Your time" line follow it, so the page tracks the
  admin setting. Without it, the fixed times are used: in the script, `SESS` holds
  8:30 Europe/Berlin and 22:00 America/New_York, and the markup reads 10pm New York /
  7pm Los Angeles (moved from 9pm on 30 Nov, 12:51 pm Bali). If a time changes and
  the engine still sends no `startsAt`, change `SESS`, the row text, the FAQ and
  the form option labels.

**Engine follow-up:** `packages/forms/snippets/rm-open-session.html` in
parallaxx-engine still carries the old option labels. Change them there too, or
the next paste of the snippet brings the codes back. Engine emails may also still
use the codes.

### Follow-up, same day (2:11 pm Bali): wired to the engine's session fields (WS23, engine #284)

The engine's options answer now gives each session `open`, `date`, `startsAt`,
`label` and `closedLabel`.

**Rows on the page:**
- The date comes from `date`.
- The clock words come from `label`, taking the part after "Region · Wednesdays ".
  If `label` is missing, they are built from `startsAt`.
- The "Your time" line comes from `startsAt`.
- So a time change set in the engine admin reaches the page with no site edit.

**The form:**
- The snippet was pulled again from engine main
  (`packages/forms/snippets/rm-open-session.html`). It matched the page's copy exactly.
- embed.js now writes `label` / `closedLabel` into the two options itself.

### Follow-up, same day (2:24 pm Bali): shorter rows

Daniel found the rows long.
- **Short dates everywhere on the page:** "Wed 2 Dec", "Wed 9 Dec". This covers
  the rows, the lede line under the FAQ and the page's own first draw.
- **"LA" in the rows:** the engine's label says "Los Angeles", and the page shortens
  it when it draws the rows. The form and the FAQ keep the full name.
- **Short "Your time" line:** e.g. "Your time: Thu 11am", in small grey text.
  Daniel then asked (2:25 pm) for it on BOTH rows, always, for every visitor, even
  when it repeats a city already named. To remove it, delete the `sess-local`
  paragraphs in the hero and in the card.
- **Phone:** the date and the city times now share one line.

### Follow-up, same day (2:28–2:31 pm Bali): registration form changes, and LA first

**The form** (the pop-up) is the engine's regenerated `rm-open-session.html` snippet.
The engine PR is linked from the site PR.
- **Question:** "Which session are you joining for?", still two tap options.
- **Answer boxes:** each says "1-2 sentences required" until he types, and needs a full
  sentence (5+ words). Otherwise "Please write at least one full sentence." shows under
  the box before anything is sent.
- **WhatsApp:** a searchable country-code picker with flags beside the number. Its first
  choice is guessed from the visitor's time zone (Bali +62, New York +1, Berlin +49,
  London +44). The engine joins the code to the number and drops a leading 0.
- **Publish order:** only after that engine change is deployed. Before it, the engine
  ignores the picked country and refuses a number typed without its code.

**LA first:** "7pm LA / 10pm New York", earliest first like Berlin / Bali.
- The row words come from the engine's label, so they follow it in either order. The
  page's own fallback text and the FAQ were reordered.
- When the row is built from `startsAt` (no label), `SESS.first` picks which city leads.

Screenshots: sent to the coordinator (not kept in the repo, see below).

### Follow-up, same day (2:46 pm Bali): a lighter hero

Daniel: the session block was "a big chunk" in the hero on desktop and phone.

**The hero now:**
- Headline, "For men who are needed, but want more from life.", the button.
- Then his line: "Online weekly with men across Europe, Asia, Australia, and the Americas.
  Two open session times available." (only "sessions times" fixed).
- Then a gold down arrow (`.js-to-sessions`).
- The old decorative arrow at the bottom of the hero is gone, so there is one arrow.

**The arrow:**
- It smooth-scrolls to the session card (`#rm-sessions`).
- It centres the card when it fits below the sticky header, else puts the card's top just
  under it.
- The header is measured inside `parallaxx-nav`'s shadow root.

**The session card:**
- It carries "This month" + the theme (the same `js-theme-*` elements the hero had, so the
  monthly theme logic is unchanged) and both session rows in full.
- Its line now reads "Online weekly with men across Europe, Asia, Australia, and the Americas."

Screenshots: sent to the coordinator (not kept in the repo, see below).

### Housekeeping, same day (3:41 pm Bali): "Claude outputs/" out of the repo

The repo is public, and the README says GitHub Pages serves `main` as it is, so committed
screenshots there could be reached at parallaxxlifeco.github.io/parallaxx-transformations/.

- **Live site:** the Cloudflare site does not publish the folder. `build-site.py` copies only
  the routes, bundles, `assets/`, `covers/`, `audio/` and a few named files into `dist/`, and
  three of its addresses on www answered 404.
- **GitHub Pages:** not checked; github.io is blocked from the session that did this.
- **What changed:** all 61 files in "Claude outputs/" were removed from the repo and the folder
  is now in `.gitignore`. Keep working screenshots outside the repo.
- **Still visible:** the files remain in git history (and on GitHub through old commits).
  Removing them from history would mean rewriting `main`, which was not done.

### 4 Dec 2026 (2:46 pm Bali): library note on both doors, and an RM episode (branch `library-note-and-rm-episode`, NOT merged)

Daniel: add "Get full access to library recordings with registration." under the RW player and
next to the registration buttons, and give the RM page one public episode built the same way.

**Hold:** do not merge before the engine change that grants the session-audio library on
open-session registration is live. The line promises that.

**RW page** (`reconnected-woman-v10-preview.html` → `build_bundle_v10.py`):
- One `<p class="lib-note">` under the player (inside `#listen`) and under each of the three
  `data-trw-modal` buttons (hero, pricing, close). Style: `.lib-note`, 0.82rem, `--mist` at 85%.

**RM page** (`reconnected-man-v2-preview.html` → `build_bundle_man_v2.py`):
- The RW player ported as is: same `#listen .listen-more` block, same CSS, same `listen()`
  transport (ids `rm-listen`, `rm-listen-play`, `rm-now`), placed in `#voices` after the reels,
  as on the RW page. Same headings: "Or listen to a summary of a recent session."
- The file: `audio/reconnected-man-summary.mp3` = RM-S13, "Time for Yourself: The Smallest Rep,
  the Addiction to Productivity, and the Elevator" (Drive "Course Audio - compressed (for the
  site)", "Why You Use Productivity To Hide.mp3", id 1eTyz0vvheYOSmgOsFWJxghQlOR5AKv02).
  18:10, 5.5 MB. Served from `/audio/` like the RW file (build-site.py copies `audio/`).
- The same line under the player and under the three `data-trm-modal` buttons.
- Why S13: opens on Daniel's own stories (motorbike, truck drivers, elevator), members only as
  A-D, nothing that matches a named quote on the page. S5 was the runner-up but its member B's
  acknowledgement is the same words as Jordi's quote on this page, so it would identify him.
  S16 names a new member in its first two minutes.

**To swap the episode:** replace `audio/reconnected-man-summary.mp3`, then in the RM source
update the length and size in `#listen .meta` and `PEAKS` in `listen()` (190 values: short-window
RMS of the file, scaled 0.16-1), rebuild the bundle.
- **Same day, 3:22 pm:** Daniel: the line "blends in... looks like an acknowledgement clause". Now a gold
  pill with a headphones icon (`.lib-note`: `--gold` text, Poppins 600, gold-tinted fill and border,
  inline SVG icon in the markup, since the RM build refuses `data:` images). Same on both pages.
- **Same day, 3:31 pm:** on a phone the pill wrapped one word onto a second, left-aligned line. Under
  600px it is now `white-space:nowrap` with the text sized to the screen (`min(.8rem, 2.75vw)`), smaller
  icon and padding: one centred line from 360px phones up (measured at 360, 390, 430). In the RM
  offer card and under the player it stays left-aligned, like the text around it.
- **Same day, 3:56 pm:** Daniel: take the line out of the hero. Removed from both heroes; it stays under
  the player, the pricing/offer button and the closing button (3 per page).
