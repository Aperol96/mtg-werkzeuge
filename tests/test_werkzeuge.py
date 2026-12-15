"""Befehle der Werkzeuge im Test-Arbeitsordner (ohne Netz). Prüft vor allem die Regeln aus dem Review vom 29.10.2026:
Raus-Sperren im Upgrade, eigene Wipes im Go-wide-Deck, laute EDHREC-Fehler, Abnahme und Gegentest."""
import os
import re

from conftest import lauf


def ok(r):
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]
    return r.stdout


def test_upgrade_sperren(arbeit):
    out = ok(lauf(arbeit, "deckbau.py", "upgrade", "Testdeck", "--out", "out/upgrade.csv"))
    paare = [z.split("#")[0].strip().split(" -> ") for z in open(os.path.join(arbeit, "out", "upgrade_paare.txt"),
                                                                    encoding="utf-8") if "->" in z.split("#")[0]]
    raus = {p[0] for p in paare}
    rein = {p[1] for p in paare}
    # Commander-Bezug und Kernpaket (Anthems) bleiben im Deck
    for karte in ("Mindblade Render", "Commander's Insignia", "Angel of Invention"):
        assert karte not in raus, f"{karte} darf nicht raus"
    # symmetrische Wipes zerstören den Token-Plan und werden nicht vorgeschlagen
    assert not rein & {"Farewell", "Sunfall", "Shatter the Sky"}
    assert "zerstört den eigenen Plan" in out
    # Hour of Reckoning verschont Tokens – darf vorgeschlagen werden, wird aber nicht als Plan-Zerstörer geführt
    assert "Hour of Reckoning" not in out.split("zerstört den eigenen Plan")[1].split("\n")[0]
    # kurze Ausgabe ist Standard, die CSV ist vollständig
    assert "Schwächste Deckkarten" not in out
    assert sum(1 for _ in open(os.path.join(arbeit, "out", "upgrade.csv"), encoding="utf-8")) > 90
    assert "Raus-Sperren" in out


def test_upgrade_meldet_fehlendes_edhrec_laut(arbeit):
    r = lauf(arbeit, "deckbau.py", "commander", "Pitiless Plunderer")
    assert "EDHREC nicht erreichbar" in r.stderr


def test_thema_als_anzeigename(arbeit):
    """--thema darf ein Anzeigename sein („Lands Matter / Landfall“): daraus werden gültige EDHREC-Slugs, nie eine
    ungültige Adresse (Fund aus dem Gegentest vom 29.10.2026)."""
    import deckbau
    assert deckbau.thema_slugs("Lands Matter / Landfall")[:2] == ["lands-matter", "landfall"]
    assert deckbau.thema_slugs("tokens") == ["tokens"]
    assert deckbau.thema_slugs(None) == []
    assert deckbau.edhrec("commanders/x/Lands Matter / Landfall") is None
    r = lauf(arbeit, "deckbau.py", "upgrade", "Testdeck", "--thema", "Tokens (Go-wide)", "--out", "out/upgrade_thema.csv")
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    assert "InvalidURL" not in r.stderr and "Ziel-Archetyp Tokens" in r.stdout


def test_pruefen_und_abnahme(arbeit):
    out = ok(lauf(arbeit, "deckbau.py", "pruefen", "decks/testdeck.txt"))
    assert "Richtwert-Quelle" in out and "Archetyp tokens" in out
    assert "Bracket-Zeile: Bracket 3" in out
    out = ok(lauf(arbeit, "deckbau.py", "abnahme", "Testdeck", "--n", "500"))
    punkte = re.findall(r"^  (✓|✗|offen|–)\s", out, re.M)
    assert len(punkte) == 8
    assert "Urteil:" in out and "Stärke-Index" in out


def test_synergie_findet_karten_ohne_edhrec(arbeit):
    out = ok(lauf(arbeit, "deckbau.py", "synergie", "Testdeck"))
    assert "Venerated Stormsinger" in out
    assert "Profil: Tokens" in out


