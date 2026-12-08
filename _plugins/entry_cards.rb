# frozen_string_literal: true

require "uri"

# NFDI4Objects – Felder für die Karten der Übersichten (Commons, OER)
# ===================================================================
# Ergänzt jedes Dokument der Collections in COLLECTIONS beim Build um Felder,
# die _includes/entry-card.html und _includes/sections/entry-grid.html nutzen:
#
#   entry_authors   Liste der Autor:innen-Namen (aus authors)
#   entry_teaser    Anreißer als HTML: excerpt aus dem Front Matter, sonst der
#                   erste Absatz des Textes (Überschriften wie
#                   "### Beschreibung" übersprungen)
#   entry_origins   Herkunft für den Filter: Liste aus "areas", "ccs", "twgs",
#                   "trails" – je nachdem, welche dieser Felder gefüllt sind
#                   (Text oder Liste)
#   entry_groups    die konkreten Task Areas, CCs, TWGs und TRAILs in der
#                   Sprache des Dokuments: Liste von {"type", "title", "url"}
#                   (Zuordnung wie in dynamic-content.html: translation_key
#                   oder ID im Pfad; nicht gefundene IDs fehlen)

module Jekyll
  module N4O
    class EntryCards < Generator
      safe true
      priority :high

      COLLECTIONS = %w[commons oers].freeze
      ORIGINS = %w[areas ccs twgs trails].freeze

      def generate(site)
        markdown = site.find_converter_instance(Jekyll::Converters::Markdown)

        COLLECTIONS.each do |name|
          collection = site.collections[name]
          next unless collection

          collection.docs.each do |doc|
            data = doc.data
            data["entry_authors"] = authors(data["authors"])
            data["entry_teaser"] = teaser(doc, markdown)
            data["entry_origins"] = ORIGINS.reject { |key| ids(data[key]).empty? }
            data["entry_groups"] = groups(site, data)
          end
        end
      end

      private

      def authors(value)
        Array(value).filter_map do |a|
          name = (a.is_a?(Hash) ? a["name"] : a).to_s.strip
          name unless name.empty?
        end
      end

      # Text oder Liste -> Liste nicht-leerer IDs
      def ids(value)
        Array(value).map { |v| v.to_s.strip }.reject(&:empty?)
      end

      def teaser(doc, markdown)
        excerpt = doc.data["excerpt"]
        return excerpt.strip if excerpt.is_a?(String) && !excerpt.strip.empty?

        first = doc.content.to_s.split(/\n\s*\n/).map(&:strip).find do |block|
          !block.empty? && !block.start_with?("#")
        end
        first ? markdown.convert(first) : nil
      end

      def groups(site, data)
        lang = data["lang"].to_s
        ORIGINS.flat_map do |key|
          docs = site.collections[key]&.docs || []
          ids(data[key]).filter_map do |id|
            doc = docs.find do |d|
              d.data["lang"].to_s == lang &&
                (d.data["translation_key"].to_s == id || unescape(d.url).include?(id))
            end
            next unless doc

            { "type" => key, "title" => doc.data["title"].to_s.strip, "url" => doc.url }
          end
        end
      end

      def unescape(url)
        URI.decode_www_form_component(url.to_s)
      rescue ArgumentError
        url.to_s
      end
    end
  end
end
