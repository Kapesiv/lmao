import Foundation
import WebKit

final class PartyDeckURLSchemeHandler: NSObject, WKURLSchemeHandler {
    static let scheme = "partydeck"

    private let contentStore: PartyDeckContentStore

    init(contentStore: PartyDeckContentStore) {
        self.contentStore = contentStore
        super.init()
    }

    func webView(_ webView: WKWebView, start urlSchemeTask: any WKURLSchemeTask) {
        guard let url = urlSchemeTask.request.url else {
            urlSchemeTask.didFailWithError(NSError(domain: NSURLErrorDomain, code: NSURLErrorBadURL))
            return
        }

        do {
            let response = try route(request: urlSchemeTask.request, url: url)
            let urlResponse = try httpResponse(
                url: url,
                mimeType: response.mimeType,
                encoding: response.encoding,
                expectedContentLength: response.data.count
            )
            urlSchemeTask.didReceive(urlResponse)
            urlSchemeTask.didReceive(response.data)
            urlSchemeTask.didFinish()
        } catch {
            urlSchemeTask.didFailWithError(error)
        }
    }

    func webView(_ webView: WKWebView, stop urlSchemeTask: any WKURLSchemeTask) {}

    private func route(request: URLRequest, url: URL) throws -> (data: Data, mimeType: String, encoding: String?) {
        let components = URLComponents(url: url, resolvingAgainstBaseURL: false)
        let path = url.path.isEmpty ? "/" : url.path
        let method = request.httpMethod?.uppercased() ?? "GET"

        switch (method, path) {
        case ("GET", "/"), ("GET", "/index.html"):
            return try staticResource(path: "index.html", mimeType: "text/html")
        case ("GET", "/styles.css"):
            return try staticResource(path: "styles.css", mimeType: "text/css")
        case ("GET", "/app.js"):
            return try staticResource(path: "app.js", mimeType: "text/javascript")
        case ("GET", "/app-icon.png"):
            return try binaryResource(named: "partydeck_app_icon", extension: "png", mimeType: "image/png")
        case ("GET", "/manifest.webmanifest"):
            let locale = components?.queryItems?.first(where: { $0.name == "lang" })?.value
            return (contentStore.manifest(locale: locale), "application/manifest+json", "utf-8")
        case ("GET", "/api/bootstrap"):
            let locale = components?.queryItems?.first(where: { $0.name == "lang" })?.value
            return (contentStore.bootstrap(locale: locale), "application/json", "utf-8")
        case ("GET", "/api/cards"):
            let locale = components?.queryItems?.first(where: { $0.name == "lang" })?.value
            let count = components?.queryItems?.first(where: { $0.name == "count" })?.value
            return (contentStore.cards(locale: locale, requestedCount: count), "application/json", "utf-8")
        case ("POST", "/api/session"):
            return (contentStore.session(body: requestBody(from: request)), "application/json", "utf-8")
        default:
            throw NSError(domain: NSURLErrorDomain, code: NSURLErrorFileDoesNotExist)
        }
    }

    private func staticResource(path: String, mimeType: String) throws -> (data: Data, mimeType: String, encoding: String?) {
        guard let root = Bundle.main.resourceURL?.appendingPathComponent("static"),
              let data = try? Data(contentsOf: root.appendingPathComponent(path)) else {
            throw NSError(domain: NSURLErrorDomain, code: NSURLErrorFileDoesNotExist)
        }
        return (data, mimeType, "utf-8")
    }

    private func binaryResource(named name: String, extension ext: String, mimeType: String) throws -> (data: Data, mimeType: String, encoding: String?) {
        guard let url = Bundle.main.url(forResource: name, withExtension: ext),
              let data = try? Data(contentsOf: url) else {
            throw NSError(domain: NSURLErrorDomain, code: NSURLErrorFileDoesNotExist)
        }
        return (data, mimeType, nil)
    }

    private func requestBody(from request: URLRequest) -> Data {
        if let body = request.httpBody {
            return body
        }

        guard let stream = request.httpBodyStream else {
            return Data()
        }

        stream.open()
        defer { stream.close() }

        var data = Data()
        let bufferSize = 1024
        var buffer = [UInt8](repeating: 0, count: bufferSize)

        while stream.hasBytesAvailable {
            let read = stream.read(&buffer, maxLength: bufferSize)
            if read <= 0 {
                break
            }
            data.append(buffer, count: read)
        }

        return data
    }

    private func httpResponse(url: URL, mimeType: String, encoding: String?, expectedContentLength: Int) throws -> HTTPURLResponse {
        var headers = [
            "Content-Type": mimeType,
            "Content-Length": String(expectedContentLength),
            "Cache-Control": "no-store",
        ]

        if let encoding {
            headers["Content-Type"] = "\(mimeType); charset=\(encoding)"
        }

        guard let response = HTTPURLResponse(url: url, statusCode: 200, httpVersion: "HTTP/1.1", headerFields: headers) else {
            throw NSError(domain: NSURLErrorDomain, code: NSURLErrorCannotParseResponse)
        }

        return response
    }
}