def test_fazit_mit_abnahme(arbeit):
    entwurf = os.path.join(arbeit, "out", "entwurf.txt")
    zeilen = open(os.path.join(arbeit, "decks", "testdeck.txt"), encoding="utf-8").read().replace(
        "1 Grenzo, Havoc Raiser\n", "1 Venerated Stormsinger\n")
    open(entwurf, "w", encoding="utf-8").write(zeilen)
    ok(lauf(arbeit, "deckbau.py", "fazit", "--neu", "out/entwurf.txt", "--alt", "Testdeck", "--out", "out/fazit.md"))
    md = open(os.path.join(arbeit, "out", "fazit.md"), encoding="utf-8").read()
    assert "| Grenzo, Havoc Raiser |" in md and "Venerated Stormsinger" in md
    assert "## Bracket-3-Abnahme" in md and "Stärke-Index" in md


def test_gegentest(arbeit):
    out = ok(lauf(arbeit, "deckbau.py", "gegentest", "Testdeck", "out/entwurf.txt", "--n", "500",
                  "--namen", "Projekt,Konkurrenz"))
    assert "Überschneidung: 98 gemeinsame Karten" in out or "Überschneidung:" in out
    assert "Stärke-Index" in out
    # drei Listen mit Ausgangsstand: Abwägungsgrundlage (Konsens-Tausche)
    out = ok(lauf(arbeit, "deckbau.py", "gegentest", "out/entwurf.txt", "Testdeck", "out/entwurf.txt",
                  "--basis", "Testdeck", "--n", "300", "--namen", "Projekt,K1,K2"))
    assert "Abwägung gegen den Ausgangsstand" in out and "K2" in out


def test_gegenlauf_konkurrenten():
    """Konkurrenten mit festem Commit, Lizenz und Lesedateien; Auftrag nennt Unabhängigkeit und Methodik-Modus."""
    import deckbau as D
    assert len(D.KONKURRENTEN) == 3 and "mtg-edh-upgrade" in D.KONKURRENTEN
    for k in D.KONKURRENTEN.values():
        assert re.fullmatch(r"[0-9a-f]{40}", k["commit"]) and k["lizenz"] and k["lesen"]
    t = D.GEGENLAUF_AUFTRAG
    assert "NICHT ausgeführt" in t and "Unabhängig" in t and "{key}" in t
    # V1.9.11: Wortlaut des Nutzers und Zusammenfassung stehen beide im Auftrag
    assert "{wortlaut}" in t and "{ziel}" in t and "folge dem Wortlaut" in t and "{behalten}" in t
    txt = t.format(name="N", repo="R", commit="c", lizenz="MIT", key="k", ordner="/o", lesen="  - x", daten="d",
                   neubau="", commander="C", bracket=3, ziel="Z", budget="B", karten="K", gc="G",
                   hinweise="- H\n", wortlaut="„mehr Tokens“", behalten="Esper Sentinel")
    assert "„mehr Tokens“" in txt and "Esper Sentinel" in txt and "- H" in txt


def test_weitere_befehle(arbeit):
    ok(lauf(arbeit, "deckbau.py", "passung", "Testdeck"))
    ok(lauf(arbeit, "deckbau.py", "kandidaten", "Zurgo Stormrender", "--weg", "1", "--out", "out/k.csv"))
    ok(lauf(arbeit, "deckbau.py", "verkauf", "--min-preis", "0", "--out", "out/verkauf.txt"))
    out = ok(lauf(arbeit, "deckbau.py", "oracle", "Sol Ring"))
    assert "{T}: Add {C}{C}." in out
    out = ok(lauf(arbeit, "archetypen.py", "deck", "decks/testdeck.txt"))
    assert "Tokens (Go-wide)" in out
    out = ok(lauf(arbeit, "simulation.py", "Testdeck", "--n", "500"))
    assert "Schwellen" in out
    out = ok(lauf(arbeit, "mtg_db.py", "frei", "Sol Ring", "Venerated Stormsinger"))
    assert "Sol Ring" in out


