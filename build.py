"""Generate the Oasis Gardens demo site (static HTML pages, robots.txt, sitemap.xml).

    python build.py

Run it after changing content here or after editing style.css / app.js: the pages link
those files with a content hash (?v=...), so browsers always fetch the latest version.
Before deploying, set SITE_URL to the public address (see README, "Go-live checklist"):

    SITE_URL=https://your-site.netlify.app/ python build.py
"""
import hashlib
import json
import os
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).parent

# ---------------------------------------------------------------------------
# Site settings — the README "Go-live checklist" walks through each of these.
# ---------------------------------------------------------------------------
SITE_NAME = 'Oasis Gardens'
# Public address. Only used where the web requires absolute URLs: Open Graph/Twitter
# images, canonical links, sitemap.xml, robots.txt and JSON-LD. Netlify builds set URL.
SITE_URL = (os.environ.get('SITE_URL') or os.environ.get('URL') or 'https://oasis-gardens.example/').rstrip('/') + '/'
# Folder the site is served from. Only 404.html uses it, because hosts show that page at
# any depth: '/' for Netlify, Vercel or a GitHub Pages user site, '/<repo>/' for a project site.
SITE_ROOT = os.environ.get('SITE_ROOT', '/')
DEMO = True  # True keeps the demo banner and noindex. Set to False at go-live.
NOTICE = 'Portfolio demo · Fictional landscaping company'
SHOW_NOTICE = False  # top banner; off in the portfolio version, so the header sits at top: 0
# Small credit line under the copyright in the footer bottom bar (None hides it).
FOOTER_CREDIT = 'Concept project · Design & development by Firdaous'
# Real contact details. While None, every phone/WhatsApp/email control opens a preview
# on the contact page instead of dialling, messaging or emailing anyone.
PHONE = None                    # e.g. '+971 4 000 0000': shown as written; tel: links use the digits only
WHATSAPP = None                 # international format, digits only
WHATSAPP_TEXT = "Hello Oasis Gardens, I'd like a quote for my garden."
EMAIL = None                    # e.g. 'hello@example.com'
# 'netlify': the quote and contact forms submit to Netlify Forms (form detection must be
# enabled for the site in Netlify). None: forms only show a preview and send nothing.
FORMS = None
YEAR = date.today().year

# ---------------------------------------------------------------------------
# Content
# ---------------------------------------------------------------------------
# (slug, title, summary, detail, icon, checklist, what-you-get cards, price factors)
services = [
    ('garden-design', 'Garden design', 'Plan a courtyard or garden around shade, paths and the way you use the space.',
     'Start with a site walk-through. We map the areas for seating, movement and planting before drawing a layout.', 'pen-ruler',
     ['Site walk-through with sun and shade mapping', 'Layout for seating, paths and planting', 'Planting and materials list before any work starts'],
     [('Site survey', 'Measurements, levels, access and existing planting recorded on one plan.'),
      ('Concept layout', 'Zones for seating, movement, shade and planting, drawn to scale.'),
      ('Planting plan', 'Species chosen for light, water needs and the maintenance you want.'),
      ('Clear scope', 'A written scope and timeline to review before anything is scheduled.')],
     ['Size of the garden or courtyard', 'Level changes, access and existing hardscape', 'Number of design revisions', 'Planting density and plant sizes', 'Irrigation and lighting coordination']),
    ('planting', 'Planting & installation', 'Choose planting for the light, available space and maintenance you want.',
     'We group plants with similar watering needs and use layers of foliage to give the space structure.', 'seedling',
     ['Plants grouped by water and light needs', 'Soil preparation and organic mulch', 'Layered planting for structure and shade'],
     [('Soil preparation', 'Beds cleared, improved and levelled before planting.'),
      ('Plant sourcing', 'Healthy stock sized to fill the space without crowding it.'),
      ('Installation', 'Planting, staking and a first deep watering on the day.'),
      ('Care notes', 'A simple watering and pruning guide for the first season.')],
     ['Number and size of plants', 'Soil condition and preparation needed', 'Access for barrows and deliveries', 'Mature trees or palms', 'Mulch, edging and finishing']),
    ('irrigation', 'Drip irrigation', 'Plan targeted watering for beds, trees and containers.',
     'We divide the garden into watering zones based on sun exposure and planting needs.', 'droplet',
     ['Zones based on sun exposure and planting', 'Drippers sized for beds, trees and pots', 'Timer set-up with a seasonal schedule'],
     [('Zone plan', 'Beds, trees and containers split into zones with their own schedule.'),
      ('Drip lines', 'Pressure-compensating drippers sized for each plant group.'),
      ('Controller set-up', 'Timers programmed for summer and winter watering.'),
      ('Leak check', 'A full run-through of every zone before handover.')],
     ['Number of zones and controllers', 'Distance from the water supply', 'Trees, beds and containers to cover', 'Existing pipework to reuse or replace', 'Paving or decking to cross']),
    ('maintenance', 'Garden maintenance', 'Keep planting, soil and irrigation in good condition throughout the year.',
     'A maintenance visit can include pruning, irrigation checks and seasonal planting adjustments.', 'scissors',
     ['Pruning, weeding and feeding', 'Irrigation checks on every visit', 'Seasonal planting adjustments'],
     [('Regular visits', 'Weekly, fortnightly or monthly visits agreed in advance.'),
      ('Pruning & shaping', 'Hedges, shrubs and palms kept tidy and healthy.'),
      ('Irrigation checks', 'Drippers, timers and leaks checked on each visit.'),
      ('Visit notes', 'A short note after each visit with anything that needs attention.')],
     ['Garden size and planting density', 'Visit frequency', 'Palm and tree pruning height', 'Green waste removal', 'Seasonal replanting']),
    ('terraces', 'Terrace gardens', 'Make a balcony or terrace more usable with containers and seating.',
     'We consider wind, shade and access before suggesting containers and suitable planting.', 'chair',
     ['Wind, shade, load and drainage checked first', 'Containers sized to keep the space usable', 'Planting that copes with heat and exposure'],
     [('Space check', 'Wind exposure, shade, drainage and access reviewed on site.'),
      ('Container plan', 'Planters placed to keep a clear route and room to sit.'),
      ('Exposure-proof planting', 'Species that handle heat, wind and reflected light.'),
      ('Watering options', 'Self-watering pots or a compact drip kit where it suits.')],
     ['Terrace size and floor level', 'Lift access and delivery route', 'Number and size of containers', 'Load and drainage checks', 'Irrigation for containers']),
    ('lighting', 'Outdoor lighting', 'Light steps, paths and seating areas for safer use after sunset.',
     'We sketch lighting positions around how you move and sit, with fixtures aimed to reduce glare.', 'lightbulb',
     ['Paths, steps and seating lit for safe use', 'Warm, low-glare fixtures', 'Timers and zones for easy control'],
     [('Lighting sketch', 'Fixture positions planned around paths, steps and seating.'),
      ('Low-glare fixtures', 'Warm, shielded fittings aimed away from eye level.'),
      ('Feature lighting', 'Gentle uplights for trees, palms and textured walls.'),
      ('Simple control', 'Timers or zones so the garden lights itself at dusk.')],
     ['Number of fixtures and zones', 'Cable runs and power points', 'Feature trees or walls to light', 'Timers and smart controls', 'Fixture finish and rating']),
]

