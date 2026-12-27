[... earlier output omitted: 1045 lines, 67681 characters dropped from the start ...]
        if lang in ("ar", "ckb") else ""
    )
    return (
        f'<!doctype html>\n<html lang="{t["lang"]}" dir="{t["dir"]}">\n<head>\n'
        f'<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n'
        f'<title>{E(title)}</title>\n'
        f'<meta name="theme-color" content="#FFFFFF">\n'
        f'<link rel="icon" href="{r}favicon.svg" type="image/svg+xml">\n'
        f'<link rel="apple-touch-icon" href="https://infinitle.com/assets/img/apple-touch-icon.png">\n'
        f'{font_html}'
        f'<link rel="stylesheet" href="https://infinitle.com/assets/css/infinitle-agent-widget.css?v=20261227-mobile1">\n'
        f'{seo_clean}\n{hreflangs}\n'
        f'<style>{CSS}\n{tokens}</style>\n'
        f'</head>\n<body>\n'
    )

def build_lang_links(rel_path, cur_lang):
    out = []
    for lc, label, title in LANGS_ORDER:
        href = lang_url_for(rel_path, lc)
        cur = ' aria-current="page"' if lc == cur_lang else ""
        out.append(f'<a href="{href}" hreflang="{lc}" lang="{lc}" title="{title}"{cur}>{label}</a>')
    return "".join(out)

def build_header(domain, cfg, lang, depth_lang, nav_items, rel_path):
    t = UI[lang]
    r = "../" * depth_lang
    home = r + "index.html"
    links = []
    for label, href in nav_items:
        h = href if href.startswith(("/", "http", "#")) else (r + href)
        links.append(f'<a href="{h}">{E(label)}</a>')
    nav_html = "".join(links)
    lang_html = build_lang_links(rel_path, lang)
    return (
        f'<a class="skip" href="#main">{t["skip"]}</a>\n'
        f'<header class="site-header">\n<div class="wrap hd">\n'
        f'<a class="brand" href="{home}" aria-label="{E(domain)}">'
        f'{LOGO_PICTURE}<span class="brand-name">{cfg["brand"]}</span></a>\n'
        f'<nav class="nav" aria-label="Main">{nav_html}</nav>\n'
        f'<nav class="langs" aria-label="Languages">{lang_html}</nav>\n'
        f'<details class="menu"><summary aria-label="{t["menu"]}"><span></span></summary>'
        f'<nav class="menu-panel" aria-label="{t["menu"]}">{nav_html}<div class="menu-langs">{lang_html}</div></nav></details>\n'
        f'</div>\n</header>\n'
    )

def build_footer(domain, cfg, lang, depth_lang, extra_scripts=""):
    t = UI[lang]
    r = "../" * depth_lang
    foot_links = []
    for label, href in t["foot_links"]:
        check_p = os.path.join(ROOT, (f"{lang}/" if lang != "en" else "") + href)
        if os.path.exists(check_p):
            foot_links.append(f'<a href="{r}{href}">{E(label)}</a>')
    net_items = []
    for dom, en_l, ar_l in NETWORK:
        if dom == domain:
            net_items.append(f'<li><span aria-current="page" dir="ltr">{dom_html(dom)}</span></li>')
        else:
            url = f"https://{dom}/" + (f"{lang}/" if lang != "en" else "")
            net_items.append(f'<li><a href="{url}" dir="ltr">{dom_html(dom)}</a></li>')
    desc = cfg.get(lang) or NET_SUBTITLES.get(lang, {}).get(domain) or cfg["en"]
    pc_label = t.get("pc_label", "مصادر الصور" if lang == "ar" else "Photo credits")
    adv_url = f"https://infinitle.com/{lang}/advertise.html" if lang != "en" else "https://infinitle.com/advertise.html"
    adv_label = t.get("adv_label", "أعلن معنا" if lang == "ar" else "Advertise with us")
    foot_links.append(f'<a href="{adv_url}">{adv_label}</a>')
    foot_links.append(f'<a href="https://infinitle.com/photo-credits.html">{pc_label}</a>')
    return (
        f'<footer class="site-footer">\n<div class="wrap">\n'
        f'<div class="f-top">\n'
        f'<div class="f-about"><div class="f-brand">{LOGO_PICTURE}<span class="brand-name">{cfg["brand"]}</span></div><p>{E(desc)}</p></div>\n'
        f'<nav class="f-links" aria-label="Footer">{"".join(foot_links)}</nav>\n'
        f'</div>\n'
        f'{build_founder_block(lang, "footer")}'
        f'{build_footer_newsletter(domain, lang)}'
        f'<nav class="f-net" aria-label="Infinitle network">\n'
        f'<div class="f-net-h">{INF_LOGO}<span>{t["foot_net"]}</span></div>\n'
        f'<ul>{"".join(net_items)}</ul>\n</nav>\n'
        f'<div class="f-stats" data-inf-stats="1" hidden></div>\n'
        f'<div class="f-bottom"><span>© 2026 {E(domain)} · Infinitle</span><span>{t["foot_net"]}</span></div>\n'
        f'</div>\n</footer>\n'
        f'<script defer src="https://infinitle.com/assets/js/infinitle-agent-widget.js?v=20261227-r6" data-site="{cfg["id"]}" data-lang="{t["lang"]}"></script>\n'
        f'{NL_SUBMIT_JS}{NET_STATS_JS}{extra_scripts}</body>\n</html>\n'
    )

def build_network_section(domain, lang):
    t = UI[lang]
    lis = []
    k = 0
    for dom, en_l, ar_l in NETWORK:
        if dom == domain:
            continue
        label = ar_l if lang == "ar" else (NET_SUBTITLES.get(lang, {}).get(dom, en_l) if lang != "en" else en_l)
        hub = " hub" if dom == "infinitle.com" else ""
        c = f"c{k % 4 + 1}"
        k += 1
        url = f"https://{dom}/" + (f"{lang}/" if lang != "en" else "")
        nslug = NET_SITE_PHOTO.get(dom, "dxb-u03")
        lis.append(f'<li><a class="net-tile has-img {c}{hub}" href="{url}"><span class="net-media"><img src="{TILE_BASE}{nslug}.webp" alt="{E(dom + " — " + label)}" width="600" height="400" loading="lazy" decoding="async"></span><span class="net-body"><b dir="ltr">{dom_html(dom)}</b><small>{E(label)}</small></span></a></li>')
    return (
        f'<section class="section soft" id="network">\n<div class="wrap">\n'
        f'<div class="sec-head"><div><p class="eyebrow">{t["net_eyebrow"]}</p><h2>{t["net_h"]}</h2></div><p>{t["net_p"]}</p></div>\n'
        f'<ul class="net-tiles">{"".join(lis)}</ul>\n</div>\n</section>\n'
    )

HOME_SEARCH_JS = """<script>
(function(){
  var f=document.getElementById('site-search');if(!f)return;
  var q=f.querySelector('input'),items=[].slice.call(document.querySelectorAll('[data-search]'));
  function run(){var v=q.value.trim().toLowerCase();items.forEach(function(el){var li=el.parentNode;li.hidden=!!v&&(el.getAttribute('data-search')||'').indexOf(v)===-1;});}
  f.addEventListener('submit',function(e){
    e.preventDefault();
    var dir=document.getElementById('directory');
    if(dir && !items.length){dir.scrollIntoView({behavior:'smooth'});return;}
    run();
    var g=document.getElementById('featured')||document.getElementById('categories');
    if(g)g.scrollIntoView({behavior:'smooth'});
  });
  q.addEventListener('input',run);
})();
</script>
"""