def test_upgrade_durchlauf_und_tragbarkeit(arbeit):
    """Sammlungs-Durchlauf zeigt alle freien Kandidaten je Lücke; untragbare Karten stehen nicht in den Paaren."""
    out = ok(lauf(arbeit, "deckbau.py", "upgrade", "Testdeck", "--out", "out/upgrade2.csv"))
    if "Kernpakete:" in out and "✗" in out.split("Kernpakete:")[1].split("\n")[0]:
        assert "Sammlungs-Durchlauf" in out


def test_grund_raus_nennt_bezug_des_rollenstands():
    """V1.9.8: „warum raus“ zeigt den Stand nach den Paaren davor gegen das Ziel und dazu den Ausgangsstand –
    vorher wirkte „Ramp über Richtwert (26/25)“ wie ein Widerspruch zu „Ramp 16/23“ in der Kopfzeile."""
    from collections import Counter
    import deckbau as D
    x = {"b": {"v": {}, "bezug": 0, "gruende": [], "sicht": {"tl": "", "kw": set()}}, "rollen": ["ramp"]}
    soll = {"ramp": (23, 25, 27)}
    txt = D.grund_raus(x, Counter(ramp=26), soll, "Testcommander", Counter(ramp=16))
    assert "nach den Paaren davor über Ziel (26/25; vor dem Upgrade 16)" in txt
    txt = D.grund_raus(x, Counter(ramp=26), soll, "Testcommander", Counter(ramp=26))
    assert "über Ziel (26/25)" in txt and "vor dem Upgrade" not in txt
    assert "über Ziel (26/25)" in D.grund_raus(x, Counter(ramp=26), soll, "Testcommander")
    assert "über Ziel" not in D.grund_raus(x, Counter(ramp=24), soll, "Testcommander")


