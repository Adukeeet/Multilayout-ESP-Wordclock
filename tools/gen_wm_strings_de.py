#!/usr/bin/env python3
"""Erzeugt include/wm_strings_de_custom.h aus der WiFiManager-Originaldatei.

Übersetzt alle nutzersichtbaren Portal-Texte ins Deutsche und ersetzt die
"Gespeichert"-Seite durch eine Erfolgsseite mit Links und QR-Code zur Uhr.
Aufruf aus dem Repo-Root:  python3 tools/gen_wm_strings_de.py
Voraussetzung: .pio/libdeps/ESP32C3/WiFiManager wurde bereits geladen (pio run).
"""

import io
import pathlib
import sys

SRC = pathlib.Path(".pio/libdeps/ESP32C3/WiFiManager/wm_strings_en.h")
DST = pathlib.Path("include/wm_strings_de_custom.h")


def qr_svg() -> str:
    import segno

    qr = segno.make("http://espwordclock.local", error="m")
    buf = io.BytesIO()
    qr.save(buf, kind="svg", xmldecl=False, svgns=True, scale=4, border=2,
            dark="#000", light=None)
    svg = buf.getvalue().decode().replace("\n", "").replace("\r", "")
    # C-String-tauglich: doppelte durch einfache Anführungszeichen
    assert "'" not in svg, "SVG enthält einfache Anführungszeichen"
    assert "\\" not in svg, "SVG enthält Backslashes"
    return svg.replace('"', "'")


SAVED_PAGE = (
    "<div class='msg S'><h2>Geschafft! &#127881;</h2>"
    "Deine Wortuhr verbindet sich jetzt selbst mit deinem WLAN und stellt "
    "die Uhrzeit automatisch.<br/><br/>"
    "<b>Tipp:</b> Farben &amp; Helligkeit kannst du sp&auml;ter hier "
    "&auml;ndern (Handy muss im selben WLAN sein):<br/><br/>"
    "<a href='http://espwordclock.local' style='display:block;text-align:center;"
    "background:#1fa3ec;color:#fff;border-radius:.3rem;padding:.7rem;"
    "text-decoration:none;margin-bottom:.5rem'>espwordclock.local</a>"
    "<a href='http://espwordclock' style='display:block;text-align:center;"
    "background:#1fa3ec;color:#fff;border-radius:.3rem;padding:.7rem;"
    "text-decoration:none'>espwordclock (Android)</a>"
    "<br/>Oder QR-Code scannen:<br/>"
    "<div style='background:#fff;padding:8px;display:inline-block'>{QR}</div>"
    "</div>"
)

REPLACEMENTS = {
    # Erfolgsseite (Original-String muss exakt passen)
    "<div class='msg'>Saving Credentials<br/>Trying to connect ESP to network."
    "<br />If it fails reconnect to AP to try again</div>": None,  # -> SAVED_PAGE
    # Menü-Buttons
    ">Configure WiFi</button>": ">WLAN einrichten</button>",
    ">Configure WiFi (No scan)</button>": ">WLAN manuell eingeben</button>",
    ">Setup</button>": ">Einstellungen</button>",
    ">Close</button>": ">Schlie&szlig;en</button>",
    ">Restart</button>": ">Neu starten</button>",
    ">Exit</button>": ">Beenden</button>",
    ">Erase</button>": ">WLAN l&ouml;schen</button>",
    ">Erase WiFi config</button>": ">WLAN-Daten l&ouml;schen</button>",
    ">Update</button>": ">Firmware-Update</button>",
    ">Back</button>": ">Zur&uuml;ck</button>",
    ">Refresh</button>": ">Neu suchen</button>",
    ">Save</button>": ">Speichern</button>",
    # Formular
    "<label for='s'>SSID</label>": "<label for='s'>WLAN-Name (SSID)</label>",
    "<label for='p'>Password</label>": "<label for='p'>WLAN-Passwort</label>",
    "<label for='showpass'>Show Password</label>":
        "<label for='showpass'>Passwort anzeigen</label>",
    # Status
    "<strong>Connected</strong> to {v}": "<strong>Verbunden</strong> mit {v}",
    "<em><small>with IP {i}</small></em>": "<em><small>IP: {i}</small></em>",
    "<strong>Not connected</strong> to {v}{r}":
        "<strong>Nicht verbunden</strong> mit {v}{r}",
    "<br/>Authentication failure": "<br/>Passwort falsch",
    "<br/>AP not found": "<br/>WLAN nicht gefunden",
    "<br/>Could not connect": "<br/>Verbindung fehlgeschlagen",
    "<div class='msg'>No AP set</div>":
        "<div class='msg'>Kein WLAN eingerichtet</div>",
    # Titel / Sonstiges
    '"Credentials saved"': '"WLAN gespeichert"',
    '"Settings saved"': '"Einstellungen gespeichert"',
    '"Config ESP"': '"Wortuhr einrichten"',
    '"Setup saved"': '"Einstellungen gespeichert"',
    '"No networks found. Refresh to scan again."':
        '"Keine WLANs gefunden. Bitte neu suchen."',
    '"Module will reset in a few seconds."':
        '"Die Uhr startet in wenigen Sekunden neu."',
    '"You can close the page, portal will continue to run"':
        '"Du kannst diese Seite schlie\\u00dfen."',
    '"An error occured"': '"Ein Fehler ist aufgetreten"',
    'const char S_brand[]              PROGMEM = "WiFiManager"':
        'const char S_brand[]              PROGMEM = "Wortuhr"',
}


def main() -> int:
    if not SRC.exists():
        print(f"FEHLER: {SRC} fehlt — erst 'pio run -e ESP32C3' ausführen")
        return 1
    text = SRC.read_text()
    saved_src = next(k for k, v in REPLACEMENTS.items() if v is None)
    if saved_src not in text:
        print("FEHLER: HTTP_SAVED-Original nicht gefunden (WiFiManager-Update?)")
        return 1
    text = text.replace(saved_src, SAVED_PAGE.replace("{QR}", qr_svg()))
    missed = []
    for old, new in REPLACEMENTS.items():
        if new is None:
            continue
        if old not in text:
            missed.append(old)
            continue
        text = text.replace(old, new)
    header = ("// AUTOGENERIERT von tools/gen_wm_strings_de.py — nicht von Hand"
              " editieren.\n// Deutsche Portal-Texte + Erfolgsseite mit QR."
              " Basis: wm_strings_en.h\n")
    DST.write_text(header + text)
    print(f"OK: {DST} geschrieben ({DST.stat().st_size} Bytes)")
    if missed:
        print("WARNUNG, nicht gefunden (Portal bleibt dort englisch):")
        for m in missed:
            print("  " + m)
    return 0


if __name__ == "__main__":
    sys.exit(main())
