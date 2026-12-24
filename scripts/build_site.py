#!/usr/bin/env python3
"""共产合作社区官网 · 零依赖静态站点生成器

读取 content/*.json，生成 dist/ 纯静态多页站点。
输出纯静态站点 dist/，供 GitHub Pages 发布使用（项目子路径 /GongChan-Community-Page）。
"""
import json
import os
import shutil
import tempfile
import html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, 'dist')
SITE_URL = os.environ.get('SITE_URL', 'https://gongchan-community.github.io/GongChan-Community-Page').rstrip('/')
BASE_PATH = os.environ.get('BASE_PATH', '/GongChan-Community-Page').rstrip('/')
DESIGNER = 'WuBarlynn'


def esc(s):
    return html.escape(str(s), quote=True)


def load_json(name):
    with open(os.path.join(ROOT, 'content', name), encoding='utf-8') as f:
        return json.load(f)


SITE = load_json('site.json')
RECRUIT = load_json('recruitment.json')
MEMBERS = load_json('members.json')
GALLERY = load_json('gallery.json')

GALLERY_ITEMS = []
for g in GALLERY:
    stem = os.path.splitext(g['file'])[0]
    GALLERY_ITEMS.append({
        'no': g['no'],
        'src': f'/assets/img/gallery/{stem}.jpg',
        'credit': g['credit'],
    })

QQ_GROUP = SITE['contact']['qqGroupUrl']
QQ_NUMBER = SITE['contact']['qq']


# --------------------------------------------------------------------------
# 共享片段
# --------------------------------------------------------------------------
def head(title, desc, path, og_type='website'):
    canonical = SITE_URL + path
    return f'''<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">
  <meta name="author" content="{DESIGNER}">
  <meta name="theme-color" content="#C32B1E">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="{og_type}">
  <meta property="og:site_name" content="共产合作社区">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{SITE_URL}/assets/img/ui/og.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" type="image/svg+xml" href="/assets/img/ui/favicon.svg">
  <link rel="icon" type="image/png" sizes="32x32" href="/assets/img/ui/favicon-32.png">
  <link rel="icon" type="image/png" sizes="16x16" href="/assets/img/ui/favicon-16.png">
  <link rel="icon" href="/assets/img/ui/favicon.ico" sizes="any">
  <link rel="apple-touch-icon" href="/assets/img/ui/apple-touch-icon.png">
  <link rel="mask-icon" href="/assets/img/ui/safari-pinned-tab.svg" color="#C32B1E">
  <link rel="stylesheet" href="/assets/fonts/fonts.css">
  <link rel="stylesheet" href="/assets/css/site.css">
  <script>document.documentElement.classList.add('js');</script>
</head>
<body>
  <a class="skip-link" href="#main">跳到主要内容</a>'''


def topbar():
    items = [
        '共产合作社区 · 招新进行中',
        '一起玩乐，一起创造',
        '建筑 / 生电 / 零基础新手',
        '资源共享，互相帮助',
        '欢迎新伙伴加入合作社',
    ]
    group = '\n'.join(f'        <span class="item">{x}</span>' for x in items)
    return f'''
  <div class="topbar" aria-hidden="true">
    <div class="topbar-track">
      <div class="ticker-group">
{group}
      </div>
      <div class="ticker-group">
{group}
      </div>
    </div>
  </div>'''


NAV_ITEMS = [
    ('home', '/', '首页'),
    ('gallery', '/gallery/', '画廊'),
    ('members', '/members/', '成员'),
    ('join', '/join/', '加入我们'),
]


def header(active):
    links = []
    for key, href, label in NAV_ITEMS:
        cls = ' class="is-active"' if key == active else ''
        links.append(f'        <a href="{href}"{cls}>{label}</a>')
    return f'''
  <header class="site-header" id="siteHeader">
    <div class="wrap header-inner">
      <a class="brand" href="/" aria-label="共产合作社区 首页">
        <span class="brand-mark" aria-hidden="true">共</span>
        <span class="brand-text">
          <strong>共产合作社区</strong>
          <em>COMMUNIST COOPERATIVE COMMUNITY</em>
        </span>
      </a>
      <nav class="nav" id="nav" aria-label="主导航">
{chr(10).join(links)}
      </nav>
      <div class="header-cta">
        <a class="btn btn-primary btn-sm" href="{QQ_GROUP}" target="_blank" rel="noopener">加入审核群 <span aria-hidden="true">↗</span></a>
        <button class="menu-btn" id="menuBtn" type="button" aria-expanded="false" aria-controls="nav">菜单</button>
      </div>
    </div>
  </header>'''


