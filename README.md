# Cobblemon Ride+ Wiki

Public documentation for Cobblemon Ride+. Browse the mount catalogue, riding
statistics and datapack guides in English or French.

The visual theme follows the [OS Weather Wiki](https://levelsfr.github.io/OSWeather-Wiki/)
design system, with shared typography, navigation, colors and theme controls.

## Local build

Python 3.12 is sufficient. From the repository root, run

    python wiki/build.py
    python wiki/verify.py
    python -m http.server 8000 --directory _site

Open http://localhost:8000. The output is generated in _site.

## Catalogue updates

Edit data/mounts.json directly or export an allowlisted catalogue from a local
resource directory containing species_additions and form_ridings.

    python tools/export_catalog.py /path/to/resources data/mounts.json

Review the diff before committing. The exporter includes only species IDs,
display names, form selectors, movement modes and stat ranges. It does not
copy model transforms, source code, sounds or other resource fields. This
repository has no access to the private mod repository and requires no token.

## Publishing

GitHub Actions builds and checks the site. Select GitHub Actions under
Settings > Pages to publish from main. Pull requests run validation only.
Only the generated site is uploaded to Pages.

## Community

Contributors can share datapacks through the Discord support thread linked
in the site. Maintainers review submissions and obtain permission before
publishing or crediting community work. Public contributions do not deploy
automatically.
