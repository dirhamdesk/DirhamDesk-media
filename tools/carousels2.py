import os, sys
sys.path.insert(0, "/home/claude/carousels")
from make import cover, content, closing
POSTS = {
    "salary-tax": [
        ("cover", "Is your salary\ntaxed in the UAE?", "Short answer: no. One catch."),
        ("content", "Your salary", [
            ("NO PERSONAL INCOME TAX", "There's no federal or emirate income tax on salary, allowances or bonuses."),
            ("EVEN A BIG ONE", "A salary over AED 1M is still not taxed.")]),
        ("content", "Your side business", [
            ("THE AED 1M RULE", "Run a business in your own name with turnover over AED 1M in a calendar year? It falls under Corporate Tax."),
            ("THEN", "Register, file and pay 9% on taxable income above AED 375,000.")]),
        ("content", "What doesn't count", [
            ("LEFT OUT OF THE AED 1M", "Wages, personal investment income and personal real estate income (where no licence is needed)."),
            ("WHAT DOES COUNT", "Freelance, consulting and trading income from all your business activities, added together.")]),
        ("content", "Keep an eye on it", [
            ("TRACK MONTHLY", "Add up your business turnover through the year, not in December."),
            ("PASSED AED 1M?", "Register for Corporate Tax by 31 March of the next year.")]),
        ("closing", "Save this and send it\nto a freelancer friend"),
    ],
    "tax-invoice": [
        ("cover", "Is your invoice\na valid tax invoice?", "What the FTA expects to see"),
        ("content", "The must-haves", [
            ("AT THE TOP", "The words 'Tax Invoice', your name, address and TRN, a unique invoice number and the date."),
            ("FOR YOUR CUSTOMER", "Their name and address, and their TRN if they're VAT registered.")]),
        ("content", "The numbers", [
            ("PER LINE", "Description, quantity, unit price, VAT rate and VAT amount."),
            ("IN AED", "The VAT charged must be shown in dirhams, even on a foreign currency invoice.")]),
        ("content", "Simplified invoice", [
            ("ALLOWED WHEN", "Your customer isn't VAT registered, or they are and the supply is AED 10,000 or less."),
            ("STILL SHOWS", "'Tax Invoice', your name, address, TRN, date, description, total and VAT.")]),
        ("content", "Timing", [
            ("14 DAYS", "Issue the tax invoice within 14 days of the date of supply."),
            ("FROM 2027", "E-invoicing changes how many B2B invoices are sent. Check your go-live date.")]),
        ("closing", "Save this and check\nyour invoice template"),
    ],
    "ct-non-deductible": [
        ("cover", "Not every expense\ncuts your\nCorporate Tax", "What gets added back"),
        ("content", "Never deductible", [
            ("FINES AND PENALTIES", "Traffic, municipality, licensing and FTA fines."),
            ("ALSO OUT", "Bribes, dividends, Corporate Tax itself, recoverable VAT, and donations to non-approved entities.")]),
        ("content", "Half deductible", [
            ("CLIENT ENTERTAINMENT", "Meals, hospitality and events for customers, suppliers or shareholders: only 50% counts."),
            ("STAFF EVENTS", "Entertainment for your own employees is usually fully deductible.")]),
        ("content", "Interest has a cap", [
            ("THE LIMIT", "Net interest is deductible up to 30% of tax EBITDA, or AED 12M if that's higher."),
            ("NOT LOST", "Anything above the cap carries forward for up to 10 tax periods.")]),
        ("content", "Why it matters", [
            ("ADDED BACK", "Every non-deductible AED 1,000 above the AED 375K band costs AED 90 in tax."),
            ("TAG IT EARLY", "Code fines and client entertainment separately in your books.")]),
        ("closing", "Save this before\nyou book your\nnext client dinner"),
    ],
    "blocked-input-vat": [
        ("cover", "VAT you can't\nclaim back", "Three costs the FTA blocks"),
        ("content", "1. Client entertainment", [
            ("BLOCKED", "Meals, hotels and events for customers, suppliers, shareholders or officials."),
            ("NOT BLOCKED", "Hotel stays for your staff on a business trip.")]),
        ("content", "2. Cars with personal use", [
            ("BLOCKED", "VAT on buying, leasing or renting a car that's available for anyone's personal use."),
            ("NOT BLOCKED", "Genuinely commercial vehicles, like delivery vans and taxis.")]),
        ("content", "3. Free staff perks", [
            ("BLOCKED", "Goods and services given free to employees for their personal benefit."),
            ("NOT BLOCKED", "Benefits you must provide under UAE labour law, such as health insurance.")]),
        ("content", "Stay safe", [
            ("KEEP IT SEPARATE", "Code entertainment, car and staff costs on their own lines."),
            ("DON'T CLAIM IT", "Wrongly reclaimed VAT can mean penalties when it's picked up.")]),
        ("closing", "Save this before\nyour next VAT return"),
    ],
    "tax-losses": [
        ("cover", "Made a loss\nlast year?", "It can lower your Corporate Tax later"),
        ("content", "Carry it forward", [
            ("NO TIME LIMIT", "Tax losses can be carried forward indefinitely."),
            ("THE CAP", "Each year, losses can offset up to 75% of that year's taxable income.")]),
        ("content", "An example", [
            ("TAXABLE INCOME", "AED 1,200,000 this year, AED 2,000,000 of losses brought forward."),
            ("THE RESULT", "Offset AED 900,000 (75%). AED 300,000 stays taxable. The rest rolls on.")]),
        ("content", "Watch ownership", [
            ("THE 50% RULE", "The same owners must keep at least 50% from the loss year to the year you use it."),
            ("IF NOT", "Losses can still be used if the business carries on the same or a similar activity.")]),
        ("content", "Don't lose them", [
            ("FILE EVERY YEAR", "A loss only counts if it's reported in your Corporate Tax return."),
            ("NOT ALL LOSSES", "Losses from before you became a taxable person can't be carried forward.")]),
        ("closing", "Save this and send it\nto a founder friend"),
    ],
    "reverse-charge": [
        ("cover", "Paying for\nsoftware from\nabroad?", "Your VAT return may need it"),
        ("content", "What it is", [
            ("REVERSE CHARGE", "When a foreign supplier sells you services, you account for the 5% VAT yourself."),
            ("WHO", "VAT-registered UAE businesses buying services for their business.")]),
        ("content", "Common examples", [
            ("EVERYDAY TOOLS", "Cloud software, online ads, hosting, design apps and overseas consultants."),
            ("IF THEY CHARGE UAE VAT", "A supplier registered in the UAE already adds VAT, so no reverse charge.")]),
        ("content", "How it works", [
            ("BOTH SIDES", "Report the VAT as output tax and claim it as input tax in the same return."),
            ("USUALLY NET ZERO", "If the cost is for taxable business activities, the two cancel out.")]),
        ("content", "Why it matters", [
            ("MISSING IT", "Leaving it off can still mean an incorrect return and penalties."),
            ("KEEP RECORDS", "Save the foreign invoices and note the reverse charge on each one.")]),
        ("closing", "Save this before\nyour next VAT return"),
    ],
    "trc": [
        ("cover", "What is a Tax\nResidency\nCertificate?", "And who actually needs one"),
        ("content", "What it does", [
            ("PROOF", "An official FTA document confirming you're a UAE tax resident."),
            ("WHY", "Helps you use the UAE's tax treaties so you're not taxed twice abroad.")]),
        ("content", "Who qualifies", [
            ("183 DAYS", "You were in the UAE 183 days or more in a 12-month period."),
            ("OR 90 DAYS", "90 days or more, plus extra ties to the UAE, such as residence and a home or job here.")]),
        ("content", "How to get it", [
            ("ONLINE", "Apply on EmaraTax under Other Services. AED 50 to submit, plus a review fee."),
            ("TIMING", "Usually issued within about 5 business days of a complete application.")]),
        ("content", "Good to know", [
            ("VALID 1 YEAR", "It covers a set 12-month period and isn't renewed automatically."),
            ("COMPANIES TOO", "UAE companies can apply as well, with their own supporting documents.")]),
        ("closing", "Save this and send it\nto someone who\nworks abroad"),
    ],
    "vat-return": [
        ("cover", "When is your\nVAT return due?", "28 days. No grace period."),
        ("content", "The deadline", [
            ("FILE AND PAY", "Within 28 days after your tax period ends."),
            ("EXAMPLE", "Quarter ends 31 March? File and pay by 28 April.")]),
        ("content", "Even with no sales", [
            ("NIL RETURN", "A registered business files a return every period, even with nothing to report."),
            ("SAME FINE", "A late nil return costs the same as any other late return.")]),
        ("content", "Late costs", [
            ("LATE FILING", "AED 1,000 the first time. AED 2,000 if repeated within 24 months."),
            ("LATE PAYMENT", "A separate charge of 14% a year on VAT paid late.")]),
        ("content", "Make it easy", [
            ("RECONCILE MONTHLY", "Match sales, purchases and bank each month."),
            ("SET A DATE", "Aim to file by the 20th, not the 28th.")]),
        ("closing", "Save this and set\nyour reminders"),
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
