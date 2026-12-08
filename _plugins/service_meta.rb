# frozen_string_literal: true

# NFDI4Objects – Metadaten der Dienste (Angebote) aufbereiten
# ============================================================
# Ergänzt jedes Dokument der Collection "services" beim Build um Felder in der
# Sprache der Seite, die _includes/dynamic-content.html ("Über diesen Dienst"),
# _includes/sections/services-overview.html (Karten und Filter) und
# _includes/breadcrumb.html nutzen:
#
#   service_categories     [{"id", "name", "icon"}] aus nfdi_categories bzw.
#                          nfdi_category (Text oder Liste)
#   service_types          [{"id", "name"}] aus nfdi_service_types, sonst aus
#                          service_types/service_type
#   service_phases         [{"id", "name", "url"}] aus lifecycle_phases bzw.
#                          lifecycle-phases (Liste oder "planung, erhebung")
#   service_organizations  [{"name", "short", "url"}] aus organization bzw.
#                          institution (ID oder Name aus _data/<lang>/institutions.yml)
#   service_homepage       homepage, wenn es eine URL ist (http(s)://…)
#
# Vokabulare: _data/service_categories.yml; ein Wert darf ID, deutscher oder
# englischer Name oder ein Eintrag aus aliases sein (Regeln:
# _plugins/n4o_vocab.rb). Unbekannte Werte erscheinen unverändert, als ID dient
# dann der Wert selbst.

module Jekyll
  module N4O
    class ServiceMeta < Generator
      safe true
      priority :high

      def generate(site)
        services = site.collections["services"]
        return unless services

        vocab = site.data["service_categories"] || {}

        services.docs.each do |doc|
          data = doc.data
          lang = data["lang"].to_s == "en" ? "en" : "de"

          data["service_categories"] = terms(
            Vocab.list(data["nfdi_categories"], data["nfdi_category"]), vocab["nfdi_categories"], lang
          ) { |e| { "icon" => e["icon"] } }

          types = terms(Vocab.list(data["nfdi_service_types"], data["nfdi_service_type"]), vocab["nfdi_service_types"], lang)
          types = terms(Vocab.list(data["service_types"], data["service_type"]), vocab["service_types"], lang) if types.empty?
          data["service_types"] = types

          data["service_phases"] = terms(
            Vocab.list(data["lifecycle_phases"], data["lifecycle-phases"], split: true), vocab["lifecycle_phases"], lang
          ) { |e| { "url" => e["url_#{lang}"] } }

          institutions = site.data.dig(lang, "institutions") || []
          data["service_organizations"] = Vocab.list(data["organization"], data["institution"]).map do |org|
            inst = Vocab.lookup(org, institutions)
            if inst
              { "name" => inst["name"].to_s, "short" => inst["short"], "url" => inst["url"] }
            else
              { "name" => org, "short" => nil, "url" => nil }
            end
          end

          homepage = data["homepage"].to_s.strip
          data["service_homepage"] = homepage.match?(%r{\Ahttps?://\S+\z}) ? homepage : nil
        end
      end

      private

      # Werte -> [{"id", "name", …}]; der Block ergänzt weitere Felder aus dem
      # Vokabular-Eintrag
      def terms(values, entries, lang)
        values.map do |v|
          entry = Vocab.lookup(v, entries)
          if entry
            term = { "id" => entry["id"].to_s, "name" => entry["name_#{lang}"].to_s }
            term.merge!(yield(entry)) if block_given?
            term
          else
            { "id" => Jekyll::Utils.slugify(v), "name" => v }
          end
        end.uniq { |t| t["id"] }
      end
    end
  end
end
