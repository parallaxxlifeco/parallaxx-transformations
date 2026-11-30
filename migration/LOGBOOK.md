# Site logbook

What was changed on the site, and how to update it later. Newest first.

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

Screenshots: `Claude outputs/ws24/` (RM with the engine answer mocked to the
doc's example, and the engine's new embed.js served locally).

### Follow-up, same day (12:41 pm Bali): US session made as visible as the CET one

Daniel could not see the US time in the grey sub-line. Now:
- **Hero:** a gold line of its own directly under the CET line, built from the same
  `.next` style: "US open session · Wednesday 9 December · 9pm ET / 8pm CT · In 9 days".
  Daniel's "Online weekly with men across Europe, Asia and Australia" sits under the two.
  The grey US line is gone.
- **Session card:** the CET date, times and countdown, then a gold "US open session"
  label with the US date, "9pm ET / 8pm CT" and its own countdown, then the
  "Online…" lines. The CET countdown moved up to sit with the CET date.
- The US date and the countdown both come from the engine (search "THE US SESSION" in
  the page script). The countdown counts calendar days to the engine's US date, the same
  way the CET one does. Closed or no date: "Next date coming soon" and no countdown.
  Engine unreachable: "US open session · 9pm ET / 8pm CT" with no date.