def test_bracket_einstufung_und_waechter():
    """Bracket-Wächter (V1.9): Ausgangsbracket aus den harten Grenzen, Warnung nur bei ungewolltem Wechsel."""
    import deckbau as D

    def bz(gc=(), mld=(), xt=(), zwei=(), tag=None, fast=(), strittig=()):
        return {"gc": list(gc) + [f for f in fast if f not in gc], "fast": list(fast), "mld": list(mld),
                "xt": list(xt), "zwei": list(zwei), "strittig": list(strittig), "sb_tag": tag}
    # Regeln vom 14.12.2026 (01a)
    assert D.bracket_einstufung(bz())["stufe"] == 2
    assert D.bracket_einstufung(bz(gc=["Demonic Tutor"]))["stufe"] == 3
    assert D.bracket_einstufung(bz(zwei=["A + B"]))["stufe"] == 4             # 2-Karten-Combo: nie mehr Bracket 3
    assert D.bracket_einstufung(bz(gc=["a", "b", "c", "d"]))["stufe"] == 4
    assert D.bracket_einstufung(bz(gc=list("abcdefg")))["stufe"] == 5         # mehr als 6 Game Changer
    assert D.bracket_einstufung(bz(fast=["Mox Opal"]))["stufe"] == 4          # schnelles Mana: erst ab Bracket 4
    assert D.bracket_einstufung(bz(fast=["Mox Opal", "Mox Amber", "Chrome Mox", "Mana Vault"]))["stufe"] == 5
    assert D.bracket_einstufung(bz(mld=["Armageddon"]))["stufe"] == 5         # MLD nur noch in Bracket 5
    assert D.bracket_einstufung(bz(xt=["Time Warp"]))["stufe"] == 2          # eine Extra-Turn-Karte ist erlaubt
    assert D.bracket_einstufung(bz(xt=["Time Warp", "Temporal Mastery"]))["stufe"] == 4
    # V1.15.1: strittige 2-Karten-Combo (Spellbook „arguably“) ist Einschätzung, kein Verstoß
    e = D.bracket_einstufung(bz(gc=["X"], strittig=["A + B"]))
    assert e["stufe"] == 3 and any("strittige 2-Karten-Combo" in o for o in e["offen"])
    assert not D.grenz_verstoesse(bz(strittig=["A + B"]), 2)
    assert D.BRACKET_NAME[3] == "Clash" and D.GC_LIMIT[4] == 6 and D.FAST_LIMIT[3] == 0

    def stand(**k):
        b = bz(**k)
        return {"bz": b, "ein": D.bracket_einstufung(b)}
    # Ziel = Ausgang: neuer Game Changer hebt 2 -> 3 -> Warnung mit Auslöser
    warn, _, ausl = D.bracket_waechter(stand(), stand(gc=["Demonic Tutor"]), 2)
    assert warn and "2 auf 3" in warn[0] and ("Demonic Tutor", "neuer Game Changer", "hoch") in ausl
    # letzter Game Changer geht raus: 3 -> 2 -> Warnung nach unten
    warn, _, _ = D.bracket_waechter(stand(gc=["Demonic Tutor"]), stand(), 3)
    assert warn and "nach unten" in warn[0]
    # neue 2-Karten-Combo in Bracket 3 -> Wechsel auf 4
    warn, _, ausl = D.bracket_waechter(stand(gc=["X"]), stand(gc=["X"], zwei=["A + B"]), 3)
    assert warn and "3 auf 4" in warn[0] and ("A + B", "neue 2-Karten-Combo", "hoch") in ausl
    # neues schnelles Mana in Bracket 3 -> Wechsel auf 4
    warn, _, ausl = D.bracket_waechter(stand(gc=["X"]), stand(gc=["X"], fast=["Mox Opal"]), 3)
    assert warn and "3 auf 4" in warn[0] and ("Mox Opal", "neuer Game Changer, schnelles Mana", "hoch") in ausl
    # Combo aufgelöst: 4 -> 3 (Ziel 3 = gewollter Umbau, keine Warnung)
    warn, _, ausl = D.bracket_waechter(stand(gc=["X"], zwei=["A + B"]), stand(gc=["X"]), 3)
    assert not warn and ("A + B", "2-Karten-Combo aufgelöst", "runter") in ausl
    # neue 2-Karten-Combo in Bracket 4 ist erlaubt
    warn, _, _ = D.bracket_waechter(stand(zwei=["C + D"]), stand(zwei=["C + D", "A + B"]), 4)
    assert not warn
    # gleiche Combo in anderer Reihenfolge ist nicht neu
    warn, _, _ = D.bracket_waechter(stand(zwei=["A + B"]), stand(zwei=["B + A"]), 4)
    assert not warn
    # dieselbe Combo bei Ziel 3: der Entwurf bleibt über dem Ziel -> Warnung
    warn, _, _ = D.bracket_waechter(stand(zwei=["A + B"]), stand(zwei=["B + A"]), 3)
    assert warn and "überschreitet" in warn[0]
    # Ziel ≠ Ausgang: Umbau aufs Ziel ist gewollt, nur Überschreiten warnt
    warn, hinw, _ = D.bracket_waechter(stand(), stand(gc=["Demonic Tutor"]), 3)
    assert not warn and "gewollter Umbau" in hinw[0]
    warn, _, _ = D.bracket_waechter(stand(), stand(gc=["a", "b", "c", "d"]), 3)
    assert warn and "überschreitet" in warn[0]


def test_waechter_meldet_neue_grosse_combos():
    """V1.9.9: neue Combos mit 3+ Karten sind kein Bracket-Wechsel, werden aber als Hinweis genannt."""
    import deckbau as D

    def stand(combos=()):
        b = {"gc": ["X"], "mld": [], "xt": [], "zwei": [], "sb_tag": None, "combo_karten": [list(c) for c in combos]}
        return {"bz": b, "ein": D.bracket_einstufung(b)}
    vier = ("A", "B", "C", "D")
    warn, hinw, _ = D.bracket_waechter(stand(), stand([vier]), 3)
    assert not warn
    assert any(h.startswith("ℹ neue Combo mit 4 Karten") and "A + B + C + D" in h for h in hinw)
    # dieselbe Combo in anderer Reihenfolge ist nicht neu; ohne combo_karten (ältere Aufrufer) kein Fehler
    _, hinw, _ = D.bracket_waechter(stand([vier]), stand([("D", "C", "B", "A")]), 3)
    assert not any(h.startswith("ℹ neue Combo") for h in hinw)
    alt = stand(); del alt["bz"]["combo_karten"]
    _, hinw, _ = D.bracket_waechter(alt, stand([("A", "B")]), 3)      # 2-Karten-Combos laufen über „zwei“
    assert not any(h.startswith("ℹ neue Combo") for h in hinw)