# (slug, title, summary, category, ISO date, minutes, body blocks)
posts = [
    ('shade', 'Planning shade for a courtyard', 'Watch how light moves across the space before choosing where to sit.', 'Planning', '2026-10-14', 4, [
        ('p', 'Check the site in the morning and late afternoon. A spot that feels cool at breakfast can be exposed by sunset.'),
        ('p', 'Choose a seating area first, then decide whether a tree or a shade structure fits the space.'),
        ('h2', 'Map the light before you plant'),
        ('p', 'Walk the courtyard at three times of day and note where shadows fall from walls, neighbouring buildings and existing trees. A quick sketch with an arrow for the afternoon sun is enough to see which corners stay usable in summer.'),
        ('h2', 'Trees or structures?'),
        ('p', 'A multi-stem tree gives dappled shade and cools the air around it, but it needs room for roots and a few years to fill out. A pergola, sail or louvred roof gives shade on day one and suits small courtyards with shallow soil.'),
        ('tip', 'Plan shade for the hours you actually use the space. A breakfast terrace and an evening dining area need shade from opposite directions.'),
        ('h2', 'Layer the planting'),
        ('p', 'Once the main shade is decided, add lower layers — shrubs and groundcovers that cope with partial shade — to soften walls and keep paving cooler.'),
    ]),
    ('water', 'Watering a mixed garden', 'Give each planting area the water it needs.', 'Irrigation', '2026-09-30', 4, [
        ('p', 'Group plants with comparable watering needs. Trees and small containers often benefit from different schedules.'),
        ('p', 'Check soil moisture before increasing watering time. A blocked emitter can make one plant dry while the rest of the bed stays wet.'),
        ('h2', 'Zone by need, not by bed'),
        ('p', 'Lawns, shrubs, trees and pots dry out at different rates. Giving each group its own drip zone lets you water deeply where roots are deep and lightly where they are shallow, without overwatering the rest.'),
        ('h2', 'Water early'),
        ('p', 'Run watering cycles before sunrise. Less water evaporates, leaves dry quickly and the soil has time to absorb moisture before the heat of the day.'),
        ('tip', 'Push a finger or a moisture probe 5 cm into the soil before changing the timer. Dry on top does not always mean dry at the roots.'),
        ('h2', 'Check the system monthly'),
        ('p', 'Walk each zone while it runs. Look for dry patches, puddles and drippers that spray instead of drip — small fixes keep the whole garden even.'),
    ]),
    ('terrace-guide', 'Making room on a small terrace', 'Use layout and container placement to keep small spaces practical.', 'Terraces', '2026-09-12', 3, [
        ('p', 'Keep a clear route between the door and seating. Place taller planting at the edges to preserve usable space.'),
        ('p', 'Before adding large planters, check load and drainage with the property manager.'),
        ('h2', 'Start with the route'),
        ('p', 'Mark the path from the door to the seating area with tape before buying anything. Containers and furniture go around that route, never across it.'),
        ('h2', 'Choose containers that work hard'),
        ('p', 'Tall, narrow planters screen views without taking floor space, and a bench with planters behind it combines seating and greenery in one footprint.'),
        ('tip', 'Repeat one plant in several containers. A small terrace feels calmer with fewer species used more often.'),
        ('h2', 'Plan for wind'),
        ('p', 'Higher floors catch strong gusts. Use heavier pots and wind-tolerant planting, and secure anything that could tip or blow away.'),
    ]),
    ('heat-plants', 'Choosing plants for Dubai summers', 'Heat-tolerant planting that stays green with less water.', 'Planting', '2026-08-26', 4, [
        ('p', 'Summer heat, strong light and sandy soil narrow the plant list, but they do not make a garden dull. The key is choosing species that evolved for heat and drought and giving them a good start.'),
        ('h2', 'Start with natives and near-natives'),
        ('p', 'Plants from arid regions — desert grasses, bougainvillea, frangipani and date palms among them — cope with heat and need far less water once established.'),
        ('h2', 'Plant in the cooler months'),
        ('p', 'October to March is the best window for new planting. Roots establish before the summer heat, and young plants need less help through their first season.'),
        ('tip', 'A 5–8 cm layer of mulch over the root zone keeps soil cooler and can noticeably reduce how often you water.'),
        ('h2', 'Give plants room'),
        ('p', 'Crowded planting competes for water and air. Space plants for their mature size and fill the gaps with mulch rather than extra plants.'),
    ]),
    ('mulch-soil', 'Soil and mulch for a summer garden', 'Healthy soil holds water longer and keeps roots cooler.', 'Soil care', '2026-08-05', 3, [
        ('p', 'Sandy soil drains quickly and holds few nutrients. Improving it before planting is one of the most cost-effective things you can do for a garden in a hot climate.'),
        ('h2', 'Add organic matter'),
        ('p', 'Mixing compost into planting beds helps sandy soil hold moisture and nutrients. Work it into the top layer rather than burying it deep.'),
        ('h2', 'Mulch every bed'),
        ('p', 'A layer of bark, wood chip or gravel shades the soil, slows evaporation and keeps weeds down. Keep mulch a few centimetres away from stems and trunks.'),
        ('tip', 'Top up organic mulch once or twice a year. It breaks down slowly and feeds the soil as it goes.'),
        ('h2', 'Test before you feed'),
        ('p', 'A simple soil test shows whether beds need nutrients or a pH adjustment, so you feed what the plants actually need.'),
    ]),
    ('path-lighting', 'Lighting a garden path', 'Warm, low-glare lights make evenings safer and calmer.', 'Lighting', '2026-07-18', 3, [
        ('p', 'Good garden lighting is mostly about what you do not notice: no glare, no harsh bright spots, no fixtures that dazzle. Aim for soft pools of light where people walk and sit.'),
        ('h2', 'Light the route first'),
        ('p', 'Start with steps, level changes and the path from the door to the seating area. Low bollards or wall lights at regular intervals make the route easy to follow.'),
        ('h2', 'Keep it warm and shielded'),
        ('p', 'Choose warm white light and fixtures that point down or are shielded, so light falls on the ground and planting rather than into people’s eyes.'),
        ('tip', 'Put feature lighting — uplights on palms or textured walls — on its own zone, so it can stay off when you only need the path.'),
        ('h2', 'Plan for control'),
        ('p', 'A timer or light sensor switches the lights on at dusk without anyone remembering, and zones let you light only the areas you are using.'),
    ]),
]

questions = [
    ('Where do you work?', 'Oasis Gardens covers homes, courtyards and terraces across Dubai.'),
    ('What should I include in a quote request?', 'Include the service, area, type of space and your preferred date.'),
    ('What affects the price?', 'Size, access, materials and the amount of preparation needed affect the quote.'),
    ('Can I request ongoing maintenance?', 'Yes. Include the frequency you want in your enquiry.'),
    ('Can you work with an existing garden?', 'Yes. The scope can include retaining existing plants and updating planting, watering or lighting.'),
    ('How long does a typical project take?', 'Planting or irrigation work often takes a few days on site; a full design and installation can take several weeks. The quote sets out the timeline before anything is scheduled.'),
    ('Which plants cope with Dubai summers?', 'Heat-tolerant and native species such as desert grasses, bougainvillea and palms handle summer best, especially when planted in the cooler months and mulched well.'),
    ('Do you design for balconies and small terraces?', 'Yes. We check wind, load and drainage first, then plan containers and seating so the space stays usable.'),
    ('Is outdoor lighting safe around planting and water?', 'Fixtures are chosen with suitable outdoor ratings and placed to avoid glare. On a live project, a licensed electrician makes the connections.'),
    ('What happens after I send a quote request?', 'Oasis Gardens is a concept project, so the quote form is a preview and nothing is sent. A real landscaping business would confirm the details, arrange a site visit if needed and then share a written quote.'),
]

reviews = [
    ('Nadia R.', 'Dubai Hills Estate', 'Courtyard design', 'The layout gave us a shaded spot for breakfast and kept a clear path from the back door.'),
    ('James P.', 'Dubai Marina', 'Terrace planting', 'The planting plan worked around the wind on our balcony and left enough room for a small table.'),
    ('Huda A.', 'Arabian Ranches', 'Drip irrigation', 'Splitting the watering into zones made it easier to look after the planters and garden beds.'),
    ('Karim S.', 'Jumeirah', 'Garden maintenance', 'Visits are on time, and the note after each one tells us exactly what was pruned, fed and checked.'),
    ('Elena M.', 'Palm Jumeirah', 'Outdoor lighting', 'The path lights are warm and low, so the garden feels calm in the evening instead of floodlit.'),
    ('Faisal D.', 'Emirates Hills', 'Planting & installation', 'They grouped the plants by watering needs, and the new beds looked settled within a few weeks.'),
]

areas = ['Dubai Hills Estate', 'Arabian Ranches', 'Jumeirah', 'Dubai Marina', 'Palm Jumeirah', 'Emirates Hills',
         'The Springs', 'The Meadows', 'The Lakes', 'Al Barari', 'Damac Hills', 'Tilal Al Ghaf', 'Al Furjan',
         'Mudon', 'Jumeirah Golf Estates', 'Jumeirah Village Circle', 'Umm Suqeim', 'Al Barsha']

stats = [(12, '+', 'Years designing gardens'), (850, '+', 'Gardens planted & cared for'), (100, '%', 'Client satisfaction')]

why_us = [
    ('sun', 'Planned around shade', 'We map sun, wind and how you use the space before choosing a single plant.'),
    ('hand-holding-droplet', 'Water-wise by design', 'Drip zones, mulch and heat-tolerant planting keep summer water use predictable.'),
    ('clipboard-check', 'Clear scope, no surprises', 'You review the layout, planting list and timeline before any work is scheduled.'),
]

quote_steps = [
    ('Tell us about your project', 'Choose a service and share your Dubai neighborhood, type of space and preferred start date.'),
    ('Discuss the scope', 'For a live enquiry, we’d review access, site conditions and materials with you before pricing the work.'),
    ('Review the quote', 'Confirm the scope and timing before scheduling the work. Try a sample request in the demo.'),
]

install_steps = [
    ('Share your site', 'Share your site and the service you need — the type of space, your area and a rough timeline.'),
    ('Agree the scope', 'Review the scope and agree a date. Layout, planting and materials are confirmed in writing first.'),
    ('Install and hand over', 'Install the garden and review its care needs, with simple notes for the first season.'),
]

price_factors = ['Size of the garden, courtyard or terrace', 'Access for materials and equipment',
                 'Soil preparation and levelling', 'Plant sizes, species and quantities',
                 'Irrigation zones and controllers', 'Lighting fixtures, cable runs and power']

# ---------------------------------------------------------------------------
# Media. Each entry is a base path; build.py finds its -480/-800/-1200/-1280/-1600
# .webp variants (and the unsuffixed original) and writes srcset/sizes for them.
# The first existing candidate wins, so a missing photo falls back to FALLBACK_IMAGE.
# ---------------------------------------------------------------------------
FALLBACK_IMAGE = 'assets/media/banner-villa-garden'


def media(*candidates):
    for base in candidates:
        if variants(base):
            return base
    raise FileNotFoundError(f'no image variants for {candidates}')


def webp_size(path):
    """Width and height of a .webp file, read from its header."""
    b = Path(path).read_bytes()[:30]
    kind = b[12:16]
    if kind == b'VP8 ':
        return int.from_bytes(b[26:28], 'little') & 0x3FFF, int.from_bytes(b[28:30], 'little') & 0x3FFF
    if kind == b'VP8L':
        bits = int.from_bytes(b[21:25], 'little')
        return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    if kind == b'VP8X':
        return int.from_bytes(b[24:27], 'little') + 1, int.from_bytes(b[27:30], 'little') + 1
    raise ValueError(f'not a WebP file: {path}')


