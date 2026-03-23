import Foundation

struct DemoCard: Codable {
    let id: String
    let category: String
    let prompt: String
}

struct SessionCard: Codable {
    let id: String
    let category: String
    let prompt: String
    let target_mode: String
}

struct SessionMeta: Codable {
    let total_cards: Int
    let categories: [String]
    let optional_sip: Bool
}

struct SessionResponse: Codable {
    let session_id: String
    let players: [String]
    let deck: [SessionCard]
    let meta: SessionMeta
}

struct CardsResponse: Codable {
    let locale: String
    let cards: [SessionCard]
}

struct SessionRequest: Codable {
    let lang: String?
    let players: [String]?
    let categories: [String]?
    let optional_sip: Bool?
    let card_count: Int?
}

final class PartyDeckContentStore {
    static let categoryOrder = [
        "warmup",
        "spotlight",
        "vote",
        "duo",
        "chaos",
        "group",
        "elite",
        "choice",
        "speed",
        "story",
    ]

    static let targetModes = [
        "warmup": "single",
        "spotlight": "single",
        "vote": "group",
        "duo": "single",
        "chaos": "group",
        "group": "group",
        "elite": "single",
        "choice": "single",
        "speed": "single",
        "story": "single",
    ]

    private let bootstrapData: [String: Data]
    private let cardsByLocale: [String: [DemoCard]]
    private let jsonEncoder: JSONEncoder
    private let jsonDecoder: JSONDecoder

    init(bundle: Bundle = .main) {
        jsonEncoder = JSONEncoder()
        jsonDecoder = JSONDecoder()
        jsonEncoder.outputFormatting = []

        bootstrapData = [
            "fi": Self.loadRequiredData(named: "bootstrap-fi", extension: "json", bundle: bundle),
            "en": Self.loadRequiredData(named: "bootstrap-en", extension: "json", bundle: bundle),
        ]

        let cardsData = Self.loadRequiredData(named: "demo_cards", extension: "json", subdirectory: "data", bundle: bundle)
        cardsByLocale = (try? jsonDecoder.decode([String: [DemoCard]].self, from: cardsData)) ?? [:]
    }

    func bootstrap(locale rawLocale: String?) -> Data {
        bootstrapData[normalizedLocale(rawLocale)] ?? bootstrapData["fi"] ?? Data()
    }

    func cards(locale rawLocale: String?, requestedCount: String?) -> Data {
        let locale = normalizedLocale(rawLocale)
        let count = clamp(Int(requestedCount ?? "") ?? 12, min: 1, max: 24)
        let deck = sessionDeck(locale: locale, categories: Self.categoryOrder, optionalSip: true, desiredCount: count)
        let payload = CardsResponse(locale: locale, cards: deck)
        return (try? jsonEncoder.encode(payload)) ?? Data()
    }

    func session(body: Data?) -> Data {
        let request = (try? jsonDecoder.decode(SessionRequest.self, from: body ?? Data())) ?? SessionRequest(lang: nil, players: nil, categories: nil, optional_sip: nil, card_count: nil)
        let locale = normalizedLocale(request.lang)
        let players = normalizePlayers(request.players ?? [], locale: locale)
        let categories = normalizeCategories(request.categories ?? [])
        let optionalSip = request.optional_sip ?? true
        let requestedCount = clamp(request.card_count ?? 12, min: 10, max: 18)
        let deck = sessionDeck(locale: locale, categories: categories, optionalSip: optionalSip, desiredCount: requestedCount)

        let payload = SessionResponse(
            session_id: UUID().uuidString.lowercased(),
            players: players,
            deck: deck,
            meta: SessionMeta(total_cards: deck.count, categories: categories, optional_sip: optionalSip)
        )
        return (try? jsonEncoder.encode(payload)) ?? Data()
    }

