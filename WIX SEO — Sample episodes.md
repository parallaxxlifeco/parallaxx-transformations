# Search and AI-search markup: sample episodes (WS35)

For `/the-reconnected-man` and `/the-reconnected-woman`. No visible change to either page.
Written 6 Dec 2026.

## Read this first: there is nothing to paste into Wix

These two pages are no longer served by Wix. The live site is built by
`migration/build-site.py` and deployed to Cloudflare Pages on every push to `main`. That
script writes each page's `<head>`: the meta description and the structured data. A field
filled in Wix would not reach the live page.

So the change is made in `build-site.py`, and this file is the copy to review. **Merging the PR
is the publish step.** Until it is merged, nothing changes on the site.

What the pages already had before this change:
- A meta description on each (shown under "Was" below).
- Structured data: Organization, Person, WebPage, Service (the programme) and FAQPage (built
  from the page's own FAQ).
- A hidden pre-rendered copy of the page text for crawlers that do not run JavaScript. It
  carries the player's title line, but the audio file itself is stripped out. So until now no
  crawler was told the episode's title, topics, length or file.

## Meta descriptions

**The Reconnected Man** (150 characters):

```
Decide what you want, ask for it, and see what happens. Weekly online sessions for men with Daniel Lawson. Listen to a recent session before you join.
```

Was: "Decide what you want, ask for it, and see what happens. Weekly online sessions for men,
facilitated by Daniel Lawson. The first session of every month is free."

**The Reconnected Woman** (152 characters):

```
Figure out what you want, and ask for it in four weeks. Weekly online sessions for women with Daniel Lawson. Listen to a recent session before you join.
```

Was: "Work out what you want, and ask for it in four weeks, without slowing down or doing less.
A weekly online circle held by Daniel Lawson. The first session of every month is free."

The "first session of every month is free" line leaves the description. It is still in the
FAQ markup and on the page. Put it back in place of the "Listen" line if Daniel prefers it.

## Structured data (JSON-LD)

Types: the page stays a `WebPage`, now `about` the programme (the existing `Service` node),
with Daniel as `author`, Parallaxx Transformations as `publisher`, and the episode as its
`associatedMedia`. The episode is an `AudioObject`: title, summary, topics, length, file URL,
size, date, author, publisher, and the programme it comes from.

Why `AudioObject` and not `PodcastEpisode`: there is no podcast feed or series behind these
files. Each is a single public sample on a programme page, and `AudioObject` says exactly
that.

Below are only the nodes this change adds or changes. The full block on each page also
carries Organization, Person, Service and FAQPage, unchanged except that Service now has an
`@id` (`…#programme`) so the other nodes can point at it.

### The Reconnected Man

Source: RM-S13 transcript, "Time for Yourself: The Smallest Rep, the Addiction to
Productivity, and the Elevator" (the summary file on Drive is "Why You Use Productivity To
Hide.mp3"). 18:10, 5.5 MB.

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "WebPage",
      "@id": "https://www.parallaxxtransformations.com/the-reconnected-man/#webpage",
      "url": "https://www.parallaxxtransformations.com/the-reconnected-man/",
      "name": "RECONNECTED MAN | Parallaxx Transformations",
      "description": "Decide what you want, ask for it, and see what happens. Weekly online sessions for men with Daniel Lawson. Listen to a recent session before you join.",
      "isPartOf": {
        "@id": "https://www.parallaxxtransformations.com/#organization"
      },
      "about": {
        "@id": "https://www.parallaxxtransformations.com/the-reconnected-man/#programme"
      },
      "primaryImageOfPage": {
        "@type": "ImageObject",
        "url": "https://www.parallaxxtransformations.com/assets/img/og-reconnected-man-v2.png"
      },
      "author": {
        "@id": "https://www.parallaxxtransformations.com/#daniel"
      },
      "publisher": {
        "@id": "https://www.parallaxxtransformations.com/#organization"
      },
      "associatedMedia": {
        "@id": "https://www.parallaxxtransformations.com/the-reconnected-man/#sample-episode"
      }
    },
    {
      "@type": "AudioObject",
      "@id": "https://www.parallaxxtransformations.com/the-reconnected-man/#sample-episode",
      "name": "Why You Use Productivity to Hide: a summary of a recent Reconnected Man session",
      "description": "A summary of a recent Reconnected Man session with Daniel Lawson. Why busy men hide in productivity, what it covers up, making time for yourself, starting a new practice with the smallest rep, and noticing where your attention goes. Daniel shares the week he spent alone in his room, and the conversations he started in the elevator.",
      "about": [
        {
          "@id": "https://www.parallaxxtransformations.com/the-reconnected-man/#programme"
        },
        {
          "@type": "Thing",
          "name": "Addiction to productivity"
        },
        {
          "@type": "Thing",
          "name": "Making time for yourself"
        },
        {
          "@type": "Thing",
          "name": "Building a habit with the smallest rep"
        },
        {
          "@type": "Thing",
          "name": "Where your attention goes"
        },
        {
          "@type": "Thing",
          "name": "Connection for men"
        }
      ],
      "duration": "PT18M10S",
      "contentUrl": "https://www.parallaxxtransformations.com/audio/reconnected-man-summary.mp3",
      "encodingFormat": "audio/mpeg",
      "contentSize": "5.5 MB",
      "inLanguage": "en",
      "isAccessibleForFree": true,
      "uploadDate": "2026-12-04",
      "author": {
        "@id": "https://www.parallaxxtransformations.com/#daniel"
      },
      "publisher": {
        "@id": "https://www.parallaxxtransformations.com/#organization"
      },
      "isPartOf": {
        "@id": "https://www.parallaxxtransformations.com/the-reconnected-man/#webpage"
      }
    }
  ]
}
```

### The Reconnected Woman

Source: the summary's own transcript on Drive ("Reconnected Woman Summary-.mp4", the same
recording as the page's mp3). 10:45, 5.2 MB. Date: when the site file was made, 7 Sep 2026.

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "WebPage",
      "@id": "https://www.parallaxxtransformations.com/the-reconnected-woman/#webpage",
      "url": "https://www.parallaxxtransformations.com/the-reconnected-woman/",
      "name": "RECONNECTED WOMAN | Parallaxx Transformations",
      "description": "Figure out what you want, and ask for it in four weeks. Weekly online sessions for women with Daniel Lawson. Listen to a recent session before you join.",
      "isPartOf": {
        "@id": "https://www.parallaxxtransformations.com/#organization"
      },
      "about": {
        "@id": "https://www.parallaxxtransformations.com/the-reconnected-woman/#programme"
      },
      "primaryImageOfPage": {
        "@type": "ImageObject",
        "url": "https://www.parallaxxtransformations.com/assets/img/og-reconnected-woman.png"
      },
      "author": {
        "@id": "https://www.parallaxxtransformations.com/#daniel"
      },
      "publisher": {
        "@id": "https://www.parallaxxtransformations.com/#organization"
      },
      "associatedMedia": {
        "@id": "https://www.parallaxxtransformations.com/the-reconnected-woman/#sample-episode"
      }
    },
    {
      "@type": "AudioObject",
      "@id": "https://www.parallaxxtransformations.com/the-reconnected-woman/#sample-episode",
      "name": "Putting Your Own Needs First: a summary of a recent Reconnected Woman session",
      "description": "A summary of a recent Reconnected Woman session with Daniel Lawson. How high-achieving women lose touch with their own needs by managing everyone else's, how busyness numbs what you feel, what happens when there is nothing left to fix, the loneliness of setting boundaries, and why self-acknowledgement built on evidence works where affirmations do not.",
      "about": [
        {
          "@id": "https://www.parallaxxtransformations.com/the-reconnected-woman/#programme"
        },
        {
          "@type": "Thing",
          "name": "Emotional needs"
        },
        {
          "@type": "Thing",
          "name": "Caretaking and people-pleasing"
        },
        {
          "@type": "Thing",
          "name": "High-achieving women"
        },
        {
          "@type": "Thing",
          "name": "Busyness and emotional suppression"
        },
        {
          "@type": "Thing",
          "name": "Boundaries"
        },
        {
          "@type": "Thing",
          "name": "Self-acknowledgement"
        }
      ],
      "duration": "PT10M45S",
      "contentUrl": "https://www.parallaxxtransformations.com/audio/reconnected-woman-summary.mp3",
      "encodingFormat": "audio/mpeg",
      "contentSize": "5.2 MB",
      "inLanguage": "en",
      "isAccessibleForFree": true,
      "uploadDate": "2026-09-07",
      "author": {
        "@id": "https://www.parallaxxtransformations.com/#daniel"
      },
      "publisher": {
        "@id": "https://www.parallaxxtransformations.com/#organization"
      },
      "isPartOf": {
        "@id": "https://www.parallaxxtransformations.com/the-reconnected-woman/#webpage"
      }
    }
  ]
}
```

## Checks

- Both pages built with the change. Only these two pages differ from a build without it, and
  only in the meta description and the JSON-LD.
- The JSON-LD parses, and every `@id` it points at is defined in the same block.
- Every type and property was checked against the schema.org vocabulary (the `schema-dts`
  package from npm). All exist. One range fix: the episode's `isPartOf` points at the page,
  because `isPartOf` takes a creative work and the programme is a `Service`; the programme
  is linked through `about` instead.
- Not run: Google's Rich Results Test and the schema.org validator. Both are blocked from the
  build session. Worth running on each URL once it is live. Expect no rich result for these
  types: Google shows none for `AudioObject`. The point is that Google and AI tools can read
  what the episode is.

## To change it later

Edit `SAMPLE_EPISODES` (episode details) and the `desc` lines in `ROUTES` (meta
descriptions) in `migration/build-site.py`, then push to `main`. If an episode file is
swapped, update its name, description, topics, duration, size and date in the same entry.
