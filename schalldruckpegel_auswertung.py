# Auswertung der Messwerte von Schalldruckpegeln aus Excel(CSV) zur Risikoabschätzung und zur Ergreifung von Schutzmaßnahmen.

import csv

ANZAHL_KOPFZEILEN_MESSDATEN = 3
ANZAHL_KOPFZEILEN_GEFAHRENSTUFEN = 2
PEGEL_MIN = 10  # dB(A)
PEGEL_MAX = 140  # dB(A)
MAX_ANTEIL_UNPLAUSIBEL = 0.1  # entspricht 10 % Fehlertoleranz
messungen_gesamt = 0
anzahl_fehlerhafter_messungen = 0

messdaten = []
gefahrenstufen = []
zaehler = {}


print("Messdaten")

with open("Messungen_Schalldruckpegel.csv", newline="", encoding="utf-8-sig") as datei:
    leser = csv.DictReader(datei, delimiter=";")
    for _ in range(ANZAHL_KOPFZEILEN_MESSDATEN):
        next(datei)
    for zeile in leser:
        messungen_gesamt = messungen_gesamt + 1
        try:
            print(f"{zeile['Ort']}: {zeile['Schalldruckpegel dB(A)']}")
            zeile['Schalldruckpegel dB(A)'] = float(zeile['Schalldruckpegel dB(A)'].strip())
            messdaten.append(zeile)
        except ValueError:
            print(f"{zeile['Ort']} - kein gültiger Messwert")
            anzahl_fehlerhafter_messungen = anzahl_fehlerhafter_messungen + 1

print("")
print("Gefahrenstufen")

with open("gefahrenstufen.csv", newline="", encoding="utf-8-sig") as datei:
    leser = csv.DictReader(datei, delimiter=";")
    for _ in range(ANZAHL_KOPFZEILEN_GEFAHRENSTUFEN):
        next(datei)
    for zeile in leser:
        try:
            print(f"{zeile['ab_dBA']}: {zeile['Bewertung']}")
            zeile['ab_dBA'] = float(zeile['ab_dBA'].strip())
            zeile['Bewertung'] = zeile['Bewertung'].strip()
            gefahrenstufen.append(zeile)
        except ValueError:
            print(f"{zeile['ab_dBA']} ungültiger Wert")

print("")

for stufe in gefahrenstufen:
    zaehler[stufe["Bewertung"]] = 0

for messung in messdaten:
    ort = messung['Ort']
    schalldruckpegel = messung['Schalldruckpegel dB(A)']
    if schalldruckpegel < PEGEL_MIN or schalldruckpegel > PEGEL_MAX:
        print(f"{ort}: {schalldruckpegel} dB(A) - nicht plausibel")
        anzahl_fehlerhafter_messungen = anzahl_fehlerhafter_messungen + 1
    else:
        bewertung = "keine Stufe gefunden"
        for stufe in gefahrenstufen:
            grenzwert = stufe['ab_dBA']
            if schalldruckpegel >= grenzwert:
                bewertung = stufe['Bewertung']
        print(f"{ort}: {schalldruckpegel} dB(A) - {bewertung}")
        zaehler[bewertung] = zaehler[bewertung] + 1

print("")
print("Auswertung Übersicht")

if messungen_gesamt == 0:
    print("keine Messwerte vorhanden")
    print("Fazit: keine Aussage möglich")
else:
    print(f"Anzahl Messungen: {messungen_gesamt}")
    print(f"Anzahl unplausibler Messungen: {anzahl_fehlerhafter_messungen}")
    if anzahl_fehlerhafter_messungen == 0:
        print("Fazit: Alle Messungen liegen in einem plausiblen Spektrum")
        print("")
    elif anzahl_fehlerhafter_messungen/messungen_gesamt > MAX_ANTEIL_UNPLAUSIBEL:
        print(f"{anzahl_fehlerhafter_messungen} von {messungen_gesamt} Messungen unplausibel")
        print("Fazit: Messreihe nicht verwertbar, Fehlertoleranz überschritten, Messung wiederholen")
        print("")
    else:
        print("Fazit: einzelne Ausreißer prüfen")
        print("")
    print("Messungen je Gefahrenstufe")
    for bewertung, anzahl in zaehler.items():
        print(f"{bewertung}: {anzahl}")

print("")
print("Auswertung beendet")