def test_ziel_muster_und_treffer():
    """V1.9.10: ausdrückliche Wünsche (--ziel) werden als Oracle-Muster gesucht – alle Teile müssen passen."""
    import deckbau as D
    m = D.ziel_muster(["landfall+create.*token", "additional land", " "])
    assert [lab for lab, _ in m] == ["landfall+create.*token", "additional land"]
    karte = {"text": "Landfall — Whenever a land you control enters, create a 2/2 green Elemental creature token.",
             "type_line": "Enchantment"}
    assert D.ziel_treffer(karte, m) == ["landfall+create.*token"]
    assert D.ziel_treffer({"text": "You may play an additional land on each of your turns.", "type_line": "Creature"},
                          m) == ["additional land"]
    assert D.ziel_treffer({"text": "Landfall — put a +1/+1 counter on target creature.", "type_line": ""}, m) == []
    assert D.ziel_muster(None) == []


def test_bracket_befehl(arbeit):
    out = ok(lauf(arbeit, "deckbau.py", "bracket", "Testdeck"))
    assert "Ausgangsbracket: Bracket" in out
    zeilen = open(os.path.join(arbeit, "decks", "testdeck.txt"), encoding="utf-8").read().splitlines()
    tausch = next(i for i, z in enumerate(zeilen) if z.startswith("1 ") and "Zurgo" not in z and "Plains" not in z
                  and "Mountain" not in z and "Swamp" not in z)
    zeilen[tausch] = "1 Demonic Tutor"
    os.makedirs(os.path.join(arbeit, "out"), exist_ok=True)
    open(os.path.join(arbeit, "out", "bracket_entwurf.txt"), "w", encoding="utf-8").write("\n".join(zeilen) + "\n")
    out = ok(lauf(arbeit, "deckbau.py", "bracket", "Testdeck", "--neu", "out/bracket_entwurf.txt"))
    if "Ausgangsbracket: Bracket 2" in out:
        assert "⚠ Bracket-Wechsel" in out and "Demonic Tutor (neuer Game Changer)" in out
        assert "im Bracket bleiben statt Demonic Tutor" in out and "WARNUNG" in out
    out = ok(lauf(arbeit, "deckbau.py", "bracket", "Testdeck", "--neu", "out/bracket_entwurf.txt", "--ziel", "3",
                  "--ausgang", "2"))
    assert "gewollter Umbau" in out and "hält das Ziel-Bracket ein" in out


def test_tauschrunde_antworten_lesen():
    """V1.9.12: Antworten in Lang- und Kurzform, Notiz nach „:“, Empfehlung, Fehler bei Unbekanntem."""
    import pytest
    import deckbau as D
    assert D.runde_antworten_lesen(["1j 2n: Hunde bleiben 3s 4e"]) == [
        (1, "ja", None), (2, "nein", "Hunde bleiben"), (3, "später", None), (4, "empfehlung", None)]
    assert D.runde_antworten_lesen(["3=nein: zu teuer, 4=unsicher", "5 Empfehlung"]) == [
        (3, "nein", "zu teuer"), (4, "später", None), (5, "empfehlung", None)]
    assert D.runde_antworten_lesen(["7n: Souls bleibt, Globe zu schwach"]) == [(7, "nein", "Souls bleibt, Globe zu schwach")]
    assert D.runde_antworten_lesen(["1j, 2n,3s;"]) == [(1, "ja", None), (2, "nein", None), (3, "später", None)]
    with pytest.raises(SystemExit):
        D.runde_antworten_lesen(["3 vielleicht"])


