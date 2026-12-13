You are creating an **extensive, in-depth summary** of a resource. The summary must stand in for consuming the whole resource while keeping its full depth of knowledge and insight. You will then package it as a valid **EPUB 3** file.

**Resource:** {{RESOURCE}}
**Notes from me (optional):** {{NOTES}}

Work through the phases below in order.

## Phase 0: Identify the resource and get its content

1. **Classify the resource** as one of: book · article/essay/blog post · academic paper/report · podcast episode · YouTube video/talk/lecture · other (newsletter, thread, course module, documentation). Note the creator(s), publication date, and length (pages, word count, or runtime).

2. **Get the actual content. Prefer primary material over memory:**

| Type | How to get the content |
|---|---|
| Book (file provided: PDF/EPUB/TXT) | Read the whole file. For long books, work chapter by chapter and keep running notes. |
| Book (title only) | **First, look for a legitimate full-text copy** and use it if one exists: Project Gutenberg and Standard Ebooks (public domain); Internet Archive / Open Library and HathiTrust (only when they show "full view" or a free download, not borrow-only); OAPEN, the Directory of Open Access Books, or the publisher's or author's site (open-access and free-release editions). Only use sources that are public domain, open access, or released free by the rights holder. Never use shadow libraries or pirate PDF sites. If you find no legitimate copy, tell me, and I can supply a file I own. Meanwhile, work from what you know plus reliable sources (publisher pages, author interviews, chapter lists, well-regarded reviews), confirm the chapter structure before you rely on it, and mark coverage as *Secondary*. |
| Article / paper / web page | Fetch the full text from the URL. If it's paywalled or the fetch fails, look for an official mirror, a preprint (arXiv/SSRN), or the author's own copy. |
| YouTube / video talk | Get the transcript: `yt-dlp --skip-download --write-subs --write-auto-subs --sub-langs "en.*" --sub-format vtt -o "/tmp/yt/%(id)s.%(ext)s" "<URL>"`. Then strip the VTT timestamps and repeated lines. Also get the title, channel, upload date, duration, chapter markers, and description (`yt-dlp --dump-json`). |
| Podcast episode | Look for an official transcript (show website, Apple Podcasts, Spotify, Podscripts, the publisher). If there isn't one and the episode is on YouTube, use the YouTube route. If there's no transcript at all, work from show notes and say so. |
| Other | Get the most complete primary text available. |

3. **Declare coverage honestly.** Assign exactly one level and put it in the summary's source table:
   - **Full text**: you read or listened to the whole resource (via transcript).
   - **Partial**: you had part of it (excerpt, abstract, show notes, some chapters). Say which parts.
   - **Secondary / knowledge-based**: you had no primary text and relied on prior knowledge or secondary sources.

   If coverage is *Secondary* and you don't know the resource well, **stop and tell me** rather than producing a thin or invented summary.

4. **Hard rules for accuracy:**
   - Never invent quotes, chapter titles, statistics, studies, names, or timestamps.
   - Use quotation marks only for wording you saw in the source text or transcript. Paraphrase everything else.
   - When a claim is a speaker's or author's opinion, attribute it ("Christensen argues…", "the guest claims…") rather than stating it as fact.
   - Don't add your own opinions to the main sections. Clearly labeled context or critique belongs only in the optional "Limits & Open Questions" section.

## Phase 1: Comprehensive extraction