def extract_body_scripts(orig_html):
    """Preserve all local/inline scripts (directory.js, compare.js, web3forms submit, etc.),
    excluding gtag, infinitle-agent-widget, and legacy infinitle.js mask badge."""
    body_m = re.search(r"<body[^>]*>(.*?)</body>", orig_html, re.S | re.I)
    if not body_m:
        return ""
    out = []
    for m in re.finditer(r"<script\b[^>]*>.*?</script>", body_m.group(1), re.S | re.I):
        sc = m.group(0)
        low = sc.lower()
        if "googletagmanager" in low or "infinitle-agent-widget" in low or "application/ld+json" in low:
            continue
        if 'src="assets/js/infinitle.js"' in low or "src='../assets/js/infinitle.js'" in low or 'src="../assets/js/infinitle.js"' in low:
            continue
        out.append(sc)
    return "\n".join(out) + ("\n" if out else "")

def extract_directory_section(orig_html):
    """If a Family B home page has a live interactive #directory section, preserve it cleanly."""
    if 'id="directory"' not in orig_html and "directory.js" not in orig_html:
        return ""
    m = re.search(r'(<section[^>]+id="directory"[^>]*>.*?</section>)', orig_html, re.S | re.I)
    if m:
        return m.group(1) + "\n"
    return ""

def alt_for(rel_path, lang):
    if lang == "en":
        cand = "ar/" + rel_path
        if os.path.exists(os.path.join(ROOT, cand)):
            return "/ar/" + ("" if rel_path == "index.html" else rel_path)
        return "/ar/"
    else:
        sub = rel_path[3:] if rel_path.startswith("ar/") else rel_path
        if os.path.exists(os.path.join(ROOT, sub)):
            return "/" + ("" if sub == "index.html" else sub)
        return "/"

def transform_home(domain, cfg, rel_path, lang, nav_items):
    orig = open(os.path.join(ROOT, rel_path), encoding="utf-8", errors="replace").read()
    t = UI[lang]
    depth_root = 0 if lang == "en" else 1
    tm = re.search(r"<title>(.*?)</title>", orig, re.S | re.I)
    title = strip_tags(tm.group(1)) if tm else domain
    h1, lead, cats, feats = extract_home_tiles(orig, lang)
    if not h1:
        h1 = domain
    if not lead:
        lead = cfg.get(lang) or NET_SUBTITLES.get(lang, {}).get(domain) or cfg["en"]

    used_photos = set()
    cat_tiles = []
    for i, c in enumerate(cats):
        cls = f"c{i % 4 + 1}"
        slug = pick_photo(domain, c["title"] + " " + c["tag"], used_photos)
        tag_html = f'<span class="tag">{E(c["count"])}</span>' if c["count"] else (f'<span class="tag">{E(c["tag"])}</span>' if c["tag"] else "")
        blurb_html = f"<p>{E(c['blurb'])}</p>" if c["blurb"] else ""
        alt_txt = f"{c['title']} — {domain}"
        cat_tiles.append(
            f'<li><a class="tile cat has-img {cls}" href="{E(c["href"])}" data-search="{E((c["title"] + " " + c["blurb"]).lower())}">'
            f'<span class="tile-media"><img src="{TILE_BASE}{slug}.webp" alt="{E(alt_txt)}" width="600" height="400" loading="lazy" decoding="async"><span class="tile-badge">{i+1:02d}</span></span>'
            f'<span class="tile-body">{tag_html}<h3>{E(c["title"])}</h3>{blurb_html}</span></a></li>'
        )

    feat_tiles = []
    for i, c in enumerate(feats):
        cls = f"c{i % 4 + 1}"
        slug = pick_photo(domain, c["title"] + " " + c["tag"], used_photos)
        tag_html = f'<span class="tag">{E(c["tag"])}</span>' if c["tag"] else ""
        blurb_html = f"<p>{E(c['blurb'])}</p>" if c["blurb"] else ""
        alt_txt = f"{c['title']} — {domain}"
        feat_tiles.append(
            f'<li><a class="tile has-img {cls}" href="{E(c["href"])}" data-search="{E((c["title"] + " " + c["blurb"] + " " + c["tag"]).lower())}">'
            f'<span class="tile-media"><img src="{TILE_BASE}{slug}.webp" alt="{E(alt_txt)}" width="600" height="400" loading="lazy" decoding="async"><span class="tile-badge">{i+1:02d}</span></span>'
            f'<span class="tile-body">{tag_html}<h3>{E(c["title"])}</h3>{blurb_html}</span></a></li>'
        )

    chips = "".join(f'<a class="chip c{i % 4 + 1}" href="{E(c["href"])}"><i></i>{E(c["title"][:34])}</a>' for i, c in enumerate(cats[:6]))
    pillars = "".join(f'<li><span class="ico c{i+1}">{PILLAR_ICONS[i]}</span><div><b>{E(a)}</b><span>{E(b)}</span></div></li>' for i, (a, b) in enumerate(t["pillars"]))
    about_href = "about.html" if os.path.exists(os.path.join(ROOT, (f"{lang}/" if lang != "en" else "") + "about.html")) else "#network"
    desc = cfg.get(lang) or NET_SUBTITLES.get(lang, {}).get(domain) or cfg["en"]
    dir_sec = extract_directory_section(orig)
    body_scripts = extract_body_scripts(orig)

    h = build_head(domain, cfg, lang, depth_root, title, extract_head_seo(orig), rel_path)
    h += build_header(domain, cfg, lang, 0, nav_items, rel_path)
    h += (
        f'<main id="main">\n<section class="hero">\n<div class="wrap">\n'
        f'<p class="eyebrow">{t.get("flagship", "الموقع الرائد · شبكة Infinitle" if lang == "ar" else "Flagship publication · Infinitle network") if domain == "dubaiite.com" else t["eyebrow"]}</p>\n<h1>{E(h1)}</h1>\n<p class="lead">{E(lead)}</p>\n'
        f'<form class="search" id="site-search" role="search"><input type="search" placeholder="{E(t["search_ph"])}" aria-label="{E(t["search_ph"])}"><button type="submit">{t["search_btn"]}</button></form>\n'
        f'{f"<div class='chips'>{chips}</div>" if chips else ""}\n'
        f'{build_data_callout(domain, lang)}'
        f'</div>\n</section>\n'
    )
    if cat_tiles:
        h += (
            f'<section class="section" id="categories">\n<div class="wrap">\n'
            f'<div class="sec-head"><div><p class="eyebrow">{t["cat_eyebrow"]}</p><h2>{t["cat_h"]}</h2></div><p>{t["cat_p"]}</p></div>\n'
            f'<ul class="tiles">{"".join(cat_tiles)}</ul>\n</div>\n</section>\n'
        )
    if feat_tiles:
        h += (
            f'<section class="section soft" id="featured">\n<div class="wrap">\n'
            f'<div class="sec-head"><div><p class="eyebrow">{t["feat_eyebrow"]}</p><h2>{t["feat_h"]}</h2></div><p>{t["feat_p"]}</p></div>\n'
            f'<ul class="tiles guides">{"".join(feat_tiles)}</ul>\n</div>\n</section>\n'
        )
    if dir_sec:
        compat_map = [
            ("hero-search", '<form id="hero-search"><input type="search"></form>'),
            ("hero-q", '<input id="hero-q" type="search">'), ("q", '<input id="q" type="search">'),
            ("hero-emirate", '<select id="hero-emirate"></select>'),
            ("stat-schools", '<span id="stat-schools"></span>'),
            ("stat-curr", '<span id="stat-curr"></span>'),
            ("stat-fees", '<span id="stat-fees"></span>'),
            ("emirate-cards", '<div id="emirate-cards"></div>'),
            ("curr-chips", '<div id="curr-chips"></div>'),
            ("cmp-n", '<div class="compare-bar"><span id="cmp-n"></span><a id="cmp-go"></a><button id="cmp-clear"></button></div>'),
            ("stat-projects", '<span id="stat-projects"></span>'),
            ("stat-dev", '<span id="stat-dev"></span>'),
            ("stat-price", '<span id="stat-price"></span>'),
            ("country-cards", '<div id="country-cards"></div>'),
            ("em-cards", '<div id="em-cards"></div>'),
            ("tray", '<div id="tray"><div class="slots"></div><a class="go"></a></div>'),
        ]
        compat_els = [frag for cid, frag in compat_map if f'id="{cid}"' not in dir_sec and f"id='{cid}'" not in dir_sec]
        if 'filters-toggle' not in dir_sec:
            compat_els.append('<button class="filters-toggle" type="button"></button>')
        h += dir_sec + f'<div hidden aria-hidden="true" style="display:none">{"".join(compat_els)}</div>\n'
    h += (
        f'<section class="section">\n<div class="wrap">\n<div class="about">\n'
        f'<div><p class="eyebrow">{t["about_eyebrow"]}</p><h2>{t["about_h"]}</h2><p>{E(desc)}</p>'
        f'<p style="margin-top:14px"><a class="more" href="{about_href}">{t["about_link"]}</a></p></div>\n'
        f'<ul class="pillars">{pillars}</ul>\n</div>\n</div>\n</section>\n'
        f'{build_newsletter_section(domain, lang)}'
        f'{build_network_section(domain, lang)}</main>\n'
    )
    dir_photo_js = build_directory_photo_js(domain, lang) if dir_sec else ""
    h += build_footer(domain, cfg, lang, 0, HOME_SEARCH_JS + dir_photo_js + body_scripts)
    open(os.path.join(ROOT, rel_path), "w", encoding="utf-8").write(h)

