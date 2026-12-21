#!/usr/bin/python3
import os, sys, datetime

PRE_HEADER = """

<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=Source+Sans+3:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<style>
@media (prefers-color-scheme: dark) {
    body {
        background-color: #0a0a0f;
        color: white;
    }
    .markdown-body table tr {
        background-color: #0a0a0f;
    }
    .markdown-body table tr:nth-child(2n) {
        background-color: #12121a;
    }
}
</style>
</head>
<body>

"""

# ---------------------------------------------------------------------------
# Shared ZKNOX navigation and footer.
#
# This is a port of ../website/nav.js + the nav/footer rules of
# ../website/styles.css. The blog is served from its own origin
# (zknox.eth.limo) and from a relative root, so the website's root-relative
# hrefs are replaced by absolute https://zknox.com links. Keep NAV_LINKS in
# sync with the LINKS array of website/nav.js.
#
# Sizes are in px rather than rem: the blog theme sets html font-size to 10px,
# whereas the website's rem is 16px.
# ---------------------------------------------------------------------------

X_PATH = 'M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z'
GH_PATH = 'M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z'

WEBSITE = 'https://zknox.com'

BLOG = 'https://zknox.eth.limo/'

# (label, href, external, items or None). Mirrors website/nav.js LINKS.
# The website lists the blog as an external link; here it is the current site,
# so it is marked active (as nav.js does for the current page) and opens in
# the same tab.
NAV_LINKS = [
    ('Services', WEBSITE + '/services.html', False, None),
    ('Demo', WEBSITE + '/demo.html', False, [
        ('ZKNOX hardware apps', WEBSITE + '/sideloader.html', False),
        ('Rust Railgun wallet', 'https://railgun-hardware.netlify.app/', True),
        ('PQ 4337 wallet', 'https://pq4337.netlify.app/', True),
        ('ZKNOX bunker', WEBSITE + '/bunker.html', False),
    ]),
    ('Blog', BLOG, False, None),
    ('Media', WEBSITE + '/media.html', False, None),
    ('Team', WEBSITE + '/team.html', False, None),
]
EXTERNAL_ATTRS = ' target="_blank" rel="noopener noreferrer"'


def _icon_link(path, cls, href, title, text=''):
    return ('<a href="{href}" class="{cls}" target="_blank" rel="noopener" title="{title}" aria-label="{title}">'
            '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="{path}"/></svg>{text}</a>'
            ).format(href=href, cls=cls, title=title, path=path, text=text)


def make_nav_banner():
    o = ['<!-- ZKNOX Navigation (port of website/nav.js) -->',
         '<nav class="zknox-nav">',
         '<div class="nav-container">',
         '<a href="{}/" class="logo"><img src="$root/images/zknox-logo.png" alt="ZKNOX"></a>'.format(WEBSITE),
         '<div class="nav-links">']
    for label, href, external, items in NAV_LINKS:
        cls = 'nav-link' + (' active' if href == BLOG else '')
        if not items:
            o.append('<a href="{}" class="{}"{}>{}</a>'.format(
                href, cls, EXTERNAL_ATTRS if external else '', label))
            continue
        o.append('<div class="nav-dropdown">')
        o.append('<a href="{}" class="{}">{}</a>'.format(href, cls, label))
        o.append('<div class="dropdown-menu">')
        for ilabel, ihref, iexternal in items:
            o.append('<a href="{}" class="dropdown-item"{}>{}</a>'.format(
                ihref, EXTERNAL_ATTRS if iexternal else '', ilabel))
        o.append('</div></div>')
    o.append(_icon_link(X_PATH, 'nav-link nav-icon', 'https://x.com/zknoxHQ', 'ZKNOX on X'))
    o.append(_icon_link(GH_PATH, 'nav-link nav-icon', 'https://github.com/ZKNoxHQ', 'ZKNOX on GitHub'))
    o.append('</div>')
    o.append('<button class="mobile-menu-btn" aria-label="Menu" aria-expanded="false">'
             '<span></span><span></span><span></span></button>')
    o.append('<div class="nav-backdrop" aria-hidden="true"></div>')
    o.append('</div></nav>')
    o.append('<!-- End ZKNOX Navigation -->')
    return '\n'.join(o)