_variant_cache = {}


def variants(base):
    """[(width, height, relative path)] for every .webp rendition of base, smallest first."""
    if base not in _variant_cache:
        found = []
        for suffix in ['-480', '-800', '-1200', '-1280', '-1600', '']:
            p = ROOT / f'{base}{suffix}.webp'
            if p.exists():
                w, h = webp_size(p)
                found.append((w, h, f'{base}{suffix}.webp'))
        found.sort()
        _variant_cache[base] = [v for i, v in enumerate(found) if i == 0 or v[0] != found[i - 1][0]]
    return _variant_cache[base]


POST_IMAGES = {'shade': 'blog-pergola', 'water': 'blog-watering', 'terrace-guide': 'blog-terrace-pots',
               'heat-plants': 'blog-desert-plants', 'mulch-soil': 'blog-mulch', 'path-lighting': 'service-lighting'}
IMG = {
    'about': media('assets/media/gallery-villa-lawn', FALLBACK_IMAGE),
    'services_intro': media('assets/media/service-garden-design', FALLBACK_IMAGE),
    'operations': media('assets/media/banner-path', FALLBACK_IMAGE),
    'gallery': [
        (media('assets/media/gallery-villa-lawn', FALLBACK_IMAGE), 'Modern villa with a lawn and palm trees'),
        (media('assets/media/gallery-courtyard-olive', FALLBACK_IMAGE), 'Stone courtyard with olive trees and potted plants'),
        (media('assets/media/gallery-poolside', FALLBACK_IMAGE), 'Swimming pool framed by lush tropical planting'),
        (media('assets/media/gallery-rooftop', FALLBACK_IMAGE), 'Rooftop terrace with clipped trees and planters'),
        (media('assets/media/gallery-xeriscape', FALLBACK_IMAGE), 'Desert-style planting with aloes and boulders'),
        (media('assets/media/gallery-night', FALLBACK_IMAGE), 'Garden at night with string lights and a small pool'),
    ],
    'banner': {
        'about': media('assets/media/banner-villa-garden', FALLBACK_IMAGE),
        'services': media('assets/media/banner-pool', FALLBACK_IMAGE),
        'faq': media('assets/media/banner-palms', FALLBACK_IMAGE),
        'blog': media('assets/media/banner-path', FALLBACK_IMAGE),
        'contact': media('assets/media/gallery-night', FALLBACK_IMAGE),
        'quote': media('assets/media/gallery-courtyard-olive', FALLBACK_IMAGE),
        'legal': media('assets/media/gallery-rooftop', FALLBACK_IMAGE),
        '404': media('assets/media/blog-golden-palms', FALLBACK_IMAGE),
    },
    'service': {s[0]: media(f'assets/media/service-{s[0]}', FALLBACK_IMAGE) for s in services},
    'post': {p[0]: media(f'assets/media/{POST_IMAGES[p[0]]}', FALLBACK_IMAGE) for p in posts},
}
HERO_POSTER = media('assets/video/hero-poster', FALLBACK_IMAGE)
HERO_VIDEO = [(f, t) for f, t in [('assets/video/hero.webm', 'video/webm'), ('assets/video/hero.mp4', 'video/mp4')] if (ROOT / f).exists()]
SERVICES_VIDEO = [(f, t) for f, t in [('assets/video/services.webm', 'video/webm'), ('assets/video/services.mp4', 'video/mp4')] if (ROOT / f).exists()]
SERVICES_POSTER = media('assets/video/services-poster', IMG['services_intro'])
SHARE_IMAGE = 'assets/og-image.jpg'


def picture(base, alt, sizes='100vw', cls='', lazy=True, priority=False):
    """Responsive <img> with srcset. Below-the-fold images lazy-load."""
    vs = variants(base)
    w, h, _ = vs[-1]
    src = next((p for vw, _, p in vs if vw >= 800), vs[-1][2])
    srcset = ', '.join(f'{p} {vw}w' for vw, _, p in vs)
    attrs = [f'src="{src}"', f'srcset="{srcset}"', f'sizes="{sizes}"', f'width="{w}"', f'height="{h}"', f'alt="{escape(alt)}"']
    if cls:
        attrs.append(f'class="{cls}"')
    attrs.append('fetchpriority="high"' if priority else ('loading="lazy" decoding="async"' if lazy else 'decoding="async"'))
    return f'<img {" ".join(attrs)}>'


def largest(base):
    return variants(base)[-1][2]


# ---------------------------------------------------------------------------
# Icons: Font Awesome Free 6.5.1 SVGs (CC BY 4.0) from assets/icons, inlined.
# ---------------------------------------------------------------------------
_icons = {}


def icon(name, cls='icon'):
    if name not in _icons:
        svg = (ROOT / 'assets' / 'icons' / f'{name}.svg').read_text(encoding='utf-8')
        view_box = svg.split('viewBox="', 1)[1].split('"', 1)[0]
        paths = svg[svg.index('<path'):svg.rindex('</svg>')]
        _icons[name] = (view_box, paths)
    view_box, paths = _icons[name]
    return f'<svg class="{cls}" viewBox="{view_box}" aria-hidden="true" focusable="false">{paths}</svg>'


LOGO_MARK = ('<svg class="logo-mark" viewBox="0 0 48 48" aria-hidden="true" focusable="false">'
             '<circle cx="24" cy="24" r="21.5" fill="none" stroke="currentColor" stroke-width="2.5"/>'
             '<path d="M13.5 34.5C13.5 21 21.5 13.5 35 13.5c0 13.5-7.5 21.5-21 21.5z" fill="currentColor"/>'
             '<path d="M15.5 32.5 29.5 18.5" fill="none" stroke="var(--logo-vein, #0B1420)" stroke-width="2" stroke-linecap="round"/></svg>')


def logo(cls='logo'):
    return (f'<a class="{cls}" href="index.html">{LOGO_MARK}'
            '<span class="logo-text"><span class="logo-name">Oasis Gardens</span><span class="logo-tag">Dubai landscaping</span></span></a>')


# ---------------------------------------------------------------------------
# Contact controls: previews in the demo, real links once PHONE/WHATSAPP/EMAIL are set.
# ---------------------------------------------------------------------------
def phone_link():
    return (f'tel:{"".join(c for c in PHONE if c.isdigit() or c == "+")}', 'Call now') if PHONE else ('contact.html#phone-preview', 'Call preview')


def whatsapp_link():
    if WHATSAPP:
        text = f'?text={quote(WHATSAPP_TEXT, safe="")}' if WHATSAPP_TEXT else ''
        return (f'https://wa.me/{WHATSAPP}{text}', 'WhatsApp')
    return ('contact.html#whatsapp-preview', 'WhatsApp preview')


def email_link():
    if EMAIL:
        return (f'mailto:{EMAIL}', EMAIL)
    if FORMS:
        return ('contact.html#contact-form', 'Send a message')
    return ('contact.html#email-preview', 'Email preview')


def ext(href):
    """Chat links open in a new tab so the site stays open behind them."""
    return ' target="_blank" rel="noopener"' if href.startswith('https://') else ''


# ---------------------------------------------------------------------------
# Page shell
# ---------------------------------------------------------------------------
nav = [('index', 'Home'), ('about', 'About'), ('services', 'Services'), ('faq', 'FAQ'),
       ('quote', 'Get a quote'), ('contact', 'Contact'), ('blog', 'Blog')]


CSP_FORM_ACTION = "'self'" if FORMS else "'none'"


def file_hash(name):
    return hashlib.sha256((ROOT / name).read_bytes()).hexdigest()[:10]


def head(slug, title, description, image=None, preload_image=None, extra_head=''):
    page_url = SITE_URL + ('' if slug == 'index' else f'{slug}.html')
    full_title = f'{title} | {SITE_NAME}' if slug != 'index' else f'{SITE_NAME} | Garden design & care in Dubai'
    # Versioned so chat apps (WhatsApp caches previews) fetch the new image after it changes.
    share = SITE_URL + (image or SHARE_IMAGE) + f'?v={file_hash(image or SHARE_IMAGE)}'
    tags = [
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        # Forms may only post back to this site (Netlify Forms); 'none' when forms are preview-only.
        f'<meta http-equiv="Content-Security-Policy" content="form-action {CSP_FORM_ACTION}">',
    ]
    if DEMO:
        tags.append('<meta name="robots" content="noindex,nofollow">')  # DEMO: remove at go-live (DEMO = False)
    tags += [
        f'<title>{escape(full_title)}</title>',
        f'<meta name="description" content="{escape(description)}">',
        f'<link rel="canonical" href="{page_url}">',
        '<meta property="og:type" content="website">',
        f'<meta property="og:site_name" content="{SITE_NAME}">',
        f'<meta property="og:title" content="{escape(full_title)}">',
        f'<meta property="og:description" content="{escape(description)}">',
        f'<meta property="og:url" content="{page_url}">',
        f'<meta property="og:image" content="{share}">',
        f'<meta property="og:image:secure_url" content="{share}">',
        '<meta property="og:image:type" content="image/jpeg">',
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="Villa garden with a wide green lawn — {SITE_NAME}">',
        '<meta property="og:locale" content="en_US">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{escape(full_title)}">',
        f'<meta name="twitter:description" content="{escape(description)}">',
        f'<meta name="twitter:image" content="{share}">',
        '<meta name="theme-color" content="#0B1420">',
        '<link rel="icon" href="favicon.svg" type="image/svg+xml">',
        '<link rel="icon" href="favicon-32.png" sizes="32x32" type="image/png">',
        '<link rel="apple-touch-icon" href="apple-touch-icon.png">',
        '<link rel="manifest" href="site.webmanifest">',
        '<link rel="preload" href="assets/fonts/space-grotesk-latin-var.woff2" as="font" type="font/woff2" crossorigin>',
        '<link rel="preload" href="assets/fonts/inter-latin-var.woff2" as="font" type="font/woff2" crossorigin>',
    ]
    if preload_image:
        vs = variants(preload_image)
        srcset = ', '.join(f'{p} {vw}w' for vw, _, p in vs)
        tags.append(f'<link rel="preload" as="image" imagesrcset="{srcset}" imagesizes="100vw" fetchpriority="high">')
    tags += [
        f'<link rel="stylesheet" href="style.css?v={file_hash("style.css")}">',
        f'<script src="app.js?v={file_hash("app.js")}" defer></script>',
        # Reveal-on-scroll styles only apply when JavaScript runs, so nothing stays hidden without it.
        '<script>document.documentElement.classList.add("js")</script>',
        '<!-- Icons: Font Awesome Free 6.5.1 by @fontawesome - https://fontawesome.com License - https://fontawesome.com/license/free (Icons: CC BY 4.0) -->',
    ]
    return '\n'.join(tags) + extra_head


