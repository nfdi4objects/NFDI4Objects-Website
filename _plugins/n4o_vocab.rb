# frozen_string_literal: true

# NFDI4Objects – Begriffe aus Vokabularen in _data nachschlagen
# =============================================================
# Gemeinsame Hilfen für _plugins/oer_meta.rb und _plugins/service_meta.rb.
#
# Ein Wert aus dem Front Matter passt zu einem Eintrag, wenn er – ohne
# Groß-/Kleinschreibung, Leer- und Sonderzeichen, Umlaute als ae/oe/ue/ss –
# gleich ist mit dessen id, name_de, name_en, name oder einem Eintrag in
# aliases. Bei Bedarf zählt auch der Name ohne Versionsnummer am Ende
# ("CC BY" = "CC BY 4.0").

module Jekyll
  module N4O
    module Vocab
      TRANSLIT = { "ä" => "ae", "ö" => "oe", "ü" => "ue", "ß" => "ss" }.freeze

      module_function

      def key(text)
        text.to_s.downcase.gsub(/[äöüß]/, TRANSLIT).gsub(/[^[:alnum:]]/, "")
      end

      # Text oder Liste -> Liste nicht-leerer Texte; das erste nicht-leere der
      # übergebenen Felder gewinnt. split: true trennt Texte zusätzlich an Kommas
      # ("planung, erhebung").
      def list(*values, split: false)
        values.each do |v|
          items = Array(v).flat_map { |x| split ? x.to_s.split(",") : [x.to_s] }.map(&:strip).reject(&:empty?)
          return items unless items.empty?
        end
        []
      end

      def lookup(value, entries, ignore_version: false)
        wanted = key(value)
        return nil if wanted.empty?

        Array(entries).find do |e|
          next false unless e.is_a?(Hash)

          candidates = [e["id"], e["name_de"], e["name_en"], e["name"], e["short"], *Array(e["aliases"])]
          candidates.any? do |c|
            k = key(c)
            next false if k.empty?

            k == wanted || (ignore_version && k.sub(/\d+\z/, "") == wanted)
          end
        end
      end
    end
  end
end
