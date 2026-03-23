import SwiftUI
import WebKit

struct RootView: View {
    private let bridge = PartyDeckWebAppBridge()

    var body: some View {
        PartyDeckWebView(bridge: bridge)
            .ignoresSafeArea()
    }
}

final class PartyDeckWebAppBridge {
    let contentStore = PartyDeckContentStore()
    lazy var schemeHandler = PartyDeckURLSchemeHandler(contentStore: contentStore)
    let startURL = URL(string: "\(PartyDeckURLSchemeHandler.scheme)://app/index.html")!
}

struct PartyDeckWebView: UIViewRepresentable {
    let bridge: PartyDeckWebAppBridge

    func makeUIView(context: Context) -> WKWebView {
        let configuration = WKWebViewConfiguration()
        configuration.defaultWebpagePreferences.allowsContentJavaScript = true
        configuration.setURLSchemeHandler(bridge.schemeHandler, forURLScheme: PartyDeckURLSchemeHandler.scheme)

        let webView = WKWebView(frame: .zero, configuration: configuration)
        webView.isOpaque = false
        webView.backgroundColor = .black
        webView.scrollView.backgroundColor = .black
        webView.scrollView.contentInsetAdjustmentBehavior = .never
        webView.scrollView.bounces = false
        webView.load(URLRequest(url: bridge.startURL))
        return webView
    }

    func updateUIView(_ uiView: WKWebView, context: Context) {}
}
