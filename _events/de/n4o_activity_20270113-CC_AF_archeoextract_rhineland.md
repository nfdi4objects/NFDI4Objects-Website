---
layout: event
lang: de
translation_key: n4o_activity_20270113-CC_AF_archeoextract_rhineland
title: 'Clustertreffen des CC Authority Files and Community-driven Vocabularies'
excerpt: 'Von historischen Fundchroniken in den Knowledge Graph: Normdatenzentrierte Informationsextraktion mit SKOS, hierarchie-augmentierten Embeddings und Human-in-the-Loop (ArchaeoExtract-Rhineland)'
date: 2026-12-16
event_date: 2027-01-13
location: 'online'
areas:
trails: []
ccs:
- cc_authority_and_norm_data
twgs:
event_type: 
- CC-TWG-Treffen
permalink: /events/n4o_activity_20270113-CC_AF_archeoextract_rhineland/
--- 
#### Hiermit laden wir zur ersten Clustersitzung des CC Authority Files and Community-driven Vocabularies am 13. Januar 2027, 14:00 bis 15:30 Uhr, ein. Matthias Lang vom Bonn Center for Digital Humanities wird ArchaeoExtract-Rhineland vorstellen.

Historische Fundchroniken wie die *Bonner Jahrbücher* (1970–2014) enthalten umfangreiche raum-zeitliche Primärdaten zur Archäologie, liegen jedoch meist nur als unstrukturierte PDF-Digitalisate mit wechselnden Layouts, OCR-Artefakten und historisch gewachsener Fachterminologie vor. Im Vortrag wird ArchaeoExtract-Rhineland vorgestellt — eine am Bonn Center for Digital Humanities entwickelte, offene Hybrid-Pipeline, die kontrollierte Vokabulare und Normdaten ins Zentrum der KI-gestützten Extraktion stellt, statt auf intransparente „Black-Box“-LLMs zu setzen.

Nach einer deterministischen Layout- und OCR-Vorstufe verankert das System archäologische Entitäten (Datierung, Befund, Fund, Ort) mehrstufig gegen das live angebundene HECTOR-SKOS-Vokabular (via Skosmos REST API): Zunächst greift eine regelbasierte deutsche Morphologie- und Kompositum-Schicht, die den Thesaurus konsequent lemmatisiert hält; für historische Paraphrasen und typologische Bezeichnungen folgt ein Dense-Embedding-Fallback, bei dem skos:broader-Pfade gezielt in den Vektorraum eingebettet werden. In einer lokalen Kuratierungs-Workbench bleiben deterministische und probabilistische Zuordnungen transparent unterscheidbar; fehlende Fachbegriffe lassen sich direkt als SKOS-Turtle (.ttl) zur Vokabularpflege zurückführen. Ergänzend wird ein eigenständiger 3D SKOS Embedding & Hierarchy Viewer gezeigt, der kuratierte Taxonomien (Skosmos / .ttl) und neuronale Ähnlichkeitsräume für Vokabular-Audits gegenüberstellt. Abschließend diskutieren wir den direkten Anschluss an das NFDI4Objects-Ökosystem über einen standardisierten CIDOC-CRM / CRMarchaeo / GeoSPARQL / PROV-O-Export inklusive HECTOR-, Pleiades- und Quellenprovenienz für den N4O Knowledge Graph.

**GitHub:** [https://github.com/bcdhbonn/archaeo_text_extraction_BJB](https://github.com/bcdhbonn/archaeo_text_extraction_BJB)  

**Zoom-Zugangsdaten:**    
[https://dainst-org.zoom.us/j/98454915676?pwd=LIrn90zzFFUMc1bsYAWA5jd6ecaplN.1](https://dainst-org.zoom.us/j/98454915676?pwd=LIrn90zzFFUMc1bsYAWA5jd6ecaplN.1)  
Meeting-ID: 984 5491 5676     
Kenncode: 670359   
  
**Eine Anmeldung ist nicht erforderlich, wir freuen uns über Eure Teilnahme und auf den Austausch.**