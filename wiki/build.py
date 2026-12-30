#!/usr/bin/env python3
"""Build the public Ride+ wiki from bundled riding data only."""
import html
import hashlib
import json
import posixpath
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/mounts.json"
OUT = ROOT / "_site"
ASSETS = ROOT / "wiki/assets"

def asset_url(path, name):
    digest = hashlib.sha256((ASSETS / name).read_bytes()).hexdigest()[:12]
    return f"{link(path, 'assets/' + name)}?v={digest}"
MODES = ("LAND", "LIQUID", "AIR")
STATS = ("SPEED", "ACCELERATION", "JUMP", "SKILL", "STAMINA")
NAMES = {
    "gougingfire": "Gouging Fire", "ironleaves": "Iron Leaves",
    "ironvaliant": "Iron Valiant", "ragingbolt": "Raging Bolt",
    "walkingwake": "Walking Wake", "tornadus": "Tornadus",
}
LABELS = {
    "en": {
        "catalog": "Mount catalogue", "guide": "Datapack guide", "contribute": "Contribute",
        "search": "Search mounts", "all": "All modes", "LAND": "Land", "LIQUID": "Water", "AIR": "Air",
        "SPEED": "Speed", "ACCELERATION": "Acceleration", "JUMP": "Jump", "SKILL": "Skill", "STAMINA": "Stamina",
        "title": "Ride+ mount catalogue", "intro": "Explore the riding data bundled with Cobblemon Ride+.",
        "entries": "entries", "details": "View mount", "back": "Back to catalogue",
        "stats": "Configured riding stats", "inherit": "This form patch does not specify movement stats. Existing form data is retained.",
        "note": "Ranges are values in the bundled configuration, not measured in-game speeds. Native or other mod data may take precedence.",
        "form": "Form overlay", "species": "Species definition", "empty": "No matching mounts.",
        "support": "Project support", "source": "Source project", "menu": "Navigation",
    },
    "fr": {
        "catalog": "Catalogue des montures", "guide": "Guide datapack", "contribute": "Contribuer",
        "search": "Rechercher une monture", "all": "Tous les modes", "LAND": "Terre", "LIQUID": "Eau", "AIR": "Air",
        "SPEED": "Vitesse", "ACCELERATION": "Accélération", "JUMP": "Saut", "SKILL": "Maîtrise", "STAMINA": "Endurance",
        "title": "Catalogue des montures Ride+", "intro": "Explorez les données de monture incluses dans Cobblemon Ride+.",
        "entries": "entrées", "details": "Voir la monture", "back": "Retour au catalogue",
        "stats": "Statistiques configurées", "inherit": "Cette extension de forme ne définit pas de statistiques de déplacement. Les données existantes sont conservées.",
        "note": "Ces plages proviennent de la configuration incluse. Elles ne représentent pas des vitesses mesurées en jeu. Les données natives ou d’autres mods peuvent être prioritaires.",
        "form": "Extension de forme", "species": "Définition d’espèce", "empty": "Aucune monture correspondante.",
        "support": "Assistance du projet", "source": "Projet", "menu": "Navigation",
    },
}
ICONS = {
    "LAND": '<path d="M2 17l6-9 4 5 4-7 6 11z"/>',
    "LIQUID": '<path d="M2 11q3-4 6 0t6 0t6 0M2 17q3-4 6 0t6 0t6 0"/>',
    "AIR": '<path d="M2 15l9-10-2 8 12-6-8 12-5-3z"/>',
}
MARK = '<svg viewBox="0 0 40 40" aria-hidden="true"><path d="M7 31l5-12-2-9 8 4 6-7 9 10-7 2-4 12z"/><path d="M18 14l5 4 5-1M15 25l8-5"/></svg>'
PROJECT = "https://www.curseforge.com/minecraft/mc-mods/cobblemon-ride"
SUPPORT = "https://discord.com/channels/934267676354834442/1554137721943887882"
MODRINTH = "https://modrinth.com/mod/cobblemon-ride"

def esc(value):
    return html.escape(str(value), quote=True)

def link(current, target):
    return posixpath.relpath(target, posixpath.dirname(current) or ".")

def pretty(target):
    key = target.split(":")[-1]
    return NAMES.get(key, key.replace("_", " ").title())

