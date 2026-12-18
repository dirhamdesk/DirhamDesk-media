"""Dirham Desk static carousels (brand table: green #0F4C3A, gold #C9A227, white, mint, DejaVu Sans, 1080x1350)."""
from PIL import Image, ImageDraw, ImageFont
import os, textwrap
MASCOT = Image.open("/home/claude/mrd3d/mr-dirham-3d-thumbs.png").convert("RGBA")

def mascot(im, h, cx, bottom):
    m = MASCOT.resize((int(MASCOT.width * h / MASCOT.height), h), Image.LANCZOS)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.ellipse([cx - m.width * 0.36, bottom - 14, cx + m.width * 0.36, bottom + 14], fill=(0, 0, 0, 70))
    im.paste(sh, (0, 0), sh)
    im.paste(m, (int(cx - m.width / 2), bottom - h), m)


W, H = 1080, 1350
GREEN, GOLD, WHITE, MINT, RULE = (15, 76, 58), (201, 162, 39), (255, 255, 255), (214, 228, 220), (46, 107, 87)
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F = lambda p, s: ImageFont.truetype(p, s)
LEFT = 90
MAXW = W - 2 * LEFT


def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def base():
    im = Image.new("RGB", (W, H), GREEN); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 16], fill=GOLD)
    f = F(B, 34); t = "@dirhamdesk.ae"
    d.text(((W - d.textlength(t, font=f)) / 2, H - 110 - 34), t, font=f, fill=GOLD)
    return im, d


def centered(d, lines, y, font, fill, gap=1.18):
    for ln in lines:
        d.text(((W - d.textlength(ln, font=font)) / 2, y), ln, font=font, fill=fill)
        y += font.size * gap
    return y