def footer():
    return f'''
  <footer class="site-footer">
    <div class="wrap">
      <div class="footer-grid">
        <div class="footer-brand">
          <a class="brand brand--footer" href="/" aria-label="共产合作社区 首页">
            <span class="brand-mark" aria-hidden="true">共</span>
            <span class="brand-text"><strong>共产合作社区</strong><em>COMMUNIST COOPERATIVE COMMUNITY</em></span>
          </a>
          <h2>一起玩乐，一起创造。</h2>
          <p>共产合作社区 · 建筑 / 生电 / 零基础新手 · 招新进行中。</p>
        </div>
        <div class="footer-col">
          <h3>站内导航</h3>
          <ul>
            <li><a href="/">首页</a></li>
            <li><a href="/gallery/">画廊</a></li>
            <li><a href="/members/">成员</a></li>
            <li><a href="/join/">加入我们</a></li>
          </ul>
        </div>
        <div class="footer-col">
          <h3>找到我们</h3>
          <ul>
            <li><a href="{QQ_GROUP}" target="_blank" rel="noopener">审核群 · qm.qq.com/q/8CIDtGEg5a</a></li>
            <li><span>游戏内 / QQ：Yugut_ · {QQ_NUMBER}</span></li>
          </ul>
        </div>
        <div class="footer-col">
          <h3>社区说明</h3>
          <ul>
            <li><span>作品摄影 / 制作署名见画廊</span></li>
            <li><span>头像来源：Minotar（Minecraft 正版皮肤）</span></li>
            <li><span>招新进行中，欢迎加入我们</span></li>
          </ul>
        </div>
      </div>
      <div class="footer-bottom">
        <span>© 2026 共产合作社区</span>
        <span class="footer-credit">网站设计：{DESIGNER}</span>
      </div>
    </div>
  </footer>'''

def ticker():
    block = '<span>我们在寻找</span><i>✦</i><span>建筑达人</span><i>✦</i><span>生电高手</span><i>✦</i><span>零基础新手</span><i>✦</i>'
    return f'''
  <div class="ticker" aria-hidden="true">
    <div class="ticker-track">
      <div class="ticker-group">{block * 2}</div>
      <div class="ticker-group">{block * 2}</div>
    </div>
  </div>'''


def shot(idx, item, hidden=False, lazy=True):
    alt = item.get('alt') or f"共产合作社区画廊作品 {item['no']}，{item['credit']}"
    loading = ' loading="lazy"' if lazy else ''
    hid = ' hidden' if hidden else ''
    return f'''          <figure class="shot reveal"{hid}>
            <button class="shot-btn" type="button" data-index="{idx}" aria-label="查看作品 {esc(item['no'])}，{esc(item['credit'])}">
              <img src="{item['src']}" alt="{esc(alt)}" width="1100" height="619"{loading}>
              <span class="shot-no">{esc(item['no'])}</span>
              <span class="shot-meta"><span>{esc(item['credit'])}</span><span class="shot-zoom">放大 ↗</span></span>
            </button>
          </figure>'''


def member_wall():
    cells = []
    for i, m in enumerate(MEMBERS, 1):
        cells.append(f'''        <div class="member" title="{esc(m['name'])}">
          <img src="/assets/img/avatars/{esc(m['uuid'])}.png" alt="" width="42" height="42" loading="lazy">
          <span class="mname">{esc(m['name'])}</span>
          <span class="midx">{i:02d}</span>
        </div>''')
    return '\n'.join(cells)


