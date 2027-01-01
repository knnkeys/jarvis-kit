import QtQuick
import QtQuick.Window

Window {
    id: w; width: 1920; height: 1080; visible: true; color: "#070a10"; title: "Jarvis"
    readonly property color accent: "#e8743b"
    readonly property color ink: "#f1ece4"
    readonly property color faint: "#93a1b3"
    readonly property var s: JSON.parse(bridge.data)
    readonly property var t: JSON.parse(bridge.texts)
    readonly property real k: Math.min(width / 1920, height / 1080)
    property date now: new Date()
    property real loud: s.level
    Behavior on loud { NumberAnimation { duration: 90 } }
    Timer { interval: 1000; running: true; repeat: true; onTriggered: w.now = new Date() }

    Canvas {   // background: painted once per size
        anchors.fill: parent
        onPaint: {
            const g = getContext("2d"), glow = (x, y, r, c) => { const q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, `rgba(${c})`); q.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = q; g.fillRect(0, 0, width, height) }
            g.fillStyle = "#070a10"; g.fillRect(0, 0, width, height)
            glow(width / 2, height * .4, width * .4, "38,58,88,.55"); glow(width, height, width * .45, "232,116,59,.10")
            g.fillStyle = "rgba(160,185,220,.10)"; for (let x = 24; x < width; x += 32) for (let y = 24; y < height; y += 32) g.fillRect(x, y, 1.5, 1.5)
        }
    }

    component Side: Flickable {
        id: f; required property string side
        width: 440; height: 900; contentHeight: col.height; clip: true; boundsBehavior: Flickable.StopAtBounds
        Column {
            id: col; width: parent.width; spacing: 20
            Repeater {
                model: w.s.cards.filter(c => c.side === f.side)
                Rectangle {
                    required property var modelData
                    width: 440; height: body.height + 40; radius: 16; color: "#cc121a27"; border.color: "#269fb8d8"
                    Rectangle { x: 0; y: 20; width: 3; height: 18; color: w.accent }
                    Column {
                        id: body; x: 24; y: 18; width: 392; spacing: 10
                        Text { text: modelData.title; color: w.ink; font.pixelSize: 17; font.weight: Font.Medium; textFormat: Text.PlainText }
                        Repeater {
                            model: modelData.rows
                            Row {
                                required property var modelData
                                spacing: 14
                                Text { visible: !!parent.modelData.label; width: 128; text: parent.modelData.label; color: w.faint; font.pixelSize: 16; elide: Text.ElideRight; textFormat: Text.PlainText }
                                Text { width: parent.modelData.label ? 250 : 392; text: parent.modelData.value; color: w.ink; font.pixelSize: 17; wrapMode: Text.Wrap; maximumLineCount: 3; elide: Text.ElideRight; textFormat: Text.PlainText }
                            }
                        }
                    }
                }
            }
        }
    }

    Item {
        width: 1920; height: 1080; scale: w.k; anchors.centerIn: parent
        Side { side: "left"; x: 48; y: 48 }
        Side { side: "right"; x: 1432; y: 48 }
        Text { visible: !w.s.cards.length; x: 48; y: 48; text: w.t.nowidgets; color: w.faint; font.pixelSize: 17 }

        Canvas {
            id: ring; width: 620; height: 620; x: 650; y: 90; property real p: 0
            Timer { interval: 33; running: w.visible; repeat: true; onTriggered: { ring.p += w.s.mode === "idle" ? .012 : .05; ring.requestPaint() } }
            onPaint: {
                const g = getContext("2d"), P = Math.PI, top = -P / 2, c = w.s.mode === "speaking" ? "232,116,59" : w.s.mode === "idle" ? "104,122,148" : "190,214,245"
                const day = (w.now.getHours() + w.now.getMinutes() / 60) / 24, arc = (r, a, b, n, q) => { g.beginPath(); g.lineWidth = n; g.strokeStyle = q; g.arc(0, 0, r, a, b); g.stroke() }
                g.reset(); g.translate(310, 310); g.lineCap = "round"
                arc(292, 0, 2 * P, 1.5, "rgba(160,185,220,.16)"); arc(292, top, top + day * 2 * P, 3.5, "rgba(232,116,59,.95)")
                for (let i = 0; i < 120; i++) {
                    const a = i / 60 * P, d = Math.abs(Math.sin(a * 3 + p * 1.7) * .5 + Math.sin(a * 7 - p * 2.6) * .32 + Math.sin(a * 13 + p * 3.4) * .18), u = 4 + d * (6 + w.loud * 84)
                    g.beginPath(); g.lineWidth = 3; g.strokeStyle = `rgba(${c},${.35 + d * .5})`; g.moveTo(Math.cos(a) * 172, Math.sin(a) * 172); g.lineTo(Math.cos(a) * (172 + u), Math.sin(a) * (172 + u)); g.stroke()
                }
                arc(156, p * .6, p * .6 + 1.1, 2, `rgba(${c},.8)`); arc(156, p * .6 + P, p * .6 + P + 1.1, 2, `rgba(${c},.8)`)
            }
        }
        Column {
            anchors.horizontalCenter: ring.horizontalCenter; y: 340
            Text { anchors.horizontalCenter: parent.horizontalCenter; text: Qt.formatTime(w.now, "HH:mm"); color: w.ink; font.pixelSize: 76; font.weight: Font.Light }
            Text { anchors.horizontalCenter: parent.horizontalCenter; text: w.now.toLocaleDateString(Qt.locale(bridge.language), "d MMMM dddd"); color: w.faint; font.pixelSize: 19 }
        }
        Column {
            anchors.horizontalCenter: parent.horizontalCenter; y: 730; width: 840; spacing: 14
            Text { width: parent.width; horizontalAlignment: Text.AlignHCenter; text: w.s.heard; color: w.faint; font.pixelSize: 20; wrapMode: Text.Wrap; maximumLineCount: 2; elide: Text.ElideRight; textFormat: Text.PlainText }
            Text { width: parent.width; horizontalAlignment: Text.AlignHCenter; text: w.s.answer; color: w.ink; font.pixelSize: w.s.answer.length > 260 ? 20 : 27; wrapMode: Text.Wrap; maximumLineCount: w.s.answer.length > 260 ? 7 : 4; elide: Text.ElideRight; textFormat: Text.PlainText }
        }
        Text { x: 48; y: 1010; text: (w.s.mode === "idle" ? w.t.talk : w.t.stop) + "      " + w.t.quit; color: w.faint; font.pixelSize: 17 }
        Text { x: 1872 - width; y: 1010; text: w.t[w.s.mode]; color: w.s.mode === "speaking" ? w.accent : w.faint; font.pixelSize: 17 }
        Rectangle {
            width: 700; height: 48; radius: 24; x: 610; y: 996; color: "#cc121a27"; border.color: input.text ? w.accent : "#339fb8d8"
            Text { visible: !input.text; anchors.centerIn: parent; text: w.t.hint; color: "#5d6a7b"; font.pixelSize: 17 }
            TextInput {
                id: input; objectName: "input"; anchors.fill: parent; anchors.leftMargin: 24; anchors.rightMargin: 24; verticalAlignment: TextInput.AlignVCenter; color: w.ink; font.pixelSize: 17; clip: true; focus: true; maximumLength: 4000
                Keys.onPressed: (e) => {
                    if (e.key === Qt.Key_Escape) { Qt.quit(); e.accepted = true }
                    else if (e.key === Qt.Key_Space && !text) { if (!e.isAutoRepeat) bridge.talk(); e.accepted = true }
                }
                onAccepted: if (bridge.send(text)) text = ""
            }
        }
    }
}
