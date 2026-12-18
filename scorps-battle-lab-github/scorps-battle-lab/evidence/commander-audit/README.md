# Commander-by-commander evidence audit

**December 17, 2026.** An AI-assisted search of my conversation history and saved files, deck by deck, to find every earlier experiment or game connected to each of the 98 deck profiles. It is an inventory of leads, not a new simulation or proof that any reported result is correct.

## What was searched

- 91 individual commander searches of indexed conversation history (98 deck profiles; alternate builds share a commander).
- A file-by-file inventory of 1,649 saved items, matched against commander names and filename aliases.
- Byte-level recovery of 65 original files (24 Cruelclaw, 41 Alexios), kept in a private archive.

## Files

| File | What it holds |
|---|---|
| [commander_search_register.csv](commander_search_register.csv) | One row per deck profile: what was searched, matching saved files, and what extra evidence was found |
| [commander_benchmark_leads.csv](commander_benchmark_leads.csv) | 29 dated numerical experiment records across 16 commanders, each with its qualification |
| [commander_exhibition_leads.csv](commander_exhibition_leads.csv) | 8 exhibition-game reports, including the games excluded after a rules audit |

## How to read these results

- **Leads, not verified results.** Most rows are AI-reported results from conversation history. Without matching raw logs, they show what was claimed, not what was proven.
- **Do not add the numbers together.** Units and scope differ, some reports repeat earlier runs, and some use oversized test decks.
- **Rules audit.** Five early exhibition games were excluded from the official standings after a rules audit. One reported winning line was illegal: blinking Kira Nerys does not return her to combat as still attacking. These games are kept as failure-analysis examples.
- **Coverage.** 31 deck profiles gained new indexed leads and 2 gained archived files; 65 had nothing new. Combined with earlier records, 56 of 98 profiles have some deeper evidence, but that count mixes chat claims, manual scenarios and verified tests.

The raw recovered files, including 20 spreadsheets and 220,000 rows of July model output, are kept privately. See the [extended notes](../extended-notes.md) for the most relevant ones.