    func manifest(locale rawLocale: String?) -> Data {
        let locale = normalizedLocale(rawLocale)
        let name = locale == "en" ? "PartyDeck Demo" : "PartyDeck Demo"
        let payload: [String: Any] = [
            "name": name,
            "short_name": "PartyDeck",
            "display": "standalone",
            "background_color": "#09080c",
            "theme_color": "#181320",
            "start_url": "/?lang=\(locale)",
            "icons": [
                [
                    "src": "/app-icon.png",
                    "sizes": "1024x1024",
                    "type": "image/png",
                ],
            ],
        ]
        return (try? JSONSerialization.data(withJSONObject: payload, options: [])) ?? Data()
    }

    private func normalizedLocale(_ raw: String?) -> String {
        raw == "en" ? "en" : "fi"
    }

    private func normalizePlayers(_ players: [String], locale: String) -> [String] {
        let fallbackBase = locale == "en" ? "Player" : "Pelaaja"
        var cleaned = players.compactMap { raw -> String? in
            let collapsed = raw
                .split(whereSeparator: \.isWhitespace)
                .joined(separator: " ")
                .trimmingCharacters(in: .whitespacesAndNewlines)
            guard !collapsed.isEmpty else { return nil }
            return String(collapsed.prefix(18))
        }

        while cleaned.count < 2 {
            cleaned.append("\(fallbackBase) \(cleaned.count + 1)")
        }

        return Array(cleaned.prefix(6))
    }

    private func normalizeCategories(_ categories: [String]) -> [String] {
        let filtered = categories.filter { Self.categoryOrder.contains($0) }
        return filtered.isEmpty ? Array(Self.categoryOrder.prefix(4)) : filtered
    }

    private func sanitizePrompt(_ prompt: String, locale: String, optionalSip: Bool) -> String {
        guard !optionalSip else {
            return prompt
        }

        let replacements: [String: String]
        if locale == "en" {
            replacements = [
                " or an optional sip.": ".",
                ", mini challenge, or an optional sip.": ", mini challenge, or a skip.",
                "optional sip": "skip",
            ]
        } else {
            replacements = [
                " tai vapaaehtoinen huikka.": ".",
                ", minihaaste tai vapaaehtoinen huikka.": ", minihaaste tai ohitus.",
                "vapaaehtoinen huikka": "ohitus",
            ]
        }

        return replacements.reduce(prompt) { partial, pair in
            partial.replacingOccurrences(of: pair.key, with: pair.value)
        }
    }

    private func sessionDeck(locale: String, categories: [String], optionalSip: Bool, desiredCount: Int) -> [SessionCard] {
        let cards = cardsByLocale[locale] ?? []

        var primary = cards
            .filter { categories.contains($0.category) }
            .map { card in
                SessionCard(
                    id: card.id,
                    category: card.category,
                    prompt: sanitizePrompt(card.prompt, locale: locale, optionalSip: optionalSip),
                    target_mode: Self.targetModes[card.category] ?? "single"
                )
            }

        var fallback = cards
            .filter { !categories.contains($0.category) }
            .map { card in
                SessionCard(
                    id: card.id,
                    category: card.category,
                    prompt: sanitizePrompt(card.prompt, locale: locale, optionalSip: optionalSip),
                    target_mode: Self.targetModes[card.category] ?? "single"
                )
            }

        primary.shuffle()
        fallback.shuffle()

        if primary.count < desiredCount {
            primary.append(contentsOf: fallback.prefix(desiredCount - primary.count))
        }

        return Array(primary.prefix(desiredCount))
    }

    private func clamp(_ value: Int, min minimum: Int, max maximum: Int) -> Int {
        Swift.max(minimum, Swift.min(maximum, value))
    }

    private static func loadRequiredData(named name: String, extension ext: String, subdirectory: String? = nil, bundle: Bundle) -> Data {
        guard let url = bundle.url(forResource: name, withExtension: ext, subdirectory: subdirectory),
              let data = try? Data(contentsOf: url) else {
            fatalError("Missing resource \(name).\(ext)")
        }
        return data
    }
}