ZKNOX_NAV_BANNER = make_nav_banner()

ZKNOX_NAV_CSS = """
<style>
/* ZKNOX shared nav + footer (port of website/styles.css). Scoped under
   .zknox-nav / .zknox-footer so the markdown theme CSS does not leak in. */
@font-face {
    font-family: 'Archivo';
    src: url('$root/fonts/archivo-variable.woff2') format('woff2');
    font-weight: 100 900;
    font-stretch: 62% 125%;
    font-style: normal;
    font-display: swap;
}

:root {
    --zk-orchid: #d08cf2;
    --zk-silver: #c4c2ca;
    --zk-nav-height: 70px;
    --zk-page-width: 1200px;
    --zk-font: 'Archivo', system-ui, -apple-system, 'Segoe UI', sans-serif;
}

.zknox-nav, .zknox-nav *,
.zknox-footer, .zknox-footer * {
    box-sizing: border-box !important;
    margin: 0 !important;
    padding: 0 !important;
    font-family: var(--zk-font) !important;
    letter-spacing: normal !important;
    line-height: 1.6 !important;
}

/* ---- Navigation ---- */
.zknox-nav {
    position: fixed !important;
    top: 0 !important;
    left: 0 !important;
    right: 0 !important;
    z-index: 1000 !important;
    background: #000 !important;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1) !important;
    display: block !important;
}

.zknox-nav .nav-container {
    max-width: var(--zk-page-width) !important;
    margin: 0 auto !important;
    padding: 0 32px !important;
    height: var(--zk-nav-height) !important;
    display: flex !important;
    align-items: center !important;
    gap: 20px !important;
}

.zknox-nav .logo {
    display: flex !important;
    align-items: center !important;
    text-decoration: none !important;
    margin-right: auto !important;
}

.zknox-nav .logo img {
    height: 42px !important;
    width: auto !important;
    display: block !important;
    border: 0 !important;
}

.zknox-nav .nav-links {
    display: flex !important;
    align-items: center !important;
    gap: 4px !important;
}

.zknox-nav .nav-link {
    color: var(--zk-silver) !important;
    text-decoration: none !important;
    padding: 8px 14.4px !important;
    font-size: 15.2px !important;
    font-weight: 550 !important;
    border-radius: 6px !important;
    background: transparent !important;
    border: none !important;
    transition: color 0.15s ease, background-color 0.15s ease !important;
}

.zknox-nav .nav-link:hover {
    color: #fff !important;
    background: rgba(255, 255, 255, 0.08) !important;
}

.zknox-nav .nav-link.active {
    color: #fff !important;
    box-shadow: inset 0 -2px 0 var(--zk-orchid) !important;
    border-radius: 0 !important;
}

.zknox-nav .nav-dropdown {
    position: relative !important;
}

.zknox-nav .nav-dropdown > .nav-link {
    display: flex !important;
    align-items: center !important;
    gap: 6.4px !important;
}

.zknox-nav .nav-dropdown > .nav-link::after {
    content: '' !important;
    width: 6px !important;
    height: 6px !important;
    border-right: 1.5px solid currentColor !important;
    border-bottom: 1.5px solid currentColor !important;
    transform: translateY(-2px) rotate(45deg) !important;
    transition: transform 0.15s ease !important;
}

.zknox-nav .nav-dropdown:hover > .nav-link::after,
.zknox-nav .nav-dropdown:focus-within > .nav-link::after {
    transform: translateY(1px) rotate(225deg) !important;
}

.zknox-nav .dropdown-menu {
    position: absolute !important;
    top: 100% !important;
    left: 0 !important;
    min-width: 210px !important;
    background: #0e0b11 !important;
    border: 1px solid rgba(255, 255, 255, 0.14) !important;
    border-radius: 12px !important;
    padding: 6.4px !important;
    opacity: 0 !important;
    visibility: hidden !important;
    transform: translateY(4px) !important;
    transition: opacity 0.15s ease, transform 0.15s ease, visibility 0.15s !important;
    box-shadow: 0 18px 50px rgba(0, 0, 0, 0.6) !important;
    display: block !important;
}

.zknox-nav .nav-dropdown:hover .dropdown-menu,
.zknox-nav .nav-dropdown:focus-within .dropdown-menu {
    opacity: 1 !important;
    visibility: visible !important;
    transform: translateY(8px) !important;
}

.zknox-nav .dropdown-item {
    display: block !important;
    padding: 9.6px 13.6px !important;
    color: var(--zk-silver) !important;
    text-decoration: none !important;
    font-size: 14.9px !important;
    border-radius: 8px !important;
    background: transparent !important;
    transition: color 0.15s ease, background-color 0.15s ease !important;
}

.zknox-nav .dropdown-item:hover {
    color: #fff !important;
    background: rgba(208, 140, 242, 0.16) !important;
}

.zknox-nav .nav-icon {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    width: 38px !important;
    padding: 8px 0 !important;
}

.zknox-nav .nav-icon svg {
    width: 19px !important;
    height: 19px !important;
}

.zknox-nav .mobile-menu-btn {
    display: none !important;
    flex-direction: column !important;
    gap: 5px !important;
    padding: 9.6px 8px !important;
    background: none !important;
    border: none !important;
    cursor: pointer !important;
}

.zknox-nav .mobile-menu-btn span {
    width: 22px !important;
    height: 2px !important;
    background: #fff !important;
    display: block !important;
}

/* Room for the fixed nav */
body {
    padding-top: var(--zk-nav-height) !important;
}

/* Page must not scroll behind an open mobile menu. */
body.nav-open {
    overflow: hidden !important;
}

/* ---- Footer ---- */
.zknox-footer {
    position: static !important;
    display: block !important;
    width: 100% !important;
    background: #000 !important;
    color: var(--zk-silver) !important;
    padding: 40px 32px !important;
    border-top: 1px solid rgba(255, 255, 255, 0.12) !important;
    margin-top: 64px !important;
    font-size: 17px !important;
    transform: none !important;
}

.zknox-footer .footer-container {
    max-width: var(--zk-page-width) !important;
    margin: 0 auto !important;
    display: flex !important;
    align-items: center !important;
    flex-wrap: wrap !important;
    gap: 16px 32px !important;
}

.zknox-footer .footer-mark {
    display: block !important;
    line-height: 0 !important;
}

.zknox-footer .footer-mark img {
    width: 38px !important;
    height: 38px !important;
    border: 0 !important;
}

.zknox-footer .footer-icons {
    display: flex !important;
    gap: 4px !important;
    margin-left: auto !important;
}

.zknox-footer .footer-icon {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    width: 40px !important;
    height: 40px !important;
    border-radius: 8px !important;
    color: var(--zk-silver) !important;
    transition: color 0.15s ease, background-color 0.15s ease !important;
}

.zknox-footer .footer-icon:hover {
    color: #fff !important;
    background: rgba(255, 255, 255, 0.08) !important;
}

.zknox-footer .footer-icon svg {
    width: 19px !important;
    height: 19px !important;
}

.zknox-footer .footer-copy {
    color: #8f8c97 !important;
    font-size: 14.1px !important;
}

.zknox-footer .footer-copy a {
    color: #fff !important;
    text-decoration: none !important;
    font-weight: 600 !important;
}

/* ---- Mobile (port of the CSS block injected by website/nav.js) ---- */
.zknox-nav .nav-backdrop {
    display: none !important;
}

@media (max-width: 900px) {
    .zknox-nav .nav-container {
        padding: 0 20px !important;
    }

    /* Drawer: slides in from the right edge, over a dimmed page. It stays
       display:flex so the slide can animate; visibility keeps the closed
       drawer's links out of the tab order. */
    .zknox-nav .nav-links {
        display: flex !important;
        position: fixed !important;
        top: var(--zk-nav-height) !important;
        right: 0 !important;
        bottom: 0 !important;
        width: min(320px, 85vw) !important;
        overflow-y: auto !important;
        overscroll-behavior: contain !important;
        -webkit-overflow-scrolling: touch !important;
        background: #000 !important;
        flex-direction: column !important;
        align-items: stretch !important;
        gap: 0 !important;
        padding: 8px 0 24px !important;
        border-left: 1px solid rgba(255, 255, 255, 0.1) !important;
        z-index: 2 !important;
        transform: translateX(100%) !important;
        visibility: hidden !important;
        transition: transform 0.28s cubic-bezier(0.2, 0.8, 0.2, 1), visibility 0s linear 0.28s !important;
    }

    .zknox-nav .nav-links.active {
        transform: none !important;
        visibility: visible !important;
        transition: transform 0.28s cubic-bezier(0.2, 0.8, 0.2, 1) !important;
    }

    .zknox-nav .nav-backdrop {
        display: block !important;
        position: fixed !important;
        top: var(--zk-nav-height) !important;
        left: 0 !important;
        right: 0 !important;
        bottom: 0 !important;
        background: rgba(0, 0, 0, 0.55) !important;
        z-index: 1 !important;
        opacity: 0 !important;
        visibility: hidden !important;
        transition: opacity 0.28s ease, visibility 0s linear 0.28s !important;
    }

    .zknox-nav .nav-links.active ~ .nav-backdrop {
        opacity: 1 !important;
        visibility: visible !important;
        transition: opacity 0.28s ease !important;
    }

    /* The three bars turn into a cross while the drawer is open. */
    .zknox-nav .mobile-menu-btn span {
        transition: transform 0.25s ease, opacity 0.2s ease !important;
    }

    .zknox-nav .mobile-menu-btn[aria-expanded="true"] span:nth-child(1) {
        transform: translateY(7px) rotate(45deg) !important;
    }

    .zknox-nav .mobile-menu-btn[aria-expanded="true"] span:nth-child(2) {
        opacity: 0 !important;
    }

    .zknox-nav .mobile-menu-btn[aria-expanded="true"] span:nth-child(3) {
        transform: translateY(-7px) rotate(-45deg) !important;
    }

    .zknox-nav .nav-link {
        width: 100% !important;
        padding: 13.6px 20px !important;
        border-radius: 0 !important;
    }

    .zknox-nav .nav-link.active {
        box-shadow: inset 3px 0 0 var(--zk-orchid) !important;
    }

    .zknox-nav .nav-icon {
        width: 100% !important;
        justify-content: flex-start !important;
        padding: 13.6px 20px !important;
    }

    /* Sections are short, so their children are always listed under the
       header, which links to the section page like any other entry. */
    .zknox-nav .dropdown-menu {
        display: block !important;
        position: static !important;
        opacity: 1 !important;
        visibility: visible !important;
        transform: none !important;
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        min-width: 0 !important;
        padding: 0 0 8px !important;
    }

    .zknox-nav .nav-dropdown > .nav-link::after {
        display: none !important;
    }

    .zknox-nav .dropdown-item {
        padding: 9.6px 20px 9.6px 36px !important;
    }

    .zknox-nav .mobile-menu-btn {
        display: flex !important;
    }

    .zknox-footer {
        padding: 32px 20px !important;
    }
}

@media (prefers-reduced-motion: reduce) {
    .zknox-nav .nav-links,
    .zknox-nav .nav-backdrop,
    .zknox-nav .mobile-menu-btn span {
        transition: none !important;
    }
}
</style>
"""

