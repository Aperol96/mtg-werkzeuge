"""V1.11: Tauschbild mit Sammlung/Kauf-Band und Decktitel, Instant-Interaktion als Abnahme-Punkt, Datenbank-
Auffrischung, nachziehen-aendern, Kategorien A–F, Partnersuche, Bezug für Fähigkeits-Verstärker."""
import os
import time

import pytest
from conftest import lauf


def ok(r):
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


def test_runde_titel_aus_kopfzeile(tmp_path):
    import deckbau as D
    f = tmp_path / "testdeck-bv1.txt"
    f.write_text("// Testdeck – Bauversion 1 (freigegeben 30.11.2026) · Commander X\n1 Sol Ring\n", encoding="utf-8")
    assert D.runde_titel(str(f)) == "Testdeck – Bauversion 1"
    g = tmp_path / "mein-deck.txt"
    g.write_text("1 Sol Ring\n", encoding="utf-8")
    assert D.runde_titel(str(g)) == "mein deck"
    assert D.runde_titel("Testdeck") == "Testdeck"


def test_tausch_bild_zeigt_band(tmp_path, monkeypatch):
    kb = pytest.importorskip("kartenbilder")
    from PIL import Image
    leer = tmp_path / "leer.png"
    Image.new("RGB", (488, 680), (236, 226, 204)).save(leer)

    class OhneBilder:
        def __init__(self, cache):
            pass

        def vorladen(self, *a, **k):
            pass

        def pfad(self, k, groesse="normal"):
            return str(leer)

    monkeypatch.setattr(kb, "scryfall", lambda alle: None)
    monkeypatch.setattr(kb, "Bilder", OhneBilder)
    ziel = tmp_path / "t.png"
    r = kb.tausch_bild(["Alt"], ["Neu"], str(ziel), "Test",
                       hinweise={"Alt": "frei", "Neu": "Kauf ab 0,31 €"})
    assert r and os.path.exists(r)
    img = Image.open(r).convert("RGB")
    farben = {img.getpixel((x, y)) for x in range(0, img.width, 4) for y in range(0, img.height, 4)}
    assert (30, 120, 50) in farben and (200, 110, 0) in farben       # grünes SAMMLUNG- und oranges KAUFEN-Band


def test_abnahme_prueft_instant_interaktion(arbeit):
    out = ok(lauf(arbeit, "deckbau.py", "abnahme", "decks/testdeck.txt", "--n", "200"))
    assert "Instant-Tempo (≥ 4)" in out and ("· Instant " in out or "Instant-Interaktion " in out)


def test_db_veraltet_erkennt_neuere_quelle(tmp_path):
    import start
    (tmp_path / "data").mkdir()
    db = tmp_path / "mtg.sqlite"
    db.write_text("x")
    alt = time.time() - 100
    os.utime(db, (alt, alt))
    assert start.db_veraltet(str(tmp_path)) == []
    (tmp_path / "data" / "vormerkungen.csv").write_text("Idee,Name\n")
    assert [os.path.basename(f) for f in start.db_veraltet(str(tmp_path))] == ["vormerkungen.csv"]
    assert start.db_auffrischen(str(tmp_path)) is False          # ohne Basis-Dateien kein Neubau, kein Absturz


def test_nachziehen_aendern(tmp_path):
    (tmp_path / "projekt").mkdir()
    (tmp_path / "projekt" / "10_Geplante-Kaeufe-und-Ideen.md").write_text(
        "# Geplante Käufe / Ideen\n\n## In Moxfield nachziehen\n\n| Datum | Was | Aufgabe |\n|---|---|---|\n"
        "| 01.01.2026 | Deck X AV1 | Liste AV1 übernehmen |\n\n## Erledigt\n", encoding="utf-8")
    out = ok(lauf(tmp_path, "protokoll.py", "--ordner", "projekt", "nachziehen-aendern", "Deck X", "--was",
                  "Deck X BV1", "--aufgabe", "Liste BV1 übernehmen"))
    assert "geändert" in out
    text = (tmp_path / "projekt" / "10_Geplante-Kaeufe-und-Ideen.md").read_text(encoding="utf-8")
    assert "Deck X BV1 | Liste BV1 übernehmen" in text and "AV1" not in text
    assert lauf(tmp_path, "protokoll.py", "--ordner", "projekt", "nachziehen-aendern", "gibt es nicht").returncode != 0


def test_kategorien_und_festlegungen(arbeit):
    import deckbau as D
    w = os.path.join(arbeit, "out", "testdeck-wuensche.txt")
    os.makedirs(os.path.dirname(w), exist_ok=True)
    open(w, "w", encoding="utf-8").write("# Test\nSol Ring | E | Test-Festlegung\nBone Devourer\n")
    f = D.wuensche_lesen(w)
    assert f[D.M.fold("Sol Ring")] == ("E", "Test-Festlegung") and f[D.M.fold("Bone Devourer")][0] == "A"
    out = ok(lauf(arbeit, "deckbau.py", "kategorien", "decks/testdeck.txt", "--wunsch", w, "--out", "out/kat.csv"))
    assert "Kategorien A–F" in out and "Test-Festlegung" in out and "Größte Posten" in out
    kat = open(os.path.join(arbeit, "out", "kat.csv"), encoding="utf-8").read()
    assert kat.startswith("Kategorie,Karte,Rolle") and "Zurgo Stormrender" in kat


def test_partner_findet_kandidaten(arbeit):
    out = ok(lauf(arbeit, "deckbau.py", "partner", "decks/testdeck.txt", "--rein", "Blood Artist", "--top", "1",
                  "--n", "200"))
    assert "Partnersuche · rein: Blood Artist" in out and "Richtwerte" in out


def test_bezug_fuer_faehigkeits_verstaerker():
    import bewertung as B
    cmdr = {"name": "Testcommander", "tl": "{r}{g}{w}, {t}: ~ deals damage equal to the number of dogs you control",
            "text": "", "kw": set(), "typ": "Legendary Creature — Dog Cat", "tags": set()}
    prof = B.commander_profil([cmdr])
    assert "faehigkeit" in prof["themen"]
    bracers = {"name": "Bracers", "tl": "whenever an ability of equipped creature is activated, if it isn't a mana "
               "ability, copy that ability. you may choose new targets for the copy.", "text": "", "kw": set(),
               "typ": "Artifact — Equipment", "tags": set()}
    assert B._faehigkeit_geber(bracers)
    mana = {"name": "Mana", "tl": "{t}: add {g}.", "text": "", "kw": set(), "typ": "Legendary Creature — Elf", "tags": set()}
    assert "faehigkeit" not in B.commander_profil([mana])["themen"]
