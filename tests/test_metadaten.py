"""V1.12: Lookup-Tabelle je Bestandskarte (Schlüsselwörter, Archetypen) und Pool-Abfrage über alle Farben."""
import re

from conftest import lauf


def ok(r):
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


def karte(name, typ, text, kw=(), tags=()):
    return {"oid": name, "name": name, "typ": typ, "text": text, "cmc": 3, "ci": "W", "kw": {x.lower() for x in kw},
            "t": set(tags), "td": set(tags), "legal": "legal", "gc": False, "eur": 1, "rank": 100}


def test_schluesselwoerter_eigen_und_erwaehnt():
    import archetypen as A
    kat = {w: re.compile(rx, re.I) for w, rx in {"Flying": r"\bFlying\b", "Lifelink": r"\bLifelink\b",
                                                 "Mill": r"\bMill(?:s|es|ed|d|ing)?\b", "Flash": r"\bFlash\b"}.items()}
    k = karte("Testengel", "Creature — Angel",
              "Flying\nOther creatures you control have lifelink.\nWhen Testengel enters, each opponent mills two cards. "
              "(Flash reminder in parentheses)", kw=["Flying"])
    eigen, erw, arch, pak = A.karten_metadaten(k, kat)
    assert eigen == {"Flying"}
    assert erw == {"Lifelink", "Mill"}            # Erinnerungstext zählt nicht
    assert isinstance(arch, set) and isinstance(pak, set)


def test_typ_pakete_allein_kein_archetyp():
    import archetypen as A
    k = karte("Testfels", "Artifact", "{T}: Add {C}.")
    _, _, arch, pak = A.karten_metadaten(k, {})
    assert ("artefakte", "artefakte") in pak and "artefakte" not in arch


def test_metadaten_und_pool(arbeit):
    out = ok(lauf(arbeit, "archetypen.py", "metadaten"))
    assert "Karten" in out and (arbeit / "data" / "karten_metadaten.csv").exists()
    kopf = (arbeit / "data" / "karten_metadaten.csv").read_text(encoding="utf-8").splitlines()[1]
    assert kopf.startswith("Name,Farbidentität,Typ,Schlüsselwörter,Erwähnt,Archetypen,Pakete")
    assert "Pool" in ok(lauf(arbeit, "archetypen.py", "pool", "--archetyp", "tokens"))
    assert "Pool" in ok(lauf(arbeit, "archetypen.py", "pool", "--wort", "Flying", "--farben", "WG"))