ZKNOX_NAV_JS = """
<script>
/* Mobile drawer behaviour, ported from website/nav.js */
(function () {
    'use strict';
    var MOBILE = '(max-width: 900px)';
    var host = document.querySelector('.zknox-nav');
    if (!host) return;
    var btn = host.querySelector('.mobile-menu-btn');
    var links = host.querySelector('.nav-links');

    function setOpen(open) {
        links.classList.toggle('active', open);
        btn.setAttribute('aria-expanded', open ? 'true' : 'false');
        document.body.classList.toggle('nav-open', open);
    }

    btn.addEventListener('click', function () {
        setOpen(!links.classList.contains('active'));
    });

    /* Tapping the dimmed page or pressing Escape closes the drawer. */
    host.querySelector('.nav-backdrop').addEventListener('click', function () {
        setOpen(false);
    });
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && links.classList.contains('active')) {
            setOpen(false);
            btn.focus();
        }
    });

    links.addEventListener('click', function (e) {
        if (!e.target.closest('a')) return;
        /* Any navigation closes the menu, so #anchor targets are
           not left hidden behind it. */
        setOpen(false);
    });

    /* Leaving mobile width must not strand the body in a locked state. */
    window.matchMedia(MOBILE).addEventListener('change', function (e) {
        if (!e.matches) setOpen(false);
    });
})();
</script>
"""