SEEK_STYLE = {
    'builder': {
        'bg': 'var(--red)', 'fg': 'var(--paper)', 'cut': 'var(--red)',
        'icon': '''<svg viewBox="0 0 16 16" shape-rendering="crispEdges">
                  <rect x="7" y="1" width="2" height="2" fill="currentColor"/>
                  <rect x="3" y="4" width="10" height="2" fill="currentColor"/>
                  <rect x="2" y="6" width="12" height="2" fill="currentColor"/>
                  <rect x="2" y="8" width="12" height="6" fill="currentColor"/>
                  <rect x="4" y="10" width="2" height="2" fill="var(--cut)"/>
                  <rect x="10" y="10" width="2" height="2" fill="var(--cut)"/>
                  <rect x="7" y="11" width="2" height="1.5" fill="var(--cut)"/>
                </svg>''',
    },
    'redstone': {
        'bg': 'var(--yellow)', 'fg': 'var(--ink)', 'cut': 'var(--yellow)',
        'icon': '''<svg viewBox="0 0 16 16" shape-rendering="crispEdges">
                  <rect x="7" y="8" width="2" height="7" fill="currentColor"/>
                  <rect x="5" y="14" width="6" height="1.5" fill="currentColor"/>
                  <rect x="5" y="3" width="6" height="6" fill="currentColor"/>
                  <rect x="7" y="5" width="2" height="2" fill="var(--cut)"/>
                  <rect x="7" y="1" width="2" height="1.5" fill="currentColor"/>
                  <rect x="2" y="4" width="2" height="2" fill="currentColor"/>
                  <rect x="12" y="4" width="2" height="2" fill="currentColor"/>
                </svg>''',
    },
    'newcomer': {
        'bg': 'var(--green)', 'fg': 'var(--paper)', 'cut': 'var(--green)',
        'icon': '''<svg viewBox="0 0 16 16" shape-rendering="crispEdges">
                  <rect x="7" y="9" width="2" height="6" fill="currentColor"/>
                  <rect x="6" y="13" width="4" height="2" fill="currentColor"/>
                  <rect x="3" y="4" width="4" height="3" fill="currentColor"/>
                  <rect x="9" y="6" width="4" height="3" fill="currentColor"/>
                  <rect x="5" y="7" width="6" height="3" fill="currentColor"/>
                </svg>''',
    },
}


def seek_cards():
    cards = []
    for i, s in enumerate(RECRUIT['seeking']):
        st = SEEK_STYLE[s['key']]
        tags = ''.join(f'<span>{esc(t)}</span>' for t in s['tags'])
        cards.append(f'''          <article class="seek-card reveal" style="--d:{i * 0.06:.2f}s">
            <div class="seek-top">
              <span class="seek-ico" style="--bg:{st['bg']};--fg:{st['fg']};--cut:{st['cut']}" aria-hidden="true">
                {st['icon']}
              </span>
              <span class="seek-no" aria-hidden="true">{i + 1:02d}</span>
            </div>
            <span class="seek-role">{esc(s['role'])} · {esc(s['roleEn'])}</span>
            <h3>{esc(s['headline'])}</h3>
            <p>{esc(s['body'])}</p>
            <div class="seek-tags">{tags}</div>
          </article>''')
    return '\n'.join(cards)


def provide_cards():
    ids = ['A / COMMUNITY', 'B / SHARING']
    cards = []
    for i, o in enumerate(RECRUIT['offers']):
        cards.append(f'''            <article class="provide reveal" style="--d:{0.04 + i * 0.06:.2f}s">
              <span class="p-idx">{ids[i]}</span>
              <h3>{esc(o['title'])}</h3>
              <p>{esc(o['body'])}</p>
            </article>''')
    return '\n'.join(cards)


def qr_card():
    return f'''        <aside class="qr-card reveal" style="--d:.08s" aria-label="审核群二维码">
          <div class="qr-frame">
            <img src="/assets/img/ui/qq-group-qr.png" alt="共产合作社区审核群 QQ 群二维码" width="496" height="496" loading="lazy">
          </div>
          <h3 class="qr-title">扫码加入审核群</h3>
          <p class="qr-sub">用手机 QQ 扫描二维码，或直接访问下方链接。</p>
          <p class="qr-url">{QQ_GROUP}</p>
        </aside>'''


def join_copy():
    return f'''        <div class="join-copy">
          <div class="sec-kicker reveal"><span>( 05 )</span><span>JOIN THE COOPERATIVE</span></div>
          <h2 id="joinTitle" class="reveal">想与志同道合的<br>友人一起冒险？</h2>
          <p class="join-lede reveal">如果你对建筑和生电充满热情，欢迎联系 Yugut_，或直接扫码进入审核群。我们在合作社等你。</p>
          <div class="contact-line reveal">
            <span class="chip">QQ {QQ_NUMBER} <button class="copy-btn" id="copyQQ" type="button" data-qq="{QQ_NUMBER}">复制</button></span>
          </div>
          <div class="join-actions reveal">
            <a class="btn btn-yellow" href="{QQ_GROUP}" target="_blank" rel="noopener">加入审核群 <span aria-hidden="true">↗</span></a>
          </div>
        </div>'''