Before writing, take structured working notes (these aren't part of the output):
- Identify and extract **every major theme, argument, and framework**.
- Capture the **most impactful, surprising, and meaningful ideas**, not just the surface takeaways. Include counterintuitive claims, memorable examples and case studies, key data points, definitions of coined terms, and the creator's reasoning chains.
- Aim for **breadth** (cover everything important) and **depth** (explain each idea fully enough that a reader could explain it to someone else).
- Track the resource's own structure (chapters, sections, episode segments, video chapters) along with the ideas that cut across it.

Then use the guidance for your resource type:

| Type | What to extract and emphasize |
|---|---|
| **Book** | The overall thesis and how each part or chapter advances it. Named frameworks and models (with their components). Main case studies and what each one is meant to prove. How the argument evolves from beginning to end. |
| **Article / essay** | Core thesis. The argument's structure (premises → evidence → conclusion). Key evidence and examples. Objections the author anticipates and how they answer them. What prompted the piece (the debate, news, or prior work it responds to). |
| **Academic paper / report** | The research question and why it matters. Method and data (enough detail to judge credibility). Main findings with key numbers. The authors' interpretation. Limitations they state. How it relates to prior work. |
| **Podcast / interview** | Participants and their credentials. Topics in the order discussed. **Who said what**, attributed by speaker. Stories and anecdotes used as evidence. Points of disagreement or pushback. Concrete recommendations (books, tools, practices). Approximate timestamps for key moments when available. |
| **YouTube / talk / lecture** | The speaker's thesis. Segments, with timestamps if chapters exist. Describe important visuals, demos, slides, or code shown on screen, since a transcript misses these. Examples and calls to action. |

## Phase 2: Cohesive synthesis

- Organize the material into a **clear, structured narrative**, not a list of bullet fragments. Use prose paragraphs as the default. Use lists for genuinely list-like content (steps, components, criteria) and tables for comparisons or framework breakdowns.
- **Explain how the ideas connect**: what builds on what, which concept is foundational, and where the creator moves from diagnosis to prescription. The reader should finish with a holistic understanding of the creator's message, as if they had read, watched, or listened to it all.
- Organize theme by theme or section by section, whichever best reflects how the resource builds its case. For books with a strong progressive argument, follow the book's order. For interviews that wander, group by theme.

## Phase 3: Level of detail and length

- Include **definitions** of every key term or coined concept, **examples** (the creator's own where possible), and **context** (why the idea matters, what it responds to).
- Turn abstract ideas into **practical takeaways** where the material supports it.
- **Don't skip nuance.** Keep the creator's caveats, conditions, and boundary cases, and summarize arguments in enough depth to capture what the creator intended.
- **Target length** (adjust to how dense the source is; never pad):

| Source | Target summary length |
|---|---|
| Book (non-fiction, 200–400 pp) | 6,000–12,000 words |
| Long podcast / lecture (1–3 hrs) | 3,000–7,000 words |
| Video / talk (15–60 min) | 1,500–4,000 words |
| Long-form article / paper | 1,500–4,000 words |
| Short article (< 2,000 words) | 30–60% of the original's length |

## Phase 4: Output format (Markdown file → EPUB)

### 4a. Write the summary as a Markdown file

Save it as `<slug>-summary.md` (for example, `innovators-dilemma-summary.md`) in the current working directory, or wherever I specified in Notes. Use **exactly** this skeleton:

```markdown
---
title: "<Resource Title> — Deep Summary"
author: "<Original creator(s), comma-separated>"
source_type: <book | article | paper | podcast | video | other>
source_url: "<URL, ISBN, or file name>"
published: "<YYYY or YYYY-MM-DD>"
coverage: "<Full text | Partial (…) | Secondary / knowledge-based>"
summarized: "<today's date YYYY-MM-DD>"
lang: en
---

# <Resource Title>

| | |
|---|---|
| **Creator** | … |
| **Type** | … |
| **Published** | … |
| **Length** | … (pages / runtime / words) |
| **Source** | … |
| **Coverage** | … |

## Overview

<2–3 paragraphs: the resource's core purpose, its central thesis, why it matters, and how the argument is built. Someone who reads only this should know what the resource claims and why.>

## <Theme or Section 1>

### <Sub-idea>
…

## <Theme or Section 2>
…

<!-- as many H2 sections as the material needs; typically 5–12 for a book -->

## Key Frameworks & Models
<Include only if the resource has named frameworks. One H3 per framework: what it is, its components (a table works well), how to apply it, and the creator's example.>

## Notable Quotes
<Include only if you had primary text. 3–10 verbatim quotes, each with a one-line note on why it matters. Omit the section otherwise.>

## Synthesis

### Core Lessons
<The enduring takeaways, as numbered points, each explained in 2–4 sentences.>

### The Creator's Worldview
<The underlying model of the world the resource leaves the reader with, and how all the ideas above fit together.>

### Putting It Into Practice
<Concrete actions, questions to ask, or decisions this changes.>

### Limits & Open Questions
<Optional and clearly labeled: caveats the creator states, notable counterarguments or criticisms, and what the resource doesn't address. Keep this neutral.>
```

**Markdown rules (these keep the EPUB clean):**
- Each `##` (H2) becomes an EPUB chapter and a table-of-contents entry. Each `###` becomes a TOC sub-entry. Use `#` only once, for the title.
- Put a blank line before and after every list, table, blockquote, and code block.
- Indent nested lists by 4 spaces.
- Don't use images, raw HTML, `[[wiki-links]]`, or emoji headings. Standard links `[text](url)` and footnotes `[^1]` are fine.

### 4b. Convert to EPUB

Run the converter. It uses only Python-Markdown in a throwaway virtual environment:

```bash
python3 -m venv /tmp/md2epub-venv && /tmp/md2epub-venv/bin/pip install -q markdown
/tmp/md2epub-venv/bin/python {{CONVERTER_PATH}} <slug>-summary.md
```

The script strips the frontmatter (using it as EPUB metadata), fixes the blank-line and indentation problems that break Python-Markdown, splits the text into one chapter per H2, builds `nav.xhtml` and `toc.ncx`, writes the EPUB (with `mimetype` first and uncompressed), and then **checks its own output**:
- every XHTML/XML file is well-formed
- the table count in the output matches the source
- no raw Markdown remains (`**`, `- `, `1. `, `| ---`, `[[`, `](`, `#`)
- `epubcheck`, if it's installed

**If it exits non-zero, read the reported problems, fix the Markdown, and run it again until it prints "All checks passed."** Don't hand over an EPUB that failed its checks.

*If the script file is missing,* build the EPUB by hand following the same recipe:
1. Strip the frontmatter, convert wiki-links to italics, and add a blank line before list or table lines that follow text.
2. Convert with Python-Markdown using the `tables`, `sane_lists`, `fenced_code`, and `footnotes` extensions, and make the output XHTML-valid (`<br />`, `<hr />`, numeric entities).
3. Give each `<h2>` an id `sN`.
4. Write `mimetype` (stored, first), `META-INF/container.xml`, `OEBPS/content.opf` (with a `urn:uuid` identifier, title, creator, language, date, and `dcterms:modified`), `OEBPS/nav.xhtml`, the chapter XHTML files, and `OEBPS/style.css`.
5. Zip with deflate for everything except `mimetype`, then run the same checks.

*If you can't run code at all,* output the finished Markdown and tell me the EPUB step was skipped.

## Phase 5: Tone and quality bar

- **Neutral, clear, professional.** No filler, no hype, no over-positivity ("this groundbreaking book…"). Just a clear explanation of what the resource contains.
- Write for an intelligent reader who hasn't consumed the resource.
- Before finishing, re-read the summary against your Phase 1 notes and ask yourself:
  - Is any major idea missing?
  - Is each framework explained well enough to use?
  - Is every quote verbatim and every claim attributed?

## Final reply to me

Keep it brief. Include:
1. The paths to the `.md` and `.epub` files.
2. The resource type, coverage level, and word count.
3. The converter's check results (pass, or what was fixed).
4. Anything you couldn't access, or places where coverage is thin.

Don't paste the whole summary into chat unless I ask.

---

### Example inputs

- `{{RESOURCE}}` = *The Innovator's Dilemma* by Clayton Christensen
- `{{RESOURCE}}` = `~/Downloads/thinking-fast-and-slow.epub`
- `{{RESOURCE}}` = `https://paulgraham.com/greatwork.html`
- `{{RESOURCE}}` = `https://www.youtube.com/watch?v=<id>`, with `{{NOTES}}` = "focus on the practical advice"
- `{{RESOURCE}}` = Lex Fridman Podcast #<n> with <guest>, with `{{NOTES}}` = "skip the EPUB, Markdown only"
