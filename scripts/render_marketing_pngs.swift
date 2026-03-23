import AppKit

let fileManager = FileManager.default
let root = URL(fileURLWithPath: fileManager.currentDirectoryPath)
let iconDir = root.appendingPathComponent("assets/icon", isDirectory: true)
let screenshotsDir = root.appendingPathComponent("assets/screenshots", isDirectory: true)

try fileManager.createDirectory(at: iconDir, withIntermediateDirectories: true)
try fileManager.createDirectory(at: screenshotsDir, withIntermediateDirectories: true)

func color(_ hex: UInt32, alpha: CGFloat = 1.0) -> NSColor {
    let red = CGFloat((hex >> 16) & 0xFF) / 255.0
    let green = CGFloat((hex >> 8) & 0xFF) / 255.0
    let blue = CGFloat(hex & 0xFF) / 255.0
    return NSColor(calibratedRed: red, green: green, blue: blue, alpha: alpha)
}

func roundedRect(_ rect: NSRect, radius: CGFloat) -> NSBezierPath {
    NSBezierPath(roundedRect: rect, xRadius: radius, yRadius: radius)
}

func savePNG(size: NSSize, to url: URL, draw: () -> Void) throws {
    let image = NSImage(size: size)
    image.lockFocusFlipped(true)
    draw()
    image.unlockFocus()

    guard
        let tiff = image.tiffRepresentation,
        let rep = NSBitmapImageRep(data: tiff),
        let png = rep.representation(using: .png, properties: [:])
    else {
        throw NSError(domain: "render", code: 1, userInfo: [NSLocalizedDescriptionKey: "Failed to render PNG"])
    }

    try png.write(to: url)
}

func drawBackground(in rect: NSRect) {
    let gradient = NSGradient(colors: [
        color(0x181320),
        color(0x0F0F0F),
        color(0x070707)
    ])!
    gradient.draw(in: rect, angle: 90)

    let topGlow = NSBezierPath(ovalIn: NSRect(x: rect.width * 0.05, y: -120, width: rect.width * 0.9, height: rect.width * 0.9))
    color(0xA970FF, alpha: 0.24).setFill()
    topGlow.fill()

    let lowerGlow = NSBezierPath(ovalIn: NSRect(x: rect.width * 0.58, y: rect.height * 0.67, width: rect.width * 0.34, height: rect.width * 0.34))
    color(0x7C3AED, alpha: 0.18).setFill()
    lowerGlow.fill()
}

func drawText(_ text: String, rect: NSRect, fontSize: CGFloat, weight: NSFont.Weight = .regular, color: NSColor = color(0xF8F3FF), alignment: NSTextAlignment = .left, lineHeight: CGFloat = 1.0) {
    let paragraph = NSMutableParagraphStyle()
    paragraph.alignment = alignment
    paragraph.lineBreakMode = .byWordWrapping
    paragraph.minimumLineHeight = fontSize * lineHeight
    paragraph.maximumLineHeight = fontSize * lineHeight

    let attributes: [NSAttributedString.Key: Any] = [
        .font: NSFont.systemFont(ofSize: fontSize, weight: weight),
        .foregroundColor: color,
        .paragraphStyle: paragraph
    ]
    NSString(string: text).draw(with: rect, options: [.usesLineFragmentOrigin, .usesFontLeading], attributes: attributes)
}

func drawCard(x: CGFloat, y: CGFloat, width: CGFloat, height: CGFloat, text: String, tag: String, secondaryText: String? = nil) {
    let shadow = NSShadow()
    shadow.shadowColor = color(0xA970FF, alpha: 0.28)
    shadow.shadowBlurRadius = 36
    shadow.shadowOffset = .zero
    shadow.set()

    color(0xFFFFFF, alpha: 0.10).setFill()
    color(0xE8D8FF, alpha: 0.24).setStroke()
    let outer = roundedRect(NSRect(x: x, y: y, width: width, height: height), radius: 72)
    outer.lineWidth = 6
    outer.fill()
    outer.stroke()

    NSGraphicsContext.current?.saveGraphicsState()
    NSShadow().set()
    color(0x120D1E, alpha: 0.42).setFill()
    color(0xF5E8FF, alpha: 0.18).setStroke()
    let inner = roundedRect(NSRect(x: x + 42, y: y + 42, width: width - 84, height: height - 84), radius: 56)
    inner.lineWidth = 3
    inner.fill()
    inner.stroke()
    NSGraphicsContext.current?.restoreGraphicsState()

    drawText(tag, rect: NSRect(x: x + 120, y: y + 130, width: width - 180, height: 40), fontSize: 32, weight: .bold, color: color(0xD9BFFF))
    drawText(text, rect: NSRect(x: x + 120, y: y + 255, width: width - 180, height: 360), fontSize: 66, weight: .bold, color: color(0xF8F3FF), lineHeight: 1.12)

    if let secondaryText {
        drawText(secondaryText, rect: NSRect(x: x + 120, y: y + height - 240, width: width - 180, height: 120), fontSize: 34, weight: .medium, color: color(0xC7BEDD), lineHeight: 1.18)
    }
}

