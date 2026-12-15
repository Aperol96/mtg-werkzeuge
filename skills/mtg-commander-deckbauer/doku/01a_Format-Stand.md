# Format-Stand – Commander (vor Nutzung live prüfen)

**Stand:** 15.12.2026 (Commander-Update vom 14.12.2026) · Pflege: nach jeder Banned-&-Restricted-Ankündigung und jedem Brackets-Update; die Werkzeuge lesen Game Changer und Banlist aus den Scryfall-Daten des Tages (`mtg.sqlite`), die Bracket-Grenzen aus `BRACKET_REGELN` in `deckbau.py`.

**Live verifiziert 15.12.2026** (Scryfall-Bulk vom 14.12.2026, 22:06 UTC, in `mtg.sqlite`): `is:gamechanger` = 59 Karten, `banned:commander` = 81 Karten – deckungsgleich mit den Listen unten. Quellen: Wizards „Commander Banned and Restricted Announcement – December 14, 2026“ und „Commander Brackets Beta Update – December 14, 2026“ (magic.wizards.com/en/news/announcements).

- **Verwaltung:** Wizards of the Coast mit dem Commander Format Panel (seit Herbst 2024).
- **Comprehensive Rules:** aktuelle Fassung 25.09.2026 (Dateiname auf magic.wizards.com/en/rules, geprüft 25.10.2026).

## Brackets (weiterhin „Beta“, Stand 14.12.2026)

Brackets sind Erwartungen für das Gespräch vor dem Spiel („unless players agree otherwise“), keine Turnierregel. **Im Projekt gelten die Grenzen unten als harte Grenzen** (Entscheidung des Admins, 15.12.2026): Ein Deck steht im niedrigsten Bracket, dessen Grenzen es vollständig einhält.

| Bracket | Name (neu) | früher | Game Changer | davon schnelles Mana¹ | 2-Karten-Combos² | Extra-Turn-Karten³ | MLD | Erwartung |
|---|---|---|---|---|---|---|---|---|
| 1 | Exhibition | Exhibition | 0 | – | keine | höchstens 1 | nein | ≈ 9 Züge Aufbau, Thema vor Stärke |
| 2 | Battlecruiser | Core | 0 | – | keine | höchstens 1 | nein | ≈ 8 Züge Aufbau |
| 3 | Clash | Upgraded | bis 3 | **keins** | **keine** (auch nicht späte) | höchstens 1 | nein | ≈ 7 Züge Aufbau |
| 4 | High-Power | (neu) | bis 6 | bis 3 | erlaubt | erlaubt | nein | ≈ 5 Züge Aufbau |
| 5 | Unlimited | Optimized + cEDH | beliebig | beliebig | erlaubt | erlaubt | erlaubt | keine Grenzen außer Banlist; cEDH gehört hierher, ist aber nicht jedes Bracket-5-Spiel |

¹ **Schnelles Mana** = Game Changer der Kategorie „Permanent Fast Mana“ (12 Karten, Liste unten). Sol Ring ist **kein** Game Changer und in jedem Deck erlaubt; eine Grenze „ein Stück schnelles Mana je Deck“ hat das Panel verworfen.
² **2-Karten-Combos:** Die Regel betrifft Combos, die das Deck gezielt zusammensetzt (Schleife, Lock oder Sieg aus zwei Karten, der Commander zählt mit). Die alte Ausnahme „erst ab Zug 6“ ist gestrichen. Eine Combo, die nur zufällig mit Karten eines Gegners entsteht, zählt nicht – in Bracket 1–3 gewinnt man mit ihr nicht. Wizards definiert „two-card combo“ nicht (weder unendlich, Sieg, Lock noch Synergie). **Im Projekt:** Was Commander Spellbook eindeutig als 2-Karten-Combo des eigenen Decks meldet (definitely two-card), ist harte Grenze. „Strittige“ Combos (arguably two-card) sind Einschätzung: Sie zählen nur, wenn sie eine Schleife, einen Lock gegen die Gegner oder einen Sieg bringen – eine reine Schutz-Synergie (z. B. dauerhafte Schadensimmunität ohne Schleife und ohne Sieg) zählt nicht (Entscheidung des Admins, 15.12.2026). 3-Karten-Combos und größere bleiben in Bracket 3 erlaubt.
³ **Extra Turns:** Frage ist „Willst du mehr als einen zusätzlichen Zug nehmen?“ – eine Karte wie Time Warp ist in Bracket 1–3 in Ordnung, zwei Extra-Turn-Karten oder eine mit Rekursion nicht (Faustregel des Panels: höchstens eine Extra-Turn-Karte).

