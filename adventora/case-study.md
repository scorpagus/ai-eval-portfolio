# Adventora: directing two AI coding assistants on a World of Warcraft addon

**Status: draft. The methodology section will be filled in from the full ChatGPT conversation log.**

## What it is
Adventora (originally "AzerothAdventurer") is a Lua addon for WoW Forever. It is a journal that suggests daily adventures, gold farms, gear upgrades, profession routes and dungeon goals from the player's own character, bags and market prices.

## My role
I did not write the code. I set the goals and rules, tested in the live game, and decided what got implemented, what got rejected and what counted as "done". Two AI assistants built it: ChatGPT/Codex from 0.1.0 to 0.10.11, then Claude from 0.10.12 to 0.10.61. I carried files between the two and had each one check the other's reports against the files.

## Scale (from the evidence folder)
- About 120 builds, from 0.1.0-alpha to 0.10.61-test, between 2026-12-13 and 2026-12-17.
- 128 automated test files, each run under Lua 5.1 (the game's version) and Lua 5.4 (`evidence/test-summary-0.10.61.txt`).
- A licence check on every bundled data source before anything was bundled (`evidence/THIRD_PARTY_LICENSES.txt`).

## Examples of rules I set
- "Never disenchant an upgrade."
- Materials you farm or disenchant are not free: they cost what they would sell for at auction.
- Nothing printed to chat may read like developer text.
- Data priority: Forever drop rates first, Classic as the fallback.
- Refused: disguising data from sources whose licences don't allow it.

## Methodology
_To be completed from the ChatGPT log._

## Honest limits
- Not publicly released yet.
- Most of the testing was automated with mocked game APIs. Live testing was my own in-game play, and there is no formal log of it.

## Evidence
- `evidence/ledger/`: the full chronological record of every version, labelled verified, reported, offline test, live test or proposal, split into pages GitHub can display. `evidence/development_ledger.md` is the same record as one file to download.
- `evidence/changelogs/`: release notes for each build.
- `evidence/test-summary-0.10.61.txt`: per-file test results.
- `evidence/version_register.csv`: one row per version (builder, build time, whether the zip survives, record source).