def header(active):
    current = ' aria-current="page"'
    links = ''.join(
        f'<li><a class="nav-link" href="{key}.html"{current if key == active else ""}>{label}</a></li>'
        for key, label in nav)
    notice = f'<div class="notice" role="note">{NOTICE}</div>' if SHOW_NOTICE else ''
    return f'''<a class="skip-link" href="#main">Skip to content</a>
{notice}
<header class="site-header" id="site-header">
  <div class="container header-inner">
    {logo()}
    <nav class="main-nav" id="main-nav" aria-label="Main navigation"><ul>{links}</ul></nav>
    <a class="btn btn-primary header-cta" href="quote.html">Get a quote</a>
    <button class="hamburger" id="hamburger" type="button" aria-controls="main-nav" aria-expanded="false" aria-label="Open menu"><span></span><span></span><span></span></button>
  </div>
</header>'''


def footer(quote_target='quote.html'):
    phone_href, phone_label = phone_link()
    wa_href, wa_label = whatsapp_link()
    mail_href, mail_label = email_link()
    social = ''.join(
        f'<li><a class="social-{key}" href="contact.html#channels" aria-label="{name} (preview, no live profile)">{icon(glyph)}</a></li>'
        for key, name, glyph in [('ig', 'Instagram', 'instagram-brands'), ('fb', 'Facebook', 'facebook-f-brands'),
                                 ('pi', 'Pinterest', 'pinterest-p-brands'), ('yt', 'YouTube', 'youtube-brands'),
                                 ('li', 'LinkedIn', 'linkedin-in-brands')])
    quick = ''.join(f'<li><a href="{k}.html">{l}</a></li>' for k, l in nav)
    about = 'Garden design, planting and year-round care for villas, courtyards and terraces across Dubai.'
    credit = f'<p class="footer-copy footer-credit">{escape(FOOTER_CREDIT)}</p>' if FOOTER_CREDIT else ''
    newsletter_note = ' Demo signup: use a sample email.' if DEMO else ''
    return f'''<footer class="site-footer">
  <div class="container footer-top">
    <div class="footer-col footer-brand">
      {logo('logo footer-logo')}
      <p class="footer-about">{about}</p>
    </div>
    <div class="footer-col">
      <h2 class="footer-heading">Quick links</h2>
      <ul class="footer-links">{quick}</ul>
    </div>
    <div class="footer-col">
      <h2 class="footer-heading">Contact</h2>
      <ul class="footer-contact">
        <li>{icon('phone')}<a href="{phone_href}">{PHONE or phone_label}</a></li>
        <li>{icon('whatsapp-brands')}<a href="{wa_href}"{ext(wa_href)}>{'WhatsApp chat' if WHATSAPP else wa_label}</a></li>
        <li>{icon('envelope')}<a href="{mail_href}">{mail_label}</a></li>
        <li>{icon('location-dot')}<span>Dubai, United Arab Emirates</span></li>
      </ul>
    </div>
    <div class="footer-col">
      <h2 class="footer-heading">Newsletter</h2>
      <p class="footer-newsletter-text">Seasonal garden notes a few times a year.{newsletter_note}</p>
      <form class="newsletter-form" data-form="newsletter" novalidate>
        <div class="newsletter-row">
          <label class="sr-only" for="newsletter-email">Email address</label>
          <input id="newsletter-email" name="email" type="email" placeholder="demo@example.com" autocomplete="off" data-rule="email" required aria-describedby="newsletter-email-error">
          <button class="btn btn-primary newsletter-btn" type="submit">Subscribe</button>
        </div>
        <span class="form-error" id="newsletter-email-error"></span>
        <p class="form-success newsletter-success" role="status" hidden>Signup preview complete. Nothing was stored.</p>
      </form>
    </div>
  </div>
  <div class="footer-bottom">
    <div class="container footer-bottom-inner">
      <div class="footer-meta"><p class="footer-copy">© <span data-year>{YEAR}</span> Oasis Gardens</p>{credit}</div>
      <ul class="footer-legal"><li><a href="privacy.html">Privacy</a></li><li><a href="terms.html">Terms</a></li><li><span>Illustrative photography</span></li></ul>
      <ul class="footer-social">{social}</ul>
    </div>
  </div>
</footer>
<a class="whatsapp-float" href="{wa_href}"{ext(wa_href)} aria-label="{'Chat on WhatsApp' if WHATSAPP else wa_label}">{icon('whatsapp-brands')}</a>
<button class="back-to-top" id="back-to-top" type="button" aria-label="Back to top">{icon('arrow-up')}</button>
<nav class="mobile-cta-bar" aria-label="Quick contact">
  <a class="mcb-quote" href="{quote_target}">{icon('clipboard-list')}Get a quote</a>
  <a class="mcb-call" href="{phone_href}">{icon('phone')}{'Call' if PHONE else 'Call preview'}</a>
  <a class="mcb-wa" href="{wa_href}"{ext(wa_href)}>{icon('whatsapp-brands')}WhatsApp</a>
</nav>
<div class="scroll-progress" aria-hidden="true"><span class="scroll-progress-bar"></span><span class="scroll-progress-leaf">{icon('leaf')}</span></div>'''


LIGHTBOX = f'''<dialog class="lightbox" id="lightbox" aria-label="Enlarged image">
  <button class="lightbox-close" type="button" data-lightbox-close aria-label="Close image">{icon('xmark')}</button>
  <img alt="">
  <p class="lightbox-caption"></p>
</dialog>'''


def write(slug, title, description, body, active=None, quote_target='quote.html', image=None,
          preload_image=None, extra_head='', base_href=None):
    base = ''
    if base_href is not None:
        # The 404 page can be served at any URL depth, so it resolves links from the site root.
        base = ('<script>if(location.protocol!=="file:"){var b=document.createElement("base");'
                f'b.href={json.dumps(base_href)};document.head.appendChild(b)}}</script>\n')
    viewport = '<meta name="viewport" content="width=device-width,initial-scale=1">'
    head_html = head(slug, title, description, image, preload_image, extra_head)
    if base:
        head_html = head_html.replace(viewport, viewport + '\n' + base.rstrip(), 1)
    html = f'''<!doctype html>
<html lang="en">
<head>
{head_html}
</head>
<body class="page-{slug}{' has-notice' if SHOW_NOTICE else ''}">
{header(active or slug)}
<main id="main">
{body}
</main>
{footer(quote_target)}
{LIGHTBOX if 'data-gallery' in body else ''}
</body>
</html>
'''
    (ROOT / f'{slug}.html').write_text(html, encoding='utf-8')


# ---------------------------------------------------------------------------
# Components
# ---------------------------------------------------------------------------
def breadcrumb(trail):
    items = ''.join(f'<li><a href="{href}">{escape(label)}</a></li>' for label, href in trail[:-1])
    return (f'<nav class="breadcrumb anim anim-4" aria-label="Breadcrumb"><ol>{items}'
            f'<li aria-current="page">{escape(trail[-1][0])}</li></ol></nav>')


def page_hero(kicker, title, intro, trail, image, actions=''):
    return f'''<section class="page-hero">
  <div class="page-hero-media" aria-hidden="true">{picture(image, '', lazy=False, priority=True)}</div>
  <div class="page-hero-overlay" aria-hidden="true"></div>
  <div class="container page-hero-inner">
    <p class="page-kicker anim anim-1">{kicker}</p>
    <h1 class="anim anim-2">{title}</h1>
    <p class="page-intro anim anim-3">{intro}</p>
    {actions}{breadcrumb(trail)}
  </div>
</section>'''


def section_title(text, cls='', tag='h2', id_=None):
    id_attr = f' id="{id_}"' if id_ else ''
    return f'<{tag} class="section-title reveal{" " + cls if cls else ""}"{id_attr}>{text}</{tag}>'


