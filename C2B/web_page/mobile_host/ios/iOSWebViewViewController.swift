import UIKit
import WebKit

class iOSWebViewViewController: UIViewController, WKNavigationDelegate {

    var webView: WKWebView!

    override func loadView() {
        let webConfiguration = WKWebViewConfiguration()
        webConfiguration.allowsInlineMediaPlayback = true
        
        webView = WKWebView(frame: .zero, configuration: webConfiguration)
        webView.navigationDelegate = self
        view = webView
    }

    override func viewDidLoad() {
        super.viewDidLoad()

        let portalUrlString = "http://127.0.0.1:5000/consumer"
        if let url = URL(string: portalUrlString) {
            let request = URLRequest(url: url)
            webView.load(request)
        }
    }
}
