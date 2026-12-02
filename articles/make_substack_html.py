#!/usr/bin/env python3
"""Build a paste-ready HTML version of the article for the Substack editor.

Usage: uv run --with markdown python articles/make_substack_html.py
Output: articles/thinking-in-bets-code-review.substack.html

Open the output in a browser, then use its buttons:
  Copy title / Copy subtitle  -> paste into Substack's title and subtitle fields
  Copy article body           -> paste into the Substack editor
Images point at the public GitHub copies; each one also has a marker naming the PNG to
insert if Substack does not bring the image across.
"""
import html
import re
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
SRC = HERE / "thinking-in-bets-code-review.md"
OUT = HERE / "thinking-in-bets-code-review.substack.html"
RAW = "https://raw.githubusercontent.com/ShahriyarR/thinking-in-bets-code-reviewer/main/articles/images/"


def split_front(md: str):
    """Pull the title (# line) and subtitle (first *italic* line) out of the body."""
    lines = md.splitlines()
    title = next(l[2:].strip() for l in lines if l.startswith("# "))
    subtitle = next(l.strip().strip("*") for l in lines if l.startswith("*") and l.endswith("*") and not l.startswith("**"))
    body, skipped_hr = [], False
    for l in lines:
        if l.startswith("# ") or l.strip() == f"*{subtitle}*":
            continue
        if l.strip() == "---" and not skipped_hr:
            skipped_hr = True
            continue
        if "make_figures.py" in l:  # repo-only footnote, not for readers
            continue
        body.append(l)
    return title, subtitle, "\n".join(body).strip() + "\n"


def mark_images(body_html: str) -> str:
    n = 0

    def repl(m):
        nonlocal n
        n += 1
        alt, src = m.group("alt"), m.group("src")
        name = src.split("/")[-1]
        return (f'<p class="marker">IMAGE {n} · {html.escape(name)} — if the image below didn’t paste, insert this file here. '
                f'Delete this line either way.</p>\n'
                f'<p><img src="{RAW}{name}" alt="{alt}"></p>')

    body_html = re.sub(r'<p><img alt="(?P<alt>[^"]*)" src="(?P<src>images/[^"]+)" ?/?></p>', repl, body_html)
    return body_html, n


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Substack paste: {title}</title>
<style>
  body {{ margin: 0; background: #FFF4E0; color: #111; font: 18px/1.6 Georgia, 'Times New Roman', serif; }}
  .panel {{ max-width: 760px; margin: 24px auto; padding: 20px 24px; background: #FFD60A; border: 4px solid #111;
            box-shadow: 8px 8px 0 #111; font-family: 'Helvetica Neue', Arial, sans-serif; font-size: 16px; }}
  .panel h1 {{ margin: 0 0 8px; font: 900 22px 'Arial Black', Arial, sans-serif; text-transform: uppercase; }}
  .panel ol {{ margin: 8px 0 0 20px; padding: 0; }}
  .field {{ display: flex; gap: 12px; align-items: center; margin: 10px 0; }}
  .field span {{ flex: 1; background: #fff; border: 3px solid #111; padding: 6px 10px; }}
  button {{ font: 800 14px 'Helvetica Neue', Arial, sans-serif; text-transform: uppercase; padding: 8px 14px;
            background: #A6FF5C; border: 3px solid #111; box-shadow: 4px 4px 0 #111; cursor: pointer; white-space: nowrap; }}
  button:active {{ transform: translate(3px, 3px); box-shadow: 1px 1px 0 #111; }}
  .big {{ background: #FF7AB6; font-size: 16px; padding: 12px 18px; margin-top: 8px; }}
  .ok {{ margin-left: 10px; font-weight: 800; }}
  #article {{ max-width: 760px; margin: 32px auto 80px; padding: 32px 40px; background: #fff; border: 4px solid #111; }}
  #article img {{ max-width: 100%; height: auto; display: block; }}
  #article pre {{ background: #f4f4f4; padding: 12px; overflow-x: auto; font-size: 14px; }}
  #article blockquote {{ border-left: 4px solid #111; margin: 0; padding-left: 16px; }}
  .marker {{ background: #FFD60A; border: 2px dashed #111; padding: 6px 10px; font: 700 14px 'Helvetica Neue', Arial, sans-serif; }}
</style>
</head>
<body>
<div class="panel">
  <h1>Paste into Substack</h1>
  <div class="field"><span id="title">{title}</span><button data-copy="title">Copy title</button></div>
  <div class="field"><span id="subtitle">{subtitle}</span><button data-copy="subtitle">Copy subtitle</button></div>
  <button class="big" data-copy="article">Copy article body</button><span class="ok" id="ok"></span>
  <ol>
    <li>In Substack: <b>Create new → Post</b>. Paste the title and subtitle into their fields.</li>
    <li>Click <b>Copy article body</b>, click into the Substack editor, and paste (⌘V / Ctrl+V).</li>
    <li>At each yellow <b>IMAGE</b> marker: if the figure came through, delete the marker. If not, insert that PNG from <code>articles/images/</code> there, then delete the marker.</li>
    <li>Check that the diff pasted as a code block. Then preview, and send yourself a test email.</li>
  </ol>
</div>
<div id="article">
{body}
</div>
<script>
  function copyNode(id) {{
    const node = document.getElementById(id);
    const range = document.createRange();
    range.selectNodeContents(node);
    const sel = window.getSelection();
    sel.removeAllRanges();
    sel.addRange(range);
    const ok = document.execCommand('copy');
    sel.removeAllRanges();
    return ok;
  }}
  document.querySelectorAll('button[data-copy]').forEach(b => b.addEventListener('click', () => {{
    const ok = copyNode(b.dataset.copy);
    document.getElementById('ok').textContent = ok ? 'Copied: ' + b.textContent.replace('Copy ', '') : 'Copy failed, select the text manually';
  }}));
</script>
</body>
</html>
"""


def main():
    title, subtitle, body_md = split_front(SRC.read_text())
    body_html = markdown.markdown(body_md, extensions=["fenced_code"])
    body_html, n = mark_images(body_html)
    OUT.write_text(PAGE.format(title=html.escape(title), subtitle=html.escape(subtitle), body=body_html))
    print(f"{OUT.name}: title, subtitle, {n} image markers")


if __name__ == "__main__":
    main()