def service_card(s, tag='h3'):
    slug, title, desc, *_rest = s
    glyph = s[4]
    return (f'<article class="service-card reveal"><span class="service-icon">{icon(glyph)}</span>'
            f'<{tag}><a class="card-link" href="service-{slug}.html">{title}</a></{tag}><p>{desc}</p>'
            f'<span class="card-more" aria-hidden="true">Explore {title.lower()} {icon("arrow-right")}</span></article>')


def services_grid(items):
    return '<div class="services-grid" data-stagger>' + ''.join(service_card(s) for s in items) + '</div>'


def stats_row():
    return '<div class="about-stats" data-stagger="0.1">' + ''.join(
        f'<div class="about-stat reveal"><span class="about-stat-number"><span data-count="{n}">{n:,}</span>{suffix}</span>'
        f'<span class="about-stat-label">{label}</span></div>' for n, suffix, label in stats) + '</div>'


def info_cards(items, cls='three'):
    cards = []
    for glyph, t, d in items:
        badge = f'<span class="info-icon">{icon(glyph)}</span>' if glyph else ''
        cards.append(f'<article class="info-card reveal">{badge}<h3>{t}</h3><p>{d}</p></article>')
    return f'<div class="info-grid {cls}" data-stagger>' + ''.join(cards) + '</div>'


def steps_section(title, intro, steps, media_html='', action=True, id_='how-it-works'):
    items = ''.join(
        f'<li class="ops-block reveal"><span class="ops-marker" aria-hidden="true">{i}</span><h3>{t}</h3><p>{d}</p></li>'
        for i, (t, d) in enumerate(steps, 1))
    button = '<div class="section-actions reveal"><a class="btn btn-primary" href="quote.html">Get a quote</a></div>' if action else ''
    return f'''<section class="operations" id="{id_}">
  <div class="container">
    {section_title(title, 'on-dark')}
    <p class="ops-intro reveal">{intro}</p>
    <ol class="ops-route" data-stagger="0.15">{items}</ol>
    {media_html}{button}
  </div>
</section>'''


def gallery(items, sizes='(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 380px'):
    tiles = ''.join(
        f'<li class="fleet-item reveal"><button class="gallery-btn" type="button" data-gallery data-full="{largest(base)}" '
        f'aria-label="Enlarge: {escape(alt.lower())}">{picture(base, alt, sizes)}<span class="gallery-zoom">{icon("magnifying-glass-plus")}</span></button></li>'
        for base, alt in items)
    return f'<ul class="fleet-gallery" data-stagger="0.08">{tiles}</ul>'


def review_cards():
    cards = []
    for i, (name, area, project, text) in enumerate(reviews, 1):
        initials = ''.join(part[0] for part in name.replace('.', '').split()[:2])
        stars = ''.join(icon('star') for _ in range(5))
        cards.append(
            f'<div class="review-card" role="group" aria-roledescription="slide" aria-label="Review {i} of {len(reviews)}">'
            f'<div class="review-top"><span class="review-avatar" aria-hidden="true">{initials}</span>'
            f'<div><span class="review-name">{name}</span><span class="review-location">{area} · {project}</span></div></div>'
            f'<blockquote class="review-text"><p>“{text}”</p></blockquote>'
            f'<p class="review-stars" role="img" aria-label="Rated 5 out of 5 (sample review)">{stars}</p></div>')
    return ''.join(cards)


def reviews_section():
    return f'''<section class="reviews" id="sample-reviews" aria-labelledby="reviews-heading">
  <div class="container">
    <h2 class="reviews-kicker reveal" id="reviews-heading">What our clients say</h2>
    <p class="reviews-subtitle reveal">{'Sample reviews' if DEMO else 'Homeowners across Dubai on their new gardens.'}</p>
    <div class="reviews-slider-wrap reveal" data-carousel role="region" aria-roledescription="carousel" aria-label="Sample reviews">
      <button class="reviews-nav" type="button" data-carousel-prev aria-label="Previous reviews">{icon('chevron-left')}</button>
      <div class="reviews-track-viewport"><div class="reviews-track" data-carousel-track>{review_cards()}</div></div>
      <button class="reviews-nav" type="button" data-carousel-next aria-label="Next reviews">{icon('chevron-right')}</button>
    </div>
    <div class="reviews-controls"><button class="reviews-pause" type="button" data-carousel-pause aria-pressed="false">{icon('pause', 'icon icon-pause')}{icon('play', 'icon icon-play')}<span>Pause autoplay</span></button></div>
  </div>
</section>'''


def areas_section():
    chips = ''.join(f'<li class="reveal">{a}</li>' for a in areas)
    return f'''<section class="info-section alt" id="areas">
  <div class="container">
    {section_title('Dubai areas we cover')}
    <p class="areas-note reveal">Example service areas for villa gardens, courtyards and terraces in Dubai, including:</p>
    <ul class="areas-grid" data-stagger="0.03">{chips}</ul>
    <p class="areas-note reveal">Not sure whether we cover your community? Mention it in your quote request.</p>
  </div>
</section>'''


def pricing_section(factors=price_factors, title='How quotes work'):
    items = ''.join(f'<li>{f}</li>' for f in factors)
    return f'''<section class="info-section" id="pricing">
  <div class="container">
    {section_title(title)}
    <div class="info-grid" data-stagger>
      <article class="info-card reveal"><span class="info-icon">{icon('clipboard-check')}</span><h3>A clear quote before any work</h3><p>Share your project details and we reply with a written scope and price. You decide whether to go ahead — a quote never commits you to anything.</p></article>
      <article class="info-card reveal"><span class="info-icon">{icon('ruler-combined') if (ROOT / 'assets/icons/ruler-combined.svg').exists() else icon('pen-ruler')}</span><h3>What affects the price</h3><ul class="price-list">{items}</ul></article>
    </div>
  </div>
</section>'''


def faq_items(items, prefix='faq'):
    out = []
    for i, (q, a) in enumerate(items, 1):
        out.append(
            f'<div class="faq-item reveal"><h3 class="faq-heading"><button class="faq-question" type="button" id="{prefix}-q{i}" '
            f'aria-expanded="false" aria-controls="{prefix}-a{i}">{q}{icon("chevron-down")}</button></h3>'
            f'<div class="faq-answer" id="{prefix}-a{i}" role="region" aria-labelledby="{prefix}-q{i}"><p>{a}</p></div></div>')
    return '<div class="faq-list" data-faq data-stagger="0.06">' + ''.join(out) + '</div>'


def cta_band(title='Planning a garden project?', text='Tell us about your space and try a sample quote request — it takes about two minutes.'):
    return f'''<section class="cta-band">
  <div class="container cta-band-inner">
    <div class="cta-band-text reveal"><h2>{title}</h2><p>{text}</p></div>
    <div class="cta-band-actions reveal"><a class="btn btn-primary" href="quote.html">Get a quote</a><a class="btn btn-outline" href="contact.html">Contact us</a></div>
  </div>
</section>'''


def human_date(iso):
    y, m, d = (int(x) for x in iso.split('-'))
    return date(y, m, d).strftime('%d %b %Y').lstrip('0')


def blog_card(p, heading='h3'):
    slug, title, desc, category, iso, minutes, _ = p
    return (f'<article class="blog-card reveal"><div class="blog-thumb">{picture(IMG["post"][slug], "", "(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 380px")}</div>'
            f'<div class="blog-body"><p class="blog-meta">{category} · <time datetime="{iso}">{human_date(iso)}</time></p>'
            f'<{heading}><a class="card-link" href="article-{slug}.html">{title}</a></{heading}><p>{desc}</p>'
            f'<span class="blog-status" aria-hidden="true">Read article {icon("arrow-right")}</span></div></article>')


def blog_grid(items):
    return '<div class="blog-grid" data-stagger>' + ''.join(blog_card(p) for p in items) + '</div>'


# Forms ---------------------------------------------------------------------
space_types = ['Villa garden', 'Courtyard', 'Balcony or terrace']
service_options = ''.join(f'<option value="{s[0]}">{escape(s[1])}</option>' for s in services)


def field(id_, label, control, cls='', optional=False):
    opt = ' <span class="form-optional">(optional)</span>' if optional else ''
    return (f'<div class="form-group{" " + cls if cls else ""}"><label for="{id_}">{label}{opt}</label>{control}'
            f'<span class="form-error" id="{id_}-error"></span></div>')


FORM_NOTE = ('Your message is sent to Oasis Gardens.'
             if FORMS else 'Demo only. Use sample details — nothing is sent.')


def netlify_form(name):
    """Attributes + hidden fields for Netlify Forms (form-name for JS posts, honeypot against bots)."""
    if FORMS != 'netlify':
        return '', ''
    # Netlify strips data-netlify / netlify-honeypot from the served HTML after detecting the form,
    # so app.js recognises live forms by data-submit="netlify" (and the hidden form-name field).
    attrs = f' name="{name}" method="POST" data-netlify="true" netlify-honeypot="bot-field" data-submit="netlify"'
    hidden = (f'<input type="hidden" name="form-name" value="{name}">'
              '<p class="hp-field" hidden><label>Leave this field empty: <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>')
    return attrs, hidden


