# Lead Well

Lead Well is a practical GTM leadership operating system. This repository contains the public website, the methodology reference, and a searchable database of 103 coaching scenarios.

## Run locally

```bash
npm install
npm run dev
```

`npm run build` validates the scenario database before creating the production bundle in `dist/`.

## Scenario database

The source of truth is [`src/data/scenarios.json`](src/data/scenarios.json). Every record includes:

- symptoms and root causes;
- strategic focus areas, management pillars, and leadership philosophies;
- coaching and enablement moves;
- follow-up measures;
- source provenance and an `aiGtm` flag.

The current mix is:

- 43 normalized Simple Excellence scenarios;
- 40 Lead Well GTM expansions;
- 20 new AI-GTM scenarios.

To rebuild the database from the original 43-scenario export:

```bash
python3 scripts/build_scenarios.py /path/to/43\ scenarios.csv src/data/scenarios.json
npm run validate:data
```

## Deployment

The repository is configured for Cloudflare Workers Static Assets through `wrangler.jsonc`.

```bash
npm run deploy
```

The Git-connected Cloudflare project should use `npm run build` as its build command and `npx wrangler deploy` as its deploy command.

## Visual system

The implementation follows the approved image concepts in `research/concepts/`:

- Egyptian blue, stone blue, scarlet, porcelain, and ink;
- Swiss editorial structure with restrained glass overlays;
- diagrams, rails, gauges, and tables in place of copy-heavy cards;
- a generated Victorian scientific instrument as the primary brand object.