# --------------------------------------------------------------------------
# 页面
# --------------------------------------------------------------------------
def page_home():
    shots = '\n'.join(shot(i, item) for i, item in enumerate(GALLERY_ITEMS))
    gallery_json = json.dumps(GALLERY_ITEMS, ensure_ascii=False)
    return f'''{head('共产合作社区 · 招新进行中', SITE['description'], '/')}
{topbar()}
{header('home')}

  <main id="main">
    <section class="hero wrap" id="top" aria-labelledby="heroTitle">
      <div class="hero-copy">
        <div class="eyebrow">
          <span class="tag-yellow">合作社招新中</span>
          <span class="mono-note">COMMUNIST COOPERATIVE COMMUNITY</span>
        </div>
        <h1 id="heroTitle">
          <span class="line">共产</span>
          <span class="line"><span class="hl">合作</span></span>
          <span class="line outline">社区</span>
        </h1>
        <p class="lede-q">你是否热爱沙盒建造，<br>享受与朋友们一起打造属于自己的虚拟世界？</p>
        <p class="lede-a">现在，我们的社区正在寻找更多有才华的玩家加入——如果你擅长建筑或者生电，我们热烈欢迎你的加入！</p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="{QQ_GROUP}" target="_blank" rel="noopener">申请加入 <span aria-hidden="true">↗</span></a>
          <a class="btn" href="#gallery">看看我们的作品 <span aria-hidden="true">↓</span></a>
        </div>
        <dl class="stats">
          <div class="stat"><dt>成员</dt><dd><b>21</b><span>成员</span></dd></div>
          <div class="stat"><dt>画廊作品</dt><dd><b>{len(GALLERY_ITEMS)}</b><span>幅作品</span></dd></div>
          <div class="stat"><dt>招新方向</dt><dd><b>03</b><span>个方向</span></dd></div>
        </dl>
      </div>
      <div class="hero-visual">
        <div class="hero-block" aria-hidden="true"></div>
        <div class="hero-dots" aria-hidden="true"></div>
        <figure class="poster-frame">
          <span class="tape" aria-hidden="true"></span>
          <img src="/assets/img/ui/hero.jpg" alt="社区成员的建筑截图" width="1400" height="788" fetchpriority="high">
          <figcaption class="frame-cap"><span>FIG. 01</span><span>合作社成员截图</span></figcaption>
        </figure>
        <div class="stamp" aria-hidden="true">
          <strong>火热<br>招新中</strong>
          <small>RECRUITING</small>
        </div>
        <figure class="mini-frame">
          <img src="/assets/img/gallery/showcase12.jpg" alt="社区成员作品截图" width="1100" height="619" loading="lazy">
          <figcaption class="mini-cap">FIG. 02 — 一隅</figcaption>
        </figure>
      </div>
    </section>

{ticker()}

    <section class="section seek" id="seek" aria-labelledby="seekTitle">
      <div class="wrap">
        <header class="sec-head reveal">
          <div class="sec-kicker"><span>( 01 )</span><span>WHO WE ARE LOOKING FOR</span></div>
          <div class="sec-title-row">
            <h2 id="seekTitle">我们在寻找</h2>
            <p>无论你是已经独当一面的建筑或生电玩家，还是完全没接触过这个游戏的新朋友，这里都有你的位置。</p>
          </div>
        </header>
        <div class="seek-grid">
{seek_cards()}
        </div>
      </div>
    </section>

    <section class="section about on-ink" id="about" aria-labelledby="aboutTitle">
      <div class="wrap about-grid">
        <div class="about-copy">
          <div class="sec-kicker light reveal"><span>( 02 )</span><span>WHAT WE SHARE</span></div>
          <h2 id="aboutTitle" class="reveal">一起玩乐，<br><span class="outline-light">一起创造。</span></h2>
          <p class="about-sub reveal">没有任何压力，只有乐趣！</p>
          <blockquote class="about-quote reveal">
            “现在，我们的社区正在寻找更多有才华的玩家加入！如果你擅长建筑或者生电，我们热烈欢迎你的加入。”
          </blockquote>
          <div class="provide-grid">
{provide_cards()}
          </div>
        </div>
        <div class="poster-stack reveal" style="--d:.08s">
          <figure class="poster-card">
            <span class="poster-tape" aria-hidden="true"></span>
            <img src="/assets/img/ui/poster-2.jpg" alt="共产合作社区招新海报 2" width="1200" height="675" loading="lazy">
            <figcaption><b>PROMOTION 02</b><span>RECRUITING</span></figcaption>
          </figure>
          <figure class="poster-card">
            <span class="poster-tape" aria-hidden="true"></span>
            <img src="/assets/img/ui/poster-1.jpg" alt="共产合作社区招新海报 1" width="1200" height="675" loading="lazy">
            <figcaption><b>PROMOTION 01</b><span>RECRUITING</span></figcaption>
          </figure>
        </div>
      </div>
    </section>

    <section class="section gallery" id="gallery" aria-labelledby="galleryTitle">
      <div class="wrap">
        <header class="sec-head reveal">
          <div class="sec-kicker"><span>( 03 )</span><span>GALLERY · MEMBER WORKS</span></div>
          <div class="sec-title-row">
            <h2 id="galleryTitle">画廊</h2>
            <div class="gallery-head-meta">
              <p>来自合作社成员们的一张张截图与一件件作品，记录了我们一起建造与创造的时光。</p>
              <span class="gallery-count">{len(GALLERY_ITEMS)} WORKS / {len(GALLERY_ITEMS)} 幅作品</span>
              <a class="text-link" href="/gallery/">进入完整画廊 →</a>
            </div>
          </div>
        </header>
        <div class="gallery-grid" id="galleryGrid">
{shots}
        </div>
        <div class="gallery-more">
          <button class="btn btn-outline" id="toggleGallery" type="button" hidden>查看全部 {len(GALLERY_ITEMS)} 幅作品 <span aria-hidden="true">↓</span></button>
        </div>
      </div>
    </section>

    <section class="section members" id="members" aria-labelledby="membersTitle">
      <div class="wrap">
        <header class="sec-head reveal">
          <div class="sec-kicker"><span>( 04 )</span><span>COOP MEMBERS</span></div>
          <div class="sec-title-row">
            <h2 id="membersTitle">成员</h2>
            <p>21 位伙伴，一起搭建、研究、聊天和闲逛。名单按原名单顺序排列。</p>
          </div>
        </header>
        <div class="member-wall">
{member_wall()}
        </div>
        <div class="member-note">
          <span>21 MEMBERS · 按原名单顺序</span>
          <span>头像来自 Minotar（Minecraft 正版皮肤）</span>
        </div>
      </div>
    </section>

    <section class="section join" id="join" aria-labelledby="joinTitle">
      <div class="wrap join-grid">
{join_copy()}
{qr_card()}
      </div>
    </section>
  </main>
{footer()}

  <div class="lightbox" id="lightbox" role="dialog" aria-modal="true" aria-label="作品查看" hidden>
    <div class="lb-top">
      <span id="lbCounter">01 / {len(GALLERY_ITEMS)}</span>
      <button class="lb-close" id="lbClose" type="button" aria-label="关闭作品查看">关闭 ✕</button>
    </div>
    <button class="lb-nav lb-prev" id="lbPrev" type="button" aria-label="上一幅作品">←</button>
    <div class="lb-stage"><img id="lbImg" src="" alt=""></div>
    <button class="lb-nav lb-next" id="lbNext" type="button" aria-label="下一幅作品">→</button>
    <div class="lb-cap" id="lbCap"></div>
  </div>

  <script>window.GALLERY = {gallery_json};</script>
  <script src="/assets/js/app.js"></script>
</body>
</html>
'''