def mode_icon(mode):
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true">' + ICONS[mode] + '</svg>'

def badge(mode, t):
    return '<span class="badge ' + mode.lower() + '">' + mode_icon(mode) + esc(t[mode]) + '</span>'

SEARCH_INDEX = []

def page(path, lang, active, title, body):
    t = LABELS[lang]
    prefix = "fr/" if lang == "fr" else ""
    other = "en" if lang == "fr" else "fr"
    alternate = ("fr/" if other == "fr" else "") + path.removeprefix(prefix)
    root = "../" * path.count("/")
    search_label = "Rechercher dans le wiki" if lang == "fr" else "Search the wiki"
    theme_label = "Changer le thème" if lang == "fr" else "Change theme"
    menu_label = "Ouvrir le menu" if lang == "fr" else "Open menu"
    toc_label = "Sur cette page" if lang == "fr" else "On this page"
    community = "Communauté" if lang == "fr" else "Community"
    docs = "Documentation"
    support = '<li><a href="' + SUPPORT + '">' + esc(t["support"]) + ' ↗</a></li>'
    groups = []
    for group, items in ((docs, (("catalog", "index.html"), ("guide", "guide.html"))),
                         (community, (("contribute", "contribute.html"),))):
        links = []
        for key, file in items:
            selected = ' class="active" aria-current="page"' if key == active else ""
            links.append('<li><a' + selected + ' href="' + link(path, prefix + file) + '">' + esc(t[key]) + '</a></li>')
        if group == community:
            links.append(support)
        groups.append('<details class="nav-group" open><summary><span>' + esc(group)
                      + '</span><span class="nav-chevron" aria-hidden="true"></span></summary><ul>'
                      + ''.join(links) + '</ul></details>')
    headings = []
    used = set()
    def heading(match):
        level, contents = match.group(1), match.group(2)
        label = html.unescape(re.sub(r"<[^>]*>", "", contents)).strip()
        anchor = re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-") or "section"
        original, n = anchor, 1
        while anchor in used:
            n += 1
            anchor = original + "-" + str(n)
        used.add(anchor)
        headings.append((level, label, anchor))
        return f'<h{level} id="{anchor}">{contents}</h{level}>'
    body = re.sub(r"<h([23])>(.*?)</h\1>", heading, body, flags=re.S)
    toc = ''.join('<a class="toc-depth-' + level + '" href="#' + anchor + '">' + esc(label) + '</a>'
                  for level, label, anchor in headings)
    toc_hidden = "" if toc else " hidden"
    search_text = html.unescape(re.sub(r"<[^>]*>", " ", body))
    SEARCH_INDEX.append({"title": title, "lang": lang, "url": path,
                         "text": re.sub(r"\s+", " ", search_text).strip()[:6500]})
    sun = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l2 2m10 10 2 2M5 19l2-2M17 7l2-2"/></svg>'
    moon = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M20.5 14.2A8.5 8.5 0 0 1 9.8 3.5 8.5 8.5 0 1 0 20.5 14.2Z"/></svg>'
    doc = f'''<!doctype html>
<html lang="{lang}" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'">
<meta name="theme-color" content="#191919">
<title>{esc(title)} | Cobblemon Ride+ Wiki</title>
<link rel="stylesheet" href="{asset_url(path, 'wiki-base.css')}">
<link rel="stylesheet" href="{asset_url(path, 'wiki-enhancements.css')}">
<link rel="stylesheet" href="{asset_url(path, 'wiki.css')}">
<script src="{asset_url(path, 'wiki.js')}"></script></head>
<body data-root="{root}" data-language="{lang}">
<div id="reading-progress" class="reading-progress" aria-hidden="true"><span></span></div>
<header class="topbar">
<button id="menu-button" class="menu-button" type="button" aria-label="{esc(menu_label)}" aria-expanded="false">☰</button>
<a class="brand" href="{link(path, prefix + 'index.html')}" aria-label="Cobblemon Ride+ Wiki">
<span class="brand-copy"><strong>COBBLEMON RIDE+ <span class="brand-version">Wiki</span></strong></span></a>
<div class="search-wrap"><span class="search-icon" aria-hidden="true"></span>
<input id="search" type="search" autocomplete="off" spellcheck="false" placeholder="{esc(search_label)}" aria-label="{esc(search_label)}" aria-controls="search-results" aria-expanded="false">
<kbd>Ctrl K</kbd><div id="search-results" class="search-results" hidden></div></div>
<div class="header-tools"><a class="issues-link" href="{SUPPORT}">{esc(t['support'])}</a>
<a class="language" hreflang="{other}" href="{link(path, alternate)}">{other.upper()}</a>
<button id="theme-toggle" class="theme-toggle" type="button" aria-label="{esc(theme_label)}" title="{esc(theme_label)}">
<span class="theme-icon theme-icon-sun" aria-hidden="true">{sun}</span><span class="theme-icon theme-icon-moon" aria-hidden="true">{moon}</span></button></div>
</header><div id="overlay" class="os-overlay"></div>
<div class="layout"><nav id="sidebar" class="sidebar" aria-label="{esc(t['menu'])}">
<div class="sidebar-navigation">{''.join(groups)}</div>
<div class="sidebar-credits"><div class="sidebar-credits-title"><span class="sidebar-credits-mark">R+</span><span>Cobblemon Ride+ Wiki</span></div>
<div class="sidebar-credit-person"><strong>LevelsFR</strong><small>Cobblemon Ride+</small></div>
<div class="sidebar-credit-person"><a href="{PROJECT}">CurseForge</a> · <a href="{MODRINTH}">Modrinth</a></div></div></nav>
<main><article>{body}<footer class="article-meta">Cobblemon Ride+ · Minecraft 1.21.1 · Cobblemon 1.8.4</footer></article></main>
<aside id="page-toc" class="page-toc" aria-label="{esc(toc_label)}"{toc_hidden}>
<strong class="page-toc-title">{esc(toc_label)}</strong><nav>{toc}</nav></aside></div>
<button id="back-to-top" class="back-to-top" type="button" aria-label="Back to top"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="m6 14 6-6 6 6"/></svg></button>
</body></html>'''
    dest = OUT / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(doc, encoding="utf-8")

