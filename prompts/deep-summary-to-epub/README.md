# Deep Summary → EPUB

Turn a book, article, paper, podcast, or video into a long, faithful summary. The output is a Markdown file plus a clean EPUB you can read on any e-reader or load into a read-later app.

## What it does

The prompt walks an AI agent through six phases:

1. **Get the content.** The agent classifies the resource and gets the real text: it reads a file you give it, fetches the article, or pulls a YouTube transcript with `yt-dlp`. It then states its coverage honestly (*Full text*, *Partial*, or *Secondary*). If it has no source text and doesn't know the work well, it stops instead of inventing a summary.
2. **Extract.** The agent takes working notes on every major theme, framework, example, and coined term. What it looks for depends on the source type (a book's thesis and chapter arc, a paper's method and findings, who said what in a podcast).
3. **Synthesize.** It writes connected prose, not bullet fragments, so you finish with the whole argument, not a list of takeaways.
4. **Set the depth.** Length targets scale with the source (for example, 6,000–12,000 words for a typical non-fiction book). Definitions, the author's own examples, and caveats are kept.
5. **Format.** A fixed Markdown skeleton: overview, themed chapters, frameworks, verbatim quotes (only when the agent had the source text), and a synthesis section with core lessons, the author's worldview, practical steps, and limits.
6. **Convert to EPUB.** The included `md_to_epub.py` builds an EPUB 3 file and checks its own output. The agent fixes problems until the checks pass.

Accuracy rules are built in: no invented quotes, chapter titles, or statistics; opinions are attributed to the author; the agent's own critique goes only in a labeled "Limits & Open Questions" section.

## Files

| File | Purpose |
|---|---|
| `prompt.md` | The prompt. Paste it into your agent, filling in the placeholders. |
| `md_to_epub.py` | Markdown → EPUB 3 converter with self-checks. Needs Python 3 and the `markdown` package only. |

## Requirements

- An agent that can read files and run shell commands (Claude Code, Codex, Cursor, and similar). In a plain chat app with no code tools, you still get the Markdown summary, but not the EPUB.
- Python 3.
- Optional: `yt-dlp` for YouTube and video transcripts, and `epubcheck` for extra EPUB checks.

## Set it up with your agent

Don't copy this by hand. Point your agent at this folder and ask it to adapt the prompt to your setup. For example:

> Read `prompts/deep-summary-to-epub/` from https://github.com/jteusa/ai-prompts. Set it up for me: save `md_to_epub.py` somewhere permanent, replace `{{CONVERTER_PATH}}` with its full path, and save the prompt where I keep reusable prompts (a slash command, a skill, or a snippet). Ask me where summaries should go and whether I want a step that sends the EPUB to my reading app.

### Placeholders

| Placeholder | Fill with |
|---|---|
| `{{RESOURCE}}` | Each run: a book title, file path, URL, YouTube link, or podcast episode. |
| `{{NOTES}}` | Each run, optional: focus areas, audience, output folder, or "Markdown only, skip the EPUB". |
| `{{CONVERTER_PATH}}` | Once, at setup: the full path to `md_to_epub.py` on your machine. |

### Ideas for customizing

- **Turn it into a reusable command.** In Claude Code, save it as a skill or slash command so you can type `/deep-summary <resource>`.
- **Add a delivery step.** Add a final phase that sends the EPUB where you read. Examples: upload it to Readwise Reader (readwise.io/books/upload, using a browser-capable agent), email it with Send to Kindle, or drop it in an Apple Books or Calibre folder.
- **Change the output folder.** Point it at your notes vault (Obsidian, Logseq) so the Markdown version lives with your other notes.
- **Tune the length targets** in Phase 3 if you want shorter digests.

## Example use

The prompt is the reusable part. Each time, add a line or two above it that says what to summarize and what to do with the result:

> Do this for the book in the attached PDF. When done, use the browser to upload the `.epub` to my reading app.
>
> *(full prompt, with `{{RESOURCE}}` = the attached PDF)*

Other inputs that work:

- `{{RESOURCE}}` = *The Innovator's Dilemma* by Clayton Christensen (title only, so coverage is *Secondary*)
- `{{RESOURCE}}` = `~/Downloads/some-book.epub`
- `{{RESOURCE}}` = `https://paulgraham.com/greatwork.html`
- `{{RESOURCE}}` = a YouTube URL, with `{{NOTES}}` = "focus on the practical advice"

## Tips

- **Give it the file when you can.** A PDF or EPUB yields *Full text* coverage and real quotes. A title alone gives a *Secondary* summary, which is less detailed and has no quotes.
- **Check the coverage line** in the summary's header table before you rely on it.
- Long books take a while. The agent works chapter by chapter.
- Only summarize material you have the right to use. Keep summaries of copyrighted books for your own use.
