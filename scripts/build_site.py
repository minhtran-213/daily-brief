#!/usr/bin/env python3
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DOCS_DIR = ROOT / "docs"


def esc(s: str) -> str:
    return html.escape(s or "", quote=True)


def render_issue(issue: dict, all_dates: list) -> str:
    brief_html = "\n".join(f"<li>{esc(b)}</li>" for b in issue.get("brief", []))
    cover = issue["cover"]

    articles_map = {
        cover.get("id", "cover"): {
            "title": cover["title"],
            "topic_name": cover["topic_name"],
            "tag": cover["tag"],
            "source": cover["source"],
            "url": cover["url"],
            "summary": cover["summary"],
            "takeaways": cover.get("takeaways", []),
            "why": cover.get("why", ""),
            "color": "#c83714",
        }
    }

    pills = ['<button class="pill is-active" data-filter="all">Tất cả</button>']
    for sec in issue["sections"]:
        pills.append(
            f'<button class="pill" data-filter="{esc(sec["id"])}" style="--dot:{esc(sec["color"])}">'
            f'<span class="pill-dot"></span>{esc(sec["name"])}</button>'
        )
    pills_html = "\n".join(pills)

    sections_html = []
    for sec in issue["sections"]:
        cards = []
        for idx, it in enumerate(sec["items"]):
            aid = it.get("id") or f"{sec['id']}-{idx}"
            articles_map[aid] = {
                "title": it["title"],
                "topic_name": sec["name"],
                "tag": it.get("tag", "NEWS"),
                "source": it["source"],
                "url": it["url"],
                "summary": it["summary"],
                "takeaways": it.get("takeaways", []),
                "why": it.get("why", ""),
                "color": sec["color"],
            }
            cards.append(f"""
            <article class="story-card" data-article-id="{esc(aid)}" data-search="{esc((it['title'] + ' ' + it['summary'] + ' ' + it['source']).lower())}" tabindex="0" role="button">
              <div class="story-meta">
                <span class="story-tag">{esc(it.get('tag', 'NEWS'))}</span>
                <span class="story-source">{esc(it['source'])}</span>
              </div>
              <h3 class="story-title">{esc(it['title'])}</h3>
              <p class="story-summary">{esc(it['summary'])}</p>
              <span class="story-more">Xem chi tiết →</span>
            </article>
            """)
        angle_html = f'<p class="section-angle">{esc(sec["angle"])}</p>' if sec.get("angle") else ""
        sections_html.append(f"""
        <section class="topic-section" data-topic="{esc(sec['id'])}" style="--accent:{esc(sec['color'])}">
          <div class="section-head">
            <div class="section-title-wrap">
              <span class="section-bar"></span>
              <h2>{esc(sec['name'])}</h2>
            </div>
            <span class="section-count">{len(sec['items'])} tin</span>
          </div>
          {angle_html}
          <div class="story-grid">
            {''.join(cards)}
          </div>
        </section>
        """)

    archive_opts = "\n".join(
        f'<option value="{esc(d)}" {"selected" if d == issue["date"] else ""}>{esc(d)}</option>'
        for d in all_dates
    )
    articles_json = json.dumps(articles_map, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!doctype html>
<html lang="vi" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Daily Brief · {esc(issue['date'])}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Newsreader:ital,opsz,wght@0,6..72,500;0,6..72,600;0,6..72,700;1,6..72,400&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg: #faf8f5;
      --surface: #ffffff;
      --surface-2: #f3efe8;
      --text: #18181b;
      --muted: #52525b;
      --border: #e4e0d8;
      --brand: #c83714;
      --backdrop: rgba(15, 15, 18, 0.45);
    }}
    [data-theme="dark"] {{
      --bg: #111113;
      --surface: #18181b;
      --surface-2: #222226;
      --text: #f4f4f5;
      --muted: #a1a1aa;
      --border: #2c2c32;
      --brand: #ef532c;
      --backdrop: rgba(0, 0, 0, 0.65);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: 'Be Vietnam Pro', system-ui, sans-serif;
      line-height: 1.6;
      -webkit-font-smoothing: antialiased;
    }}
    .wrap {{ max-width: 1040px; margin: 0 auto; padding: 0 20px; }}
    .strip {{
      border-bottom: 1px solid var(--border);
      font-family: 'JetBrains Mono', monospace;
      font-size: 11px;
      letter-spacing: .06em;
      color: var(--muted);
      padding: 8px 0;
    }}
    .strip-inner {{ display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; }}
    .masthead {{ border-bottom: 2px solid var(--text); padding: 18px 0; }}
    .masthead-inner {{ display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap; }}
    .brand {{ display: flex; align-items: baseline; gap: 12px; text-decoration: none; color: inherit; }}
    .brand-name {{ font-family: 'Newsreader', Georgia, serif; font-size: 30px; font-weight: 700; letter-spacing: -.02em; }}
    .brand-date {{ font-size: 13px; color: var(--muted); font-weight: 500; }}
    .tools {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .search-input, .archive-select, .theme-btn {{
      background: var(--surface);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 6px 10px;
      font-size: 13px;
      font-family: inherit;
    }}
    .search-input {{ width: 190px; }}
    .theme-btn {{ cursor: pointer; font-weight: 500; }}
    .pills {{ display: flex; gap: 8px; flex-wrap: wrap; padding: 16px 0 8px; }}
    .pill {{
      display: inline-flex; align-items: center; gap: 6px;
      background: var(--surface); color: var(--muted);
      border: 1px solid var(--border); border-radius: 999px;
      padding: 6px 13px; font-size: 13px; font-weight: 500; cursor: pointer;
      transition: all .15s ease;
    }}
    .pill:hover {{ border-color: var(--text); color: var(--text); }}
    .pill.is-active {{ background: var(--text); color: var(--bg); border-color: var(--text); }}
    .pill-dot {{ width: 8px; height: 8px; border-radius: 50%; background: var(--dot, var(--brand)); }}
    .brief-box {{
      background: var(--surface-2);
      border-left: 3px solid var(--brand);
      border-radius: 0 8px 8px 0;
      padding: 16px 20px;
      margin: 14px 0 22px;
    }}
    .brief-kicker {{
      font-family: 'JetBrains Mono', monospace;
      font-size: 11px; font-weight: 600; letter-spacing: .08em;
      color: var(--brand); text-transform: uppercase; margin-bottom: 8px;
    }}
    .brief-box ul {{ margin: 0; padding-left: 18px; display: grid; gap: 6px; font-size: 14px; }}
    .cover {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 24px 26px;
      margin-bottom: 28px;
      cursor: pointer;
      transition: border-color .15s ease, transform .15s ease;
    }}
    .cover:hover {{ border-color: var(--brand); }}
    .cover-eyebrow {{
      display: flex; align-items: center; gap: 10px; flex-wrap: wrap;
      font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 600;
      margin-bottom: 10px;
    }}
    .kicker-accent {{ color: var(--brand); }}
    .mono-tag {{ background: var(--surface-2); padding: 2px 7px; border-radius: 4px; color: var(--muted); }}
    .cover-title {{ font-family: 'Newsreader', Georgia, serif; font-size: 28px; line-height: 1.25; margin: 0 0 12px; }}
    .cover-summary {{ margin: 0 0 12px; font-size: 15px; color: var(--text); }}
    .cover-why {{
      margin: 0 0 14px; font-size: 13.5px; color: var(--muted);
      padding-top: 10px; border-top: 1px dashed var(--border);
    }}
    .cover-link {{ display: inline-block; font-size: 13px; font-weight: 600; color: var(--brand); }}
    .topic-section {{ margin-bottom: 30px; }}
    .section-head {{
      display: flex; justify-content: space-between; align-items: center;
      border-bottom: 1px solid var(--border); padding-bottom: 8px; margin-bottom: 10px;
    }}
    .section-title-wrap {{ display: flex; align-items: center; gap: 10px; }}
    .section-bar {{ width: 4px; height: 20px; border-radius: 2px; background: var(--accent); }}
    .section-head h2 {{ font-family: 'Newsreader', Georgia, serif; font-size: 22px; margin: 0; }}
    .section-count {{ font-family: 'JetBrains Mono', monospace; font-size: 12px; color: var(--muted); }}
    .section-angle {{ margin: 0 0 14px; font-size: 13.5px; color: var(--muted); font-style: italic; }}
    .story-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: 14px; }}
    .story-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 16px;
      display: flex; flex-direction: column; gap: 8px;
      cursor: pointer;
      transition: border-color .15s ease, transform .12s ease;
    }}
    .story-card:hover {{ border-color: var(--accent); transform: translateY(-1px); }}
    .story-meta {{
      display: flex; justify-content: space-between; align-items: center; gap: 8px;
      font-family: 'JetBrains Mono', monospace; font-size: 11px;
    }}
    .story-tag {{ color: var(--accent); font-weight: 600; }}
    .story-source {{ color: var(--muted); }}
    .story-title {{ margin: 0; font-size: 15.5px; line-height: 1.4; font-weight: 600; }}
    .story-summary {{ margin: 0; font-size: 13.5px; color: var(--muted); flex: 1; }}
    .story-more {{ font-size: 12.5px; font-weight: 600; color: var(--accent); margin-top: 4px; }}
    footer {{
      border-top: 1px solid var(--border);
      padding: 20px 0 36px;
      margin-top: 24px;
      font-size: 12px;
      color: var(--muted);
    }}
    .is-hidden {{ display: none !important; }}

    /* Large Centered Reader Modal */
    .drawer-backdrop {{
      position: fixed; inset: 0; background: var(--backdrop);
      backdrop-filter: blur(4px);
      opacity: 0; pointer-events: none; transition: opacity .2s ease; z-index: 40;
    }}
    .drawer-backdrop.is-open {{ opacity: 1; pointer-events: auto; }}
    .drawer {{
      position: fixed; top: 50%; left: 50%;
      width: min(980px, 94vw); height: min(90vh, 880px);
      background: var(--surface); border: 1px solid var(--border);
      border-radius: 14px;
      transform: translate(-50%, -48%) scale(0.97);
      opacity: 0; pointer-events: none;
      transition: transform .2s cubic-bezier(.22,1,.36,1), opacity .2s ease;
      z-index: 50; display: flex; flex-direction: column; overflow: hidden;
      box-shadow: 0 24px 64px rgba(0,0,0,.28);
    }}
    .drawer.is-open {{
      transform: translate(-50%, -50%) scale(1);
      opacity: 1; pointer-events: auto;
    }}
    .drawer-head {{
      display: flex; justify-content: space-between; align-items: center; gap: 12px;
      padding: 16px 28px; border-bottom: 1px solid var(--border);
      font-family: 'JetBrains Mono', monospace; font-size: 12px;
    }}
    .drawer-close {{
      background: var(--surface-2); color: var(--text); border: 1px solid var(--border);
      border-radius: 6px; padding: 6px 12px; font-size: 12px; cursor: pointer; font-weight: 600;
    }}
    .drawer-body {{ padding: 30px 36px 40px; overflow-y: auto; flex: 1; max-width: 820px; width: 100%; margin: 0 auto; }}
    .drawer-title {{
      font-family: 'Newsreader', Georgia, serif; font-size: 32px; line-height: 1.24; margin: 0 0 20px;
    }}
    .drawer-block {{ margin-bottom: 24px; }}
    .drawer-label {{
      font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 600;
      text-transform: uppercase; letter-spacing: .07em; color: var(--muted); margin-bottom: 8px;
    }}
    .drawer-tldr {{ margin: 0; font-size: 16.5px; line-height: 1.7; color: var(--text); }}
    .drawer-list {{ margin: 0; padding-left: 20px; display: grid; gap: 10px; font-size: 15.5px; line-height: 1.65; }}
    .drawer-why {{
      background: var(--surface-2); border-left: 4px solid var(--drawer-accent, var(--brand));
      padding: 16px 18px; border-radius: 0 8px 8px 0; font-size: 15.5px; line-height: 1.65; margin: 0;
    }}
    .drawer-actions {{
      display: flex; gap: 10px; flex-wrap: wrap; padding: 16px 28px;
      border-top: 1px solid var(--border); background: var(--surface);
    }}
    @media (max-width: 640px) {{
      .drawer {{ width: 96vw; height: 92vh; border-radius: 10px; }}
      .drawer-head, .drawer-actions {{ padding: 12px 16px; }}
      .drawer-body {{ padding: 20px 18px 28px; }}
      .drawer-title {{ font-size: 24px; }}
    }}
    .btn-primary, .btn-secondary {{
      border-radius: 6px; padding: 8px 14px; font-size: 13px; font-weight: 600;
      text-decoration: none; cursor: pointer; font-family: inherit;
    }}
    .btn-primary {{ background: var(--text); color: var(--bg); border: 1px solid var(--text); }}
    .btn-secondary {{ background: var(--surface-2); color: var(--text); border: 1px solid var(--border); }}
  </style>