def read_mounts():
    rows = json.loads(DATA.read_text(encoding="utf-8"))
    for row in rows:
        if set(row) != {"slug", "name", "target", "form", "aspects", "behaviours"}:
            raise ValueError("Unexpected catalogue fields")
        if not isinstance(row["name"], str) or not re.fullmatch(r"[A-Za-z0-9 ()_-]{1,80}", row["name"]):
            raise ValueError("Invalid display name")
        if not re.fullmatch(r"[a-z0-9_]+", row["slug"]):
            raise ValueError("Invalid mount slug")
        if not re.fullmatch(r"cobblemon:[a-z0-9_]+", row["target"]):
            raise ValueError("Invalid target ID")
        if set(row["behaviours"]) - set(MODES):
            raise ValueError("Unknown riding mode")
        for behaviour in row["behaviours"].values():
            if set(behaviour) != {"stats"}:
                raise ValueError("Unexpected behaviour fields")
            if set(behaviour.get("stats", {})) - set(STATS):
                raise ValueError("Unknown riding stat")
            for value in behaviour["stats"].values():
                if not isinstance(value, str) or not re.fullmatch(r"[0-9]{1,4}(-[0-9]{1,4})?", value):
                    raise ValueError("Invalid stat range")
    if not rows or len({r["slug"] for r in rows}) != len(rows):
        raise ValueError("Missing or duplicate mount definitions")
    return sorted(rows, key=lambda row: row["name"].lower())

def catalog(rows, lang):
    t = LABELS[lang]
    prefix = "fr/" if lang == "fr" else ""
    path = prefix + "index.html"
    cards = []
    for row in rows:
        modes = [m for m in MODES if m in row["behaviours"]]
        # Form overlays inherit movement data, so keep them visible under All modes.
        cards.append(f'''<a class="card" data-modes="{esc(' '.join(modes))}" data-name="{esc(row['name'] + ' ' + row['target'])}" href="mounts/{esc(row['slug'])}.html">
<span class="card-title">{esc(row['name'])}</span><span class="badges">{''.join(badge(m, t) for m in modes) if modes else '<span class="badge">' + esc(t['form']) + '</span>'}</span>
<span class="card-action">{esc(t['details'])} <span aria-hidden="true">→</span></span></a>''')
    options = '<option value="">' + esc(t["all"]) + '</option>' + ''.join(
        '<option value="' + m + '">' + esc(t[m]) + '</option>' for m in MODES)
    body = f'''<div class="eyebrow">COBBLEMON RIDE+ / WIKI</div><h1>{esc(t['title'])}</h1>
<p class="lead">{esc(t['intro'])}</p><div class="filters"><label>{esc(t['search'])}<input id="query" type="search" placeholder="{esc(t['search'])}"></label>
<label>{esc(t['all'])}<select id="mode">{options}</select></label></div>
<p class="count" aria-live="polite"><span id="count">{len(rows)}</span> {esc(t['entries'])}</p>
<div class="grid" id="catalog">{''.join(cards)}</div><p id="empty" hidden>{esc(t['empty'])}</p>
<p class="notice">{esc(t['note'])}</p>'''
    page(path, lang, "catalog", t["title"], body)

