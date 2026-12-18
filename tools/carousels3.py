import os, sys
sys.path.insert(0, "/home/claude/carousels")
from make import cover, content, closing
POSTS = {
 "vat-deposits": [
  ("cover", "Took a deposit?\nVAT may be\ndue already", "Payment can come before delivery"),
  ("content", "The date of supply", [
   ("EARLIEST OF THESE", "Delivery or completion, the tax invoice date, or the date you receive payment."),
   ("SO", "A deposit received today can create VAT due in this return, not when the job ends.")]),
  ("content", "Part payments", [
   ("PART PAYMENT", "VAT is due on the amount received. The rest follows when it's invoiced or paid."),
   ("EXAMPLE", "AED 21,000 advance on a AED 105,000 job: account for VAT on the AED 21,000 now.")]),
  ("content", "Refundable deposits", [
   ("USUALLY DIFFERENT", "A fully refundable security deposit generally isn't consideration until it's applied to a supply."),
   ("CHECK THE CONTRACT", "How the deposit is worded decides the treatment.")]),
  ("content", "Stay safe", [
   ("INVOICE IT", "Issue a tax invoice for the advance within 14 days."),
   ("RIGHT PERIOD", "Report the VAT in the return for the period you received the money.")]),
  ("closing", "Save this before\nyou take your\nnext advance"),
 ],
 "participation-exemption": [
  ("cover", "Dividends and\nshare gains:\ntaxed or not?", "The participation exemption"),
  ("content", "From UAE companies", [
   ("DIVIDENDS", "Dividends from UAE resident companies are exempt from Corporate Tax."),
   ("NO EXTRA TESTS", "The holding conditions below are for foreign shareholdings.")]),
  ("content", "From foreign shares", [
   ("5% OR AED 4M", "Own at least 5%, or an acquisition cost of AED 4 million or more."),
   ("12 MONTHS", "Hold it, or intend to hold it, for at least 12 months.")]),
  ("content", "The tax test", [
   ("9% OR MORE", "The company you hold must be taxed at a rate of at least 9%."),
   ("THEN EXEMPT", "Dividends and gains on selling those shares can be exempt.")]),
  ("content", "Watch out", [
   ("SELL TOO EARLY", "Miss the 12 months and exempt income can come back into tax."),
   ("LOW-TAX COUNTRIES", "A subsidiary in a 0% country usually fails the test.")]),
  ("closing", "Save this and send it\nto an investor friend"),
 ],
 "vat-deregistration": [
  ("cover", "Closing down or\nsales dropped?", "You may have to deregister for VAT"),
  ("content", "When you must", [
   ("STOPPED TRADING", "You no longer make taxable supplies."),
   ("BELOW AED 187,500", "Taxable supplies in the last 12 months are under AED 187,500 and won't pass it in the next 30 days.")]),
  ("content", "When you may", [
   ("AED 187,500 TO 375,000", "Below the mandatory threshold but above the voluntary one: deregistering is optional."),
   ("REGISTERED VOLUNTARILY?", "You generally need 12 months of registration first.")]),
  ("content", "The deadline", [
   ("20 BUSINESS DAYS", "Apply on EmaraTax within 20 business days of the event."),
   ("LATE?", "AED 1,000, then AED 1,000 each month, up to AED 10,000.")]),
  ("content", "To finish it", [
   ("FINAL RETURN", "File your last VAT return and pay everything due."),
   ("KEEP RECORDS", "Hold onto your VAT records for at least 5 years.")]),
  ("closing", "Save this and send it\nto someone closing\na business"),
 ],
 "audited-accounts": [
  ("cover", "Need audited\naccounts?", "Who must have them for Corporate Tax"),
  ("content", "Over AED 50M", [
   ("MUST AUDIT", "A taxable person with revenue over AED 50 million in the tax period."),
   ("WHY", "The FTA can ask for audited financial statements to back up your return.")]),
  ("content", "Free zone (QFZP)", [
   ("ANY SIZE", "A Qualifying Free Zone Person needs audited accounts whatever its revenue."),
   ("NO AUDIT?", "Without them, the 0% free zone rate isn't available.")]),
  ("content", "Tax groups", [
   ("ALSO AUDITED", "Tax groups prepare audited special purpose aggregated financial statements."),
   ("FROM 2025", "This applies to tax periods starting on or after 1 January 2025.")]),
  ("content", "Everyone else", [
   ("NOT REQUIRED", "Below AED 50M and not a QFZP? An audit isn't mandatory for Corporate Tax."),
   ("STILL NEEDED", "You still keep financial statements that support your return.")]),
  ("closing", "Save this before\nyour year end"),
 ],
 "related-party": [
  ("cover", "Paying yourself\nor a sister\ncompany?", "Market value rules apply"),
  ("content", "Arm's length", [
   ("THE RULE", "Deals with related parties must be priced like deals with strangers."),
   ("IF NOT", "The FTA can adjust your taxable income.")]),
  ("content", "Who's related?", [
   ("RELATED PARTIES", "Companies with 50% or more common ownership or control, and close family."),
   ("CONNECTED PERSONS", "Owners, directors and officers of the business, and their related parties.")]),
  ("content", "Disclosure form", [
   ("RELATED PARTIES", "Disclose when related-party deals total more than AED 40 million."),
   ("CONNECTED PERSONS", "Disclose payments over AED 500,000 to any one connected person.")]),
  ("content", "Owner's salary", [
   ("MARKET VALUE", "What you pay owners and directors must match what the role is worth."),
   ("KEEP PROOF", "Board approvals, contracts and benchmarks support your number.")]),
  ("closing", "Save this before\nyou set your\nown salary"),
 ],
 "exports-zero": [
  ("cover", "Exporting goods?\n0% VAT needs\nproof", "The 90-day rule"),
  ("content", "When it's 0%", [
   ("OUTSIDE THE GCC", "Goods leave the GCC VAT states, or enter customs suspension."),
   ("WITHIN 90 DAYS", "That has to happen within 90 days of the date of supply.")]),
  ("content", "The proof", [
   ("OFFICIAL", "Customs exit or clearance documents."),
   ("COMMERCIAL", "Airway bill, bill of lading or consignment note.")]),
  ("content", "Customer ships it?", [
   ("INDIRECT EXPORT", "Your overseas customer must give you the export evidence."),
   ("NO CHANGES", "The goods can't be used or altered before they leave.")]),
  ("content", "Miss it", [
   ("NO PROOF IN TIME", "The sale can become a normal 5% supply."),
   ("FILE IT", "Keep the evidence with each invoice, ready for an FTA check.")]),
  ("closing", "Save this and send it\nto an exporter"),
 ],
 "excise-tax": [
  ("cover", "Selling drinks,\nvapes or tobacco?", "UAE excise tax in 2026"),
  ("content", "100% excise", [
   ("TOBACCO", "Tobacco products, e-cigarettes, vapes and their liquids."),
   ("ENERGY DRINKS", "Energy drinks stay at 100%, whatever their sugar content.")]),
  ("content", "Sweetened drinks", [
   ("8g+ SUGAR PER 100ml", "AED 1.09 per litre."),
   ("5g TO UNDER 8g", "AED 0.79 per litre.")]),
  ("content", "Zero excise", [
   ("UNDER 5g PER 100ml", "Low-sugar drinks: AED 0."),
   ("ARTIFICIAL ONLY", "Drinks with only artificial sweeteners: AED 0.")]),
  ("content", "What changed", [
   ("NO MORE FLAT 50%", "Since 1 January 2026, sweetened drinks are taxed by sugar content."),
   ("PROVE IT", "Producers need approved sugar certificates, or face the top rate.")]),
  ("closing", "Save this and send it\nto a shop owner"),
 ],
 "bad-debt-relief": [
  ("cover", "Customer never\npaid you?", "You may get the VAT back"),
  ("content", "The problem", [
   ("YOU ALREADY PAID", "You paid VAT to the FTA when you invoiced."),
   ("BUT NO CASH", "The customer never paid, so you're out of pocket twice.")]),
  ("content", "Bad debt relief", [
   ("WHAT IT DOES", "Lets you reduce your output VAT for the amount written off."),
   ("IN YOUR RETURN", "Claim it as an adjustment once the conditions are met.")]),
  ("content", "The 4 conditions", [
   ("1 AND 2", "VAT was charged and paid, and the debt is written off in your accounts."),
   ("3 AND 4", "More than 6 months since the supply, and you've told the customer in writing.")]),
  ("content", "Keep proof", [
   ("CHASE FIRST", "Show you tried to collect during those 6 months."),
   ("WRITE-OFF, NOT PROVISION", "A doubtful-debt provision alone isn't enough.")]),
  ("closing", "Save this and check\nyour old invoices"),
 ],
 "property-vat": [
  ("cover", "VAT on property\nin the UAE", "Residential, commercial or land?"),
  ("content", "Commercial", [
   ("5% VAT", "Selling or renting offices, shops and warehouses."),
   ("HOTELS TOO", "Hotels and serviced accommodation are 5%.")]),
  ("content", "Residential", [
   ("0% FIRST TIME", "First sale or lease within 3 years of completion."),
   ("EXEMPT AFTER", "Later sales and ordinary home rents are exempt.")]),
  ("content", "Land", [
   ("BARE LAND", "Exempt, with no buildings or works on it."),
   ("DEVELOPED LAND", "Land with works on it is generally 5%.")]),
  ("content", "Services around it", [
   ("5% VAT", "Brokerage, property management and consultancy."),
   ("LANDLORDS", "Commercial rent counts toward the AED 375,000 VAT threshold.")]),
  ("closing", "Save this and send it\nto a landlord friend"),
 ],
 "qfzp-de-minimis": [
  ("cover", "Free zone at 0%?\nWatch the\n5% rule", "The de minimis test"),
  ("content", "The test", [
   ("NON-QUALIFYING REVENUE", "Must stay at or below 5% of total revenue or AED 5 million, whichever is lower."),
   ("EACH TAX PERIOD", "It's checked every year.")]),
  ("content", "An example", [
   ("AED 10M REVENUE", "Your limit is AED 500,000 of non-qualifying revenue."),
   ("AED 600,000?", "That's 6%. The test fails.")]),
  ("content", "Fail it", [
   ("STATUS LOST", "No 0% rate for that year and the next 4 years."),
   ("TAXED AS MAINLAND", "9% on taxable income above AED 375,000.")]),
  ("content", "Stay inside", [
   ("TRACK MAINLAND SALES", "Know which customers and activities count as non-qualifying."),
   ("ALSO NEEDED", "Real substance, audited accounts and transfer pricing compliance.")]),
  ("closing", "Save this and send it\nto a free zone owner"),
 ],
 "vat-group": [
  ("cover", "Own more than\none company?", "Consider a VAT group"),
  ("content", "What it is", [
   ("ONE REGISTRATION", "Related UAE companies register as one taxable person with one TRN."),
   ("ONE RETURN", "The group files a single VAT return.")]),
  ("content", "Who can join", [
   ("LEGAL PERSONS IN THE UAE", "Each member is a company with a place of establishment here."),
   ("RELATED AND CONTROLLED", "Members are related parties under common control.")]),
  ("content", "Why do it", [
   ("NO VAT INSIDE", "Supplies between group members are generally outside VAT."),
   ("LESS ADMIN", "One return instead of several.")]),
  ("content", "The catch", [
   ("SHARED LIABILITY", "Every member is jointly liable for the group's VAT."),
   ("CHECK FIRST", "Mixed or exempt activities can change input VAT recovery.")]),
  ("closing", "Save this and send it\nto a group owner"),
 ],
 "voluntary-disclosure": [
  ("cover", "Found a mistake\nin a filed return?", "Fix it before the FTA does"),
  ("content", "When you must", [
   ("OVER AED 10,000", "If the error underpaid tax by more than AED 10,000, file a voluntary disclosure."),
   ("20 BUSINESS DAYS", "From the day you became aware of the error.")]),
  ("content", "Smaller errors", [
   ("AED 10,000 OR LESS", "Usually corrected in your next return instead."),
   ("REFUND OVERCLAIM", "Any overclaimed refund needs a disclosure, whatever the size.")]),
  ("content", "The cost", [
   ("YOU FIX IT", "1% a month on the tax difference."),
   ("FTA FINDS IT", "15% plus 1% a month, after an audit notice.")]),
  ("content", "Pay on time", [
   ("20 BUSINESS DAYS", "Pay the extra tax within 20 business days of submitting."),
   ("KEEP NOTES", "Record what went wrong and how you fixed it.")]),
  ("closing", "Save this and fix\nit early"),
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
