"""V1.12/V1.13: Lookup-Tabelle je Bestandskarte (Schlüsselwörter, Aktionen, Trigger, Archetypen) und Pool-Abfrage."""
import re

from conftest import lauf


def ok(r):
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


def karte(name, typ, text, kw=(), tags=()):
    return {"oid": name, "name": name, "typ": typ, "text": text, "cmc": 3, "ci": "W", "kw": {x.lower() for x in kw},
            "t": set(tags), "td": set(tags), "legal": "legal", "gc": False, "eur": 1, "rank": 100}


def katalog():
    def c(d):
        return {w: re.compile(rx, re.I) for w, rx in d.items()}
    import archetypen as A
    return {"faehigkeit": c({"Flying": r"\bFlying\b", "Lifelink": r"\bLifelink\b", "Flash": r"\bFlash\b"}),
            "aktion": c({"Mill": r"\bMill(?:s|es|ed|d|ing)?\b", "Exile": r"\bExile(?:s|d)?\b", **A.AKTION_MUSTER}),
            "faehigkeitswort": c({"Landfall": r"(?:^|\n|• )Landfall —"})}


def test_schluesselwoerter_aktionen_trigger():
    import archetypen as A
    k = karte("Testengel", "Creature — Angel",
              "Flying\nOther creatures you control have lifelink.\nWhen Testengel enters, each opponent mills two cards. "
              "(Flash reminder in parentheses)\nWhenever another creature you control dies, draw a card.\n"
              "Landfall — Whenever a land you control enters, exile target creature, then return it to the battlefield "
              "under its owner's control.", kw=["Flying"])
    m = A.karten_metadaten(k, katalog())
    assert m["Schlüsselwörter"] == {"Flying", "Landfall"}
    assert m["Erwähnt"] == {"Lifelink"}                    # Erinnerungstext zählt nicht
    assert {"Mill", "Exile", "Draw", "Blink"} <= m["Aktionen"]
    assert {"ETB (selbst)", "ETB (andere)", "Dies (andere)"} <= m["Trigger"]
    assert "Dies (selbst)" not in m["Trigger"]


def test_trigger_selbst_und_phase():
    import archetypen as A
    assert A.trigger_von("When CARDNAME dies, create a token.") == {"Dies (selbst)"}
    assert A.trigger_von("Whenever CARDNAME or another creature enters, scry 1.") == {"ETB (selbst)", "ETB (andere)"}
    assert A.trigger_von("At the beginning of your upkeep, draw a card.") == {"Upkeep"}


def test_typ_pakete_allein_kein_archetyp():
    import archetypen as A
    m = A.karten_metadaten(karte("Testfels", "Artifact", "{T}: Add {C}."), {})
    assert ("artefakte", "artefakte") in m["Pakete"] and "artefakte" not in m["Archetypen"]


def test_metadaten_und_pool(arbeit):
    out = ok(lauf(arbeit, "archetypen.py", "metadaten"))
    assert "Karten" in out and (arbeit / "data" / "karten_metadaten.csv").exists()
    kopf = (arbeit / "data" / "karten_metadaten.csv").read_text(encoding="utf-8").splitlines()[1]
    assert kopf.startswith("Name,Farbidentität,Typ,Schlüsselwörter,Erwähnt,Aktionen,Trigger,Tag-Begriffe,Archetypen,Pakete")
    assert "Pool" in ok(lauf(arbeit, "archetypen.py", "pool", "--archetyp", "tokens"))
    assert "Pool" in ok(lauf(arbeit, "archetypen.py", "pool", "--wort", "Flying", "--farben", "WG"))
    assert "Pool" in ok(lauf(arbeit, "archetypen.py", "pool", "--wort", "ETB", "--nur", "trigger"))


def test_tag_begriffe_und_synonyme():
    import archetypen as A
    k = karte("Testklinge", "Creature — Human", "Hier steht nichts Passendes.", tags=["flicker-creature", "draw"])
    m = A.karten_metadaten(k, katalog())
    assert {"Blink", "Draw"} <= m["Tag-Begriffe"]           # Tag kennt es, Muster nicht
    namen, tags = A.erweitere("Removal")
    assert {"destroy", "exile", "bounce"} <= namen and "removal" in tags
    assert "flying" in A.erweitere("Flugfähigkeit")[0]


def test_pool_netz_abgleich(arbeit):
    ok(lauf(arbeit, "archetypen.py", "metadaten"))
    out = ok(lauf(arbeit, "archetypen.py", "pool", "--text", "draw"))
    assert "Pool" in out and ("[Text]" in out or ": 0 Karten" in out)
    assert "Pool" in ok(lauf(arbeit, "archetypen.py", "pool", "--wort", "removal"))
    assert "Pool" in ok(lauf(arbeit, "archetypen.py", "pool", "--tag", "removal"))
    assert "nur Tag" in ok(lauf(arbeit, "archetypen.py", "abgleich"))
    assert (arbeit / "out" / "abgleich-muster-tags.md").exists()


def test_bau_zieht_metadaten_nach(arbeit):
    """Fester Ablauf: Nach jedem Bau bekommt jede Bestandskarte ihre Metadaten (neue Karten sofort)."""
    (arbeit / "data").mkdir(exist_ok=True)
    csv_pfad = arbeit / "data" / "karten_metadaten.csv"
    ok(lauf(arbeit, "archetypen.py", "metadaten"))
    zeilen = csv_pfad.read_text(encoding="utf-8").splitlines()
    voll = len(zeilen)
    csv_pfad.write_text("\n".join(zeilen[:-1]) + "\n", encoding="utf-8")      # eine Karte „fehlt“ (wie ein Neuzugang)
    out = ok(lauf(arbeit, "mtg_db.py", "build", "--sammlung", "sammlung.csv", "--decks", "decks/testdeck.txt",
                  "--config", "deck_namen.json", "--vormerkungen", "keine.csv"))
    assert "Metadaten:" in out
    assert len(csv_pfad.read_text(encoding="utf-8").splitlines()) == voll
    assert "unverändert" in ok(lauf(arbeit, "archetypen.py", "metadaten"))
