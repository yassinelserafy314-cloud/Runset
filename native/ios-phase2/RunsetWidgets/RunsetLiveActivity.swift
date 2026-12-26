import ActivityKit
import WidgetKit
import SwiftUI

/// The workout timer on the Lock Screen and in the Dynamic Island.
/// The countdown runs on its own (Text(timerInterval:)), so it stays right while the phone is locked.
struct RunsetLiveActivity: Widget {
    var body: some WidgetConfiguration {
        ActivityConfiguration(for: RunsetTimerAttributes.self) { ctx in
            LockView(title: ctx.attributes.title, s: ctx.state)
                .activityBackgroundTint(Color.black.opacity(0.82))
                .activitySystemActionForegroundColor(lime)
        } dynamicIsland: { ctx in
            DynamicIsland {
                DynamicIslandExpandedRegion(.leading) {
                    Label { Text(ctx.state.label).font(.caption.weight(.semibold)).lineLimit(2) } icon: { Image(systemName: "timer").foregroundStyle(lime) }
                }
                DynamicIslandExpandedRegion(.trailing) {
                    Text(timerInterval: ctx.state.startedAt...max(ctx.state.endsAt, ctx.state.startedAt), countsDown: true)
                        .font(.title2.weight(.heavy)).monospacedDigit().multilineTextAlignment(.trailing).frame(width: 84)
                }
                DynamicIslandExpandedRegion(.bottom) {
                    VStack(alignment: .leading, spacing: 6) {
                        ProgressView(timerInterval: ctx.state.startedAt...max(ctx.state.endsAt, ctx.state.startedAt), countsDown: false) { EmptyView() } currentValueLabel: { EmptyView() }
                            .tint(lime)
                        if !ctx.state.next.isEmpty { Text(ctx.state.next).font(.caption).foregroundStyle(.secondary).lineLimit(1) }
                    }
                }
            } compactLeading: {
                Image(systemName: "timer").foregroundStyle(lime)
            } compactTrailing: {
                Text(timerInterval: ctx.state.startedAt...max(ctx.state.endsAt, ctx.state.startedAt), countsDown: true)
                    .monospacedDigit().font(.caption.weight(.bold)).frame(width: 44)
            } minimal: {
                Image(systemName: "timer").foregroundStyle(lime)
            }
            .keylineTint(lime)
        }
    }
}

private struct LockView: View {
    let title: String
    let s: RunsetTimerAttributes.ContentState
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack(alignment: .firstTextBaseline) {
                VStack(alignment: .leading, spacing: 2) {
                    Text(title.uppercased()).font(.caption2.weight(.heavy)).foregroundStyle(lime)
                    Text(s.label).font(.headline).foregroundStyle(.white).lineLimit(2)
                }
                Spacer()
                Text(timerInterval: s.startedAt...max(s.endsAt, s.startedAt), countsDown: true)
                    .font(.system(size: 40, weight: .heavy, design: .rounded)).monospacedDigit().foregroundStyle(.white)
                    .multilineTextAlignment(.trailing).frame(minWidth: 110, alignment: .trailing)
            }
            ProgressView(timerInterval: s.startedAt...max(s.endsAt, s.startedAt), countsDown: false) { EmptyView() } currentValueLabel: { EmptyView() }
                .tint(lime)
            HStack {
                if !s.next.isEmpty { Text(s.next).font(.caption).foregroundStyle(.white.opacity(0.7)).lineLimit(1) }
                Spacer()
                if !s.step.isEmpty { Text(s.step).font(.caption.weight(.semibold)).foregroundStyle(.white.opacity(0.7)) }
            }
        }
        .padding(16)
    }
}