def detail(row, lang):
    t = LABELS[lang]
    prefix = "fr/" if lang == "fr" else ""
    path = prefix + "mounts/" + row["slug"] + ".html"
    sections = []
    for mode in MODES:
        if mode not in row["behaviours"]:
            continue
        stats = row["behaviours"][mode].get("stats", {})
        items = []
        for stat in STATS:
            if stat in stats:
                items.append('<div><dt>' + esc(t[stat]) + '</dt><dd>' + esc(stats[stat]) + '</dd></div>')
        sections.append('<section class="panel"><h2>' + badge(mode, t) + '</h2><dl class="stats">' + ''.join(items) + '</dl></section>')
    if row["form"]:
        sections.append('<p class="notice">' + esc(t["inherit"]) + '</p>')
    form = (' · ' + esc(", ".join(row["aspects"]))) if row["aspects"] else ""
    body = f'''<a class="back" href="{link(path, prefix + 'index.html')}">← {esc(t['back'])}</a>
<div class="eyebrow">{esc(t['form'] if row['form'] else t['species'])}</div><h1>{esc(row['name'])}</h1>
<p class="lead"><code>{esc(row['target'])}</code>{form}</p><h2>{esc(t['stats'])}</h2>
{''.join(sections)}<p class="notice">{esc(t['note'])}</p>'''
    page(path, lang, "catalog", row["name"], body)

TUNING = {
    "target": "cobblemon:absol",
    "riding": {"seats": [{"ridePlusOffset": {"x": 0.0, "y": 0.0, "z": 0.0},
                           "ridePlusRotation": {"x": 0.0, "y": 0.0, "z": 0.0}}]},
}
SPECIES = {
    "target": "cobblemon:absol",
    "riding": {"behaviours": {"LAND": {"key": "cobblemon:land/horse", "rideSounds": [],
      "stats": {"SPEED": "40-60", "ACCELERATION": "40-60", "JUMP": "20-40",
                "SKILL": "40-60", "STAMINA": "40-60"}}},
      "seats": [{"locator": "seat_1", "ridePlusOffset": {"x": 0.0, "y": 0.0, "z": 0.0},
                 "ridePlusRotation": {"x": 0.0, "y": 0.0, "z": 0.0}}]},
}
FORM = {
    "target": "cobblemon:gengar", "form": "Mega", "aspects": ["mega"],
    "riding": {"seats": [{"locator": "seat_1",
      "ridePlusOffset": {"x": 0.0, "y": 0.0, "z": 0.0},
      "ridePlusRotation": {"x": 0.0, "y": 0.0, "z": 0.0}}]},
}