func drawChip(x: CGFloat, y: CGFloat, text: String) {
    let width = CGFloat(120 + text.count * 14)
    color(0x8B5CF6, alpha: 0.18).setFill()
    color(0xE7D6FF, alpha: 0.28).setStroke()
    let chip = roundedRect(NSRect(x: x, y: y, width: width, height: 72), radius: 36)
    chip.lineWidth = 2
    chip.fill()
    chip.stroke()
    drawText(text, rect: NSRect(x: x + 28, y: y + 18, width: width - 56, height: 36), fontSize: 30, weight: .semibold, color: color(0xF2E8FF))
}

struct ScreenshotSpec {
    let file: String
    let title: String
    let subtitle: String
    let cardText: String
    let cardSecondary: String?
    let cardTag: String
    let chips: [String]
    let showStack: Bool
    let priceBadge: String?
}

let shots: [ScreenshotSpec] = [
    ScreenshotSpec(
        file: "screenshot_01_hook_fi.png",
        title: "Muuta mikä tahansa ilta bileiksi",
        subtitle: "Nopea alku. Yksi pyyhkäisy riittää.",
        cardText: "Haasta kaveri tai aloita kierros.",
        cardSecondary: nil,
        cardTag: "KORTTI",
        chips: [],
        showStack: false,
        priceBadge: nil
    ),
    ScreenshotSpec(
        file: "screenshot_02_swipe_fi.png",
        title: "Pyyhkäise kortteja. Aloita kaaos.",
        subtitle: "Nopeat kierrokset pitävät energian ylhäällä.",
        cardText: "Vedä kortti pois ja jatka suoraan seuraavaan.",
        cardSecondary: nil,
        cardTag: "KORTTI",
        chips: [],
        showStack: true,
        priceBadge: nil
    ),
    ScreenshotSpec(
        file: "screenshot_03_no_ads_fi.png",
        title: "Ei mainoksia. Ei häiriöitä.",
        subtitle: "Premium-kokemus ilman turhaa sotkua.",
        cardText: "Yksi kortti. Yksi tehtävä. Täysi fokus peliin.",
        cardSecondary: nil,
        cardTag: "KORTTI",
        chips: [],
        showStack: false,
        priceBadge: nil
    ),
    ScreenshotSpec(
        file: "screenshot_04_variety_fi.png",
        title: "Satoja uniikkeja haasteita",
        subtitle: "Vaihtelua joka iltaan ja joka porukalle.",
        cardText: "Valitse, äänestä, reagoi ja nosta panoksia.",
        cardSecondary: nil,
        cardTag: "KORTTI",
        chips: ["Warmup", "Chaos", "Vote", "Elite"],
        showStack: true,
        priceBadge: nil
    ),
    ScreenshotSpec(
        file: "screenshot_05_friends_fi.png",
        title: "Täydellinen ystäville ja peli-iltoihin",
        subtitle: "Helppo avata. Helppo pelata. Helppo nauraa.",
        cardText: "Paras kierros alkaa yleensä yhdestä liian itsevarmasta kortista.",
        cardSecondary: nil,
        cardTag: "KORTTI",
        chips: ["Ystävät", "Peli-ilta", "Nopea"],
        showStack: false,
        priceBadge: nil
    ),
    ScreenshotSpec(
        file: "screenshot_06_premium_fi.png",
        title: "Yksi hinta. Koko kokemus.",
        subtitle: "Maksa kerran. Pelaa ilman rajoja.",
        cardText: "Ei mainoksia. Ei tilauksia. Ei paywallia kesken illan.",
        cardSecondary: nil,
        cardTag: "KORTTI",
        chips: [],
        showStack: false,
        priceBadge: "4,99 € kertamaksu"
    ),
    ScreenshotSpec(
        file: "screenshot_01_hook_en.png",
        title: "Turn any night into a party",
        subtitle: "Fast start. One swipe is enough.",
        cardText: "Challenge a friend or kick off the round.",
        cardSecondary: nil,
        cardTag: "CARD",
        chips: [],
        showStack: false,
        priceBadge: nil
    ),
    ScreenshotSpec(
        file: "screenshot_02_swipe_en.png",
        title: "Swipe cards. Start chaos.",
        subtitle: "Fast rounds keep the energy up.",
        cardText: "Throw the card away and move straight to the next one.",
        cardSecondary: nil,
        cardTag: "CARD",
        chips: [],
        showStack: true,
        priceBadge: nil
    ),
    ScreenshotSpec(
        file: "screenshot_03_no_ads_en.png",
        title: "No ads. No distractions.",
        subtitle: "Premium feel without any clutter.",
        cardText: "One card. One challenge. Full focus on the game.",
        cardSecondary: nil,
        cardTag: "CARD",
        chips: [],
        showStack: false,
        priceBadge: nil
    ),
    ScreenshotSpec(
        file: "screenshot_04_variety_en.png",
        title: "Hundreds of unique challenges",
        subtitle: "Fresh variety for every night and every group.",
        cardText: "Choose, vote, react, and raise the stakes.",
        cardSecondary: nil,
        cardTag: "CARD",
        chips: ["Warmup", "Chaos", "Vote", "Elite"],
        showStack: true,
        priceBadge: nil
    ),
    ScreenshotSpec(
        file: "screenshot_05_friends_en.png",
        title: "Perfect for friends and game nights",
        subtitle: "Easy to open. Easy to play. Easy to laugh.",
        cardText: "The best round usually starts with one overconfident card.",
        cardSecondary: nil,
        cardTag: "CARD",
        chips: ["Friends", "Game Night", "Fast"],
        showStack: false,
        priceBadge: nil
    ),
    ScreenshotSpec(
        file: "screenshot_06_premium_en.png",
        title: "One price. Full experience.",
        subtitle: "Pay once. Play without limits.",
        cardText: "No ads. No subscriptions. No paywall in the middle of the night.",
        cardSecondary: nil,
        cardTag: "CARD",
        chips: [],
        showStack: false,
        priceBadge: "EUR 4.99 one-time"
    )
]