def page_gallery():
    shots = '\n'.join(shot(i, item) for i, item in enumerate(GALLERY_ITEMS))
    gallery_json = json.dumps(GALLERY_ITEMS, ensure_ascii=False)
    return f'''{head('画廊 · 共产合作社区', f'共产合作社区画廊：{len(GALLERY_ITEMS)} 幅来自社区成员的截图与作品，记录了一起建造与创造的时光。', '/gallery/')}
{topbar()}
{header('gallery')}

  <main id="main">
    <section class="page-head" id="top" aria-labelledby="pageTitle">
      <div class="wrap inner">
        <div>
          <div class="eyebrow">
            <span class="tag-yellow">GALLERY</span>
            <span class="mono-note">MEMBER WORKS · {len(GALLERY_ITEMS)} WORKS</span>
          </div>
          <h1 id="pageTitle"><span class="line"><span class="hl">画廊</span></span></h1>
          <div class="page-meta">
            <span class="page-tag red">{len(GALLERY_ITEMS)} 幅作品</span>
            <span class="page-tag">16:10 作品墙</span>
            <span class="page-tag">点击放大 · 署名保留</span>
          </div>
        </div>
        <p class="page-desc">来自合作社成员们的一张张截图与一件件作品，记录了一起建造与创造的时光。点击任意作品可放大查看，摄影与制作署名逐张保留。</p>
      </div>
    </section>

    <section class="section gallery" aria-label="全部作品">
      <div class="wrap">
        <header class="section-head-simple reveal">
          <h2>全部作品</h2>
          <p>{len(GALLERY_ITEMS)} 幅作品 · 摄影 / 创作署名见每张图片</p>
        </header>
        <div class="gallery-grid" id="galleryGrid">
{shots}
        </div>
      </div>
    </section>
  </main>
{footer()}

  <div class="lightbox" id="lightbox" role="dialog" aria-modal="true" aria-label="作品查看" hidden>
    <div class="lb-top">
      <span id="lbCounter">01 / {len(GALLERY_ITEMS)}</span>
      <button class="lb-close" id="lbClose" type="button" aria-label="关闭作品查看">关闭 ✕</button>
    </div>
    <button class="lb-nav lb-prev" id="lbPrev" type="button" aria-label="上一幅作品">←</button>
    <div class="lb-stage"><img id="lbImg" src="" alt=""></div>
    <button class="lb-nav lb-next" id="lbNext" type="button" aria-label="下一幅作品">→</button>
    <div class="lb-cap" id="lbCap"></div>
  </div>

  <script>window.GALLERY = {gallery_json};</script>
  <script src="/assets/js/app.js"></script>
</body>
</html>
'''


