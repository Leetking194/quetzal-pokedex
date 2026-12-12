# Quetzal Pokédex

Searchable Pokémon Quetzal Alpha9v1 reference: species search, level-up, egg, tutor and evolution tabs, sortable moves, badge selection and locked tutor filtering.

## Website

https://leetking194.github.io/quetzal-pokedex/

Enable once: Settings → Pages → Deploy from a branch → main → /(root). Future commits publish automatically once GitHub finishes deployment. Refresh the website for updates.

## Maintenance

- `index.html`, `styles.css`, `app.js`: interface.
- `data/*.json`: extracted reference tables, separated by category.
- `data/tutor_unlocks.json`: reserved for public badge requirements. Private run observations are not included; unknown moves remain visible.
- `data/progression.json`: level caps. Only initial caps 15 and 19 are included; later caps remain unknown.

Local preview: `python3 -m http.server 8000`, then http://localhost:8000. Serve over HTTP; opening index.html directly cannot fetch data.

## Validation and limits

Validated against Mankey's six base stats, all 15 level-up records, all 13 egg moves and both evolution requirements. ROM tutor list includes all 120 reported moves plus six omitted entries. Source hash and table offsets are in data/metadata.json.

Unresolved forms retain ROM IDs. Unknown evolution methods retain codes. Egg inheritance is not inferred. Abilities are ROM defaults, not randomized save data. Badge requirements have not been decoded from executable code; later requirements remain unknown. Move tables include internal unused slots.

No ROM, save files or private run records are included. Unofficial fan reference; Pokémon content belongs to its respective owners.