- Schritte zwischen den Brackets laut Panel: 1 → 2 Synergie · 2 → 3 Game Changer · 3 → 4 schnelles Mana · 4 → 5 keine Grenzen.
- Tutor-Beschränkungen gibt es seit Oktober 2025 nicht mehr; Tutoren sind eine Game-Changer-Kategorie. Beispiel des Panels: Entomb für Griselbrand kostet in Bracket 3 zwei der drei Slots.
- Maßgeblich bleibt die Absicht: Ein hart optimiertes Deck gehört auch ohne Game Changer höher; gewinnt ein Deck regelmäßig bis Zug 6, passt es nicht zu Bracket 3 (Einschätzung, nicht Werkzeug).
- **EDHREC** nutzt für den Bracket-Filter noch die alten Pfade (`/exhibition`, `/core`, `/upgraded`, `/optimized`, `/cedh`, geprüft 15.12.2026; `/clash` u. a. noch nicht vorhanden). Die Werkzeuge ordnen 1→exhibition, 2→core, 3→upgraded, 4→optimized, 5→cedh zu.

## Game Changers: 59 Karten in fünf Kategorien

Änderung 14.12.2026: **neu (10)** Griselbrand, Sylvan Primordial (beide entbannt), Entomb, Demonic Consultation, Tainted Pact, Displacer Kitten, Mana Drain, Mox Opal, Mox Amber, Gemstone Caverns · **gestrichen (4)** Biorhythm, Coalition Victory, Consecrated Sphinx, Panoptic Mirror (jetzt auch in Bracket 1–2 spielbar). Live prüfen mit Scryfall `is:gamechanger`.

| Kategorie | Karten |
|---|---|
| Disruption (17) | Aura Shards, Braids, Cabal Minion, Cyclonic Rift, Drannith Magistrate, Farewell, Fierce Guardianship, Force of Will, Glacial Chasm, Grand Arbiter Augustin IV, Humility, Narset, Parter of Veils, Notion Thief, Opposition Agent, Orcish Bowmasters, Teferi's Protection, Tergrid, God of Fright, The Tabernacle at Pendrell Vale |
| Tutoren (15) | Crop Rotation, Demonic Consultation, Demonic Tutor, Enlightened Tutor, Entomb, Gamble, Gifts Ungiven, Imperial Seal, Intuition, Mystical Tutor, Natural Order, Survival of the Fittest, Tainted Pact (auch Combo-Teil), Vampiric Tutor, Worldly Tutor |
| Ressourcenvorteil (11) | Bolas's Citadel, Field of the Dead, Griselbrand, Jeska's Will, Mana Drain, Necropotence, Rhystic Study, Seedborn Muse, Smothering Tithe, Sylvan Primordial, The One Ring |
| **Permanent Fast Mana (12)** – erst ab Bracket 4 | Ancient Tomb, Chrome Mox, Gaea's Cradle, Gemstone Caverns, Grim Monolith, Lion's Eye Diamond, Mana Vault, Mishra's Workshop, Mox Amber, Mox Diamond, Mox Opal, Serra's Sanctum |
| Combo-Teile (4) | Ad Nauseam, Displacer Kitten, Thassa's Oracle, Underworld Breach |

Nach Farbe (Scryfall): Weiß 7 · Blau 11 · Schwarz 14 · Rot 3 · Grün 7 · Mehrfarbig 3 · Farblos 14.

## Banlist

- **81 Karten** (Scryfall, 14.12.2026). Letzte Änderung **14.12.2026: Griselbrand und Sylvan Primordial entbannt** (beide sofort Game Changer, also nicht in Bracket 1–2); nichts neu gebannt. Davor 09.02.2026: Biorhythm entbannt, Lutri, the Spellchaser nur noch als Companion gebannt.
- Weiter gebannt und ausdrücklich besprochen: **Iona, Shield of Emeria** (Entbannung vorerst vom Tisch), **Sundering Titan** (bleibt, evtl. später), **Jeweled Lotus** (bleibt; nicht vor dem Check-in am 04.10.2027 wieder auf der Tagesordnung, ausdrücklich kein Entbann-Plan). Seit 09/2024 gebannt u. a. Mana Crypt, Jeweled Lotus, Dockside Extortionist, Nadu, Winged Wisdom.
- **Rhystic Study** bleibt legal (Game Changer), kein Bann geplant. **Dack Fayden, Helping Hand** (Reality Fracture Commander) wird beobachtet – möglicher Game Changer.
- Sol Ring bleibt legal. Live prüfen mit Scryfall `banned:commander`.

## Sonstiges

- **Hybrid-Regel:** unverändert (Hybrid-Symbol zählt für die Farbidentität als alle beteiligten Farben).
- **Achtung Verwechslung:** „Nur als Commander gebannt“ (Oktober 2026) betrifft Competitive Brawl auf MTG Arena, nicht Papier-Commander.
- **Nächste Commander-Check-ins 2027:** 08.03., 21.06., 04.10., 13.12.2027.