def make_footer():
    return '\n'.join([
        '<!-- ZKNOX Footer (port of website/nav.js renderFooter) -->',
        '<footer class="zknox-footer">',
        '<div class="footer-container">',
        '<a href="{}/" class="footer-mark" aria-label="ZKNOX home">'
        '<img src="$root/images/zknox-mark.svg" alt="" width="38" height="38"></a>'.format(WEBSITE),
        '<div class="footer-icons">',
        _icon_link(X_PATH, 'footer-icon', 'https://x.com/zknoxHQ', 'ZKNOX on X'),
        _icon_link(GH_PATH, 'footer-icon', 'https://github.com/ZKNoxHQ', 'ZKNOX on GitHub'),
        '</div>',
        '<p class="footer-copy">&copy; {} ZKNOX. All rights reserved.</p>'.format(datetime.date.today().year),
        '</div>',
        '</footer>',
    ])


ZKNOX_FOOTER = make_footer()

HEADER_TEMPLATE = """

<link rel="stylesheet" type="text/css" href="$root/css/common-vendor.b8ecfc406ac0b5f77a26.css">
<link rel="stylesheet" type="text/css" href="$root/css/fretboard.f32f2a8d5293869f0195.css">
<link rel="stylesheet" type="text/css" href="$root/css/pretty.0ae3265014f89d9850bf.css">
<link rel="stylesheet" type="text/css" href="$root/css/pretty-vendor.83ac49e057c3eac4fce3.css">
<link rel="stylesheet" type="text/css" href="$root/css/global.css">
<link rel="stylesheet" type="text/css" href="$root/css/misc.css">

<script>
MathJax = {
  tex: {
    inlineMath: [['\\\\(', '\\\\)']]
  },
  svg: {
    fontCache: 'global',
  }
};
</script>
<script type="text/javascript" id="MathJax-script" async
  src="$root/scripts/tex-svg.js">
</script>

<style>
</style>

<div id="doc" class="container-fluid markdown-body comment-enabled" data-hard-breaks="true">

<div id="color-mode-switch">
  <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
    <path stroke-linecap="round" stroke-linejoin="round" d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z" />
  </svg>
  <input type="checkbox" id="switch" />
  <label for="switch">Dark Mode Toggle</label>
  <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
    <path stroke-linecap="round" stroke-linejoin="round" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z" />
  </svg>
</div>
"""