MULTI = {
    "target": "cobblemon:rayquaza",
    "riding": {
        "behaviours": {
            "LAND": {"key": "cobblemon:land/horse", "rideSounds": [],
                     "stats": {"SPEED": "40-60", "ACCELERATION": "40-60", "JUMP": "20-40",
                               "SKILL": "40-60", "STAMINA": "40-60"}},
            "LIQUID": {"key": "cobblemon:liquid/boat", "rideSounds": [],
                       "stats": {"SPEED": "30-50", "ACCELERATION": "30-50", "JUMP": "20-40",
                                 "SKILL": "30-50", "STAMINA": "40-60"}},
            "AIR": {"key": "cobblemon:air/jet", "rideSounds": [],
                    "stats": {"SPEED": "60-80", "ACCELERATION": "50-70", "JUMP": "30-50",
                              "SKILL": "40-60", "STAMINA": "40-60"}}
        },
        "seats": [{
            "locator": "seat_1",
            "ridePlusOffset": {"x": 0, "y": 0, "z": 0},
            "ridePlusRotation": {"x": 0, "y": 0, "z": 0},
            "ridePlusModeOverrides": {
                "LAND": {"poseOverrides": {
                    "STAND": {"offset": {"x": 0, "y": 0, "z": 0}},
                    "WALK": {"offset": {"x": 0, "y": 0.1, "z": 0}}
                }},
                "LIQUID": {"poseOverrides": {
                    "FLOAT": {"offset": {"x": 0, "y": 0.2, "z": 0}},
                    "SWIM": {"offset": {"x": 0, "y": 0.2, "z": -0.2}}
                }},
                "AIR": {"poseOverrides": {
                    "FLY": {"offset": {"x": 0, "y": 0.1, "z": 0},
                            "rotation": {"x": 5, "y": 0, "z": 0}}
                }}
            }
        }]
    }
}

def multimode_section(lang):
    if lang == "fr":
        title = "Montures multimodes"
        intro = ("Une espèce peut avoir plusieurs comportements dans riding.behaviours. "
                 "LAND, LIQUID et AIR sont les modes de déplacement. FLOAT, SWIM, STAND, WALK et FLY "
                 "sont des poses du modèle. Une même espèce peut donc utiliser plusieurs poses dans un mode. "
                 "Les poses réellement utilisées dépendent du modèle et du comportement actif.")
        details = ("Chaque mode possède ses propres statistiques. Les réglages visuels restent dans chaque siège. "
                   "ridePlusModeOverrides permet de préciser un offset ou une rotation par mode et, avec "
                   "poseOverrides, par pose dans ce mode. ridePlusPoseOverrides s’applique à une pose "
                   "quel que soit le mode. Une valeur définie dans le mode et la pose est prioritaire, "
                   "puis viennent la pose seule, le mode et les valeurs de base. Les champs absents sont hérités.")
        warning = ("Exemple de structure pour Rayquaza avec valeurs illustratives. Vérifiez le locator et "
                   "calibrez chaque pose en jeu. Pour remplacer une monture existante, partez de sa définition "
                   "complète et conservez ses sièges, conditions et comportements utiles. Les données natives "
                   "ou d’autres mods peuvent être prioritaires. Une forme régionale ou Méga se cible séparément "
                   "avec form_ridings et ses aspects exacts.")
        test = ("Testez séparément la terre, la surface de l’eau, la nage et le vol lorsque ces poses existent. "
                "Contrôlez aussi les transitions et chaque siège. /rideplusdebug affiche le mode et la pose actifs.")
    else:
        title = "Multi-mode mounts"
        intro = ("A species can have several behaviours in riding.behaviours. LAND, LIQUID and AIR are "
                 "movement modes. FLOAT, SWIM, STAND, WALK and FLY are model poses. A species can use "
                 "several poses within one mode. Actual poses depend on the model and active behaviour.")
        details = ("Each mode has its own stats. Visual settings belong to each seat. "
                   "ridePlusModeOverrides can set an offset or rotation per mode and, through "
                   "poseOverrides, per pose within that mode. ridePlusPoseOverrides applies to a pose "
                   "across modes. Mode and pose values take priority over pose-only, mode-only and base "
                   "values, in that order. Omitted fields inherit their previous values.")
        warning = ("This Rayquaza example illustrates the structure. Verify the locator and calibrate each "
                   "pose in game. When replacing an existing mount, start with its complete definition "
                   "and preserve useful seats, conditions and behaviours. Native or other mod data may "
                   "take precedence. Target regional or Mega forms separately with form_ridings and "
                   "their exact aspects.")
        test = ("Test land, water surface, swimming and flight separately when those poses exist. "
                "Check transitions and every seat. /rideplusdebug reports the active mode and pose.")
    examples = ('<p>Fiches du catalogue, <a href="mounts/golisopod.html">Golisopod</a> et '
                '<a href="mounts/rayquaza.html">Rayquaza</a>.</p>' if lang == "fr" else
                '<p>Catalogue examples, <a href="mounts/golisopod.html">Golisopod</a> and '
                '<a href="mounts/rayquaza.html">Rayquaza</a>.</p>')
    return ('<section class="guide-section"><h2>' + esc(title) + '</h2><p>' + esc(intro)
            + '</p><p>' + esc(details) + '</p><p><code>'
            + esc("data/cobblemonrideplus/species_additions/rayquaza.json")
            + '</code></p>' + code(pretty_json(MULTI)) + '<p class="notice">'
            + esc(warning) + '</p><p>' + esc(test) + '</p>' + examples + '</section>')

