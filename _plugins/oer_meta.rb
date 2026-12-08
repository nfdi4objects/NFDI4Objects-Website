# frozen_string_literal: true

# NFDI4Objects – Metadaten der OER aufbereiten
# =============================================
# Ergänzt jedes Dokument der Collection "oers" beim Build um Felder in der
# Sprache der Seite (lang), die _includes/dynamic-content.html direkt nutzt:
#
#   oer_categories     Namen aus categories (bzw. category)
#   oer_target_groups  Namen aus target_group (bzw. target_groups)
#   oer_keywords       Namen aus keywords (bzw. keyword)
#   oer_license        {"name", "url"} aus license
#   entry_types        Arten für den Typ-Filter der Übersicht
#                      (_includes/sections/entry-grid.html, type_filter=true):
#                      Liste von {"id", "name"} aus categories; die ID kommt aus
#                      dem Vokabular, bei unbekannten Werten aus dem Wert selbst
#
# Nachgeschlagen wird in _data/oer_categories.yml. Ein Wert im Front Matter
# darf die ID oder der deutsche/englische Name sein (Groß-/Kleinschreibung und
# Leerzeichen egal, bei Lizenzen auch ohne Version: "CC BY" = "CC BY 4.0").
# Unbekannte Werte bleiben, wie sie sind.

module Jekyll
  module N4O
    class OerMeta < Generator
      safe true
      priority :high

      def generate(site)
        oers = site.collections["oers"]
        return unless oers

        vocab = site.data["oer_categories"] || {}

        oers.docs.each do |doc|
          data = doc.data
          lang = data["lang"].to_s == "en" ? "en" : "de"

          data["oer_categories"] = names(list(data["categories"], data["category"]), vocab["categories"], lang)
          data["oer_target_groups"] = names(list(data["target_group"], data["target_groups"]), vocab["target_groups"], lang)
          data["oer_keywords"] = names(list(data["keywords"], data["keyword"]), vocab["keywords"], lang)
          data["oer_license"] = license(list(data["license"]).first, vocab["licenses"], lang)
          data["entry_types"] = types(list(data["categories"], data["category"]), vocab["categories"], lang)
        end
      end

      private

      # Erstes nicht-leeres Feld als Liste nicht-leerer Texte
      def list(*values)
        values.each do |v|
          items = Array(v).map { |x| x.to_s.strip }.reject(&:empty?)
          return items unless items.empty?
        end
        []
      end

      def key(text)
        text.to_s.downcase.gsub(/[\s_-]+/, "")
      end

      def lookup(value, entries)
        wanted = key(value)
        Array(entries).find do |e|
          next false unless e.is_a?(Hash) && e["id"]

          [e["id"], e["name_de"], e["name_en"]].any? do |candidate|
            k = key(candidate)
            !k.empty? && (k == wanted || k.sub(/\d+(\.\d+)*\z/, "") == wanted)
          end
        end
      end

      def names(values, entries, lang)
        values.map do |v|
          entry = lookup(v, entries)
          entry ? entry["name_#{lang}"].to_s : v
        end.uniq
      end

      def types(values, entries, lang)
        values.map do |v|
          entry = lookup(v, entries)
          if entry
            { "id" => entry["id"].to_s, "name" => entry["name_#{lang}"].to_s }
          else
            { "id" => Jekyll::Utils.slugify(v), "name" => v }
          end
        end.uniq { |t| t["id"] }
      end

      def license(value, entries, lang)
        return nil if value.nil?

        entry = lookup(value, entries)
        return { "name" => value, "url" => nil } unless entry

        { "name" => entry["name_#{lang}"].to_s, "url" => entry["url_#{lang}"] }
      end
    end
  end
end
