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


## Pages and trainer teams

The left sidebar switches between the Pokédex (`#pokedex`) and Trainer Teams (`#trainers`). On narrow screens it becomes a Menu button. Links such as `#trainers?gym=1&id=265` can be bookmarked or shared; species links open the corresponding Pokédex entry.

Trainer Teams includes 973 main Hoenn trainer records (2,619 party entries), grouped gym leaders and 57 gym trainers, six-member alternate teams and higher-level variants. Search by trainer, class, ID or Pokémon, or choose All main-table trainers.

All five party formats are decoded. Explicit moves are distinguished from level-up approximations. Stored items, nature, EVs, IV parameters, raw ability/gimmick selectors, AI flags and script references are retained. Difficulty level previews apply the decoded base adjustment and do not simulate Auto scaling. Normal/alternate script branches are verified; the alternate team's Hard-setting label remains provisional. Separate extended trainer banks and generated Frontier parties are outside scope. See `data/trainers.json` metadata for detailed evidence and limitations.

Re-extract from your own ROM: `python3 tools/extract_trainers.py /path/to/Alpha9v1.gba data`. The script requires the existing species, moves and level-up JSON files. Gym associations are based on original Emerald script IDs, matched to Quetzal record names and validated ROM battle-command references. Never commit a ROM or save file.

Tests: `npm install`, then `npm test` (Node 22+). Tests cover the original Pokédex, all eight gym groups, alternate teams, difficulty preview, search, deep links, routing and menu state.


## Form label cleanup

472 display labels were cleaned using the ROM species identity, **all six base stats** and the unordered type set. A matching BST alone is not accepted. Labels include regional forms, Megas, Primal forms and distinguishable battle forms. Standard base entries also lose unnecessary ROM suffixes where safely identified.

The comparison uses PokéAPI's CSV form records at commit `5787c890a4d0650e4c624bf1d17e5e7286b4500c`. `data/form_labels.json` records every changed label, reference form IDs, source hashes, match basis and unresolved entries. Forms with identical signatures retain ROM IDs; no cosmetic, Gigantamax, gender or transformation state is guessed from ordering. The original national-index base slot is used only when it also matches the default form's stats and typing.

Only `display_name` changes. ROM IDs, raw names, stats, typing, ability fields and move data are preserved. Both Pokédex and Trainer Teams consume the same labels.

To reproduce the comparison: `python3 tools/label_forms.py /path/to/reference_csv_cache /path/to/site`. Missing CSVs download from the pinned [PokéAPI reference commit](https://github.com/PokeAPI/pokeapi/tree/5787c890a4d0650e4c624bf1d17e5e7286b4500c/data/v2/csv). Start from the pre-cleanup species file to reproduce this batch's audit; otherwise the script reports incremental changes.


## Cosmetic groups and verified ability forms

The catalogue groups 63 Alcremie cream/decoration entries under Alcremie and 20 Vivillon wing-pattern entries under Vivillon. Every grouped record matches across all extracted species fields and the level-up, tutor, egg and evolution tables. All raw records remain in the data. Old cosmetic-form links resolve to the representative entry, and trainer cards use the shared display name while retaining their original species IDs. The additional Alcremie record #1464 is excluded pending form identification.

Zygarde 10% and 50% each have separate Aura Break and Power Construct records. Their labels now identify those distinctions using the ROM's primary ability. `data/form_label_overrides.json` preserves these verified labels when the automatic form matcher runs again. `data/species_groups.json` defines the cosmetic groups; other unresolved or battle forms remain separate.