def transform_inner(domain, cfg, rel_path, lang, nav_items):
    orig = open(os.path.join(ROOT, rel_path), encoding="utf-8", errors="replace").read()
    parts = rel_path.split("/")
    depth_root = len(parts) - 1
    depth_lang = (depth_root - 1) if lang != "en" else depth_root
    tm = re.search(r"<title>(.*?)</title>", orig, re.S | re.I)
    title = strip_tags(tm.group(1)) if tm else domain

    # Extract <main>...</main> (or body minus header/footer/scripts)
    mm = re.search(r"<main[^>]*>(.*?)</main>", orig, re.S | re.I)
    if mm:
        main_inner = mm.group(1)
    else:
        bm = re.search(r"<body[^>]*>(.*?)</body>", orig, re.S | re.I)
        main_inner = bm.group(1) if bm else orig
        main_inner = re.sub(r"<header[^>]*>.*?</header>", "", main_inner, flags=re.S | re.I)
        main_inner = re.sub(r"<footer[^>]*>.*?</footer>", "", main_inner, flags=re.S | re.I)
        main_inner = re.sub(r"<script\b[^>]*>.*?</script>", "", main_inner, flags=re.S | re.I)

    # Strip any duplicate network bar inside main
    main_inner = re.sub(r'<nav[^>]+class="[^"]*inf-net[^"]*"[^>]*>.*?</nav>', "", main_inner, flags=re.S | re.I)
    # Strip scripts that were inside <main> so we don't duplicate them (extract_body_scripts preserves all body scripts)
    main_inner = re.sub(r"<script\b[^>]*>.*?</script>", "", main_inner, flags=re.S | re.I)
    body_scripts = extract_body_scripts(orig)

    # Inject real photos into static card/tile elements on inner pages that do not already have an <img>
    inner_used = set()
    CARD_RE = re.compile(
        r'(<(?:a|div|article|li)\b[^>]*\bclass="[^"]*\b(?:tile|card-item|gcard|pcard|guide-card|district-card|cat-card|zone-card|venue-card|school-card|clinic-card|project-card)\b[^"]*"[^>]*>)(.*?)(</(?:a|div|article|li)>)',
        re.S | re.I,
    )
    def _add_inner_photo(m):
        open_tag, body, close_tag = m.group(1), m.group(2), m.group(3)
        if "<img" in body.lower() or "tile-media" in body or "card-media" in body:
            return m.group(0)
        txt = strip_tags(body)[:120]
        sl = pick_photo(domain, txt, inner_used)
        alt = (txt[:70] + " — " + domain) if txt else domain
        media = f'<span class="card-media"><img src="{TILE_BASE}{sl}.webp" alt="{E(alt)}" width="600" height="400" loading="lazy" decoding="async"></span>'
        return open_tag + media + body + close_tag
    main_inner = CARD_RE.sub(_add_inner_photo, main_inner)

    h = build_head(domain, cfg, lang, depth_root, title, extract_head_seo(orig), rel_path)
    h += build_header(domain, cfg, lang, depth_lang, nav_items, rel_path)
    orig_main_id = re.search(r'<main\b[^>]*\bid="([^"]+)"', orig, re.I)
    main_id = orig_main_id.group(1) if orig_main_id else "main"
    founder_about = build_founder_block(lang, "about") if os.path.basename(rel_path) == "about.html" else ""
    h += f'<main id="{main_id}">\n{main_inner.strip()}\n{founder_about}</main>\n'
    h += build_footer(domain, cfg, lang, depth_lang, build_directory_photo_js(domain, lang) + body_scripts)
    open(os.path.join(ROOT, rel_path), "w", encoding="utf-8").write(h)