try savePNG(size: NSSize(width: 1024, height: 1024), to: iconDir.appendingPathComponent("partydeck_app_icon.png")) {
    let rect = NSRect(x: 0, y: 0, width: 1024, height: 1024)
    drawBackground(in: rect)

    let glow = NSShadow()
    glow.shadowColor = color(0xA970FF, alpha: 0.36)
    glow.shadowBlurRadius = 48
    glow.shadowOffset = .zero
    glow.set()

    color(0xFFFFFF, alpha: 0.11).setFill()
    color(0xE8D8FF, alpha: 0.30).setStroke()
    let outer = roundedRect(NSRect(x: 286, y: 186, width: 452, height: 652), radius: 80)
    outer.lineWidth = 8
    outer.fill()
    outer.stroke()

    NSGraphicsContext.current?.saveGraphicsState()
    NSShadow().set()
    color(0x120D1E, alpha: 0.44).setFill()
    let inner = roundedRect(NSRect(x: 326, y: 226, width: 372, height: 572), radius: 60)
    inner.fill()
    NSGraphicsContext.current?.restoreGraphicsState()

    color(0xB983FF, alpha: 0.94).setFill()
    let cup = NSBezierPath()
    cup.move(to: NSPoint(x: 512, y: 342))
    cup.curve(to: NSPoint(x: 458, y: 396), controlPoint1: NSPoint(x: 482, y: 342), controlPoint2: NSPoint(x: 458, y: 366))
    cup.curve(to: NSPoint(x: 476, y: 438), controlPoint1: NSPoint(x: 458, y: 412), controlPoint2: NSPoint(x: 465, y: 428))
    cup.curve(to: NSPoint(x: 442, y: 488), controlPoint1: NSPoint(x: 455, y: 448), controlPoint2: NSPoint(x: 442, y: 468))
    cup.line(to: NSPoint(x: 582, y: 488))
    cup.curve(to: NSPoint(x: 548, y: 438), controlPoint1: NSPoint(x: 582, y: 468), controlPoint2: NSPoint(x: 569, y: 448))
    cup.curve(to: NSPoint(x: 566, y: 396), controlPoint1: NSPoint(x: 559, y: 428), controlPoint2: NSPoint(x: 566, y: 412))
    cup.curve(to: NSPoint(x: 512, y: 342), controlPoint1: NSPoint(x: 566, y: 366), controlPoint2: NSPoint(x: 542, y: 342))
    cup.close()
    cup.fill()

    roundedRect(NSRect(x: 492, y: 488, width: 40, height: 116), radius: 20).fill()
    roundedRect(NSRect(x: 452, y: 598, width: 120, height: 28), radius: 14).fill()

    color(0xECDDFF, alpha: 0.84).setStroke()
    let wave = NSBezierPath()
    wave.lineWidth = 12
    wave.lineCapStyle = .round
    wave.move(to: NSPoint(x: 426, y: 684))
    wave.curve(to: NSPoint(x: 598, y: 684), controlPoint1: NSPoint(x: 476, y: 660), controlPoint2: NSPoint(x: 548, y: 660))
    wave.stroke()
}