def page_members():
    return f'''{head('成员 · 共产合作社区', '共产合作社区 21 位成员名单。', '/members/')}
{topbar()}
{header('members')}

  <main id="main">
    <section class="page-head" id="top" aria-labelledby="pageTitle">
      <div class="wrap inner">
        <div>
          <div class="eyebrow">
            <span class="tag-yellow">MEMBERS</span>
            <span class="mono-note">COOP MEMBERS · 21 MEMBERS</span>
          </div>
          <h1 id="pageTitle"><span class="line"><span class="hl">成员</span></span></h1>
          <div class="page-meta">
            <span class="page-tag red">21 位成员</span>
            <span class="page-tag">按原名单顺序</span>
            <span class="page-tag">头像来自 Minotar</span>
          </div>
        </div>
        <p class="page-desc">21 位伙伴，一起搭建、研究、聊天和闲逛。名单按原名单顺序排列，一位不少。</p>
      </div>
    </section>

    <section class="section members members-page" aria-label="成员名单">
      <div class="wrap">
        <div class="member-wall">
{member_wall()}
        </div>
        <div class="member-note">
          <span>21 MEMBERS · 按原名单顺序</span>
          <span>头像来自 Minotar（Minecraft 正版皮肤）</span>
        </div>
      </div>
    </section>
  </main>
{footer()}
</body>
</html>
'''