def quote_form(prefix, title, preselect=None, compact=False):
    p = prefix
    service_select = service_options.replace(f'value="{preselect}"', f'value="{preselect}" selected') if preselect else service_options
    rows = [
        field(f'{p}-name', 'Name', f'<input id="{p}-name" name="name" autocomplete="name" placeholder="Your name" required data-rule="name" aria-describedby="{p}-name-error">'),
        field(f'{p}-phone', 'Phone', f'<input id="{p}-phone" name="phone" type="tel" inputmode="tel" maxlength="30" autocomplete="tel" placeholder="Your phone number" required data-rule="phone" aria-describedby="{p}-phone-error">'),
        field(f'{p}-area', 'Project area', f'<input id="{p}-area" name="area" autocomplete="off" placeholder="e.g. Dubai Hills" required data-rule="text" aria-describedby="{p}-area-error">'),
        field(f'{p}-site', 'Type of space', f'<select id="{p}-site" name="site" required data-rule="select" aria-describedby="{p}-site-error"><option value="">Choose a space</option>'
              + ''.join(f'<option>{t}</option>' for t in space_types) + '</select>'),
        field(f'{p}-date', 'Preferred date', f'<input id="{p}-date" name="date" type="date" data-rule="date" aria-describedby="{p}-date-error">', optional=True),
        field(f'{p}-service', 'Service', f'<select id="{p}-service" name="service" required data-rule="select" aria-describedby="{p}-service-error"><option value="">Choose a service</option>{service_select}</select>'),
    ]
    grid = ''.join(f'<div class="form-row">{rows[i]}{rows[i + 1]}</div>' for i in range(0, 6, 2))
    cls = 'quote-form hero-form' if compact else 'quote-form'
    attrs, hidden = netlify_form('quote')
    submit = 'Send quote request' if FORMS else 'Preview quote request'
    return f'''<form class="{cls}" id="{p}-form" data-form="quote"{attrs} novalidate>
  {hidden}<h2 class="form-title">{title}</h2>
  {grid}
  <button class="btn btn-primary form-submit" type="submit">{submit}</button>
  <p class="form-banner-error" role="alert" hidden>Please check the highlighted fields.</p>
  <div class="form-success" role="status" hidden></div>
  <p class="form-note">{FORM_NOTE}</p>
</form>'''


def contact_form():
    attrs, hidden = netlify_form('contact')
    submit = 'Send message' if FORMS else 'Preview message'
    return f'''<form class="contact-form" id="contact-form" data-form="contact"{attrs} novalidate>
  {hidden}<h2 class="form-title">Send a message</h2>
  <div class="form-row">
    {field('c-name', 'Name', '<input id="c-name" name="name" autocomplete="name" placeholder="Your name" required data-rule="name" aria-describedby="c-name-error">')}
    {field('c-email', 'Email', '<input id="c-email" name="email" type="email" autocomplete="email" placeholder="you@example.com" required data-rule="email" aria-describedby="c-email-error">')}
  </div>
  {field('c-subject', 'Subject', '<input id="c-subject" name="subject" autocomplete="off" placeholder="Courtyard planting" required data-rule="text" aria-describedby="c-subject-error">')}
  {field('c-message', 'Message', '<textarea id="c-message" name="message" rows="5" placeholder="Tell us about the space and what you would like to change." required data-rule="message" aria-describedby="c-message-error"></textarea>')}
  <button class="btn btn-primary form-submit" type="submit">{submit}</button>
  <p class="form-banner-error" role="alert" hidden>Please check the highlighted fields.</p>
  <div class="form-success" role="status" hidden></div>
  <p class="form-note">{FORM_NOTE}</p>
</form>'''


def video_block(sources, poster_base, cls, alt):
    """Muted looping clip that app.js loads only on wide screens without reduced motion."""
    if not sources:
        return picture(poster_base, alt, '(max-width: 1024px) 100vw, 560px', cls)
    data = ' '.join(f'data-src-{t.split("/")[1]}="{f}"' for f, t in sources)
    return (f'<div class="video-frame {cls}">{picture(poster_base, alt, "(max-width: 1024px) 100vw, 560px")}'
            f'<video class="lazy-video" muted loop playsinline preload="none" aria-hidden="true" {data}></video></div>')


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
def build_index():
    wa_href, wa_label = whatsapp_link()
    phone_href, phone_label = phone_link()
    video = ''
    if HERO_VIDEO:
        data = ' '.join(f'data-src-{t.split("/")[1]}="{f}"' for f, t in HERO_VIDEO)
        video = f'<video class="hero-video" muted loop playsinline preload="none" aria-hidden="true" {data}></video>'
    faq_preview = faq_items(questions[:4], 'home-faq')
    body = f'''<section class="hero" id="top">
  <div class="hero-media" aria-hidden="true">
    {picture(HERO_POSTER, '', '100vw', 'hero-poster', lazy=False, priority=True)}
    {video}
  </div>
  <div class="hero-overlay" aria-hidden="true"></div>
  <div class="container hero-inner">
    <p class="hero-kicker anim anim-1">Trusted by <span class="count-num" data-count="2500" data-count-hero data-suffix="+">2,500+</span> garden owners</p>
    <h1 class="hero-title anim anim-2">Make more of your outdoors.</h1>
    <p class="hero-tagline anim anim-3">Garden design &amp; care in Dubai, from shaded courtyards to planted terraces.</p>
    <p class="hero-desc anim anim-4">Build an outdoor space that fits your home and your routine — planned around shade, water and the way you use it.</p>
    <div class="hero-actions anim anim-5">
      <a class="btn btn-primary" href="quote.html">Get a quote</a>
      <a class="btn btn-outline" href="{phone_href}">{phone_label}</a>
      <a class="btn btn-wa" href="{wa_href}"{ext(wa_href)}>{icon('whatsapp-brands')}{wa_label}</a>
    </div>
  </div>
</section>

<section class="about" id="about">
  <div class="container about-grid">
    <div class="about-text">
      {section_title('Designed around your space')}
      <p class="reveal">We start with how you use your outdoor space and work through shade, irrigation and maintenance before deciding what to plant.</p>
      <p class="reveal">From a breakfast corner in a courtyard to a planted roof terrace, every garden gets a layout, a planting plan and a care routine that suit Dubai’s climate.</p>
      {stats_row()}
      <div class="section-actions reveal"><a class="btn btn-ghost" href="about.html">About Oasis Gardens</a></div>
    </div>
    <div class="about-image reveal">{picture(IMG['about'], 'Modern villa with a lawn and palm trees', '(max-width: 1024px) 100vw, 534px')}</div>
  </div>
</section>

<section class="services" id="services">
  <div class="container">
    <div class="services-intro">
      <div class="services-intro-text">
        {section_title('What we do')}
        <p class="pill-heading reveal">Garden design &amp; care since 2014</p>
        <p class="reveal">From shaded courtyards to planted terraces, we design, plant, water and look after outdoor spaces across Dubai.</p>
        <p class="reveal">Every project starts with a site walk-through, so the garden fits the light, the water supply and the way you use it.</p>
      </div>
      <div class="services-intro-media reveal">{video_block(SERVICES_VIDEO, SERVICES_POSTER, 'shot-media', 'Gardener settling a shrub into fresh soil')}</div>
    </div>
    <h3 class="services-subhead reveal">What we can help with</h3>
    {services_grid(services)}
    <div class="section-actions reveal"><a class="btn btn-primary" href="services.html">View all services</a></div>
  </div>
</section>

<section class="info-section" id="why-us">
  <div class="container">
    {section_title('Why choose Oasis Gardens')}
    {info_cards(why_us)}
  </div>
</section>

{steps_section('How it works', 'How quotes work, from the first message to a scheduled visit.', quote_steps)}

<section class="fleet" id="projects">
  <div class="container">
    {section_title('Project gallery')}
    <p class="section-intro reveal">Courtyards, terraces and villa gardens in the style we design. Illustrative photography.</p>
    {gallery(IMG['gallery'])}
  </div>
</section>

{reviews_section()}

{areas_section()}

<section class="faq-section faq-preview" id="faq-preview">
  <div class="container">
    {section_title('Questions before you start')}
    {faq_preview}
    <p class="faq-help reveal">More answers on the <a href="faq.html">FAQ page</a>.</p>
  </div>
</section>

{cta_band()}'''
    business = {
        '@context': 'https://schema.org',
        '@type': 'LocalBusiness',
        '@id': SITE_URL + '#business',
        'name': SITE_NAME,
        'description': ('Concept landscaping company (portfolio project): ' if DEMO else 'Landscaping company: ')
                       + 'garden design, planting, drip irrigation, maintenance, terrace gardens and outdoor lighting in Dubai.',
        'url': SITE_URL,
        'image': SITE_URL + SHARE_IMAGE,
        'logo': SITE_URL + 'apple-touch-icon.png',
        'slogan': 'Make more of your outdoors.',
        'address': {'@type': 'PostalAddress', 'addressLocality': 'Dubai', 'addressCountry': 'AE'},
        'areaServed': [{'@type': 'Place', 'name': f'{a}, Dubai'} for a in areas],
        'openingHoursSpecification': [{'@type': 'OpeningHoursSpecification',
                                       'dayOfWeek': ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'],
                                       'opens': '08:00', 'closes': '18:00'}],
        'makesOffer': [{'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': s[1], 'description': s[2]}} for s in services],
    }
    if PHONE and not DEMO:  # a concept business does not publish the designer's number as its own
        business['telephone'] = PHONE
    if EMAIL and not DEMO:
        business['email'] = EMAIL
    ld = '\n<script type="application/ld+json">' + json.dumps(business, ensure_ascii=False) + '</script>'
    write('index', 'Home', 'Oasis Gardens designs, plants and cares for courtyards, terraces and villa gardens in Dubai.'
          + (' Concept project.' if DEMO else ''), body, preload_image=HERO_POSTER, extra_head=ld)


