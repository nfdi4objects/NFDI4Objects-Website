# Fremdbibliotheken (selbst gehostet)

Diese Dateien werden von unserem eigenen Server ausgeliefert statt von einem
CDN (unpkg, cdnjs). So gehen beim Seitenaufruf keine IP-Adressen an Dritte,
und es läuft nur Code, den wir geprüft und hier eingecheckt haben.

| Ordner        | Paket (npm)                       | Version | Lizenz                         | genutzt von                         |
|---------------|-----------------------------------|---------|--------------------------------|-------------------------------------|
| `lunr/`       | `lunr`                            | 2.3.9   | MIT                            | Suche (`assets/js/search.js`)       |
| `fontawesome/`| `@fortawesome/fontawesome-free`   | 7.0.1   | Icons CC BY 4.0, Fonts OFL 1.1, Code MIT | Icons auf allen Seiten (`_includes/head.html`) |
| `yasgui/`     | `@triply/yasgui`                  | 4.2.28  | MIT                            | SPARQL-Seite (`_includes/sparql-interface.html`) |

`fontawesome/css/all.min.css` ist byte-identisch mit der vorher von cdnjs
geladenen Datei (gleicher SRI-Hash).

## Aktualisieren

```bash
mkdir /tmp/vendor && cd /tmp/vendor
npm pack lunr@<version> @fortawesome/fontawesome-free@<version> @triply/yasgui@<version>
for t in *.tgz; do mkdir "${t%.tgz}" && tar -xzf "$t" -C "${t%.tgz}"; done
```

Dann die Dateien wie oben in die Ordner kopieren (nur `lunr.js`,
`css/all.min.css` + `webfonts/*.woff2`, `build/yasgui.min.{js,css}` und die
Lizenzdateien), Version in dieser Tabelle anpassen und die Website testen
(Suche, Icons, SPARQL-Seite).