def cover(title, sub):
    im, d = base()
    ft, fs = F(B, 88), F(B, 52)
    tl = sum((wrap(d, p, ft, MAXW) for p in title.split("\n")), [])
    sl = wrap(d, sub, fs, MAXW)
    y = 150
    y = centered(d, tl, y, ft, WHITE)
    y = centered(d, sl, y + 36, fs, GOLD, 1.25)
    centered(d, ["Swipe →"], y + 40, F(B, 40), MINT)
    top = int(y + 40 + 70); bottom = H - 190
    mascot(im, min(470, bottom - top), W // 2, bottom)
    return im


def content(title, sections):
    def draw(d, y, real):
        ft, fh, fb = F(B, 80), F(B, 50), F(R, 46)
        for part in title.split("\n"):
            for ln in wrap(d, part, ft, MAXW):
                if real: d.text((LEFT, y), ln, font=ft, fill=WHITE)
                y += 80 * 1.15
        y += 44
        for i, (head, body) in enumerate(sections):
            if i:
                if real: d.line([LEFT, y, W - LEFT, y], fill=RULE, width=2)
                y += 40
            for ln in wrap(d, head, fh, MAXW):
                if real: d.text((LEFT, y), ln, font=fh, fill=GOLD)
                y += 50 * 1.2
            y += 12
            for para in body.split("\n"):
                for ln in wrap(d, para, fb, MAXW):
                    if real: d.text((LEFT, y), ln, font=fb, fill=WHITE)
                    y += 46 * 1.34
            y += 34
        return y
    im, d = base()
    h = draw(d, 0, False) - 34
    top, bottom = 110, H - 200
    assert h <= bottom - top, f"overflow on '{title}': {h}"
    draw(d, top + (bottom - top - h) / 2, True)
    return im


def closing(save_line):
    im, d = base()
    f1, f2, f3 = F(B, 64), F(B, 46), F(R, 34)
    l1 = sum((wrap(d, p, f1, MAXW) for p in save_line.split("\n")), [])
    y = 170
    y = centered(d, l1, y, f1, WHITE, 1.2)
    y = centered(d, ["Follow for 1 UAE", "tax rule a day"], y + 50, f2, GOLD, 1.2)
    y = centered(d, ["General information, not tax advice."], y + 40, f3, MINT)
    top = int(y + 50); bottom = H - 190
    mascot(im, min(460, bottom - top), W // 2, bottom)
    return im


POSTS = {
    "vat-thresholds": [
        ("cover", "Do you need to\nregister for VAT?", "Two numbers decide it"),
        ("content", "Must register:\nAED 375,000", [
            ("MANDATORY", "Your taxable supplies and imports passed AED 375,000 in the last 12 months, or will in the next 30 days."),
            ("DEADLINE", "Apply on EmaraTax within 30 days of crossing it.")]),
        ("content", "May register:\nAED 187,500", [
            ("VOLUNTARY", "Taxable supplies, imports or taxable expenses above AED 187,500 in the last 12 months, or expected in the next 30 days."),
            ("WHY BOTHER?", "Once registered, you can recover VAT on your business costs.")]),
        ("content", "Late? It costs\nAED 10,000", [
            ("THE PENALTY", "Missing the 30-day window is a fixed AED 10,000 fine."),
            ("AND THE VAT", "You can still owe VAT on sales made since you crossed the threshold.")]),
        ("content", "How to stay safe", [
            ("TRACK IT MONTHLY", "Add up the last 12 months every month, not just at year end."),
            ("WATCH BIG CONTRACTS", "One large deal can push the next 30 days over AED 375,000.")]),
        ("closing", "Save this before\nyour next big invoice"),
    ],
    "vat-zero-vs-exempt": [
        ("cover", "0% VAT and\n'exempt' are\nnot the same", "One lets you reclaim VAT. One doesn't."),
        ("content", "Standard rate: 5%", [
            ("MOST SUPPLIES", "Most goods and services in the UAE carry 5% VAT."),
            ("YOU CAN RECLAIM", "VAT on your business costs is recoverable.")]),
        ("content", "Zero-rated: 0%", [
            ("EXAMPLES", "Exports outside the GCC, international transport, certain education and healthcare, the first supply of a new residential building, investment-grade gold, silver and platinum."),
            ("THE UPSIDE", "No VAT on the sale, but you can still reclaim VAT on related costs.")]),
        ("content", "Exempt:\nno VAT at all", [
            ("EXAMPLES", "Residential rent and resale after the first supply, bare land, local passenger transport, certain financial services."),
            ("THE CATCH", "You usually can't reclaim VAT on related costs. It becomes a cost.")]),
        ("content", "Why it matters", [
            ("SAME INVOICE, DIFFERENT RESULT", "Both show no VAT to the customer, but only zero-rating keeps your input VAT."),
            ("COUNTS TOWARD AED 375K?", "Zero-rated supplies count toward the registration threshold. Exempt supplies don't.")]),
        ("closing", "Save this and check\nyour own invoices"),
    ],
    "calendar-2027": [
        ("cover", "Your 2027 UAE\ntax calendar", "Every key date in one place"),
        ("content", "1 January 2027", [
            ("CASH PAYMENTS AND VAT", "Input VAT can't be recovered on cash payments above AED 100,000 per supply or AED 1M in 12 months."),
            ("E-INVOICING: LARGE BUSINESSES", "Go-live for businesses with revenue of AED 50M or more.")]),
        ("content", "31 March 2027", [
            ("E-INVOICING: UNDER AED 50M", "Appoint your accredited service provider (ASP)."),
            ("FREELANCERS OVER AED 1M", "Individuals whose 2026 business turnover passed AED 1M register for Corporate Tax.")]),
        ("content", "1 July 2027", [
            ("E-INVOICING GO-LIVE", "Businesses under AED 50M start issuing e-invoices through their ASP."),
            ("GET READY", "Customer TRNs, legal names and invoice data need to be clean before this date.")]),
        ("content", "30 September 2027", [
            ("CORPORATE TAX RETURN", "File and pay for the year ending 31 December 2026."),
            ("SMALL BUSINESS RELIEF", "Revenue up to AED 3M? Elect it in this return if you qualify.")]),
        ("closing", "Save this calendar\nfor 2027"),
    ],
    "ct-deadline": [
        ("cover", "When is your\nCorporate Tax\nreturn due?", "9 months after your year ends"),
        ("content", "The 9-month rule", [
            ("FILE AND PAY", "The return and the tax are both due within 9 months of the end of your tax period."),
            ("EVEN AT 0%", "No tax to pay? You still have to file.")]),
        ("content", "Find your date", [
            ("YEAR ENDS 31 DEC 2026", "Due 30 September 2027"),
            ("YEAR ENDS 31 MAR 2027", "Due 31 December 2027"),
            ("YEAR ENDS 30 JUN 2027", "Due 31 March 2028")]),
        ("content", "Late filing costs", [
            ("FIRST 12 MONTHS", "AED 500 for each month, or part of a month, it's late."),
            ("AFTER THAT", "AED 1,000 per month, plus 14% a year on any tax paid late.")]),
        ("content", "Before you file", [
            ("SMALL BUSINESS RELIEF", "Revenue up to AED 3M? It's elected in the return, not automatic."),
            ("START EARLY", "Close your books 2 to 3 months before the deadline.")]),
        ("closing", "Save this and set\nyour reminder now"),
    ],
    "records-7-years": [
        ("cover", "Throwing away\nold invoices?", "Keep Corporate Tax records for 7 years"),
        ("content", "How long to\nkeep them", [
            ("CORPORATE TAX", "7 years after the end of the tax period they relate to."),
            ("VAT", "At least 5 years after the end of the tax period. Keeping everything for 7 is the simple, safe rule.")]),
        ("content", "What to keep", [
            ("THE BASICS", "Sales and purchase invoices, receipts, bank statements, contracts, payroll, ledgers and financial statements."),
            ("THE WORKINGS", "How you calculated your VAT and Corporate Tax figures.")]),
        ("content", "No records?\nAED 10,000", [
            ("FIRST TIME", "AED 10,000 per violation for not keeping required records."),
            ("AGAIN WITHIN 24 MONTHS", "AED 20,000.")]),
        ("content", "Make it easy", [
            ("GO DIGITAL", "Scan paper receipts and store them by month and year."),
            ("ONE PLACE", "Keep records in Arabic or English, ready to share if the FTA asks.")]),
        ("closing", "Save this before\nyou clear out\nthe office"),
    ],
    "mainland-vs-freezone": [
        ("cover", "Mainland or\nfree zone:\nwho pays 9%?", "Corporate Tax, side by side"),
        ("content", "Mainland company", [
            ("THE RATE", "0% on taxable income up to AED 375,000. 9% on income above that."),
            ("SMALL?", "Revenue up to AED 3M may qualify for Small Business Relief.")]),
        ("content", "Free zone company", [
            ("QUALIFYING FREE ZONE PERSON", "0% on qualifying income, 9% on income that doesn't qualify."),
            ("CONDITIONS", "Real substance in the free zone, the right kind of income and customers, and audited financial statements.")]),
        ("content", "What both must do", [
            ("REGISTER", "Every company registers for Corporate Tax, even at 0%."),
            ("FILE", "Every company files a return within 9 months of its year end.")]),
        ("content", "Which one fits you?", [
            ("IT DEPENDS ON", "Who your customers are and what your income is, not just the licence price."),
            ("CHECK BEFORE YOU SET UP", "The cheapest licence can cost more in tax later.")]),
        ("closing", "Save this before\nyou pick a licence"),
    ],
}

if __name__ == "__main__":
    out = "/home/claude/carousels"
    for slug, slides in POSTS.items():
        os.makedirs(f"{out}/{slug}", exist_ok=True)
        for i, s in enumerate(slides, 1):
            im = cover(s[1], s[2]) if s[0] == "cover" else content(s[1], s[2]) if s[0] == "content" else closing(s[1])
            im.save(f"{out}/{slug}/slide-{i}.jpg", quality=92)
    print("ok")