def page_join():
    routes = f'''          <article class="route-card reveal">
            <span class="route-step" aria-hidden="true">01</span>
            <h3>扫码进入审核群</h3>
            <p>用手机 QQ 扫描二维码，或直接打开审核群链接。</p>
            <div class="route-foot"><a class="btn btn-primary btn-sm" href="{QQ_GROUP}" target="_blank" rel="noopener">打开审核群 <span aria-hidden="true">↗</span></a></div>
          </article>
          <article class="route-card reveal" style="--d:.06s">
            <span class="route-step" aria-hidden="true">02</span>
            <h3>加 QQ 联系 Yugut_</h3>
            <p>在 QQ 搜索 <strong>{QQ_NUMBER}</strong>，或点击复制 QQ 号，添加 Yugut_ 说明你想加入合作社。</p>
            <div class="route-foot"><button class="btn btn-outline btn-sm copy-btn" id="copyQQ" type="button" data-qq="{QQ_NUMBER}">复制 QQ 号 · {QQ_NUMBER}</button></div>
          </article>
          <article class="route-card reveal" style="--d:.12s">
            <span class="route-step" aria-hidden="true">03</span>
            <h3>在游戏里找到我们</h3>
            <p>在游戏里联系 <strong>Yugut_</strong>，或者在审核群里打个招呼，告诉大家你想加入合作社。</p>
            <div class="route-foot"><a class="btn btn-outline btn-sm" href="{QQ_GROUP}" target="_blank" rel="noopener">加入审核群 <span aria-hidden="true">↗</span></a></div>
          </article>'''
    return f'''{head('加入我们 · 共产合作社区', '加入共产合作社区：扫码进入审核群，联系 Yugut_（QQ 656669487），我们在合作社等你。', '/join/')}
{topbar()}
{header('join')}

  <main id="main">
    <section class="page-head" id="top" aria-labelledby="pageTitle">
      <div class="wrap inner">
        <div>
          <div class="eyebrow">
            <span class="tag-yellow">JOIN US</span>
            <span class="mono-note">JOIN THE COOPERATIVE</span>
          </div>
          <h1 id="pageTitle"><span class="line">加入</span><span class="line"><span class="hl">我们</span></span></h1>
          <div class="page-meta">
            <span class="page-tag red">招新进行中</span>
            <span class="page-tag">审核群 · QQ 群</span>
            <span class="page-tag">QQ {QQ_NUMBER}</span>
          </div>
        </div>
        <p class="page-desc">如果你对建筑和生电充满热情，想与志同道合的友人一起冒险，欢迎联系 <strong>Yugut_</strong>（QQ：{QQ_NUMBER}），或者扫码进入审核群。</p>
      </div>
    </section>

    <section class="join join-page" aria-label="加入方式">
      <div class="wrap join-grid">
        <div class="join-copy">
          <div class="sec-kicker reveal"><span>( JOIN )</span><span>THREE WAYS TO REACH US</span></div>
          <h2 class="reveal">一起玩乐，<br>一起创造。</h2>
          <p class="join-lede reveal">没有任何压力，只有乐趣！成员们互相帮助，共享素材和技术，打造更美丽、更高效的世界。</p>
          <div class="contact-line reveal">
            <span class="chip">QQ {QQ_NUMBER} <button class="copy-btn" id="copyQQ2" type="button" data-qq="{QQ_NUMBER}">复制</button></span>
          </div>
          <div class="join-actions reveal">
            <a class="btn btn-yellow" href="{QQ_GROUP}" target="_blank" rel="noopener">加入审核群 <span aria-hidden="true">↗</span></a>
          </div>
        </div>
{qr_card()}
      </div>
    </section>

    <section class="section seek" aria-labelledby="routesTitle">
      <div class="wrap">
        <header class="sec-head reveal">
          <div class="sec-kicker"><span>( 01 )</span><span>HOW TO JOIN</span></div>
          <div class="sec-title-row">
            <h2 id="routesTitle">怎么加入我们</h2>
            <p>三种联系方式任选其一，没有额外门槛，欢迎先来聊聊。</p>
          </div>
        </header>
        <div class="route-grid">
{routes}
        </div>
      </div>
    </section>

    <section class="section about on-ink" aria-labelledby="seekTitle">
      <div class="wrap">
        <header class="sec-head reveal" style="border-color:rgba(241,235,221,.35)">
          <div class="sec-kicker light"><span>( 02 )</span><span>WHO WE ARE LOOKING FOR</span></div>
          <div class="sec-title-row">
            <h2 id="seekTitle" style="color:var(--paper)">我们在寻找</h2>
            <p style="color:rgba(241,235,221,.75)">无论你是建筑达人、生电高手，还是零基础新手，这里都有你的位置。</p>
          </div>
        </header>
        <div class="seek-grid">
{seek_cards()}
        </div>
      </div>
    </section>
  </main>
{footer()}

  <script src="/assets/js/app.js"></script>
</body>
</html>
'''

