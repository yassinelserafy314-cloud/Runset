import Foundation
#if canImport(ActivityKit)
import ActivityKit

/// The workout timer shown as a Live Activity. The same definition is compiled into the app and the widget
/// extension (RunsetWidgets/RunsetTimerAttributes.swift); keep the two copies identical.
@available(iOS 16.1, *)
public struct RunsetTimerAttributes: ActivityAttributes {
    public struct ContentState: Codable, Hashable {
        public var label: String      // "Rest · Goblet squat", "Piece 2 of 4 · 22 strokes/min"
        public var startedAt: Date    // start of the current phase
        public var endsAt: Date       // end of the current phase
        public var next: String       // "Next: Walk 1:30", or ""
        public var step: String       // "2/9", or ""
    }
    public var title: String          // session name, e.g. "Gym A · Full body"
}
#endif