TOGGLE_COLOR_SCHEME_JS = """
<script type="text/javascript">
  // Update root html class to set CSS colors
  const toggleDarkMode = () => {
    const root = document.querySelector('html');
    root.classList.toggle('dark');
  }

  // Update local storage value for colorScheme
  const toggleColorScheme = () => {
    const colorScheme = localStorage.getItem('colorScheme');
    if (colorScheme === 'light') localStorage.setItem('colorScheme', 'dark');
    else localStorage.setItem('colorScheme', 'light');
  }

  // Set toggle input handler
  const toggle = document.querySelector('#color-mode-switch input[type="checkbox"]');
  if (toggle) toggle.onclick = () => {
    toggleDarkMode();
    toggleColorScheme();
  }

  // Check for color scheme on init
  const checkColorScheme = () => {
    const colorScheme = localStorage.getItem('colorScheme');
    // Default to light for first view
    if (colorScheme === null || colorScheme === undefined) localStorage.setItem('colorScheme', 'light');
    // If previously saved to dark, toggle switch and update colors
    if (colorScheme === 'dark') {
      toggle.checked = true;
      toggleDarkMode();
    }
  }
  checkColorScheme();
</script>
"""

RSS_LINK = """

<link rel="alternate" type="application/rss+xml" href="{}/feed.xml" title="{}">

"""

TITLE_TEMPLATE = """

<br>
<h1 style="margin-bottom:7px"> {0} </h1>
<small style="float:left; color: #888"> {1} </small>
<small style="float:right; color: #888"><a href="{2}/index.html">See all posts</a></small>
<br> <br> <br>
<title> {0} </title>

"""

TOC_TITLE_TEMPLATE = """

<title> {0} </title>
<br>
<center><h1 style="border-bottom:0px"> {0} </h1></center>

"""

