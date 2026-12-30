# ColorByNumber

Kleuren op nummer in de browser. Blazor WebAssembly op .NET 10, zonder server.

## Spelen

| Actie | Vinger of muis | Apple Pencil |
| --- | --- | --- |
| Vlak inkleuren | Tik op een vlak met het gekozen nummer | Tik, of veeg over meerdere vlakken |
| Kleur kiezen | Tik op de kleur | Tik op de kleur |
| Kleur van een vlak overnemen | Houd het vlak ingedrukt | Houd het vlak ingedrukt |
| Zoomen | Knijp met twee vingers, of gebruik het muiswiel | Knijp met twee vingers |
| Verschuiven | Sleep | Sleep met twee vingers |

- **Zoek vlak** gaat naar het dichtstbijzijnde open vlak van de gekozen kleur.
- Tik je op een vlak met een ander nummer, dan beweegt de kleur die daar hoort.
- Op de iPad kun je het spel via Deel > Zet op beginscherm als app openen.

## Lokaal starten

Open `ColorByNumber.slnx` in Visual Studio en druk op F5, of:

```
dotnet run --project ColorByNumber
```

## Naar GitHub Pages

1. Dubbelklik op `move-deploy.cmd`. Die verplaatst `deploy.yml` naar `.github\workflows`.
2. Zet het project in een GitHub-repository en push naar `main` of `master`.
3. Kies op GitHub bij Settings > Pages > Source de optie **GitHub Actions**.

Elke push publiceert daarna een nieuwe versie.

## Nieuwe versie uitbrengen

1. Verhoog `<Version>` in `ColorByNumber/ColorByNumber.csproj`. Dit is de enige plek met het versienummer.
2. Beschrijf de wijziging in `CHANGELOG.md`.
3. Push.

Zonder hoger versienummer zien open browsers de nieuwe versie niet.

### Zo werkt het automatisch bijwerken

- `deploy.yml` zet het versienummer in `index.html` en in `version.json`.
- De app vraagt `version.json` op bij het starten, elke minuut en bij terugkeer naar het tabblad. Dat verzoek slaat de cache over.
- Is er een andere versie, dan ververst de app de pagina buiten de cache van de browser en GitHub Pages om.
- Platen en scripts hebben het versienummer in hun adres. Bestanden van Blazor hebben een eigen vingerafdruk.
- De open plaat en alle voortgang blijven bewaard.

## Platen

De platen staan in `ColorByNumber/wwwroot/pictures`. `index.json` is de lijst voor de galerij.

De bronnen staan in `tools/pictures` (Python 3.13):

| Bestand | Inhoud |
| --- | --- |
| `kit.py` | Tekenset die gestapelde vormen omzet naar genummerde vlakken |
| `space.py`, `land.py`, `animals.py`, `flowers.py`, `sea.py`, `still.py`, `mandala.py` | Getekende platen |
| `render.py`, `universe.py` | Realistische beelden, gemaakt met Blender en NumPy |
| `photo.py` | Zet een foto of render om naar genummerde vlakken |
| `build.py` | Maakt alle platen, miniaturen en iconen |

```
python render.py renders
python universe.py renders
python build.py renders photos
```

Een eigen foto toevoegen: zet een png in `photos` en voeg een regel toe aan `PHOTOS` in `build.py`.

Verandert de indeling van een plaat, dan begint alleen die plaat opnieuw.

### Herkomst van de foto's

| Plaat | Bron |
| --- | --- |
| Rode kat | Stéfan van der Walt, CC0, via scikit-image |
| Kop koffie | Rachel Michetti, CC0, via scikit-image |
| Raket op het platform | SpaceX, publiek domein, via scikit-image |
| Wasbeer | Publiek domein, via SciPy (dataset-face) |

Alle andere platen zijn voor dit project gemaakt.