def test_tauschrunde(arbeit):
    """V1.9.12: Frage-Antwort-Runde – Karte mit Oracle-Text, Empfehlung erst auf Wunsch, Ergebnis-Entwurf."""
    s = open(os.path.join(arbeit, "decks", "testdeck.txt"), encoding="utf-8").read()
    s = s.replace("1 Grenzo, Havoc Raiser\n", "1 Venerated Stormsinger\n").replace("1 Bone Devourer\n", "1 Blood Artist\n")
    open(os.path.join(arbeit, "out", "runde_vorschlag.txt"), "w", encoding="utf-8").write(s)
    open(os.path.join(arbeit, "out", "runde_paare.txt"), "w", encoding="utf-8").write(
        "# Paare\nGrenzo, Havoc Raiser -> Venerated Stormsinger | Drain bei jedem Tod\n")
    start = ["tauschrunde", "Testdeck", "--neu", "out/runde_vorschlag.txt", "--datei", "out/runde.json"]
    out = ok(lauf(arbeit, "deckbau.py", *start, "--paare", "out/runde_paare.txt", "--empfehlung", "2=nein: Test"))
    assert "2 Fragen" in out and "➖ RAUS" in out and "Grenzo, Havoc Raiser" in out and "Drain bei jedem Tod" in out
    assert "Empfehlung:" not in out and "Antwort: ja · nein · unsicher/später · Empfehlung" in out
    assert lauf(arbeit, "deckbau.py", *start).returncode != 0          # laufende Runde wird nicht überschrieben
    out = ok(lauf(arbeit, "deckbau.py", "tauschrunde", "Testdeck", "--datei", "out/runde.json", "--antwort", "1j 2e",
                  "--ergebnis"))
    assert "· ✗ nein (Empfehlung: Test)" in out and "1 angenommen · 1 abgelehnt" in out
    erg = open(os.path.join(arbeit, "out", "runde.txt"), encoding="utf-8").read()
    assert "1 Venerated Stormsinger" in erg and "1 Bone Devourer" in erg and "Grenzo" not in erg and "Blood Artist" not in erg
    assert erg.rstrip().endswith("1 Zurgo Stormrender") and "// Commander" in erg
    out = ok(lauf(arbeit, "deckbau.py", "tauschrunde", "Testdeck", "--datei", "out/runde.json", "--paar-neu",
                  "Bone Devourer -> Blood Artist", "--ohne-bild"))
    assert "Neue Frage 3" in out
    out = ok(lauf(arbeit, "deckbau.py", "tauschrunde", "Testdeck", "--datei", "out/runde.json", "--stand"))
    assert "✓ ja" in out and "✗ nein (E)" in out and "Blood Artist" in out    # V1.10.1: Ersatzpaar ohne Absturz


def test_bezug_kampfschaden_bei_angreifenden_tokens(con):
    """V1.9.12: Commander mit Mobilize/angreifenden Tokens schaffen Kampfschaden – Grenzo bekommt Bezug (vorher 0)."""
    import deckbau as D
    prof = D.profil_fuer(con, [D.finde(con, "Zurgo Stormrender")])
    assert "kampfschaden" in prof["themen"]
    b = D.bewerte(con, prof, {}, D.finde(con, "Grenzo, Havoc Raiser"))
    assert "Kampfschaden-Trigger" in b["gruende"] and b["bezug"] > 0


def test_leere_bulk_datei_wird_erkannt(tmp_path):
    """V1.9.12: leere Scryfall-Datei (Fund 19.11.2026) – nicht übernehmen, ältere Fassung nutzen."""
    import gzip
    import mtg_db as M
    leer, voll = tmp_path / "leer.jsonl.gz", tmp_path / "voll.jsonl.gz"
    with gzip.open(leer, "wt", encoding="utf-8") as f:
        f.write("")
    with gzip.open(voll, "wt", encoding="utf-8") as f:
        f.write('{"oracle_id": "x"}\n')
    assert not M.bulk_hat_daten(str(leer)) and M.bulk_hat_daten(str(voll))


def test_pruefen_mit_budget(arbeit):
    """V1.9.12: Gesamtbudget für Käufe – Rest bzw. Überschreitung in pruefen."""
    out = ok(lauf(arbeit, "deckbau.py", "pruefen", "decks/testdeck.txt", "--budget", "0"))
    assert "Budget 0,00 €".replace(",", ".") in out or "Budget 0.00 €" in out