FOOTER = """ </div> """

TOC_START = """

<br>
<ul class="post-list" style="padding-left:0">

"""

TOC_END = """ </ul> """

TOC_ITEM_TEMPLATE = """

<li>
    <span class="post-meta">{}</span>
    <h3 style="margin-top:12px">
      <a class="post-link" href="{}">{}</a>
    </h3>
</li>

"""

TWITTER_CARD_TEMPLATE = """
<meta name="twitter:card" content="summary" />
<meta name="twitter:title" content="{}" />
<meta name="twitter:image" content="{}" />
"""


RSS_ITEM_TEMPLATE = """
<item>
<title>{title}</title>
<link>{link}</link>
<guid>{link}</guid>
<pubDate>{pub_date}</pubDate>
<description>{description}</description>
</item>
"""


RSS_MAIN_TEMPLATE = """
<?xml version="1.0" ?>
<rss version="2.0">
<channel>
  <title>{title}</title>
  <link>{link}</link>
  <description>{title}</description>
  <image>
      <url>{icon}</url>
      <title>{title}</title>
      <link>{link}</link>
  </image>
{items}
</channel>
</rss>
"""

def extract_metadata(fil, filename=None):
    metadata = {'categories': set()}
    if filename:
        assert filename[-3:] == '.md'
        metadata["filename"] = filename[:-3]+'.html'
    while 1:
        line = fil.readline()
        if line and line[0] == '[' and ']' in line:
            key = line[1:line.find(']')]
            value_start = line.find('(')+1
            value_end = line.rfind(')')
            if key in ('category', 'categories'):
                metadata['categories'] = set([
                    x.strip().lower() for x in line[value_start:value_end].split(',')
                ])
                assert '' not in metadata['categories']
            else:
                metadata[key] = line[value_start:value_end]
        else:
            break
    return metadata


def metadata_to_path(global_config, metadata):
    return os.path.join(
        global_config.get('posts_directory', 'posts'),
        metadata['date'],
        metadata['filename']
    )


def generate_feed(global_config, metadatas):
    def get_link(route):
        return global_config['domain'] + "/" + route

    def get_date(date_text):
        year, month, day = (int(x) for x in date_text.split('/'))
        date = datetime.date(year, month, day)
        return date.strftime('%a, %d %b %Y 00:00:00 +0000')

    def get_item(metadata):
        return RSS_ITEM_TEMPLATE.format(
            title=metadata['title'],
            link=get_link('/'.join([global_config['posts_directory'], metadata['date'], metadata['filename']])),
            pub_date=get_date(metadata['date']), description=''
        )

    return RSS_MAIN_TEMPLATE.strip().format(
        title=global_config['title'],
        link=get_link(''),
        icon=global_config['icon'],
        items="\n".join(map(get_item, metadatas))
    )




def make_twitter_card(title, global_config):
    return TWITTER_CARD_TEMPLATE.format(title, global_config['icon'])


def defancify(text):
    return text \
        .replace("'", "'") \
        .replace('"', '"') \
        .replace('"', '"') \
        .replace('…', '...') \


def make_categories_header(categories, root_path):
    o = ['<center><hr>']
    for category in categories:
        template = '<span class="toc-category"><a href="{}/categories/{}.html">{}</a></span>'
        o.append(template.format(root_path, category, category.capitalize()))
    o.append('<hr></center>')
    return '\n'.join(o)


def get_printed_date(metadata):
    year, month, day = metadata['date'].split('/')
    month = 'JanFebMarAprMayJunJulAugSepOctNovDec'[int(month)*3-3:][:3]
    return year + ' ' + month + ' ' + day

def make_toc_item(global_config, metadata, root_path):
    link = metadata_to_path(global_config, metadata)
    return TOC_ITEM_TEMPLATE.format(get_printed_date(metadata), root_path + '/' + link, metadata['title'])