def code(value):
    return '<pre><code>' + esc(value) + '</code></pre>'

def pretty_json(value):
    return json.dumps(value, indent=2, ensure_ascii=False)

def guide(lang):
    fr = lang == "fr"
    prefix = "fr/" if fr else ""
    title = LABELS[lang]["guide"]
    if fr:
        sections = [
          ("1. Préparer le pack", "Créez un dossier dans saves/<monde>/datapacks/ ou dans le dossier datapacks du monde du serveur. Ajoutez pack.mcmeta à la racine. Cet exemple vise Minecraft 1.21.1."),
          ("2. Ajuster une monture existante", "Placez le fichier ci-dessous dans data/cobblemonrideplus/seat_tuning/absol.json. Il ajuste le premier siège sans remplacer les statistiques. Remplacez target par l’identifiant de l’espèce. pokemonAspect est facultatif pour cibler un aspect précis."),
          ("3. Ajouter une espèce à la monte", "Pour une espèce qui ne possède pas de données de monte utilisables, créez data/cobblemonrideplus/species_additions/<espece>.json. L’exemple reprend Absol. Adaptez target, le locator, les statistiques et les sièges au modèle. Conservez une définition complète si vous remplacez un fichier existant."),
          ("4. Cibler une forme", "Pour une forme existante, utilisez data/cobblemonrideplus/form_ridings/<nom>.json. Le nom de forme et les aspects doivent correspondre à ceux de Cobblemon. Cet exemple exige une forme Mega disponible. La liste seats remplace la liste complète de sièges de la forme."),
          ("5. Tester en jeu", "Activez le pack, lancez /reload, montez le Pokémon puis lancez /rideplusreload et /rideplusdebug. Vérifiez le modèle, le locator, la pose, le mode et Seat sync=MATCH. Testez à l’arrêt et en mouvement. Les commandes de réglage nécessitent les permissions adaptées."),
          ("6. Calibrer", "Utilisez /rideplusoffset <espece> get et /rideplusrotation <espece> get pour lire les valeurs. Les commandes set acceptent x, y et z puis un numéro de siège facultatif. Enregistrez les valeurs validées dans le JSON. Les commandes ne sauvegardent pas le pack. Les champs ridePlusPoseOverrides et ridePlusModeOverrides permettent des ajustements par pose ou mode."),
        ]
        download = "Télécharger le pack de départ"
        note = "Les valeurs des exemples sont des points de départ à calibrer. Vérifiez le locator du modèle avec /rideplusdebug. Les données natives ou d’autres mods peuvent être prioritaires. Pour une nouvelle monture, vérifiez aussi les conditions et le comportement de déplacement."
        links = "Partager votre création"
    else:
        sections = [
          ("1. Prepare the pack", "Create a folder in saves/<world>/datapacks/ or the server world’s datapacks folder. Put pack.mcmeta at its root. This example targets Minecraft 1.21.1."),
          ("2. Adjust an existing mount", "Place the JSON below in data/cobblemonrideplus/seat_tuning/absol.json. It adjusts the first seat without replacing stats. Change target to the species ID. Optional pokemonAspect limits the patch to an exact aspect."),
          ("3. Make a species rideable", "For a species without usable riding data, create data/cobblemonrideplus/species_additions/<species>.json. This example uses Absol. Adjust the target, locator, stats and seats for your model. Preserve the complete definition when replacing an existing resource."),
          ("4. Target a form", "For an existing form, use data/cobblemonrideplus/form_ridings/<name>.json. The form name and aspects must match Cobblemon. This example requires an available Mega form. The seats field replaces the form’s complete seat list."),
          ("5. Test in game", "Enable the pack, run /reload, mount the Pokémon, then run /rideplusreload and /rideplusdebug. Check the model, locator, pose, mode and Seat sync=MATCH. Test while standing and moving. Calibration commands require appropriate permissions."),
          ("6. Calibrate", "Use /rideplusoffset <species> get and /rideplusrotation <species> get to read values. The set commands take x, y and z and an optional seat number. Save accepted values in the JSON. Commands do not save the pack. ridePlusPoseOverrides and ridePlusModeOverrides allow pose and mode adjustments."),
        ]
        download = "Download starter pack"
        note = "Example values are starting points to calibrate. Locators depend on the installed model. Verify them with /rideplusdebug. Native or other mod data may take precedence. For a new mount, also check movement behavior and conditions."
        links = "Share your creation"
    examples = [code(pretty_json({"pack": {"pack_format": 48, "description": "Ride+ starter"}})),
                code(pretty_json(TUNING)), code(pretty_json(SPECIES)), code(pretty_json(FORM))]
    body = '<div class="eyebrow">COBBLEMON RIDE+ / CREATOR</div><h1>' + esc(title) + '</h1>'
    body += '<p><a class="button" href="' + link(prefix + "guide.html", "rideplus-starter.zip") + '">' + esc(download) + '</a></p>'
    for i, (heading, description) in enumerate(sections):
        body += '<section class="guide-section"><h2>' + esc(heading) + '</h2><p>' + esc(description) + '</p>'
        if i < len(examples):
            body += examples[i]
        body += '</section>'
        if i == 2:
            body += multimode_section(lang)
    body += '<p class="notice">' + esc(note) + '</p><p><a href="contribute.html">' + esc(links) + '</a></p>'
    page(prefix + "guide.html", lang, "guide", title, body)

