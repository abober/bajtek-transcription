// Local page extraction. Coordinates use a top-left origin in the rendered page.
import Foundation
import CoreGraphics
import CryptoKit
import Vision
import ImageIO

enum InputError: Error { case arguments, document, rendering, stalePage, language }
struct Block: Codable {
    let order: Int, text: String, confidence: Float, box: [Double]
}
struct Page: Codable {
    let issue: String, sha256: String, page: Int, pages: Int, rotation: Int
    let width: Int, height: Int, revision: Int, schema: Int, blocks: [Block]
}
let args = CommandLine.arguments
guard args.count == 4 else { throw InputError.arguments }
let url = URL(fileURLWithPath: args[1]), issue = args[2]
let root = URL(fileURLWithPath: args[3]).appendingPathComponent(issue)
guard issue.range(of: #"^[a-zA-Z0-9][a-zA-Z0-9_-]*$"#, options: .regularExpression) != nil,
      let pdf = CGPDFDocument(url as CFURL), pdf.numberOfPages > 0 else { throw InputError.document }
let digest = SHA256.hash(data: try Data(contentsOf: url, options: .mappedIfSafe))
    .map { String(format: "%02x", $0) }.joined()
try FileManager.default.createDirectory(at: root, withIntermediateDirectories: true)
let encoder = JSONEncoder()
encoder.outputFormatting = [.sortedKeys, .withoutEscapingSlashes]
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.recognitionLanguages = ["pl-PL", "en-US"]
request.usesLanguageCorrection = true
guard try request.supportedRecognitionLanguages().contains(where: { $0.hasPrefix("pl") }) else { throw InputError.language }
for number in 1...pdf.numberOfPages {
    try autoreleasepool {
        let target = root.appendingPathComponent(String(format: "%03d.json", number))
        if FileManager.default.fileExists(atPath: target.path) {
            let old = try JSONDecoder().decode(Page.self, from: Data(contentsOf: target))
            guard old.sha256 == digest, old.issue == issue, old.page == number,
                  old.pages == pdf.numberOfPages, old.schema == 2, old.revision == request.revision
            else { throw InputError.stalePage }
            return
        }
        guard let page = pdf.page(at: number) else { throw InputError.document }
        let bounds = page.getBoxRect(.mediaBox)
        let scale = 2500 / max(bounds.width, bounds.height)
        let turn = 0
        guard page.rotationAngle == 0 else { throw InputError.rendering }
        let w = Int(bounds.width * scale)
        let h = Int(bounds.height * scale)
        let frame = CGRect(x: 0, y: 0, width: w, height: h)
        guard let canvas = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8,
              bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(),
              bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else { throw InputError.rendering }
        canvas.setFillColor(gray: 1, alpha: 1)
        canvas.fill(frame)
        canvas.scaleBy(x: scale, y: scale)
        canvas.translateBy(x: -bounds.minX, y: -bounds.minY)
        canvas.drawPDFPage(page)
        guard let bitmap = canvas.makeImage() else { throw InputError.rendering }
        let preview = root.appendingPathComponent(String(format: "%03d.jpg", number))
        guard let output = CGImageDestinationCreateWithURL(preview as CFURL, "public.jpeg" as CFString, 1, nil)
        else { throw InputError.rendering }
        CGImageDestinationAddImage(output, bitmap, nil)
        guard CGImageDestinationFinalize(output) else { throw InputError.rendering }
        try VNImageRequestHandler(cgImage: bitmap, options: [:]).perform([request])
        var blocks = [Block]()
        for item in request.results ?? [] {
            guard let best = item.topCandidates(1).first else { continue }
            let b = item.boundingBox
            let coords = [b.minX, 1-b.maxY, b.maxX, 1-b.minY].map { (Double($0)*100000).rounded()/100000 }
            blocks.append(Block(order: blocks.count+1, text: best.string, confidence: best.confidence, box: coords))
        }
        let result = Page(issue: issue, sha256: digest, page: number, pages: pdf.numberOfPages,
                          rotation: turn, width: w, height: h, revision: request.revision,
                          schema: 2, blocks: blocks)
        try encoder.encode(result).write(to: target, options: .atomic)
        print(issue, number, blocks.count)
        fflush(stdout)
    }
}
