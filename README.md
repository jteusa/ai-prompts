# AI Prompts

AI prompts I use and find helpful, shared so you can adapt them.

Each prompt has its own folder. The folder holds the prompt, a README that explains what it does and how to set it up, and any helper scripts it needs. Personal details are replaced with placeholders like `{{RESOURCE}}`.

## How to use these

These prompts are starting points, not finished products. The easiest way to use one:

1. Open the prompt's folder and read its README.
2. Give the folder to your AI agent (Claude Code, Codex, Cursor, ChatGPT, and so on) and ask it to set the prompt up for you. The agent fills in the placeholders, fits the prompt to your tools, and saves it wherever you keep reusable prompts.
3. Run it, then tune it. Tell your agent what to change after the first few runs.

Example request to your agent:

> Read `prompts/<prompt-name>/` from https://github.com/jteusa/ai-prompts and adapt it to my setup. Ask me anything you can't work out yourself.

## Prompts

| Prompt | What it does |
|---|---|
| [Deep Summary → EPUB](prompts/deep-summary-to-epub/) | Turns a book, article, paper, podcast, or video into a long, faithful summary and packages it as an EPUB for your e-reader. |

## Folder layout

```text
prompts/
  <prompt-name>/
    README.md   what it does, requirements, setup, customizing
    prompt.md   the prompt itself
    ...         helper scripts, if any
```

## License

MIT. See [LICENSE](LICENSE). Use, change, and share freely.