def page_404():
    return f'''{head('页面不存在 · 共产合作社区', '页面不存在，返回共产合作社区首页。', '/404.html')}
{topbar()}
{header('')}

  <main id="main">
    <section class="notfound" aria-labelledby="nfTitle">
      <div class="wrap">
        <div class="code" aria-hidden="true">404</div>
        <h1 id="nfTitle">这一格还没有人建</h1>
        <p>页面不存在，或者已经被搬走了。回首页看看合作社在做什么吧。</p>
        <div class="hero-actions" style="justify-content:center">
          <a class="btn btn-primary" href="/">返回首页</a>
          <a class="btn" href="/gallery/">去画廊看看</a>
        </div>
      </div>
    </section>
  </main>
{footer()}
</body>
</html>
'''


HEADERS_FILE = '''/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
  Permissions-Policy: geolocation=(), microphone=(), camera=()
  Content-Security-Policy: default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; font-src 'self'; base-uri 'self'; form-action 'self'; frame-ancestors 'self'
/assets/*
  Cache-Control: public, max-age=31536000, immutable
'''


def write(path, content):
    full = os.path.join(DIST, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    # GitHub Pages 项目站点挂在 /<repo>/ 子路径下：给所有站内根路径加上 BASE_PATH
    if BASE_PATH and path.endswith('.html'):
        content = (content
                   .replace('href="/', f'href="{BASE_PATH}/')
                   .replace('src="/', f'src="{BASE_PATH}/')
                   .replace('"/assets/', f'"{BASE_PATH}/assets/'))
    with open(full, 'w', encoding='utf-8') as f:
        f.write(content)


def copy_tree(src, dst):
    if not os.path.isdir(src):
        return
    os.makedirs(dst, exist_ok=True)
    for name in os.listdir(src):
        s = os.path.join(src, name)
        d = os.path.join(dst, name)
        if os.path.isdir(s):
            copy_tree(s, d)
        else:
            shutil.copy2(s, d)


def main():
    # 保留已下载的字体缓存，避免每次重建都重新下载
    fonts_backup = None
    old_fonts = os.path.join(DIST, 'assets', 'fonts')
    if os.path.isdir(old_fonts):
        fonts_backup = tempfile.mkdtemp(prefix='gongchan-fonts-')
        shutil.copytree(old_fonts, os.path.join(fonts_backup, 'fonts'))
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)
    if fonts_backup:
        shutil.copytree(os.path.join(fonts_backup, 'fonts'), os.path.join(DIST, 'assets', 'fonts'))
        shutil.rmtree(fonts_backup)

    # 页面
    write('index.html', page_home())
    write('gallery/index.html', page_gallery())
    write('members/index.html', page_members())
    write('join/index.html', page_join())
    write('404.html', page_404())

    # 静态资源
    copy_tree(os.path.join(ROOT, 'assets', 'img'), os.path.join(DIST, 'assets', 'img'))
    os.makedirs(os.path.join(DIST, 'assets', 'css'), exist_ok=True)
    shutil.copy2(os.path.join(ROOT, 'src', 'site.css'), os.path.join(DIST, 'assets', 'css', 'site.css'))
    os.makedirs(os.path.join(DIST, 'assets', 'js'), exist_ok=True)
    shutil.copy2(os.path.join(ROOT, 'src', 'app.js'), os.path.join(DIST, 'assets', 'js', 'app.js'))

    # 字体占位：若已生成则保留；否则写空 css 由 build_fonts.py 生成
    fonts_dir = os.path.join(DIST, 'assets', 'fonts')
    os.makedirs(fonts_dir, exist_ok=True)
    fonts_css = os.path.join(fonts_dir, 'fonts.css')
    if not os.path.exists(fonts_css):
        write('assets/fonts/fonts.css', '/* fonts generated by scripts/build_fonts.py */\n')

    # 辅助文件
    write('_headers', HEADERS_FILE)
    write('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n')
    urls = [('/', '1.0', 'weekly'), ('/gallery/', '0.8', 'weekly'), ('/members/', '0.7', 'monthly'), ('/join/', '0.9', 'monthly')]
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p, prio, freq in urls:
        sitemap.append(f'  <url><loc>{SITE_URL}{p}</loc><changefreq>{freq}</changefreq><priority>{prio}</priority></url>')
    sitemap.append('</urlset>')
    write('sitemap.xml', '\n'.join(sitemap) + '\n')

    print('dist built:')
    for p in ['index.html', 'gallery/index.html', 'members/index.html', 'join/index.html', '404.html']:
        print(' ', p, os.path.getsize(os.path.join(DIST, p)), 'bytes')


if __name__ == '__main__':
    main()
