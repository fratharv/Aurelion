import SwiftUI

enum Theme {
    static let paper = Color(red: 0.965, green: 0.980, blue: 0.996)   // blue-white
    static let mist  = Color(red: 0.898, green: 0.941, blue: 0.988)   // pale blue
    static let navy  = Color(red: 0.043, green: 0.122, blue: 0.227)
    static let blue  = Color(red: 0.122, green: 0.306, blue: 0.475)
    static let steel = Color(red: 0.420, green: 0.525, blue: 0.627)
    static let slate = Color(red: 0.369, green: 0.400, blue: 0.447)

    static let sky   = Color(red: 0.549, green: 0.761, blue: 0.980)

    static let display = Font.system(size: 34, weight: .regular, design: .serif)
    static let heading = Font.system(size: 17, weight: .semibold)
    static let figure  = Font.system(size: 40, weight: .light).monospacedDigit()
    static let formula = Font.system(size: 14, design: .monospaced)
}