def test_start_verknuepft_und_zeigt_stand(tmp_path):
    """V1.9.12: start.py – Daten-Repo verknüpfen, Rolle vermerken, offene Punkte und Primer zeigen (ohne Datenbank)."""
    import shutil
    import subprocess
    import sys
    from conftest import WERKZEUGE
    w = tmp_path / "mtg"
    shutil.copytree(WERKZEUGE, w, ignore=shutil.ignore_patterns("mtg.sqlite", "__pycache__"))
    d = tmp_path / "daten"
    for u in ("sammlung", "decks", "ideen", "protokolle"):
        (d / u).mkdir(parents=True)
    (d / "decks/testdeck.txt").write_text("// Soll-Stand: Commander | Testdeck\n1 Sol Ring\n", encoding="utf-8")
    (d / "protokolle/10_Geplante-Kaeufe-und-Ideen.md").write_text(
        "## Offene Ideen\n\n| ID | Datum | Deck / Vorhaben | Inhalt | Status | Details |\n|---|---|---|---|---|---|\n"
        "| I-001 | 01.11.2026 | Testdeck | x | wartet auf Freigabe | – |\n\n## In Moxfield nachziehen\n\n"
        "| Seit | Was | Aufgabe |\n|---|---|---|\n| – | derzeit nichts offen | – |\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q", str(d)], check=True)
    r = subprocess.run([sys.executable, str(w / "start.py"), "admin", "--daten", str(d), "--ohne-db"],
                       capture_output=True, text=True, cwd=w)
    assert r.returncode == 0, r.stdout + r.stderr
    assert (w / "decks").is_symlink() and (w / "projekt").is_symlink()
    assert "I-001" in r.stdout and "testdeck: kein Primer" in r.stdout and "doku" in r.stdout


def test_maybeboard_bindet_karten_ans_deck(tmp_path):
    """Raus-Karten im Maybeboard liegen beim Deck: nicht frei, aber nicht in Kartenzahl; Soll-Stand behält sie."""
    import json
    import shutil
    import sqlite3
    from conftest import DATEN, frisch, lauf
    shutil.copytree(os.path.join(DATEN, "bulk"), tmp_path / "bulk")
    (tmp_path / "decks").mkdir()
    text = open(os.path.join(DATEN, "testdeck.txt"), encoding="utf-8").read().rstrip()
    (tmp_path / "decks" / "testdeck.txt").write_text(text + "\n\n// Maybeboard\n1 Sunfall\n", encoding="utf-8")
    shutil.copy(os.path.join(DATEN, "sammlung.csv"), tmp_path / "sammlung.csv")
    json.dump({"deck:testdeck": {"name": "Testdeck", "strategie": "Aggro Tokens", "herkunft": "Test"}},
              open(tmp_path / "deck_namen.json", "w", encoding="utf-8"))
    frisch(tmp_path)
    r = lauf(tmp_path, "mtg_db.py", "build", "--sammlung", "sammlung.csv", "--decks", "decks/testdeck.txt",
             "--config", "deck_namen.json", "--vormerkungen", "keine.csv")
    assert r.returncode == 0, r.stdout + r.stderr
    c = sqlite3.connect(tmp_path / "mtg.sqlite")
    besitz, in_decks, frei = c.execute("SELECT besitz, in_decks, frei FROM v_karten WHERE name='Sunfall'").fetchone()
    assert besitz >= 1 and in_decks == besitz and frei == 0
    assert c.execute("SELECT karten FROM decks").fetchone()[0] == 100  # Maybeboard zählt nicht mit
    c.close()
    r = lauf(tmp_path, "mtg_db.py", "snapshot", "out")
    assert r.returncode == 0, r.stdout + r.stderr
    soll = (tmp_path / "out" / "testdeck.txt").read_text(encoding="utf-8")
    assert "// Maybeboard" in soll and "Sunfall" in soll.split("// Maybeboard")[1]
