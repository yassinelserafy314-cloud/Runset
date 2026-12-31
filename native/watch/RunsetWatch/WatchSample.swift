import Foundation

#if targetEnvironment(simulator)
/// Sample sessions for the watch simulator only, so App Store screenshots can be taken there without a paired phone.
/// This file compiles only for the simulator: builds for a real watch (and the App Store) never contain it.
enum WatchSample {
    static func json() -> String {
        let f = Fmt.day
        let d0 = f.string(from: Date())
        let d1 = f.string(from: Date().addingTimeInterval(86400))
        let d2 = f.string(from: Date().addingTimeInterval(2 * 86400))
        return """
        {"v":1,"days":[
         {"date":"\(d0)","rest":false,"items":[
          {"k":"gym","title":"Gym A · Full body","time":"7:30","done":false,"session":"A","exercises":[
           {"id":"gs","name":"Goblet squat","target":"10","unit":"kg","rest":90,"kg":true,"reps":true,"sec":false,"sets":[{"kg":17.5,"reps":10,"done":true},{"kg":17.5,"reps":10,"done":true},{"kg":17.5,"reps":10,"done":false}]},
           {"id":"idp","name":"Incline dumbbell press","target":"10","unit":"kg","rest":90,"kg":true,"reps":true,"sec":false,"sets":[{"kg":17.5,"reps":10,"done":false},{"kg":17.5,"reps":10,"done":false},{"kg":17.5,"reps":10,"done":false}]},
           {"id":"row","name":"One-arm dumbbell row","target":"10 each arm","unit":"kg","rest":60,"kg":true,"reps":true,"sec":false,"sets":[{"kg":20,"reps":10,"done":false},{"kg":20,"reps":10,"done":false},{"kg":20,"reps":10,"done":false}]},
           {"id":"plk","name":"Plank","target":"40 s","unit":"kg","rest":45,"kg":false,"reps":false,"sec":true,"sets":[{"sec":40,"done":false},{"sec":40,"done":false}]}]},
          {"k":"run","title":"Run / walk · 5 × 3:00","time":"18:00","done":false,"phases":[{"l":"Warm-up walk","s":300},{"l":"Run","s":180},{"l":"Walk","s":90},{"l":"Run","s":180},{"l":"Walk","s":90},{"l":"Run","s":180},{"l":"Walk","s":90},{"l":"Run","s":180},{"l":"Walk","s":90},{"l":"Run","s":180}]}]},
         {"date":"\(d1)","rest":false,"items":[{"k":"sport","title":"Tennis","time":"19:00","done":false}]},
         {"date":"\(d2)","rest":true,"items":[]}]}
        """
    }
}
#endif
