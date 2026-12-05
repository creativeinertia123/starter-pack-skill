---
name: converting-markdown-docs
description: Use when a Markdown file has to become PDF, Word (.docx), or standalone HTML on this Windows machine — especially when the source contains ```mermaid diagrams, Chinese text, or needs print layout with a table of contents and page numbers. Also use when pandoc errors with "Could not find executable", "Could not find Chromium", or "unexpected comma". Search terms — pandoc, mermaid-filter, typst, docx, md 转 PDF, 转 Word.
---

# Converting Markdown to PDF / Word / HTML

## What is already installed

pandoc 3.14, mermaid-filter 1.4.7 (which brings mermaid-cli 10.9.1 and puppeteer 19), typst 0.15.1. All on PATH. **Do not install or re-download anything.** GitHub direct runs at roughly 11 KB/s here, and re-fetching a Chromium costs 500 MB.

## The three commands

Run from the folder holding the `.md`. Both environment variables are required: a shell started before this machine was configured will not have them, and the failure mode is a confusing "Could not find Chromium".

Bash:

```bash
export PUPPETEER_EXECUTABLE_PATH="C:/Program Files/Google/Chrome/Application/chrome.exe"
export MERMAID_FILTER_PUPPETEER_CONFIG="$HOME/.mermaid/puppeteer-config.json"

pandoc in.md -d mmd -o out.pdf --pdf-engine=typst --toc \
  -V papersize=a4 -M margin.x=2.5cm -M margin.y=2.5cm \
  -V fontsize=11pt -V mainfont="Microsoft YaHei" -N
pandoc in.md -d mmd -o out.docx --toc
pandoc in.md -d mmd -o out.html -s --toc --embed-resources
```

PowerShell: same three pandoc lines, with `$env:PUPPETEER_EXECUTABLE_PATH = "C:/Program Files/Google/Chrome/Application/chrome.exe"` above them.

`-d mmd` is a defaults file at `%APPDATA%\pandoc\defaults\mmd.yaml` containing `filters: [mermaid-filter.cmd]`. It exists only on this machine; for a portable command write `-F mermaid-filter.cmd` instead.

Run the three conversions one after another, never in parallel: mermaid-filter writes a single `mermaid-filter.err` into the current directory and concurrent runs race on that file.

## Seven rules that each cost real time to discover

1. **Never write `-F mermaid-filter`.** pandoc on Windows ignores PATHEXT and answers `Could not find executable mermaid-filter`. Write `mermaid-filter.cmd`, or use `-d mmd`.

2. **The PDF engine is typst.** Probing `xelatex / pdflatex / lualatex / wkhtmltopdf` and concluding "no PDF engine installed" is wrong — pandoc 3.14 supports `--pdf-engine=typst` and typst is installed. Do not fall back to Chrome `--print-to-pdf`: it loses page numbers, the TOC, page-size control and proper margins, and Chrome silently refuses to write a PDF whose output filename is Chinese.

3. **`-V margin=2.5cm` breaks the build.** The typst template expects a dict and you get `error: unexpected comma` pointing at `margin: (: ,)`. Use `-M margin.x=2.5cm -M margin.y=2.5cm`.

4. **The fence must be ```` ```mermaid ````.** mermaid-filter returns early on any code block without that class. Rendered output is a base64 data URI by default, which pandoc embeds into PDF, docx and standalone HTML alike, so no extra flags are needed per target.

5. **Chinese needs no setup, but looks like 宋体.** typst falls back to a CJK font automatically. For uniform 微软雅黑 add `-V mainfont="Microsoft YaHei"` — note this also switches Latin text to YaHei. Put `lang: zh-CN` in the frontmatter.

6. **`mermaid-filter.err` appears in the cwd after every run.** It is the filter's stderr sink, not a failure signal. Leave it alone; do not debug it.

7. **`-N` double-numbers headings that already carry numbers.** `## 1.1 目标` plus `-N` renders `1.1 1.1 目标`. Numbers typed into the heading are never stripped. Either drop `-N` and number by hand, or keep `-N` and leave the heading plain.

## Verify the diagram actually landed

Structural checks are enough; do not claim success from exit code 0 alone.

```bash
# docx — image must be in word/media/
unzip -l out.docx | grep word/media

# docx TOC — a Word field, not visible text; grepping for 目录 proves nothing
unzip -p out.docx word/document.xml | grep -o 'TOC .o[^<]*'

# html — must contain an inlined image
grep -c 'data:image/png' out.html

# pdf — render page 1 and look at it
uv run --quiet --index-url https://pypi.tuna.tsinghua.edu.cn/simple \
  --with pymupdf python -c "import pymupdf;d=pymupdf.open('out.pdf');print('pages',d.page_count,'imgs',len(d[0].get_images()));d[0].get_pixmap(dpi=110).save('page1.png')"
```

Printing Chinese extracted from a PDF to this Git Bash console raises `UnicodeEncodeError: 'gbk' codec can't encode character`. Do not judge Chinese rendering from stdout — render a page to PNG and look at it, or write the text to a file.

If a diagram still renders as literal text, the fence class is wrong — go back to rule 4.

## Common mistakes

| Symptom | Cause | Fix |
| --- | --- | --- |
| `Could not find executable mermaid-filter` | bare name, no `.cmd` | `-F mermaid-filter.cmd` or `-d mmd` |
| `Could not find Chromium (rev. 1108766)` | `PUPPETEER_EXECUTABLE_PATH` unset | export it as above |
| `error: unexpected comma` at `margin: (: ,)` | `-V margin=<string>` | `-M margin.x=` / `-M margin.y=` |
| Concluded "no PDF engine" | only checked LaTeX tools | `--pdf-engine=typst` |
| PDF has no page numbers or TOC | went through Chrome `--print-to-pdf` | use typst |
| Heading renders as `1.1 1.1 目标` | `-N` plus a heading that already has numbers | drop `-N`, or strip numbers from headings |
| `UnicodeEncodeError: 'gbk' codec` | printing Chinese to this console | write to a file, or render a page to PNG |
| Chrome writes "N bytes" but no file appears | Chinese output filename | write ASCII name, rename after |
| Chinese path gives ENOENT in Git Bash or node | non-ASCII filename in that tool | rename to ASCII, or operate from Python |
| `[WARNING] Could not load translations for zh-CN` | pandoc's zh-CN terms are incomplete | ignore; output is unaffected |

## Deeper reference

`references/troubleshooting.md` — verbatim error text and fixes, the full mermaid-filter environment and per-block option table, docx styling via `--reference-doc`, and HTML self-containment notes.