</head>
<body>
  <div class="strip">
    <div class="wrap strip-inner">
      <div>PERSONAL MORNING JOURNAL / {esc(issue['issue'])} / DAILY · 06:30 ICT</div>
      <div>CURATED BY ATOM FOR BIGBOSS</div>
    </div>
  </div>

  <header class="masthead">
    <div class="wrap masthead-inner">
      <a class="brand" href="index.html">
        <span class="brand-name">Daily Brief</span>
        <span class="brand-date">{esc(issue['display_date'])}</span>
      </a>
      <div class="tools">
        <input class="search-input" type="search" id="searchBox" placeholder="Tìm nhanh (Ctrl+K)...">
        <select class="archive-select" id="archiveSelect" aria-label="Chọn ngày">{archive_opts}</select>
        <button class="theme-btn" id="themeBtn" type="button">Dark</button>
      </div>
    </div>
  </header>

  <main class="wrap">
    <div class="pills" role="tablist">{pills_html}</div>

    <section class="brief-box" aria-label="Tóm tắt 60 giây">
      <div class="brief-kicker">Tóm tắt 60 giây</div>
      <ul>{brief_html}</ul>
    </section>

    <article class="cover" data-topic="{esc(cover['topic'])}" data-article-id="{esc(cover.get('id', 'cover'))}" tabindex="0" role="button">
      <div class="cover-eyebrow">
        <span class="kicker-accent">COVER STORY · #1</span>
        <span class="mono-tag">{esc(cover['topic_name'])}</span>
        <span class="mono-tag">{esc(cover['tag'])}</span>
        <span class="mono-tag">{esc(cover['source'])}</span>
      </div>
      <h1 class="cover-title">{esc(cover['title'])}</h1>
      <p class="cover-summary">{esc(cover['summary'])}</p>
      <p class="cover-why"><strong>Vì sao đáng chú ý:</strong> {esc(cover['why'])}</p>
      <span class="cover-link">Đọc phân tích chi tiết →</span>
    </article>

    {''.join(sections_html)}
  </main>

  <footer>
    <div class="wrap" style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;">
      <span>Daily Brief · Bản chạy thử nghiệm</span>
      <span>Nguồn: 23 RSS feeds đã kiểm chứng</span>
    </div>
  </footer>

  <div class="drawer-backdrop" id="drawerBackdrop"></div>
  <aside class="drawer" id="readerDrawer" aria-hidden="true">
    <div class="drawer-head">
      <span id="drawerMeta"></span>
      <button class="drawer-close" id="drawerClose" type="button">Đóng (Esc)</button>
    </div>
    <div class="drawer-body">
      <h2 class="drawer-title" id="drawerTitle"></h2>
      <div class="drawer-block">
        <div class="drawer-label">Tóm tắt cốt lõi (TL;DR)</div>
        <p class="drawer-tldr" id="drawerSummary"></p>
      </div>
      <div class="drawer-block" id="drawerTakeawaysWrap">
        <div class="drawer-label">Điểm chính</div>
        <ul class="drawer-list" id="drawerTakeaways"></ul>
      </div>
      <div class="drawer-block" id="drawerWhyWrap">
        <div class="drawer-label">Vì sao đáng quan tâm</div>
        <p class="drawer-why" id="drawerWhy"></p>
      </div>
    </div>
    <div class="drawer-actions">
      <a class="btn-primary" id="drawerLink" href="#" target="_blank" rel="noopener">Mở bài gốc →</a>
      <button class="btn-secondary" id="drawerCopy" type="button">Sao chép link gốc</button>
    </div>
  </aside>

  <script>
    const ARTICLES = {articles_json};
    const root = document.documentElement;
    const themeBtn = document.getElementById('themeBtn');
    const saved = localStorage.getItem('db-theme') || 'light';
    root.setAttribute('data-theme', saved);
    themeBtn.textContent = saved === 'dark' ? 'Light' : 'Dark';
    themeBtn.addEventListener('click', () => {{
      const next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      localStorage.setItem('db-theme', next);
      themeBtn.textContent = next === 'dark' ? 'Light' : 'Dark';
    }});

    const pills = document.querySelectorAll('.pill');
    const sections = document.querySelectorAll('.topic-section');
    pills.forEach(p => p.addEventListener('click', () => {{
      pills.forEach(x => x.classList.remove('is-active'));
      p.classList.add('is-active');
      const f = p.dataset.filter;
      sections.forEach(s => s.classList.toggle('is-hidden', f !== 'all' && s.dataset.topic !== f));
    }}));

    const archiveSelect = document.getElementById('archiveSelect');
    if (archiveSelect) {{
      archiveSelect.addEventListener('change', () => {{
        const v = archiveSelect.value;
        if (v) window.location.href = `${{v}}.html`;
      }});
    }}

    const searchBox = document.getElementById('searchBox');
    searchBox.addEventListener('input', () => {{
      const q = searchBox.value.trim().toLowerCase();
      document.querySelectorAll('.story-card').forEach(c => {{
        c.classList.toggle('is-hidden', q && !c.dataset.search.includes(q));
      }});
    }});

    const drawer = document.getElementById('readerDrawer');
    const backdrop = document.getElementById('drawerBackdrop');
    const drawerCopy = document.getElementById('drawerCopy');
    let currentUrl = '';

    function openDrawer(id) {{
      const a = ARTICLES[id];
      if (!a) return;
      currentUrl = a.url;
      drawer.style.setProperty('--drawer-accent', a.color || 'var(--brand)');
      document.getElementById('drawerMeta').textContent = `${{a.topic_name}} · ${{a.tag}} · ${{a.source}}`;
      document.getElementById('drawerTitle').textContent = a.title;
      document.getElementById('drawerSummary').textContent = a.summary;
      const ul = document.getElementById('drawerTakeaways');
      ul.innerHTML = '';
      (a.takeaways || []).forEach(t => {{
        const li = document.createElement('li');
        li.textContent = t;
        ul.appendChild(li);
      }});
      document.getElementById('drawerTakeawaysWrap').classList.toggle('is-hidden', !(a.takeaways && a.takeaways.length));
      document.getElementById('drawerWhy').textContent = a.why || '';
      document.getElementById('drawerWhyWrap').classList.toggle('is-hidden', !a.why);
      document.getElementById('drawerLink').href = a.url;
      drawerCopy.textContent = 'Sao chép link gốc';
      drawer.classList.add('is-open');
      backdrop.classList.add('is-open');
      drawer.setAttribute('aria-hidden', 'false');
    }}

    function closeDrawer() {{
      drawer.classList.remove('is-open');
      backdrop.classList.remove('is-open');
      drawer.setAttribute('aria-hidden', 'true');
    }}

    document.querySelectorAll('[data-article-id]').forEach(el => {{
      el.addEventListener('click', () => openDrawer(el.dataset.articleId));
      el.addEventListener('keydown', e => {{
        if (e.key === 'Enter' || e.key === ' ') {{ e.preventDefault(); openDrawer(el.dataset.articleId); }}
      }});
    }});
    document.getElementById('drawerClose').addEventListener('click', closeDrawer);
    backdrop.addEventListener('click', closeDrawer);
    drawerCopy.addEventListener('click', async () => {{
      try {{
        await navigator.clipboard.writeText(currentUrl);
        drawerCopy.textContent = 'Đã sao chép ✓';
      }} catch {{
        drawerCopy.textContent = currentUrl;
      }}
    }});
    document.addEventListener('keydown', e => {{
      if (e.key === 'Escape') closeDrawer();
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {{
        e.preventDefault();
        searchBox.focus();
      }}
    }});
  </script>
</body>
</html>
"""


def main():
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted(DATA_DIR.glob("*.json"), reverse=True)
    if not files:
        raise SystemExit("No issue JSON found in data/")
    all_dates = [f.stem for f in files]
    for i, f in enumerate(files):
        issue = json.loads(f.read_text(encoding="utf-8"))
        out = render_issue(issue, all_dates)
        (DOCS_DIR / f"{f.stem}.html").write_text(out, encoding="utf-8")
        if i == 0:
            (DOCS_DIR / "index.html").write_text(out, encoding="utf-8")
    print(f"Built {len(files)} issue(s) into {DOCS_DIR}")


if __name__ == "__main__":
    main()
