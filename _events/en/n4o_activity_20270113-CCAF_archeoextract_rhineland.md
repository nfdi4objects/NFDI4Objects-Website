---
layout: event
lang: en
translation_key: n4o_activity_20270113-CC_AF_archeoextract_rhineland
title: 'Clustermeeting of the CC Authority Files and Community-driven Vocabularies'
excerpt: 'From historical records to the Knowledge Graph: Authority-data-centred information extraction using SKOS, hierarchy-augmented embeddings and human-in-the-loop (ArchaeoExtract-Rhineland)'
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
permalink: en/events/n4o_activity_20270113-CC_AF_archeoextract_rhineland/
--- 
#### We are pleased to invite you to the first cluster meeting of the CC Authority Files and Community-driven Vocabularies on 13 January 2027, from 2.00 pm to 3.30 pm. Matthias Lang from the Bonn Centre for Digital Humanities will present ArchaeoExtract-Rhineland.

Historical records of archaeological finds, such as the *Bonner Jahrbücher* (1970–2014), contain extensive primary data on archaeology in terms of space and time; however, they are usually only available as unstructured PDF digitised versions with varying layouts, OCR artefacts and specialist terminology that has evolved over time. The talk will present ArchaeoExtract-Rhineland — an open hybrid pipeline developed at the Bonn Centre for Digital Humanities that places controlled vocabularies and standardised data at the heart of AI-supported extraction, rather than relying on opaque ‘black-box’ large language models (LLMs).

Following a deterministic pre-processing stage involving layout and OCR, the system anchors archaeological entities (dating, findings, artefact, location) in a multi-stage process against the HECTOR-SKOS vocabulary, to which it is connected in real time (via the Skosmos REST API): First, a rule-based German morphology and compound word layer is applied, which ensures the thesaurus is consistently lemmatised; for historical paraphrases and typological terms, a dense embedding fallback is used, in which skos:broader paths are specifically embedded into the vector space. In a local curation workbench, deterministic and probabilistic mappings remain transparently distinguishable; missing technical terms can be traced directly back to the vocabulary maintenance system as SKOS-Turtle (.ttl) files. In addition, a standalone 3D SKOS Embedding & Hierarchy Viewer is demonstrated, which compares curated taxonomies (Skosmos / .ttl) with neural similarity spaces for vocabulary audits. Finally, we discuss the direct integration with the NFDI4Objects ecosystem via a standardised CIDOC-CRM / CRMarchaeo / GeoSPARQL / PROV-O export, including HECTOR, Pleiades and source provenance for the N4O Knowledge Graph.

**GitHub:** [https://github.com/bcdhbonn/archaeo_text_extraction_BJB](https://github.com/bcdhbonn/archaeo_text_extraction_BJB)

**Zoom**
[https://dainst-org.zoom.us/j/98454915676?pwd=LIrn90zzFFUMc1bsYAWA5jd6ecaplN.1](https://dainst-org.zoom.us/j/98454915676?pwd=LIrn90zzFFUMc1bsYAWA5jd6ecaplN.1)  
Meeting ID: 984 5491 5676  
Passcode: 670359  

**No registration is required; we look forward to your participation and to exchanging ideas.**