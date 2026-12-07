---
layout: help
title: Helpdesk
description: Contact form for support requests
keywords: support, contact, help, ticket
lang: en
translation_key: help
permalink: /en/help/
---

# Helpdesk
The Helpdesk offers personalized support and advice on research data management issues. Incoming inquiries are forwarded to experts in the relevant fields and subject areas, depending on the topic. This ensures that questions are addressed in a targeted and knowledgeable manner. This service is open to anyone interested.

<form id="helpdeskform">
  <label for="name">Last Name:</label><br>
  <input type="text" id="name" name="name" required><br><br>

  <label for="gname">First Name:</label><br>
  <input type="text" id="gname" name="gname" required><br><br>

  <label for="email">Email:</label><br>
  <input type="email" id="email" name="email" required><br><br>

  <label for="subject">Subject:</label><br>
  <input type="text" id="subject" name="subject" required><br><br>

  <label for="qcat">Your Concern:</label><br>
  <select id="qcat" name="qcat" required>
    <option value="Technical Support">Technical Support</option>
    <option value="Cross-Cutting-Topics">Cross-Cutting-Topics</option>
    <option value="Cooporation">Cooporation</option>
    <option value="Revocation of Data Protection Agreement">evocation of Data Protection Agreement</option>
    <option value="Public Relations">Public Relations</option>
    <option value="Research Funding">Research Funding</option>
    <option value="Field Data">Field Data</option>
    <option value="Remote Sensing">Remote Sensing</option>
    <option value="GIS">GIS</option>
    <option value="3D-Data">3D-Data</option>
    <option value="Legacy Data">Legacy Data</option>
    <option value="Collection Data">Collection Data"</option>
    <option value="Natural Scientific Data">Natural Scientific Data</option>
    <option value="Experimental Data">Experimental Data</option>
    <option value="Protecting/Conservation">Protecting/Conservation</option>
    <option value="Long Time Data Storage">Long Time Data Storage</option>
    <option value="Metadata & Vocabularies">Metadata & Vocabularies</option>
    <option value="IT-Services">IT-Services</option>
    <option value="Skills & Qualification">Skills & Qualification</option>
    <option value="Website">Website</option>
    <option value="Commons">Commons</option>
    <option value="Service-Certification">Service Certification</option>
  </select><br><br>

  <label for="message">Your Message:</label><br>
  <textarea id="message" name="message" required></textarea><br><br>

  <input id="readdataprotection" type="checkbox" required>
  <label for="readdataprotection">I have read the <a href="https://www.dainst.org/en/privacy-policy" target="_blank" rel="noopener noreferrer">Privacy Policy</a></label><br><br>

  <div class="hp-field" aria-hidden="true" style="position:absolute;left:-10000px;width:1px;height:1px;overflow:hidden;">
    <label for="website">Website</label>
    <input type="text" id="website" name="website" tabindex="-1" autocomplete="off">
  </div>

  <input type="submit" value="Send">
  <input type="reset" value="Reset">
</form>

<!-- Modal for success/error messages -->
<dialog id="sentdialog">
  <p id="dialogmessage"></p>
  <button onclick="document.getElementById('sentdialog').close()">OK</button>
</dialog>
