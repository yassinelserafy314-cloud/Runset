import WidgetKit
import SwiftUI

@main
struct RunsetWidgetsBundle: WidgetBundle {
    var body: some Widget {
        RunsetTodayWidget()
        RunsetLiveActivity()
    }
}
