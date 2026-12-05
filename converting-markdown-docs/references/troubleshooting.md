# Troubleshooting and options

## Verbatim errors, and what actually causes them

### `Could not find executable mermaid-filter`

```
Error running filter 'mermaid-filter':
Could not find executable mermaid-filter
```

pandoc does not consult PATHEXT on Windows, so the `.cmd` shim sitting next to the bare shell script is invisible. Write `mermaid-filter.cmd`. Verified both ways: bare name always fails, `.cmd` always works.

### `Could not find Chromium (rev. 1108766)`

```
Error: Could not find Chromium (rev. 1108766). This can occur if either
 1. you did not perform an installation before running the script (e.g. `npm install`) or
 2. your cache path is incorrectly configured (which is: C:\Users\<you>\.cache\puppeteer).
```

puppeteer 19.11.1 was built against Chrome 113 and looks for it in its own cache. The system Chrome is 158, so puppeteer must be pointed at it explicitly. Two environment variables do that; they are set at user scope in the registry, but any process started before that change — including a long-lived terminal or an IDE — will not see them. Export them inline in scripts and one-off commands.

Note the `~/.cache/puppeteer` directory is now empty on purpose. Do not let anything recreate a partial download there; it only produces this same error.

### `error: unexpected comma`

```
error: unexpected comma
    ┌─ \\?\C:\path\to\doc.typ:146:13
    │
146 │   margin: (: ,),
    │              ^
```

`-V margin=2.5cm` is fed into a template that expects a dict:

```
$if(margin)$
  margin: ($for(margin/pairs)$$margin.key$: $margin.value$,$endfor$),
```

A bare string produces `(: ,)`. Use `-M margin.x=2.5cm -M margin.y=2.5cm` or put a `margin:` mapping in the YAML frontmatter.

### Warnings that are safe to ignore

```
[WARNING] Could not load translations for zh-CN
[WARNING] The term Abstract has no translation defined.
[WARNING] The term Table has no translation defined.
```

pandoc's typst and docx writers have incomplete zh-CN term translations. Output is unaffected.

### `Puppeteer old Headless deprecation warning`

Long yellow banner on stderr. Chrome still honours `--headless`, so it is noise. It lands in `mermaid-filter.err`, not in your document.

## mermaid-filter environment variables

| Variable | Default | Meaning |
| --- | --- | --- |
| `MERMAID_FILTER_PUPPETEER_CONFIG` | `./.puppeteer.json` | JSON passed to mmdc `-p`; holds `executablePath` and launch args |
| `MERMAID_FILTER_CMD_MMDC` | resolved from `node_modules/.bin` | replace the mmdc binary |
| `MERMAID_FILTER_MERMAID_CONFIG` | `./.mermaid-config.json` | JSON passed to mmdc `-c`, mermaid render config |
| `MERMAID_FILTER_MERMAID_CSS` | `./.mermaid.css` | CSS passed to mmdc `-C` |
| `MERMAID_FILTER_WIDTH` | `800` | viewport width |
| `MERMAID_FILTER_FORMAT` | `png` | `png`, `svg`, `pdf` |
| `MERMAID_FILTER_LOC` | `inline` | `inline` (base64 data URI), `imgur`, or a directory path |
| `MERMAID_FILTER_THEME` | `default` | mermaid theme |
| `MERMAID_FILTER_BACKGROUND` | `white` | background colour |
| `MERMAID_FILTER_SCALE` | `1` | render scale factor |
| `MERMAID_FILTER_IMAGE_CLASS` | empty | class applied to the emitted image |

Any of these can also be set per code block as an attribute, which beats the env var:

````markdown
```{.mermaid width=1400 theme=neutral scale=2}
flowchart LR
  A --> B
```
````

For a document with many large diagrams, `MERMAID_FILTER_LOC=diagrams` writes PNGs into `./diagrams/` instead of inlining megabytes of base64. Docx and PDF still build, and the images stay inspectable.

The puppeteer config used on this machine:

```json
{
  "executablePath": "C:/Program Files/Google/Chrome/Application/chrome.exe",
  "headless": true,
  "args": ["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage",
           "--disable-gpu", "--hide-scrollbars", "--font-render-hinting=none"]
}
```

Forward slashes matter. A backslash written through a shell heredoc collapses to a single `\` and JSON rejects it with `Bad escaped character`.

## Typst template variables

`pandoc -D typst` prints the template. The variables that are actually useful and actually work:

| Flag | Effect |
| --- | --- |
| `--pdf-engine=typst` | selects the engine |
| `-V papersize=a4` | paper size (`a4`, `us-letter`, `a5`, …) |
| `-M margin.x=2.5cm -M margin.y=2.5cm` | page margins, dict form only |
| `-V fontsize=11pt` | base size; pass a typst length including the unit |
| `-V mainfont="Microsoft YaHei"` | single font name, replaces the Latin default too |
| `-V mainfont="SimSun"` | serif Chinese alternative |
| `--toc --toc-depth=2` | table of contents |
| `-N` | section numbering |
| `-V page-numbering="1"` | footer numbering scheme; `none` removes it |
| `-V section-numbering="1.1"` | numbering depth |

Removing the fallback guesswork: `typst fonts` lists what the engine can see. On this machine that includes `Microsoft YaHei`, `Microsoft YaHei UI`, `SimSun`, `SimHei`, `NSimSun`, `DengXian`, `SimSun-ExtB`.

## Word output

Default docx inherits Calibri and pandoc's stock styles; Chinese falls back to whatever Word picks. To control it properly, generate a reference document once and keep it:

```bash
pandoc -o reference.docx --print-default-data-file reference.docx
# edit reference.docx styles in Word: Normal, Heading 1-3, Title, Table
pandoc in.md -d mmd -o out.docx --reference-doc=reference.docx
```

`--toc` on docx relies on the `TOC Heading` style in that reference document. If the TOC comes out empty, the reference doc is missing it — open Word, type a TOC field, save.

Tables in docx are untouched by CSS; borders come from the `Table` style in the reference document.

## HTML output

`-s` (standalone) is required for a full document; without it pandoc emits a fragment. `--embed-resources` folds the mermaid base64 into the single file so it stands alone with no sidecar images.

Do not pass `--css=/dev/null` as a way to suppress styling — pandoc tries to fetch it and warns `Could not fetch resource nul`. Omit `--css` entirely, or point it at a real stylesheet.

## Chinese filenames

Several tools on this machine mishandle non-ASCII paths:

- Chrome `--print-to-pdf` prints a byte count but writes nothing when the target name is Chinese. Write an ASCII name first, then rename.
- Git Bash `ls` and `node -e "fs.readFileSync('中文名')"` can both throw ENOENT on files that plainly exist. Use Python with a Windows path, or rename to ASCII for the duration.

The typst path itself is fine with Chinese output names — pandoc writes the PDF directly and does not route through Chrome.

## Why typst beats the Chrome fallback

Chrome `--print-to-pdf` does embed the mermaid image and renders Chinese, so it looks like a viable shortcut. What it silently gives up: page numbers, table of contents, section numbering, A4/page-size control, real page margins, and document metadata. For anything handed to a reader, use typst.
