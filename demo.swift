// Fabricated two-page input for an offline smoke test.
import AppKit
import CoreGraphics
import CoreText

var frame = CGRect(x: 0, y: 0, width: 595, height: 842)
let url = URL(fileURLWithPath: "work/demo.pdf")
precondition(!FileManager.default.fileExists(atPath: url.path))
let pdf = CGContext(url as CFURL, mediaBox: &frame, nil)!
for page in [["A classroom experiment", "Children draw a square.", "The lesson continues on page two."],
             ["They use four turns.", "Each turn is 90 degrees.", "The end."]] {
    pdf.beginPDFPage(nil)
    for (i, line) in page.enumerated() {
        let data = NSAttributedString(string: line, attributes: [.font: NSFont.systemFont(ofSize: 24)])
        pdf.textPosition = CGPoint(x: 50, y: 760 - 55 * i)
        CTLineDraw(CTLineCreateWithAttributedString(data), pdf)
    }
    pdf.endPDFPage()
}
pdf.closePDF()