for shot in shots {
    try savePNG(size: NSSize(width: 1290, height: 2796), to: screenshotsDir.appendingPathComponent(shot.file)) {
        let rect = NSRect(x: 0, y: 0, width: 1290, height: 2796)
        drawBackground(in: rect)

        drawText("PARTYDECK", rect: NSRect(x: 120, y: 88, width: 500, height: 46), fontSize: 34, weight: .bold, color: color(0xCFAEFF))
        drawText(shot.title, rect: NSRect(x: 120, y: 222, width: 1050, height: 360), fontSize: 104, weight: .bold, color: color(0xF8F3FF), lineHeight: 1.02)
        drawText(shot.subtitle, rect: NSRect(x: 120, y: 640, width: 980, height: 120), fontSize: 44, weight: .medium, color: color(0xC7BEDD), lineHeight: 1.15)

        if shot.showStack {
            color(0xFFFFFF, alpha: 0.05).setFill()
            color(0xE8D8FF, alpha: 0.18).setStroke()
            let left = roundedRect(NSRect(x: 340, y: 1040, width: 620, height: 960), radius: 64)
            let right = roundedRect(NSRect(x: 420, y: 1000, width: 620, height: 960), radius: 64)

            let t1 = AffineTransform(translationByX: 650, byY: 1520)
            let r1 = AffineTransform(rotationByDegrees: -8)
            let t2 = AffineTransform(translationByX: -650, byY: -1520)
            left.transform(using: t1)
            left.transform(using: r1)
            left.transform(using: t2)
            left.lineWidth = 3
            left.fill()
            left.stroke()

            let t3 = AffineTransform(translationByX: 730, byY: 1480)
            let r2 = AffineTransform(rotationByDegrees: 7)
            let t4 = AffineTransform(translationByX: -730, byY: -1480)
            right.transform(using: t3)
            right.transform(using: r2)
            right.transform(using: t4)
            right.lineWidth = 3
            right.fill()
            right.stroke()
        }

        drawCard(
            x: 300,
            y: 960,
            width: 690,
            height: 1080,
            text: shot.cardText,
            tag: shot.cardTag,
            secondaryText: shot.cardSecondary
        )

        var chipX: CGFloat = 120
        for chip in shot.chips {
            drawChip(x: chipX, y: 2160, text: chip)
            chipX += CGFloat(150 + chip.count * 14)
        }

        if let price = shot.priceBadge {
            color(0x8B5CF6, alpha: 0.20).setFill()
            color(0xE9D9FF, alpha: 0.28).setStroke()
            let badge = roundedRect(NSRect(x: 120, y: 2160, width: 470, height: 112), radius: 56)
            badge.lineWidth = 2
            badge.fill()
            badge.stroke()
            drawText(price, rect: NSRect(x: 170, y: 2193, width: 360, height: 48), fontSize: 52, weight: .bold, color: color(0xF8F3FF))
        }
    }
}

print("Rendered marketing PNG assets.")
