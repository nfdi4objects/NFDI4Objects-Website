# frozen_string_literal: true

require "uri"

# NFDI4Objects – Metadaten der Commons-Beiträge aufbereiten
# ==========================================================
# Ergänzt jedes Dokument der Collection "commons" beim Build um Felder, die
# _includes/dynamic-content.html, _includes/sections/commons-dynamic.html und
# _includes/schema-jsonld.html direkt nutzen:
#
#   commons_doi        DOI ohne Präfix, z.B. "10.5281/zenodo.22871824" –
#                      aus doi (Front Matter) oder zenodo_url
#                      (https://zenodo.org/records/<id> bzw. https://doi.org/<doi>)
#   commons_year       Jahr aus dem Titel "… (2025)", sonst aus date
#   commons_title      Titel ohne angehängtes "(Jahr)"
#   commons_authors    Liste der Autor:innen-Namen
#   commons_license    license (Front Matter); sonst "CC BY 4.0", sobald der
#                      Beitrag auf Zenodo liegt (alle Commons-Beiträge werden dort
#                      unter CC BY 4.0 veröffentlicht, s. /community/standards/)
#   commons_citation   Zitiervorschlag (nur mit DOI)
#   commons_teaser     Anreißer als HTML für die Übersicht: excerpt aus dem
#                      Front Matter, sonst der erste Absatz des Textes
#                      (Überschriften wie "### Beschreibung" übersprungen)
#   commons_origins    Herkunft für den Filter der Übersicht: Liste aus
#                      "areas", "ccs", "twgs", "trails" – je nachdem, welche
#                      dieser Felder gefüllt sind (Text oder Liste)
#   commons_groups     die konkreten Task Areas, CCs, TWGs und TRAILs in der
#                      Sprache des Beitrags: Liste von {"type", "title", "url"}
#                      (Zuordnung wie in dynamic-content.html: translation_key
#                      oder ID im Pfad; nicht gefundene IDs fehlen)

module Jekyll
  module N4O
    class CommonsMeta < Generator
      safe true
      priority :high

      YEAR_SUFFIX = /\s*\((\d{4})\)\s*\z/.freeze
      ZENODO_RECORD = %r{zenodo\.org/records?/(\d+)}i.freeze
      DOI_URL = %r{doi\.org/(10\.\S+?)/?\z}i.freeze
      DEFAULT_LICENSE = "CC BY 4.0"
      ORIGINS = %w[areas ccs twgs trails].freeze

      def generate(site)
        commons = site.collections["commons"]
        return unless commons

        markdown = site.find_converter_instance(Jekyll::Converters::Markdown)

        commons.docs.each do |doc|
          data = doc.data
          title = data["title"].to_s.strip
          year = title[YEAR_SUFFIX, 1] || year_of(data["date"])
          doi = doi_of(data)
          authors = Array(data["authors"]).filter_map do |a|
            name = (a.is_a?(Hash) ? a["name"] : a).to_s.strip
            name unless name.empty?
          end
          license = data["license"].to_s.strip
          license = DEFAULT_LICENSE if license.empty? && doi

          data["commons_title"] = title.sub(YEAR_SUFFIX, "")
          data["commons_year"] = year
          data["commons_doi"] = doi
          data["commons_authors"] = authors
          data["commons_license"] = license.empty? ? nil : license
          data["commons_citation"] = citation(authors, year, data["commons_title"], doi) if doi
          data["commons_teaser"] = teaser(doc, markdown)
          data["commons_origins"] = ORIGINS.reject { |key| ids(data[key]).empty? }
          data["commons_groups"] = groups(site, data)
        end
      end

      private

      def doi_of(data)
        explicit = data["doi"].to_s.strip.sub(%r{\Ahttps?://(dx\.)?doi\.org/}i, "")
        return explicit unless explicit.empty?

        url = data["zenodo_url"].to_s.strip
        return nil if url.empty?

        if (m = url.match(DOI_URL))
          m[1]
        elsif (m = url.match(ZENODO_RECORD))
          "10.5281/zenodo.#{m[1]}"
        end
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

      def year_of(value)
        return value.year.to_s if value.respond_to?(:year)

        value.to_s[/\A\d{4}/]
      end

      def citation(authors, year, title, doi)
        parts = []
        parts << authors.join(", ") unless authors.empty?
        parts << "(#{year})" if year
        head = parts.join(" ")
        title = title.end_with?(".", "?", "!") ? title : "#{title}."
        [head.empty? ? nil : "#{head}:", title, "Zenodo.", "https://doi.org/#{doi}"].compact.join(" ")
      end
    end
  end
end