def build_about():
    history = [
        ('seedling', '2014 · The first courtyard', 'A family courtyard in Jumeirah, planned around one olive tree and a breakfast table in the shade.'),
        ('droplet', '2018 · Irrigation & care', 'A dedicated team for drip irrigation and maintenance, so gardens stay healthy long after handover.'),
    ]
    cards = ''.join(f'<article class="history-card reveal"><span class="history-card-icon">{icon(g)}</span><h3>{t}</h3><p>{d}</p></article>' for g, t, d in history)
    cards += (f'<article class="history-card power-card reveal"><span class="history-card-icon">{icon("tree")}</span><h3>Today · Design to maintenance</h3>'
              '<div class="power-stat"><span class="power-number">850+</span><span class="power-label">gardens planted &amp; cared for</span></div>'
              f'<div class="power-stat"><span class="power-number">{len(areas)}</span><span class="power-label">Dubai communities served</span></div></article>')
    materials = [('droplet', 'Drip irrigation'), ('seedling', 'Native planting'), ('cubes-stacked', 'Natural stone'),
                 ('lightbulb', 'Low-glare lighting'), ('clock', 'Smart timers'), ('recycle', 'Organic mulch')]
    icon_row = ''.join(f'<li class="service-icon-item reveal"><span class="service-icon-box">{icon(g)}</span><p>{t}</p></li>' for g, t in materials)
    tags = ''.join(f'<li>{t}</li>' for t in ['Site walk-through', 'Shade & water mapping', 'Planting plans', 'Agreed scope', 'Aftercare notes'])
    body = page_hero('About us', 'About Oasis Gardens', 'Garden design, planting and ongoing care for homes and terraces in Dubai.',
                     [('Home', 'index.html'), ('About', 'about.html')], IMG['banner']['about']) + f'''
<section class="about">
  <div class="container about-grid">
    <div class="about-text">
      {section_title('Gardens planned around the way you live')}
      <p class="reveal">We look at access, shade and watering first. Then we choose planting and materials that fit how you want to use the space.</p>
      <p class="reveal">We agree the scope before scheduling installation, and explain how to care for the planting afterward.</p>
      {stats_row()}
    </div>
    <div class="about-image reveal">{picture(IMG['about'], 'Modern villa with a lawn and palm trees', '(max-width: 1024px) 100vw, 534px')}</div>
  </div>
</section>

<section class="leadership">
  <div class="container leadership-inner">
    {section_title('How we plan')}
    <p class="leadership-text reveal">Every garden starts with a walk through the site at different times of day. We note where the sun falls, where people sit and walk, and where water is easy to reach — and only then start drawing.</p>
    <ul class="leadership-tags" data-stagger="0.08">{tags.replace('<li>', '<li class="reveal">')}</ul>
  </div>
</section>

<section class="history-section">
  <div class="container">
    <p class="history-kicker reveal">Our story</p>
    <h2 class="history-title reveal">From one courtyard to gardens across Dubai</h2>
    <p class="history-desc reveal">Oasis Gardens began with a single shaded courtyard and a simple idea: plan around how people use their outdoor space, then choose planting that thrives in the climate.</p>
    <div class="history-cards" data-stagger>{cards}</div>
    <p class="history-kicker reveal">What we work with</p>
    <p class="what-we-do-desc reveal">Materials and systems chosen for heat, water and low maintenance.</p>
    <ul class="service-icons-row" data-stagger="0.08">{icon_row}</ul>
  </div>
</section>

{cta_band()}'''
    write('about', 'About', 'How Oasis Gardens plans, plants and looks after gardens in Dubai: shade and water first, then planting that fits the space.', body)


def build_services():
    media_html = f'<div class="ops-media reveal">{video_block(SERVICES_VIDEO, SERVICES_POSTER, "ops-shot", "Gardener settling a shrub into fresh soil")}</div>'
    concept = [(media('assets/media/banner-villa-garden', FALLBACK_IMAGE), 'Villa garden with a wide green lawn'),
               (media('assets/media/gallery-xeriscape', FALLBACK_IMAGE), 'Desert-style planting with aloes and boulders'),
               (media('assets/media/banner-path', FALLBACK_IMAGE), 'Stepping-stone path set into a lawn')]
    body = page_hero('Services', 'Landscaping services', 'Choose a service to learn what you can include in your project.',
                     [('Home', 'index.html'), ('Services', 'services.html')], IMG['banner']['services']) + f'''
<section class="services">
  <div class="container">
    {section_title('What we can help with')}
    <p class="section-intro reveal">Six services that can be booked on their own or combined into one project — from the first sketch to year-round care.</p>
    {services_grid(services)}
    <div class="section-actions reveal"><a class="btn btn-primary" href="quote.html">Get a quote</a></div>
  </div>
</section>

{steps_section('From enquiry to installation', 'Three steps from your first message to a finished garden.', install_steps, media_html, action=False, id_='process')}

<section class="fleet">
  <div class="container">
    {section_title('Concept gallery')}
    <p class="section-intro reveal">Garden concepts and project moods. Select an image to enlarge it.</p>
    {gallery(concept + IMG['gallery'][:3])}
  </div>
</section>

{cta_band()}'''
    write('services', 'Services', 'Garden design, planting, drip irrigation, maintenance, terrace gardens and outdoor lighting in Dubai.', body)


def build_service(s):
    slug, title, desc, detail, glyph, points, includes, factors = s
    wa_href, wa_label = whatsapp_link()
    points_html = ''.join(f'<li>{p}</li>' for p in points)
    include_cards = ''.join(f'<article class="info-card reveal"><span class="info-icon">{icon("check")}</span><h3>{t}</h3><p>{d}</p></article>' for t, d in includes)
    crumbs = breadcrumb([('Home', 'index.html'), ('Services', 'services.html'), (title, f'service-{slug}.html')])
    form = quote_form('lp', f'Request a {title.lower()} quote', preselect=slug, compact=True)
    body = f'''<section class="lp-hero">
  <div class="page-hero-media" aria-hidden="true">{picture(IMG['service'][slug], '', '100vw', lazy=False, priority=True)}</div>
  <div class="page-hero-overlay" aria-hidden="true"></div>
  <div class="container lp-grid">
    <div class="lp-copy">
      <p class="page-kicker anim anim-1">{title} · Dubai</p>
      <h1 class="anim anim-2">{title}</h1>
      <p class="lp-lead anim anim-3">{desc}</p>
      <ul class="lp-points anim anim-3">{points_html}</ul>
      <div class="hero-actions anim anim-4"><a class="btn btn-primary" href="quote.html?service={slug}">Get a quote</a><a class="btn btn-wa" href="{wa_href}"{ext(wa_href)}>{icon('whatsapp-brands')}{wa_label}</a></div>
      {crumbs}
    </div>
    <div class="lp-form anim anim-5" id="lp-quote">{form}</div>
  </div>
</section>

<section class="info-section">
  <div class="container">
    {section_title('What to expect')}
    <p class="section-intro reveal">{detail}</p>
    <div class="info-grid" data-stagger>{include_cards}</div>
    <p class="info-more reveal"><a href="services.html">All services</a></p>
  </div>
</section>

{pricing_section(factors)}

{areas_section()}'''
    write(f'service-{slug}', title, f'{desc} Oasis Gardens, Dubai{" (concept project)" if DEMO else ""}.', body, active='services', quote_target='#lp-quote')


def build_faq():
    body = page_hero('FAQ', 'Frequently asked questions', 'What to prepare before asking for a landscaping quote.',
                     [('Home', 'index.html'), ('FAQ', 'faq.html')], IMG['banner']['faq']) + f'''
<section class="faq-section">
  <div class="container">
    {section_title('Before you request a quote')}
    {faq_items(questions)}
    <p class="faq-help reveal">Still unsure? <a href="contact.html">Ask another question</a>.</p>
  </div>
</section>

{cta_band()}'''
    write('faq', 'FAQ', 'Answers about quotes, pricing, timelines, planting and maintenance for Dubai gardens.', body)


def build_blog():
    body = page_hero('Blog', 'Garden notes', 'Practical ideas for planning and caring for an outdoor space.',
                     [('Home', 'index.html'), ('Blog', 'blog.html')], IMG['banner']['blog']) + f'''
<section class="blog-section">
  <div class="container">
    {section_title('Latest garden notes')}
    <p class="preview-note reveal">Short, practical guides for courtyards, terraces and villa gardens in a hot climate.</p>
    {blog_grid(posts)}
    <p class="blog-note reveal">{'These notes are written for this concept project. ' if DEMO else ''}Plant choices and watering schedules depend on your site, so a site visit always comes first.</p>
  </div>
</section>'''
    write('blog', 'Blog', 'Garden notes on shade, watering, terraces, heat-tolerant plants, soil and lighting.', body)


