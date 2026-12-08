---
layout: help
title: Commons Commentary
description: Contact form to comment on Commons-entries
keywords: commens, commentary
lang: en
translation_key: comment
permalink: /en/comment/
---

# Commons Commentary

<form id="commentform">
  <input type="checkbox" id="anonymous" name="anonymous">
  <label for="anonymous">I want to comment anonymously</label><br><br>

  <div id="personalfields">
  <label for="name">Last name:</label><br>
  <input type="text" id="name" name="name" required><br><br>

  <label for="gname">First name:</label><br>
  <input type="text" id="gname" name="gname" required><br><br>

  <label for="email">Email:</label><br>
  <input type="email" id="email" name="email" required><br><br>
  </div>

  <label for="subject">Name of the Commons contribution:</label><br>
  <input type="text" id="subject" name="subject" required><br><br>

  <label for="message">Your comment:</label><br>
  <textarea id="message" name="message" required></textarea><br><br>

  <input id="readdataprotection" type="checkbox" required>
  <label for="readdataprotection">I have taken note of the <a href="https://www.dainst.org/datenschutz" target="_blank" rel="noopener noreferrer">privacy policy</a> and consent to the publication of my comment.</label><br><br>

  <div class="hp-field" aria-hidden="true" style="position:absolute;left:-10000px;width:1px;height:1px;overflow:hidden;">
    <label for="website">Website</label>
    <input type="text" id="website" name="website" tabindex="-1" autocomplete="off">
  </div>

  <input type="submit" value="Submit">
  <input type="reset" value="Reset">
</form>

<script>
  (function() {
    var box = document.getElementById("anonymous");
    var fields = document.getElementById("personalfields");
    var inputs = fields.querySelectorAll("input");
    function update() {
      fields.style.display = box.checked ? "none" : "";
      inputs.forEach(function(el) { el.disabled = box.checked; });
    }
    box.addEventListener("change", update);
    document.getElementById("commentform").addEventListener("reset", function() {
      setTimeout(update, 0);
    });
  })();
</script>

<!-- Modal for success/error messages -->
<dialog id="sentdialog">
  <p id="dialogmessage"></p>
  <button onclick="document.getElementById('sentdialog').close()">OK</button>
</dialog>