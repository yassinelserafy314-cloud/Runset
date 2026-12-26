import UIKit
import Capacitor

/// Capacitor's web view controller, with Runset's own native plugin registered.
/// Main.storyboard uses this class instead of CAPBridgeViewController.
class MainViewController: CAPBridgeViewController {
    override open func capacitorDidLoad() {
        bridge?.registerPluginInstance(RunsetNativePlugin())
    }
}