def build_article(p):
    slug, title, desc, category, iso, minutes, blocks = p
    html = []
    for kind, text in blocks:
        if kind == 'h2':
            html.append(f'<h2 class="reveal">{text}</h2>')
        elif kind == 'tip':
            html.append(f'<aside class="article-tip reveal"><strong>Tip</strong><p>{text}</p></aside>')
        else:
            html.append(f'<p class="reveal">{text}</p>')
    related = [q for q in posts if q[0] != slug][:3]
    body = page_hero(category, title, desc, [('Home', 'index.html'), ('Blog', 'blog.html'), (title, f'article-{slug}.html')], IMG['post'][slug]) + f'''
<section class="article-section">
  <div class="container article-inner">
    <article class="article">
      <p class="article-meta reveal">{icon('calendar-days')}<time datetime="{iso}">{human_date(iso)}</time><span aria-hidden="true">·</span>{icon('clock')}{minutes} min read<span aria-hidden="true">·</span>{category}</p>
      <figure class="article-figure reveal">{picture(IMG['post'][slug], '', '(max-width: 760px) 100vw, 712px')}</figure>
      <div class="article-body">{''.join(html)}</div>
      <div class="article-actions reveal"><a class="btn btn-ghost" href="blog.html">{icon('chevron-left')}Back to blog</a></div>
    </article>
  </div>
</section>

<section class="blog-section related">
  <div class="container">
    {section_title('More garden notes')}
    {blog_grid(related)}
  </div>
</section>

{cta_band()}'''
    write(f'article-{slug}', title, desc, body, active='blog', image=None)


def build_contact():
    channels = [
        ('phone-preview', 'phone', 'Phone', PHONE, phone_link()[0], 'Call preview', 'A live site would open the business number on your device.', ''),
        ('whatsapp-preview', 'whatsapp-brands', 'WhatsApp', WHATSAPP and 'Start a chat', whatsapp_link()[0], 'WhatsApp preview', 'A live site would open a chat with the business.', ''),
        # No address is published: with live forms the email card points to the form below.
        ('email-preview', 'envelope', 'Email', EMAIL or (FORMS and 'Use the contact form'), (EMAIL and email_link()[0]) or '#contact-form',
         'Email preview', 'A live site would open your email app.', ' contact-card-wide'),
    ]
    cards = ''
    for id_, g, label, real, href, preview, note, wide in channels:
        if real:  # live contact detail: a normal link
            cards += (f'<a class="contact-card{wide} reveal" id="{id_}" href="{href}"{ext(href)}>{icon(g)}<span><span class="contact-label">{label}</span>'
                      f'<span class="contact-value">{escape(real)}</span></span></a>')
        else:  # demo: an expandable preview explaining what would happen
            cards += (f'<details class="contact-card{wide} reveal" id="{id_}"><summary>{icon(g)}<span><span class="contact-label">{label}</span>'
                      f'<span class="contact-value">{preview}</span></span></summary><p>{note}</p></details>')
    cards += (f'<div class="contact-card reveal">{icon("location-dot")}<span><span class="contact-label">Service area</span><span class="contact-value">Dubai, UAE</span></span></div>'
              f'<div class="contact-card reveal">{icon("clock")}<span><span class="contact-label">Hours (sample)</span><span class="contact-value">Sun–Fri, 8:00–18:00</span></span></div>')
    body = page_hero('Contact', 'Contact Oasis Gardens', 'Send a message, call, or start a WhatsApp chat.',
                     [('Home', 'index.html'), ('Contact', 'contact.html')], IMG['banner']['contact']) + f'''
<section class="contact">
  <div class="container contact-grid">
    <div class="contact-intro" id="channels">
      {section_title('Contact options')}
      <p class="reveal">Service area: Dubai, UAE. Pick a channel below or send a message with the form.</p>
      <div class="contact-cards" data-stagger>{cards}</div>
      {'<p class="fine reveal">Oasis Gardens is a concept project: the call, WhatsApp and email options are previews, and the form sends nothing.</p>' if DEMO else ''}
    </div>
    <div class="reveal">{contact_form()}</div>
  </div>
</section>'''
    write('contact', 'Contact', 'Contact page of Oasis Gardens, a concept landscaping site: preview the call, WhatsApp and message options.', body)


def build_quote():
    points = ''.join(f'<li>{p}</li>' for p in ['Your Dubai community or area', 'The service you need', 'Type of space: villa garden, courtyard or terrace',
                                               'Your preferred start date', 'Photos of the space (on a live site)'])
    body = page_hero('Free quote', 'Request a free quote', 'Try a sample request for your garden or terrace project.',
                     [('Home', 'index.html'), ('Get a quote', 'quote.html')], IMG['banner']['quote']) + f'''
<section class="quote-section">
  <div class="container quote-grid">
    <div class="quote-intro">
      {section_title('What helps us quote?')}
      <p class="reveal">Tell us your location, the service you need and when you’d like the work to start.</p>
      <p class="reveal">Scope, materials and access affect the price.</p>
      <ul class="quote-points" data-stagger="0.08">{points.replace('<li>', '<li class="reveal">')}</ul>
    </div>
    <div class="reveal">{quote_form('q', 'Your project')}</div>
  </div>
</section>

{pricing_section()}

{areas_section()}'''
    write('quote', 'Get a quote', 'Try a sample quote request for garden design, planting, irrigation, maintenance, terraces or lighting in Dubai.', body)


def build_legal(slug, title, intro, note, blocks):
    items = ''.join(f'<div class="legal-block reveal"><h2>{h}</h2><p>{t}</p></div>' for h, t in blocks)
    body = page_hero('Legal', title, intro, [('Home', 'index.html'), (title, f'{slug}.html')], IMG['banner']['legal']) + f'''
<section class="legal-section">
  <div class="container legal-inner">
    <p class="legal-note reveal">{note}</p>
    {items}
  </div>
</section>'''
    write(slug, title, intro, body, active=None)


def build_404():
    links = [('index.html', 'house', 'Home', 'Start again from the homepage.'),
             ('services.html', 'seedling', 'Services', 'Garden design, planting, irrigation and more.'),
             ('quote.html', 'clipboard-list', 'Get a quote', 'Try a sample quote request.'),
             ('contact.html', 'envelope', 'Contact', 'Preview the contact options.')]
    cards = ''.join(f'<a class="info-card link-card reveal" href="{h}"><span class="info-icon">{icon(g if (ROOT / f"assets/icons/{g}.svg").exists() else "leaf")}</span><h3>{t}</h3><p>{d}</p></a>' for h, g, t, d in links)
    body = page_hero('Error 404', 'Page not found', 'The page you are looking for may have moved, or the link may be mistyped.',
                     [('Home', 'index.html'), ('Page not found', '404.html')], IMG['banner']['404'],
                     actions='<div class="hero-actions anim anim-4"><a class="btn btn-primary" href="index.html">Back to home</a><a class="btn btn-outline" href="services.html">Browse services</a></div>') + f'''
<section class="info-section">
  <div class="container">
    {section_title('Where would you like to go?')}
    <div class="info-grid four" data-stagger>{cards}</div>
  </div>
</section>'''
    write('404', 'Page not found', 'This page could not be found.', body, active=None, base_href=SITE_ROOT)


def build_seo_files():
    pages = ['index', 'about', 'services'] + [f'service-{s[0]}' for s in services] + ['faq', 'blog'] + \
            [f'article-{p[0]}' for p in posts] + ['contact', 'quote', 'privacy', 'terms']
    today = date.today().isoformat()
    urls = ''.join(f'  <url><loc>{SITE_URL}{"" if p == "index" else p + ".html"}</loc><lastmod>{today}</lastmod></url>\n' for p in pages)
    (ROOT / 'sitemap.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<!-- Generated by build.py. URLs use SITE_URL; rebuild with the real address before going live. -->\n'
        '<!-- DEMO: every page also carries <meta name="robots" content="noindex,nofollow">, so search engines\n'
        '     will not index it. At go-live set DEMO = False in build.py and rebuild. -->\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding='utf-8')
    (ROOT / 'robots.txt').write_text(
        '# Generated by build.py.\n'
        '# DEMO: crawling is allowed so search engines can read the noindex tag on every page.\n'
        '# At go-live: set DEMO = False in build.py (removes noindex), set SITE_URL, then rebuild.\n'
        'User-agent: *\nAllow: /\n\n'
        f'Sitemap: {SITE_URL}sitemap.xml\n', encoding='utf-8')


def main():
    build_index()
    build_about()
    build_services()
    for s in services:
        build_service(s)
    build_faq()
    build_blog()
    for p in posts:
        build_article(p)
    build_contact()
    build_quote()
    build_legal('privacy', 'Demo privacy',
                'The quote, contact and newsletter forms are previews: nothing you type is sent or stored. The site sets no cookies and loads no analytics.',
                'Oasis Gardens is a concept project. This page explains how the site handles information.',
                [('Forms', 'The quote, contact and newsletter forms check what you type in your browser and show a preview. Nothing is sent to a server or stored.'),
                 ('Cookies and storage', 'The site sets no cookies and uses no browser storage. It loads no analytics or advertising scripts.'),
                 ('Fonts, icons and media', 'Fonts, icons, photos and videos are served from this site. The call, WhatsApp and email buttons open a preview on the contact page; they do not dial, message or email anyone.'),
                 ('Your data', 'Because the forms send nothing, the site holds no personal data about you.'),
                 ('A live business', 'A real company using this template would publish its own privacy policy here.')])
    build_legal('terms', 'Demo terms',
                'Oasis Gardens is a concept project. Its services, quotes and newsletter are presented for demonstration.',
                'Oasis Gardens is a concept project. Nothing on this site is an offer of services.',
                [('Demo content', 'Services, prices, reviews, statistics and contact options on this site are illustrative and do not describe a real business.'),
                 ('Quotes and requests', 'The quote and contact forms are previews: submitting them sends nothing, creates no agreement, and no landscaping work will be carried out.'),
                 ('Images', 'Photography and video are licensed stock media. Sources and licences are listed in CREDITS.md.'),
                 ('A live business', 'A real company using this template would replace these terms with its own.')])
    build_404()
    build_seo_files()


if __name__ == '__main__':
    main()