# ---- Infinitle network site 18: update legacy lists and counts at build time ----
def sync_site18(h, lang):
    import json as _json
    ar = lang == "ar"
    replacements = [
        ("and all 17 Infinitle UAE publications", "and all 18 Infinitle network publications"),
        ("from 17 UAE sites in one briefing", "from 18 Infinitle network sites in one briefing"),
        ("من 17 موقعاً إماراتياً في رسالة واحدة", "من 18 موقعاً في شبكة Infinitle في رسالة واحدة"),
        ("14-site Infinitle network", "18-site Infinitle network"),
        ("15-site Infinitle network", "18-site Infinitle network"),
        ("16-site Infinitle network", "18-site Infinitle network"),
        ("17-site Infinitle network", "18-site Infinitle network"),
        ("19-site Infinitle network", "18-site Infinitle network"),
        ("16 site Infinitle network", "18-site Infinitle network"),
        ("16-site network", "18-site network"),
        ("16 sites", "18 sites"),
        ("17 sites", "18 sites"),
        ("17-site <strong>Infinitle</strong> network", "18-site <strong>Infinitle</strong> network"),
        ("17 Independent UAE &amp; Gulf Guides", "18 Independent UAE, Gulf &amp; Middle East Guides"),
        ("17 Independent UAE & Gulf Guides", "18 Independent UAE, Gulf & Middle East Guides"),
        ("17 independent UAE &amp; Gulf publications", "18 independent UAE, Gulf &amp; Middle East publications"),
        ("17 independent uae &amp; gulf publications", "18 independent uae, gulf &amp; middle east publications"),
        ("17 independent UAE & Gulf publications", "18 independent UAE, Gulf & Middle East publications"),
        ("17 independent uae & gulf publications", "18 independent uae, gulf & middle east publications"),
        ("مواقع شبكة Infinitle الـ 17", "مواقع شبكة Infinitle الـ 18"),
        ("المكوّنة من 17 موقعاً", "المكوّنة من 18 موقعاً"),
        ("المواقع الـ 17 المستقلة في شبكة", "المواقع الـ 18 المستقلة في شبكة"),
        ("المواقع الـ 17 المستقلة في شبكة", "المواقع الـ 18 المستقلة في شبكة"),
        ("شبكة Infinitle — 17 موقعاً مستقلاً في الإمارات والخليج", "شبكة Infinitle — 18 موقعاً مستقلاً في الإمارات والخليج والشرق الأوسط"),
        ("شبكة Infinitle: 17 دليلاً مستقلاً في الإمارات والخليج", "شبكة Infinitle: 18 دليلاً مستقلاً في الإمارات والخليج والشرق الأوسط"),
    ]
    for old, new in replacements:
        h = h.replace(old, new)

    def add_list(m):
        block = m.group(0)
        if "middleeastagent.com" in block:
            return block
        # Only complete network lists; leave partial lists such as data sources alone.
        domains = [d for d, _, _ in NETWORK if d not in ("infinitle.com", "middleeastagent.com")]
        low = block.lower()
        if sum(1 for d in domains if d in low) < 15:
            return block
        item = re.search(r'<li\b[^>]*>(?:(?!</li>).)*?href="https://arabcamelracing\.com/(?:ar/)?"(?:(?!</li>).)*?</li>', block, re.S)
        if not item:
            return block
        old = item.group(0)
        # Copy the existing item structure, replacing its domain and topic.
        new = old.replace("https://arabcamelracing.com/", "https://middleeastagent.com/")
        new = new.replace("arabcamelracing<wbr>.com", "middleeastagent<wbr>.com").replace("arabcamelracing.com", "middleeastagent.com")
        label = "أدلة دول الشرق الأوسط" if ar else "Middle East country guides"
        if " — " in new:
            new = new.split(" — ", 1)[0] + " — " + label + "</li>"
        else:
            return block
        return block[:item.end()] + new + block[item.end():]

    h = re.sub(r"<ul\b[^>]*>.*?</ul>", add_list, h, flags=re.S)

    def schema(m):
        try:
            data = _json.loads(m.group(2))
        except Exception:
            return m.group(0)
        changed = [False]
        def walk(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k in ("subOrganization", "sameAs", "hasPart") and isinstance(v, list):
                        txt = _json.dumps(v, ensure_ascii=False)
                        domains = [d for d, _, _ in NETWORK if d not in ("infinitle.com", "middleeastagent.com")]
                        if sum(1 for d in domains if d in txt.lower()) >= 10 and "middleeastagent.com" not in txt:
                            last = next((x for x in v if "arabcamelracing.com" in _json.dumps(x).lower()), None)
                            if isinstance(last, str):
                                v.append("https://middleeastagent.com/")
                                changed[0] = True
                            elif isinstance(last, dict):
                                v.append({"@type": "Organization", "@id": "https://middleeastagent.com/#organization",
                                          "name": "middleeastagent.com", "url": "https://middleeastagent.com/"})
                                changed[0] = True
                    walk(v)
            elif isinstance(o, list):
                for x in o:
                    walk(x)
        walk(data)
        if not changed[0]:
            return m.group(0)
        return m.group(1) + _json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c") + m.group(3)

    return re.sub(r'(<script[^>]*type=["\']application/ld\+json["\'][^>]*>)(.*?)(</script>)', schema, h, flags=re.S | re.I)



# ---- Build-time multilingual mirror generator (fr, tr, ckb from EN source + committed i18n/*.json) ----
_I18N_SKIP_TAGS = {"script", "style", "svg", "noscript", "code", "pre"}
_I18N_VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
_I18N_TRANS_ATTRS = {"title", "alt", "placeholder", "aria-label"}
_ASSET_PREFIXES = ("assets/", "../assets/", "../../assets/", "favicon", "../favicon", "img/", "../img/", "css/", "../css/", "js/", "../js/", "images/", "../images/", "fonts/", "../fonts/", "data/", "../data/")

def _i18n_key(s):
    return hashlib.md5(re.sub(r"\s+", " ", s).strip().encode("utf-8")).hexdigest()[:12]

def _tr_text(s, tr_map):
    if not s or not s.strip():
        return s
    m = re.match(r"^(\s*)(.*?)(\s*)$", s, re.S)
    lead, core, trail = m.group(1), m.group(2), m.group(3)
    k = _i18n_key(core)
    if k in tr_map:
        return lead + tr_map[k] + trail
    return s

def _rewrite_url_for_lang(val, lang):
    if not val:
        return val
    v = val.strip()
    if v.startswith(("http://", "https://", "mailto:", "tel:", "javascript:", "data:", "#")):
        return val
    if v.startswith(_ASSET_PREFIXES):
        return "../" + v
    if v.startswith("/") and not v.startswith(("//", "/assets/", "/ar/", "/fr/", "/tr/", "/ckb/", "/favicon", "/notrack/")):
        return f"/{lang}" + v
    return val

class _HTMLTranslator(HTMLParser):
    def __init__(self, tr_map, lang, domain):
        super().__init__(convert_charrefs=True)
        self.tr_map = tr_map
        self.lang = lang
        self.domain = domain
        self.skip_depth = 0
        self.out = []

    def _fmt_attrs(self, tag, attrs):
        t = tag.lower()
        d = {k.lower(): (v if v is not None else "") for k, v in attrs}
        is_trans_meta = (
            t == "meta" and (
                d.get("name", "").lower() in ("description", "keywords")
                or d.get("property", "").lower() in ("og:title", "og:description", "twitter:title", "twitter:description")
            )
        )
        parts = []
        for k, v in attrs:
            kl = k.lower()
            if v is None:
                parts.append(k)
                continue
            val = html.unescape(v)
            if t == "html" and kl == "lang":
                val = self.lang
            elif t == "html" and kl == "dir":
                val = "rtl" if self.lang in ("ar", "ckb") else "ltr"
            elif is_trans_meta and kl == "content":
                val = _tr_text(val, self.tr_map)
            elif kl in _I18N_TRANS_ATTRS:
                val = _tr_text(val, self.tr_map)
            elif kl in ("href", "src", "poster"):
                val = _rewrite_url_for_lang(val, self.lang)
            parts.append(f'{k}="{html.escape(val, quote=True)}"')
        return (" " + " ".join(parts)) if parts else ""

    def handle_starttag(self, tag, attrs):
        t = tag.lower()
        if t in _I18N_SKIP_TAGS:
            self.skip_depth += 1
        self.out.append(f"<{tag}{self._fmt_attrs(tag, attrs)}>")

    def handle_startendtag(self, tag, attrs):
        self.out.append(f"<{tag}{self._fmt_attrs(tag, attrs)}/>")

    def handle_endtag(self, tag):
        t = tag.lower()
        if t in _I18N_SKIP_TAGS and self.skip_depth > 0:
            self.skip_depth -= 1
        if t not in _I18N_VOID_TAGS:
            self.out.append(f"</{tag}>")

    def handle_data(self, data):
        if self.skip_depth > 0:
            self.out.append(data)
        else:
            self.out.append(html.escape(_tr_text(data, self.tr_map), quote=False))

    def handle_entityref(self, name):
        ch = html.unescape(f"&{name};")
        self.out.append(html.escape(ch, quote=False) if self.skip_depth == 0 else f"&{name};")

    def handle_charref(self, name):
        ch = html.unescape(f"&#{name};")
        self.out.append(html.escape(ch, quote=False) if self.skip_depth == 0 else f"&#{name};")

    def handle_comment(self, data):
        self.out.append(f"<!--{data}-->")

    def handle_decl(self, decl):
        self.out.append(f"<!{decl}>")

def generate_extra_languages(domain):
    i18n_dir = os.path.join(ROOT, ".github", "scripts", "i18n")
    if not os.path.isdir(i18n_dir):
        return []
    en_files = []
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", ".github", "ar", "fr", "tr", "ckb", "notrack", "node_modules")]
        for f in files:
            if not f.endswith(".html") or f == "404.html" or (f.startswith("google") and len(f) < 35):
                continue
            rel = os.path.relpath(os.path.join(root, f), ROOT).replace("\\", "/")
            en_files.append(rel)

    generated_langs = []
    for lang in ("fr", "tr", "ckb"):
        jp = os.path.join(i18n_dir, f"{lang}.json")
        if not os.path.exists(jp):
            continue
        tr_map = json.load(open(jp, encoding="utf-8"))
        for rel in en_files:
            raw = open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace").read()
            tr = _HTMLTranslator(tr_map, lang, domain)
            tr.feed(raw)
            tr.close()
            out_p = os.path.join(ROOT, lang, rel)
            os.makedirs(os.path.dirname(out_p), exist_ok=True)
            open(out_p, "w", encoding="utf-8").write("".join(tr.out))
        generated_langs.append(lang)
    return generated_langs

def update_sitemap_langs(domain, langs):
    sm_p = os.path.join(ROOT, "sitemap.xml")
    if not os.path.exists(sm_p) or not langs:
        return
    sm = open(sm_p, encoding="utf-8", errors="replace").read()
    existing = set(re.findall(r"<loc>(.*?)</loc>", sm))
    extra = []
    for lang in langs:
        lroot = os.path.join(ROOT, lang)
        if not os.path.isdir(lroot):
            continue
        for root, dirs, files in os.walk(lroot):
            for f in sorted(files):
                if not f.endswith(".html"):
                    continue
                rel = os.path.relpath(os.path.join(root, f), ROOT).replace("\\", "/")
                url = f"https://{domain}/" + (rel[:-10] if rel.endswith("/index.html") else rel)
                if url not in existing:
                    existing.add(url)
                    extra.append(f"  <url><loc>{url}</loc></url>")
    if extra and "</urlset>" in sm:
        sm = sm.replace("</urlset>", "\n".join(extra) + "\n</urlset>", 1)
        open(sm_p, "w", encoding="utf-8").write(sm)

def apply_dataset_licenses(root):
    """Apply the approved CC BY-NC 4.0 license to Dataset markup and add a visible notice."""
    import hashlib as _hashlib, html as _html, json as _json, os as _os, re as _re, sys as _sys

    license_url = "https://creativecommons.org/licenses/by-nc/4.0/"
    en_notice = "Data compilation licensed {license}: free to reuse with credit and a link for non-commercial use; commercial use requires permission. Third-party sources cited remain under their own terms."
    en_business = "For commercial use, contact us through our {partners}."
    en_partners = "partners page"
    ar_values = {
        en_notice: "مجموعة البيانات مرخّصة بموجب {license}: يمكن إعادة استخدامها مجاناً لأغراض غير تجارية مع ذكر المصدر وإضافة رابط؛ ويتطلب الاستخدام التجاري الحصول على إذن. تبقى مصادر الأطراف الثالثة المذكورة خاضعة لشروطها الخاصة.",
        en_business: "للاستخدام التجاري، تواصلوا معنا عبر {partners}.",
        en_partners: "صفحة الشركاء",
    }
    cache = {}

    def translated(text, lang):
        if lang == "en":
            return text
        if lang == "ar":
            return ar_values[text]
        if lang not in cache:
            script_dir = _os.path.join(root, ".github", "scripts")
            path = _os.path.join(script_dir, "i18n", lang + ".json")
            if _os.path.isfile(path):
                with open(path, encoding="utf-8") as f:
                    cache[lang] = _json.load(f)
            elif _os.path.isfile(_os.path.join(script_dir, "mea_i18n.py")):
                if script_dir not in _sys.path:
                    _sys.path.insert(0, script_dir)
                from mea_i18n import DATA_LICENSE_I18N
                cache[lang] = DATA_LICENSE_I18N[lang]
            else:
                raise SystemExit("BUILD CHECK FAILED: missing dataset license translations for " + lang)
        key = _hashlib.md5(_re.sub(r"\s+", " ", text).strip().encode("utf-8")).hexdigest()[:12]
        if key not in cache[lang]:
            raise SystemExit("BUILD CHECK FAILED: missing dataset license translation for " + lang + ": " + text)
        return cache[lang][key]

    def reject_constant(value):
        raise ValueError("nonstandard JSON constant " + value)

    def add_license(obj):
        changed = False
        found = False
        if isinstance(obj, dict):
            kind = obj.get("@type")
            if kind == "Dataset" or (isinstance(kind, list) and "Dataset" in kind):
                found = True
                if obj.get("license") != license_url:
                    obj["license"] = license_url
                    changed = True
            children = obj.values()
        elif isinstance(obj, list):
            children = obj
        else:
            children = []
        for child in children:
            c, f = add_license(child)
            changed = changed or c
            found = found or f
        return changed, found

    script_re = _re.compile(r'(<script\b[^>]*\bld\+json[^>]*>)(.*?)(<\/script\s*>)', _re.I | _re.S)
    notice_re = _re.compile(r'<p class="inf-data-license"[^>]*>.*?</p>\n?', _re.S)

    for base, dirs, files in _os.walk(root):
        dirs[:] = [d for d in dirs if d not in (".git", ".github", "node_modules", "notrack")]
        for name in files:
            if not name.endswith(".html"):
                continue
            path = _os.path.join(base, name)
            rel = _os.path.relpath(path, root).replace(_os.sep, "/")
            with open(path, encoding="utf-8") as f:
                original = f.read()
            has_dataset = [False]

            def replace_script(m):
                try:
                    data = _json.loads(m.group(2), parse_constant=reject_constant)
                except ValueError as exc:
                    raise SystemExit("BUILD CHECK FAILED: invalid JSON-LD in " + rel + ": " + str(exc))
                changed, found = add_license(data)
                has_dataset[0] = has_dataset[0] or found
                if not changed:
                    return m.group(0)
                encoded = _json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
                _json.loads(encoded, parse_constant=reject_constant)
                return m.group(1) + encoded + m.group(3)

            h = script_re.sub(replace_script, original)
            sub = rel
            for lc in ("ar", "fr", "tr", "ckb"):
                if rel.startswith(lc + "/"):
                    sub = rel[len(lc) + 1:]
                    break
            cname = _os.path.join(root, "CNAME")
            domain = ""
            if _os.path.isfile(cname):
                with open(cname, encoding="utf-8") as f:
                    domain = f.read().strip()
            extra = (
                (domain == "middleeastagent.com" and sub == "data.html")
                or (domain == "infinitle.com" and sub in ("editorial-policy.html", "indices.html"))
            )
            if has_dataset[0] or extra:
                lm = _re.search(r'<html\b[^>]*\blang=["\']([^"\']+)', h, _re.I)
                lang = lm.group(1).lower().split("-")[0] if lm else "en"
                if lang not in ("en", "ar", "fr", "tr", "ckb"):
                    raise SystemExit("BUILD CHECK FAILED: unsupported language in " + rel)
                lic = '<a href="' + license_url + '" rel="license noopener" target="_blank" dir="ltr">CC BY-NC 4.0</a>'
                partner_url = "https://infinitle.com/" + ("" if lang == "en" else lang + "/") + "partners.html"
                partner = '<a href="' + partner_url + '">' + _html.escape(translated(en_partners, lang), quote=False) + "</a>"
                text = _html.escape(translated(en_notice, lang), quote=False).replace("{license}", lic)
                business = _html.escape(translated(en_business, lang), quote=False).replace("{partners}", partner)
                notice = '<p class="inf-data-license" style="margin:16px 0;font-size:14px;line-height:1.6">' + text + " " + business + "</p>\n"
                h = notice_re.sub("", h)
                if '<div class="data-grid2">' in h:
                    h = h.replace('<div class="data-grid2">', notice + '<div class="data-grid2">', 1)
                elif domain == "middleeastagent.com" and "</table></div>" in h:
                    h = h.replace("</table></div>", "</table></div>" + notice, 1)
                elif domain == "infinitle.com" and sub == "editorial-policy.html" and "</div>\n</div></main>" in h:
                    h = h.replace("</div>\n</div></main>", notice + "</div>\n</div></main>", 1)
                elif "</main>" in h:
                    if domain == "infinitle.com" and "</div></main>" in h:
                        h = h.replace("</div></main>", notice + "</div></main>", 1)
                    else:
                        h = h.replace("</main>", notice + "</main>", 1)
                else:
                    raise SystemExit("BUILD CHECK FAILED: no place for dataset license notice in " + rel)
            if h != original:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(h)


def main():
    domain = detect_domain()
    cfg = SITES[domain]
    gen_langs = generate_extra_languages(domain)

    nav_by_lang = {}
    for lc in ("en", "ar", "fr", "tr", "ckb"):
        hp = os.path.join(ROOT, "index.html" if lc == "en" else os.path.join(lc, "index.html"))
        if os.path.exists(hp):
            nv = extract_nav(open(hp, encoding="utf-8", errors="replace").read(), lc)
            dp = os.path.join(ROOT, "data.html" if lc == "en" else os.path.join(lc, "data.html"))
            if os.path.exists(dp) and not any(h == "data.html" for _, h in nv):
                nv.append((UI[lc].get("data_nav", "البيانات" if lc == "ar" else "Data"), "data.html"))
            nav_by_lang[lc] = nv
        else:
            nav_by_lang[lc] = []

    html_files = []
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", ".github", "notrack", "node_modules")]
        for f in files:
            if f.endswith(".html") and not (f.startswith("google") and len(f) < 35):
                rel = os.path.relpath(os.path.join(root, f), ROOT).replace("\\", "/")
                html_files.append(rel)

    count = 0
    for rel in sorted(html_files):
        lang = "en"
        for lc in ("ar", "fr", "tr", "ckb"):
            if rel == f"{lc}/index.html" or rel.startswith(f"{lc}/"):
                lang = lc
                break
        nav = nav_by_lang.get(lang, nav_by_lang.get("en", []))
        if rel in ("index.html", "ar/index.html", "fr/index.html", "tr/index.html", "ckb/index.html"):
            transform_home(domain, cfg, rel, lang, nav)
        else:
            transform_inner(domain, cfg, rel, lang, nav)
        _p = os.path.join(ROOT, rel)
        with open(_p, encoding="utf-8") as _f:
            _h = _f.read()
        _synced = sync_site18(_h, lang)
        if _synced != _h:
            with open(_p, "w", encoding="utf-8") as _f:
                _f.write(_synced)
        count += 1
    # Update sitemap first so footer counts match sitemap.xml and infinitle.com hub identically (Item 7)
    update_sitemap_langs(domain, gen_langs)
    sm_p = os.path.join(ROOT, "sitemap.xml")
    if os.path.exists(sm_p):
        _locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", open(sm_p, encoding="utf-8", errors="replace").read())
        en_n = ar_n = 0
        for _u in _locs:
            _path = re.sub(r"^https?://[^/]+", "", _u)
            if _path.startswith("/ar/") or _path == "/ar": ar_n += 1
            elif not _path.startswith(("/fr/", "/tr/", "/ckb/")) and _path not in ("/fr", "/tr", "/ckb"): en_n += 1
        tot_n = len(_locs)
    else:
        en_n = sum(1 for r in html_files if not r.startswith(("ar/", "fr/", "tr/", "ckb/")))
        ar_n = sum(1 for r in html_files if r.startswith("ar/"))
        tot_n = len(html_files)
    cov_en = f'<div class="f-coverage" style="font-size:12px;color:var(--muted,#64748b);margin-top:8px">Published sitemap pages: {en_n} EN · {ar_n} AR ({tot_n:,} across 5 languages) · Measured 2026-12-27</div>'
    cov_ar = f'<div class="f-coverage" style="font-size:12px;color:var(--muted,#64748b);margin-top:8px">صفحات خريطة الموقع المنشورة: {en_n} بالإنجليزية · {ar_n} بالعربية ({tot_n:,} عبر 5 لغات) · قياس 2026-12-27</div>'
    for rel in html_files:
        _p = os.path.join(ROOT, rel)
        _h = open(_p, encoding="utf-8", errors="replace").read()
        if "f-coverage" not in _h and "</footer>" in _h:
            _cov = cov_ar if rel.startswith("ar/") else cov_en
            _h = _h.replace("</footer>", _cov + "</footer>", 1)
            open(_p, "w", encoding="utf-8").write(_h)


    # Phase 2 Proof Layer: Verification Ledger on entity/guide pages & Trust Score on data.html
    import sys as _sys
    _sys.path.insert(0, os.path.join(ROOT, ".github", "scripts"))
    import trust_rules as _trust

    _TRUST_BY_DOMAIN = {}
    _trust_site = next((k for k, v in _trust.DATASETS.items() if v[0] == domain.replace(".", "-")), None)
    if _trust_site:
        with open(os.path.join(ROOT, _trust.DATASETS[_trust_site][1]), encoding="utf-8") as _f:
            _TRUST_BY_DOMAIN[domain] = _trust.score_dataset(_trust_site, json.load(_f))
    elif domain == "dubaiguidelines.com":
        _trust_site = "dubaiguidelines"
        _TRUST_BY_DOMAIN[domain] = _trust.score_guidelines(ROOT)

    _TRUST_LABELS = {
        "en": ("Trust score", "official/primary", "checked ≤90d", "Checked", "Check date not recorded", "records", "secondary", "indicative", "Coverage & Trust", "Report correction"),
        "ar": ("درجة الثقة", "مصادر رسمية/أولية", "تم فحصها خلال 90 يوماً", "تم الفحص", "تاريخ الفحص غير مسجّل", "سجلات", "ثانوية", "استرشادية", "خريطة التغطية", "الإبلاغ عن تصحيح"),
        "fr": ("Score de confiance", "sources officielles/primaires", "vérifiés depuis ≤90 j", "Vérifié le", "Date de vérification non enregistrée", "entrées", "secondaires", "indicatives", "Couverture et confiance", "Signaler une correction"),
        "tr": ("Güven puanı", "resmî/birincil", "son 90 günde kontrol edildi", "Kontrol tarihi", "Kontrol tarihi kaydedilmemiş", "kayıt", "ikincil", "gösterge niteliğinde", "Kapsam ve güven", "Düzeltme bildir"),
        "ckb": ("نمرەی متمانە", "سەرچاوەی فەرمی/سەرەتایی", "لە ماوەی ٩٠ ڕۆژدا پشکنراو", "پشکنراو", "بەرواری پشکنین تۆمار نەکراوە", "تۆمار", "لاوەکی", "ڕێنمایی", "نەخشەی داپۆشین و متمانە", "ڕاپۆرتکردنی هەڵە"),
    }
    _GOV_DOMAINS = (
        ".gov.ae", "khda.gov.ae", "adek.gov.ae", "spea.shj.ae", "dha.gov.ae", "doh.gov.ae",
        "mohap.gov.ae", "sha.shj.ae", "dld.gov.ae", "dsc.gov.ae", "difc.ae", "dmcc.ae",
        "adgm.com", "jafza.ae", "dafz.ae", "dso.ae", "dic.ae", "tecomgroup.ae", "shams.ae",
        "rakez.com", "ifza.com", "meydanfz.ae", "masdar.ae", "hamriyahfreezone.ae",
        "saif-zone.com", "ajmanfreezone.ae", "fujairahfreezone.com", "uaqftz.com",
        "kizad.ae", "twofour54.com", "dubaisouth.ae", "rta.ae", "dewa.gov.ae", "u.ae",
    )
    _SEC_DOMAINS = ("wikipedia.org", "tripadvisor.", "timeout", "zomato.", "bayut.", "propertyfinder.", "whichschooladvisor.", "edsarabia.")
    _SKIP_DOMAINS = (
        "infinitle.com", "dubaiite.com", "elites.ae", "internationalschools.ae", "gulfproperty.ae",
        "finedining.ae", "uaefz.ae", "antiaging.ae", "surgeons.ae", "oldmoney.ae", "dubaimesh.com",
        "dubaiboutiques.com", "dubaiguidelines.com", "robos.ae", "embodied.ae", "synth.ae", "ai1.ae",
        "arabcamelracing.com", "middleeastagent.com", "fonts.googleapis.com", "fonts.gstatic.com",
        "googletagmanager.com", "google-analytics.com", "schema.org", "w3.org", "x.com", "twitter.com",
        "linkedin.com", "instagram.com", "facebook.com", "youtube.com", "api.web3forms.com",
    )
    _TOP_PAGES = {"index.html", "data.html", "about.html", "contact.html", "privacy.html", "terms.html", "methodology.html", "search.html", "404.html"}
    _ext_re = re.compile(r'href=["\'](https?://([^/"\']+)(/[^"\']*)?)["\']', re.I)

    def _classify_source(page_html):
        for m in _ext_re.finditer(page_html):
            url, host = m.group(1), m.group(2).lower()
            if host.startswith("www."):
                host = host[4:]
            if any(host == sd or host.endswith("." + sd) for sd in _SKIP_DOMAINS):
                continue
            _shared = _trust.classify_url(url, "Indicative", _trust_site)
            if _shared == "Secondary" or any(sd in host for sd in _SEC_DOMAINS):
                return host, url, "Secondary", "ثانوي", "#fef3c7", "#92400e"
            if any(host == gd or host.endswith(gd) for gd in _GOV_DOMAINS):
                return host, url, "Official", "رسمي", "#e6f4f1", "#0f766e"
            return host, url, "Official site", "الموقع الرسمي", "#e8f1f8", "#0f4c81"
        return domain, f"https://{domain}/data.html", "Indicative", "استرشادي", "#f1f5f9", "#475569"

    _ledger_dates = {}
    _ledger_default = None
    if _trust_site in _trust.DATASETS:
        with open(os.path.join(ROOT, _trust.DATASETS[_trust_site][1]), encoding="utf-8") as _f:
            _ld = json.load(_f)
        _lmta = _ld.get("meta", {}) if isinstance(_ld, dict) else {}
        _ledger_default = _trust.parse_date((_lmta or {}).get("checked")) or _trust.parse_date(_ld.get("checked") if isinstance(_ld, dict) else None)
        for _r in _trust.dataset_rows(_ld, _trust.DATASETS[_trust_site][2]):
            _id = _r.get("id") or _r.get("slug")
            if _id and _r.get("checked"):
                _ledger_dates[str(_id)] = _trust.parse_date(_r.get("checked"))

    def _ledger_date_text(sub, page_html, lc):
        d = _ledger_default
        slug = os.path.splitext(os.path.basename(sub))[0]
        if slug in _ledger_dates:
            d = _ledger_dates[slug]
        if domain == "dubaiguidelines.com":
            m = re.search(r"Last checked:\s*(\d{4}-\d{2}-\d{2})", page_html)
            if not m:
                en_p = os.path.join(ROOT, sub)
                if os.path.isfile(en_p):
                    m = re.search(r"Last checked:\s*(\d{4}-\d{2}-\d{2})", open(en_p, encoding="utf-8").read())
            d = _trust.parse_date(m.group(1)) if m else None
        labels = _TRUST_LABELS.get(lc, _TRUST_LABELS["en"])
        return f"{labels[3]} {d.isoformat()}" if d else labels[4]

    for rel in html_files:
        _p = os.path.join(ROOT, rel)
        _h = open(_p, encoding="utf-8", errors="replace").read()
        _parts = rel.replace("\\\\", "/").split("/")
        _is_lang_dir = _parts[0] in ("ar", "fr", "tr", "ckb")
        _lc = _parts[0] if _is_lang_dir else "en"
        _sub = "/".join(_parts[1:]) if _is_lang_dir else rel
        _is_ar = _lc == "ar"
        _base = _sub.split("/")[-1].lower()

        # 1. Trust Score banner on data.html
        if _sub.lower() == "data.html" and domain in _TRUST_BY_DOMAIN:
            _v = _TRUST_BY_DOMAIN[domain]
            _L = _TRUST_LABELS.get(_lc, _TRUST_LABELS["en"])
            _primary = _v["official_gov"] + _v["official_site"]
            _pct = f'{_v["pct_official_or_primary"]:g}% {_L[1]} ({_primary} / {_v["records"]})'
            if _v["pct_checked_90d"] is None:
                _fresh = _L[4]
            else:
                _fresh = f'{_v["pct_checked_90d"]:g}% {_L[2]} · {_L[3]} {_v["checked_date"]}'
            _note = f'{_v["records"]} {_L[5]}'
            if _v["secondary"]:
                _note += f' · {_v["secondary"]} {_L[6]}'
            if _v["indicative"]:
                _note += f' · {_v["indicative"]} {_L[7]}'
            _lang_prefix = "" if _lc == "en" else _lc + "/"
            _t_html = (
                f'<div class="inf-trust-bar" style="max-width:1120px;margin:14px auto;padding:12px 16px;'
                f'background:#f8fafc;border:1px solid #cbd5e1;border-radius:10px;font-size:13px;color:#334155;'
                f'display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between">'
                f'<span><strong>{_L[0]}:</strong> {_pct} · {_fresh} ({_note})</span>'
                f'<span><a href="https://infinitle.com/{_lang_prefix}coverage.html" style="color:#0f4c81;font-weight:600;text-decoration:none">'
                f'{_L[8]}</a> · '
                f'<a href="https://infinitle.com/{_lang_prefix}corrections.html" style="color:#0f4c81;text-decoration:none">'
                f'{_L[9]}</a></span></div>'
            )
            _existing = re.search(r'<div class="inf-trust-bar"[^>]*>.*?</div>', _h, re.S)
            if _existing:
                _h = _h[:_existing.start()] + _t_html + _h[_existing.end():]
                open(_p, "w", encoding="utf-8").write(_h)
            elif "</header>" in _h:
                _h = _h.replace("</header>", "</header>\n" + _t_html, 1)
                open(_p, "w", encoding="utf-8").write(_h)

        # 2. Verification Ledger on entity / detail pages
        elif ("/" in _sub or _base not in _TOP_PAGES) and "inf-vledger" in _h:
            _existing_ledger = re.search(r'<aside class="inf-vledger".*?</aside>', _h, re.S)
            if _existing_ledger:
                _ledger = _existing_ledger.group(0)
                _lm = re.search(r'<a href="([^"]+)"[^>]*>(.*?)</a>', _ledger, re.S)
                if _lm:
                    _lu = html.unescape(_lm.group(1))
                    _lt = _trust.classify_url(_lu, "Indicative", _trust_site)
                    if _lt == "Secondary":
                        _new_label = {"en": "Secondary", "ar": "ثانوي", "fr": "Secondaire", "tr": "İkincil", "ckb": "لاوەکی"}.get(_lc, "Secondary")
                        _ledger2 = re.sub(r'<span style="background:[^"]*;padding:2px 8px;border-radius:999px;font-weight:700;font-size:11px">.*?</span>',
                                          f'<span style="background:#fef3c7;color:#92400e;padding:2px 8px;border-radius:999px;font-weight:700;font-size:11px">{_new_label}</span>', _ledger, flags=re.S)
                        if _ledger2 != _ledger:
                            _h = _h[:_existing_ledger.start()] + _ledger2 + _h[_existing_ledger.end():]
                            open(_p, "w", encoding="utf-8").write(_h)

        elif ("/" in _sub or _base not in _TOP_PAGES) and "inf-vledger" not in _h:
            _host, _surl, _lbl_en, _lbl_ar, _bg, _fg = _classify_source(_h)
            _lbl = _lbl_ar if _is_ar else _lbl_en
            _ledger_tr = {
                "fr": {"Official": "Officiel", "Official site": "Site officiel", "Secondary": "Secondaire", "Indicative": "Indicatif"},
                "tr": {"Official": "Resmî", "Official site": "Resmî site", "Secondary": "İkincil", "Indicative": "Gösterge niteliğinde"},
                "ckb": {"Official": "فەرمی", "Official site": "ماڵپەڕی فەرمی", "Secondary": "لاوەکی", "Indicative": "ڕێنمایی"},
            }
            if _lc in _ledger_tr:
                _lbl = _ledger_tr[_lc].get(_lbl_en, _lbl_en)
            _v_html = (
                f'<aside class="inf-vledger" aria-label="Verification ledger" '
                f'style="max-width:1120px;margin:18px auto 12px;padding:10px 14px;background:#ffffff;'
                f'border:1px solid #e2e8f0;border-radius:10px;font-size:12.5px;color:#475569;'
                f'display:flex;flex-wrap:wrap;gap:8px;align-items:center">'
                f'<span><strong>{"سجل التحقق" if _is_ar else "Verification ledger"}:</strong> '
                f'{"المصدر" if _is_ar else "Source"}: <a href="{_surl}" target="_blank" rel="noopener" style="color:#0f4c81">{_host}</a></span>'
                f'<span>· {_ledger_date_text(_sub, _h, _lc)} ·</span>'
                f'<span style="background:{_bg};color:{_fg};padding:2px 8px;border-radius:999px;font-weight:700;font-size:11px">{_lbl}</span>'
                f'<span style="margin-inline-start:auto"><a href="https://infinitle.com/{"ar/" if _is_ar else ""}corrections.html" style="color:#64748b;text-decoration:none">'
                f'{"الإبلاغ عن تصحيح ↗" if _is_ar else "Report correction ↗"}</a></span></aside>'
            )
            if "</main>" in _h:
                _h = _h.replace("</main>", _v_html + "\n</main>", 1)
                open(_p, "w", encoding="utf-8").write(_h)
            elif "<footer" in _h:
                _h = _h.replace("<footer", _v_html + "\n<footer", 1)
                open(_p, "w", encoding="utf-8").write(_h)

    # Keep the uaefz.ae data-page authority count aligned with the computed trust score.
    if domain == "uaefz.ae":
        _uz = _TRUST_BY_DOMAIN[domain]
        for _lc2 in ("en", "ar", "fr", "tr", "ckb"):
            _dp = os.path.join(ROOT, "data.html" if _lc2 == "en" else os.path.join(_lc2, "data.html"))
            if not os.path.isfile(_dp):
                continue
            _dh = open(_dp, encoding="utf-8").read()
            _new, _n = re.subn(
                r'(<div class="data-kpi"><b>)\d+ / \d+(</b><span>[^<]*emaarmalls\.ae[^<]*</span></div>)',
                lambda m: m.group(1) + f'{_uz["official_gov"] + _uz["official_site"]} / {_uz["records"]}' + m.group(2),
                _dh, count=1)
            if _new != _dh:
                open(_dp, "w", encoding="utf-8").write(_new)

    apply_dataset_licenses(ROOT)
    import sys as _proof_sys
    _proof_dir = os.path.join(str(ROOT), ".github", "scripts")
    if _proof_dir not in _proof_sys.path:
        _proof_sys.path.insert(0, _proof_dir)
    from dataset_proof import apply_dataset_proof
    apply_dataset_proof(ROOT)
    from geo_build import apply_geo
    apply_geo(ROOT, domain)

    from mobile_nav import apply_mobile_nav
    apply_mobile_nav(ROOT, domain)

    import sys as _seo_sys
    _seo_dir = os.path.join(str(ROOT), ".github", "scripts")
    if _seo_dir not in _seo_sys.path:
        _seo_sys.path.insert(0, _seo_dir)
    from seo_indexing import apply_seo_indexing
    apply_seo_indexing(ROOT, domain)

    # Build-time safety checks (Items 1 & 9): fail if Python dict reprs or stale site counts exist
    bad_dict = []
    bad_stale = []
    stale_re = re.compile(r"\b(?:14|15|16|17|19)[\s-]site\b", re.I)
    for rel in html_files:
        _h = open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace").read()
        if "{'" in _h or "{&#x27;" in _h:
            bad_dict.append(rel)
        if stale_re.search(_h):
            bad_stale.append(rel)
    if bad_dict:
        raise SystemExit(f"BUILD CHECK FAILED on {domain}: raw Python dict repr found in {bad_dict[:5]}")
    if bad_stale:
        raise SystemExit(f"BUILD CHECK FAILED on {domain}: stale site-count string found in {bad_stale[:5]}")

    print(f"{domain}: redesigned {count} HTML pages cleanly (EN={en_n}, AR={ar_n}, total={tot_n}; langs: en, ar" + (", " + ", ".join(gen_langs) if gen_langs else "") + ").")

if __name__ == "__main__":
    main()
