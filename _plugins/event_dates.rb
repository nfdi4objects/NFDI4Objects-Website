# frozen_string_literal: true

# NFDI4Objects – Event-Daten aufbereiten
# =======================================
# Ergänzt jedes Dokument der Collection "events" beim Build um Felder, die die
# Templates direkt nutzen können (z.B. _includes/sections/events-overview.html):
#
#   event_start        Date – event_date, sonst date (Veröffentlichung)
#   event_end          Date – event_end_date, sonst event_start
#   event_status       "ongoing"  – mehrtägig, hat schon begonnen, läuft noch
#                      "today"    – findet heute statt
#                      "upcoming" – liegt in der Zukunft
#                      "past"     – ist vorbei
#   event_types        Liste der Typ-IDs (event_type darf Liste oder Text sein)
#   event_types_known  nur die Typen aus _data/event_categories.yml
#   event_untyped      true, wenn kein bekannter Typ gesetzt ist
#
# "Heute" ist das Build-Datum (Zeitzone aus TZ, in der GitHub Action
# Europe/Berlin). Der tägliche Build hält den Status aktuell.

require "date"

module Jekyll
  module N4O
    class EventDates < Generator
      safe true
      priority :high

      def generate(site)
        events = site.collections["events"]
        return unless events

        today = Date.today
        known = Array(site.data.dig("event_categories", "event_types")).map { |t| t["id"].to_s }

        events.docs.each do |doc|
          data = doc.data
          start = to_date(data["event_date"]) || to_date(data["date"])
          finish = to_date(data["event_end_date"]) || start
          finish = start if start && finish && finish < start

          data["event_start"] = start
          data["event_end"] = finish
          data["event_status"] = status(start, finish, today)

          types = Array(data["event_type"]).map { |t| t.to_s.strip }.reject(&:empty?)
          data["event_types"] = types
          data["event_types_known"] = types & known
          data["event_untyped"] = data["event_types_known"].empty?

          unless start
            Jekyll.logger.warn "N4O Events:", "#{doc.relative_path} hat weder event_date noch date"
          end
        end
      end

      private

      def to_date(value)
        case value
        when Date then value.to_date
        when Time then value.to_date
        when String
          value.strip.empty? ? nil : Date.parse(value)
        end
      rescue ArgumentError
        nil
      end

      def status(start, finish, today)
        return "past" unless start

        if finish < today
          "past"
        elsif start > today
          "upcoming"
        elsif start == today && finish == today
          "today"
        else
          "ongoing"
        end
      end
    end
  end
end