def contribute(lang):
    fr = lang == "fr"
    prefix = "fr/" if fr else ""
    title = LABELS[lang]["contribute"]
    if fr:
        intro = "Vous avez créé une monture ? Partagez votre datapack avec la communauté."
        items = ["Joignez le ZIP ou les fichiers JSON et indiquez le Pokémon et sa forme.",
                 "Précisez les versions Minecraft, Cobblemon et Ride+, le loader et les modèles ou addons utilisés.",
                 "Ajoutez des captures ou une vidéo à l’arrêt et en mouvement, les modes testés et les limites connues.",
                 "Indiquez le nom à créditer et si vous autorisez la publication de votre création et de ses instructions sur la page du projet."]
        action, end = "Ouvrir le support Discord", "Les contributions sont examinées avant une éventuelle publication. Aucun envoi automatique n’est effectué depuis ce wiki."
    else:
        intro = "Made a mount? Share your datapack with the community."
        items = ["Attach the ZIP or JSON files and name the Pokémon and form.",
                 "Include Minecraft, Cobblemon and Ride+ versions, the loader, and any model packs or addons.",
                 "Add screenshots or video while standing and moving, the modes tested and known limitations.",
                 "Provide your preferred credit and say whether you allow your creation and instructions to be published on the project page."]
        action, end = "Open Discord support", "Submissions are reviewed before possible publication. This wiki does not send files automatically."
    body = '<div class="eyebrow">COBBLEMON RIDE+ / COMMUNITY</div><h1>' + esc(title) + '</h1>'
    body += '<p class="lead">' + esc(intro) + '</p><ol>' + ''.join('<li>' + esc(x) + '</li>' for x in items) + '</ol>'
    body += '<p><a class="button" href="' + SUPPORT + '">' + esc(action) + '</a></p><p class="notice">' + esc(end) + '</p>'
    page(prefix + "contribute.html", lang, "contribute", title, body)

def main():
    import zipfile
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ASSETS, OUT / "assets")
    rows = read_mounts()
    for lang in LABELS:
        catalog(rows, lang)
        guide(lang)
        contribute(lang)
        for row in rows:
            detail(row, lang)
    with zipfile.ZipFile(OUT / "rideplus-starter.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("pack.mcmeta", pretty_json({"pack": {"pack_format": 48, "description": "Ride+ starter"}}))
        archive.writestr("data/cobblemonrideplus/seat_tuning/absol.json", pretty_json(TUNING))
    (OUT / "search-index.json").write_text(json.dumps(SEARCH_INDEX, ensure_ascii=False), encoding="utf-8")
    print(f"Built {len(rows)} mount entries in {len(LABELS)} languages")

if __name__ == "__main__":
    main()


