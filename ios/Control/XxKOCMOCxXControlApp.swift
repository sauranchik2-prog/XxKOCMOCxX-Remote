import SwiftUI
import WebKit

@main
struct XxKOCMOCxXControlApp: App {
    var body: some Scene {
        WindowGroup { HostView(path: "/remote") }
    }
}

struct HostView: View {
    let path: String
    @State private var address = "http://"
    @State private var openedURL: URL?

    var body: some View {
        NavigationView {
            VStack(spacing: 12) {
                Text("XxKOCMOCxX Control").font(.title2).bold()
                TextField("Адрес Windows-хоста", text: $address)
                    .textFieldStyle(RoundedBorderTextFieldStyle())
                    .keyboardType(.URL)
                    .autocapitalization(.none)
                    .disableAutocorrection(true)
                Button("Подключиться") {
                    let raw = address.trimmingCharacters(in: .whitespacesAndNewlines)
                    guard let base = URL(string: raw), ["http", "https"].contains(base.scheme?.lowercased() ?? "") else { return }
                    openedURL = base.appendingPathComponent(path == "/" ? "" : path)
                }
                .buttonStyle(DefaultButtonStyle())
                if let url = openedURL {
                    WebHost(url: url).frame(maxWidth: .infinity, maxHeight: .infinity)
                } else {
                    Text("Введите адрес Windows-хоста, затем PIN. Управление доступно только после разрешения на самом хосте.")
                        .foregroundColor(.secondary)
                        .multilineTextAlignment(.center)
                        .padding()
                    Spacer()
                }
            }
            .padding()
            .navigationBarHidden(true)
        }
        .navigationViewStyle(StackNavigationViewStyle())
    }
}

struct WebHost: UIViewRepresentable {
    let url: URL
    func makeUIView(context: Context) -> WKWebView {
        let view = WKWebView(frame: .zero)
        view.scrollView.contentInsetAdjustmentBehavior = .never
        view.load(URLRequest(url: url))
        return view
    }
    func updateUIView(_ uiView: WKWebView, context: Context) {
        if uiView.url != url { uiView.load(URLRequest(url: url)) }
    }
}
