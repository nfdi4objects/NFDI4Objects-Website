---
layout: help
title: Helpdesk
description: Kontaktformular für Support-Anfragen
keywords: support, kontakt, hilfe, ticket
lang: de
translation_key: help
permalink: /help/
---

# Helpdesk
Der Helpdesk bietet individuelle Unterstützung und Beratung zu Fragen des Forschungsdatenmanagements. Eingehende Anfragen werden je nach Thema an Expertinnen und Experten der spezifischen Fach- und Themenbereiche weitergeleitet. Auf diese Weise werden Fragen gezielt und fachkundig bearbeitet. Dieses Angebot steht allen Interessierten offen.  
  
<form id="helpdeskform">
  <!-- Form fields as before -->
  <label for="name">Name:</label><br>
  <input type="text" id="name" name="name" required><br><br>

  <label for="gname">Vorname:</label><br>
  <input type="text" id="gname" name="gname" required><br><br>

  <label for="email">Email:</label><br>
  <input type="email" id="email" name="email" required><br><br>

  <label for="subject">Betreff:</label><br>
  <input type="text" id="subject" name="subject" required><br><br>

  <label for="qcat">Ihr Anliegen:</label><br>
  <select id="qcat" name="qcat" required>
    <option value="Technical Support">Technische Unterstützung</option>
    <option value="Cross-Cutting-Topics">Querschnittsthemen</option>
    <option value="Cooporation">Kooperation</option>
    <option value="Revocation of Data Protection Agreement">Widerruf der Datenschutzvereinbarung</option>
    <option value="Public Relations">Öffentlichkeitsarbeit</option>
    <option value="Research Funding">Forschungsförderung</option>
    <option value="Field Data">Grabungsdaten</option>
    <option value="Remote Sensing">Fernerkundung</option>
    <option value="GIS">GIS</option>
    <option value="3D-Data">3D-Daten</option>
    <option value="Legacy Data">Altdaten</option>
    <option value="Collection Data">Sammlungsdaten</option>
    <option value="Natural Scientific Data">Naturwissenschaftliche Daten</option>
    <option value="Experimental Data">Daten aus Experimenten</option>
    <option value="Protecting/Conservation">Schutz- und Konservierungsdaten</option>
    <option value="Long Time Data Storage">Langzeitarchivierung</option>
    <option value="Metadata & Vocabularies">Metadaten & Vokabulare</option>
    <option value="IT-Services">IT-Dienste</option>
    <option value="Skills & Qualification">Aus- und Weiterbildung</option>
    <option value="Website">Website</option>
    <option value="Commons">Commons</option>
    <option value="Service-Certification">Dienstezertifizierung</option>
  </select><br><br>

  <label for="message">Ihre Nachricht:</label><br>
  <textarea id="message" name="message" required></textarea><br><br>

  <input id="readdataprotection" type="checkbox" required>
  <label for="readdataprotection">Ich habe die <a href="https://www.dainst.org/datenschutz" target="_blank" rel="noopener noreferrer">Datenschutzerklärung</a> zur Kenntnis genommen</label><br><br>

  <div class="hp-field" aria-hidden="true" style="position:absolute;left:-10000px;width:1px;height:1px;overflow:hidden;">
    <label for="website">Website</label>
    <input type="text" id="website" name="website" tabindex="-1" autocomplete="off">
  </div>

  <input type="submit" value="Senden">
  <input type="reset" value="Zurücksetzen">
</form>

<!-- Modal for success/error messages -->
<dialog id="sentdialog">
  <p id="dialogmessage"></p>
  <button onclick="document.getElementById('sentdialog').close()">OK</button>
</dialog>