def make_toc(toc_items, global_config, all_categories, category=None):
    if category:
        title = category.capitalize()
        root_path = '..'
    else:
        title = global_config['title']
        root_path = '.'

    return (
        PRE_HEADER +
        ZKNOX_NAV_CSS.replace('$root', root_path) +
        ZKNOX_NAV_BANNER.replace('$root', root_path) +
        RSS_LINK.format(root_path, title) +
        HEADER_TEMPLATE.replace('$root', root_path) +
        TOGGLE_COLOR_SCHEME_JS +
        make_twitter_card(title, global_config) +
        TOC_TITLE_TEMPLATE.format(title) +
        make_categories_header(all_categories, root_path) +
        TOC_START +
        ''.join(toc_items) +
        TOC_END +
        FOOTER +
        ZKNOX_FOOTER.replace('$root', root_path) +
        ZKNOX_NAV_JS +
        '</body></html>'
    )


if __name__ == '__main__':
    # Get blog config
    global_config = extract_metadata(open('config.md'))

    # Special case: '--sync' option
    if '--sync' in sys.argv:
        os.system('rsync -av site/. {}:{}'.format(global_config['server'], global_config['website_root']))
        sys.exit()

    # Normal case: process each provided file
    for file_location in sys.argv[1:]:
        filename = os.path.split(file_location)[1]
        print("Processing file: {}".format(filename))

        # Extract path
        file_data = open(file_location).read()
        metadata = extract_metadata(open(file_location), filename)
        path = metadata_to_path(global_config, metadata)

        # Generate the html file
        options = metadata.get('pandoc', '')

        os.system('pandoc --mathjax -o /tmp/temp_output.html {} {}'.format(file_location, options))
        root_path = '../../../..'
        total_file_contents = (
            PRE_HEADER +
            ZKNOX_NAV_CSS.replace('$root', root_path) +
            ZKNOX_NAV_BANNER.replace('$root', root_path) +
            RSS_LINK.format(root_path, metadata['title']) +
            HEADER_TEMPLATE.replace('$root', root_path) +
            TOGGLE_COLOR_SCHEME_JS +
            make_twitter_card(metadata['title'], global_config) +
            TITLE_TEMPLATE.format(metadata['title'], get_printed_date(metadata), root_path) +
            defancify(open('/tmp/temp_output.html').read()) +
            FOOTER +
            ZKNOX_FOOTER.replace('$root', root_path) +
            ZKNOX_NAV_JS +
            '</body></html>'
        )

        print("Path selected: {}".format(path))

        # Make sure target directory exists
        truncated_path = os.path.split(path)[0]
        os.system('mkdir -p {}'.format(os.path.join('site', truncated_path)))

        # Put it in the desired location
        out_location = os.path.join('site', path)
        open(out_location, 'w').write(total_file_contents)

    # Reset ToC
    metadatas = []
    categories = set()
    for filename in os.listdir('posts'):
        if filename[-4:-1] != '.sw':
            metadatas.append(extract_metadata(open(os.path.join('posts', filename)), filename))
            categories = categories.union(metadatas[-1]['categories'])
    categories = sorted(categories)

    print("Detected categories: {}".format(' '.join(categories)))

    sorted_metadatas = sorted(metadatas, key=lambda x: x['date'], reverse=True)
    feed = generate_feed(global_config, sorted_metadatas)

    os.system('mkdir -p {}'.format(os.path.join('site', 'categories')))

    print("Building tables of contents...")

    homepage_toc_items = [
        make_toc_item(global_config, metadata, '.') for metadata in sorted_metadatas if
        global_config.get('homepage_category', '') in metadata['categories'].union({''})
    ]

    for category in categories:
        category_toc_items = [
            make_toc_item(global_config, metadata, '..') for metadata in sorted_metadatas if
            category in metadata['categories']
        ]
        toc = make_toc(category_toc_items, global_config, categories, category)
        open(os.path.join('site', 'categories', category+'.html'), 'w').write(toc)

    open('site/feed.xml', 'w').write(feed)
    open('site/index.html', 'w').write(make_toc(homepage_toc_items, global_config, categories))

    # Copy CSS and scripts files
    this_file_directory = os.path.dirname(__file__)
    os.system('cp -r {} site/'.format(os.path.join(this_file_directory, 'css')))
    os.system('cp -r {} site/'.format(os.path.join(this_file_directory, 'scripts')))
    os.system('cp -r {} site/'.format(os.path.join(this_file_directory, 'fonts')))
    os.system('rsync -av images site/')
