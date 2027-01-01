"""Listed companies behind the 100 best-selling medicines, and our reading of their latest results.
Everything in EARNINGS comes from the company's own results release or filing. No share prices, no buy or sell calls.
To add a quarter: replace the company's entry, keep the fields, and check every figure against the release."""

# company name in reports/top100_2025.json -> (display name, ticker, where it trades)
LISTED = {"Eli Lilly": ("Eli Lilly", "LLY", "New York"), "AbbVie": ("AbbVie", "ABBV", "New York"), "J&J": ("Johnson & Johnson", "JNJ", "New York"), "Merck & Co": ("Merck & Co", "MRK", "New York"),
          "AstraZeneca": ("AstraZeneca", "AZN", "London"), "Roche": ("Roche", "ROG", "Zurich"), "Novo Nordisk": ("Novo Nordisk", "NVO", "Copenhagen and New York"), "Novartis": ("Novartis", "NVS", "Zurich and New York"),
          "Pfizer": ("Pfizer", "PFE", "New York"), "BMS": ("Bristol Myers Squibb", "BMY", "New York"), "Gilead": ("Gilead Sciences", "GILD", "Nasdaq"), "Amgen": ("Amgen", "AMGN", "Nasdaq"), "GSK": ("GSK", "GSK", "London"),
          "Regeneron": ("Regeneron", "REGN", "Nasdaq"), "Vertex": ("Vertex", "VRTX", "Nasdaq"), "Sanofi": ("Sanofi", "SAN", "Paris"), "Bayer": ("Bayer", "BAYN", "Frankfurt"), "Takeda": ("Takeda", "4502", "Tokyo"),
          "CSL": ("CSL", "CSL", "Sydney"), "Ono": ("Ono Pharmaceutical", "4528", "Tokyo"), "UCB": ("UCB", "UCB", "Brussels"), "Chugai": ("Chugai", "4519", "Tokyo"), "argenx": ("argenx", "ARGX", "Nasdaq and Brussels")}

S_LLY = ("Eli Lilly, third-quarter 2026 results, filed with the SEC", "https://www.sec.gov/Archives/edgar/data/59478/000005947826000104/q326lillysalesandearningsp.htm")
S_MRK = ("Merck & Co, third-quarter 2026 results, filed with the SEC", "https://www.sec.gov/Archives/edgar/data/0000310158/000110465926119825/tm2628203d1_ex99-1.htm")
S_ABBV = ("AbbVie, third-quarter 2026 results, filed with the SEC", "https://www.sec.gov/Archives/edgar/data/0001551152/000155115226000033/abbv-20260930xexhibit991.htm")
S_NVO = ("Novo Nordisk, report for the first nine months of 2026, filed with the SEC", "https://www.sec.gov/Archives/edgar/data/0000353278/000162828026069805/caq32026.htm")

# guide: "Raised", "Kept" or "Cut". rows: (line, this quarter, change on a year before).
EARNINGS = {
 "Eli Lilly": dict(period="Third quarter of 2026", date="2026-10-29", guide="Raised", rev="$24.4bn", growth=39,
  line="Volume up 53%, prices down 15%: Lilly is growing by reaching far more patients at lower prices.",
  rows=[("Revenue", "$24.4bn", "+39%"), ("Mounjaro", "$10.7bn", "+65%"), ("Zepbound", "$5.4bn", "+49%"), ("Earnings per share, adjusted", "$7.48", "+7%")],
  guidance="Revenue for 2026 is now expected at $91bn to $92bn. Before, it was $85bn to $87bn.",
  good=["Mounjaro grew faster outside the US (93%) than inside it (41%). Growth no longer depends on one country.", "Foundayo, the obesity tablet approved in April, already sold $184m in the quarter."],
  watch=["Mounjaro, Zepbound and Foundayo were 67% of revenue. A year earlier they were 57%. The company is becoming a one-ingredient story.", "Prices fell 15% across the company and 29% outside the US. Adjusted profit per share grew 7%, far slower than revenue.",
         "About $900m of the quarter's revenue came from items that will not repeat, such as final Jardiance milestones."],
  next="Full-year results and the 2027 forecast. Watch whether price cuts start to outrun volume.", sources=[S_LLY]),
 "Merck & Co": dict(period="Third quarter of 2026", date="2026-10-29", guide="Raised", rev="$18.1bn", growth=5,
  line="Keytruda is 48% of sales and still growing. The question is what replaces it from 2029.",
  rows=[("Sales", "$18.1bn", "+5%"), ("Keytruda, both forms", "$8.6bn", "+6%"), ("Winrevair", "$694m", "+93%"), ("Gardasil", "$2.0bn", "+14%"), ("Januvia and Janumet", "$380m", "-39%")],
  guidance="The lower end of the 2026 sales forecast was lifted: $66.8bn to $67.3bn, from $66.3bn to $67.3bn.",
  good=["Keytruda Qlex, the version injected under the skin, reached $830m in a quarter. It is Merck's main way to keep patients after the first Keytruda patents end.", "Winrevair nearly doubled and Gardasil returned to growth."],
  watch=["Of Merck's sales in our top-100 database, 82% are in medicines that lose US protection by 2031.", "Earnings per share fell 12% as reported and 3% adjusted, while sales rose.", "Januvia and Janumet fell 39% after generics arrived."],
  next="How fast patients move to Keytruda Qlex, and first sales of the cholesterol tablet approved in July.", sources=[S_MRK]),
 "AbbVie": dict(period="Third quarter of 2026", date="2026-10-30", guide="Raised", rev="$17.4bn", growth=10,
  line="Skyrizi and Rinvoq now bring in twelve times what Humira does. The handover is finished.",
  rows=[("Revenue", "$17.4bn", "+10.3%"), ("Skyrizi", "$5.8bn", "+22.7%"), ("Rinvoq", "$2.7bn", "+23.9%"), ("Humira", "$683m", "-31.2%"), ("Imbruvica", "$522m", "-26.1%")],
  guidance="Adjusted earnings per share for 2026: $13.95 to $13.99, up from $13.76 to $13.96. The dividend rises 5.2%.",
  good=["Skyrizi and Rinvoq together made $8.5bn, 49% of revenue, and both grew more than 22%.", "Neuroscience grew 19%, so growth does not rest on immunology alone."],
  watch=["Adjusted earnings per share doubled, but only because last year's quarter carried a $2.7bn charge for acquired research. Compare revenue, not profit.", "Cancer sales were flat. Imbruvica fell 26% and has a Medicare negotiated price.",
         "AbbVie paid $10.9bn for Apogee in September. Its medicines are still in trials."],
  next="Forecast for 2027, and first phase 3 results from the Apogee medicines.", sources=[S_ABBV]),
 "J&J": dict(period="Third quarter of 2026", date="2026-10-13", guide="Raised", rev="$25.4bn", growth=5.9,
  line="Medicines grew 7.7% even though Stelara's decline took almost 7 points off that growth.",
  rows=[("Sales", "$25.4bn", "+5.9%"), ("Innovative Medicine", "$16.8bn", "+7.7%"), ("MedTech", "$8.6bn", "+2.5%"), ("Earnings per share, adjusted", "$2.59", "-7.5%")],
  guidance="Sales for 2026: $101.0bn to $101.4bn, from $100.8bn to $101.4bn. Adjusted earnings per share: $11.05 to $11.15, from $10.96 to $11.11.",
  good=["Without Stelara's fall, the medicines business would have grown about 15%. Tremfya, Darzalex and Carvykti are doing the work.", "Sales in the US rose 9.1%."],
  watch=["Reported profit fell 96% to $210m, mainly because of a one-time charge for the proposed settlement of the talc lawsuits.", "MedTech grew only 2.5%.", "Darzalex, the largest medicine, loses US protection around 2029 by our estimate."],
  next="Whether the talc settlement is approved, and MedTech growth in the fourth quarter.", sources=[("Johnson & Johnson, third-quarter 2026 results release, 13 October 2026", None)]),
 "Pfizer": dict(period="Third quarter of 2026", date="2026-11-03", guide="Raised", rev="$16.6bn", growth=0,
  line="Flat on the surface. Underneath, Covid products are shrinking and everything else grew 7%.",
  rows=[("Revenue", "$16.6bn", "0%"), ("Eliquis", "", "+25%"), ("Padcev", "", "+55%"), ("Vyndaqel family", "", "+12%"), ("Paxlovid", "", "-63%"), ("Comirnaty", "", "-29%")],
  guidance="Revenue for 2026: $62bn to $64bn, from $60.5bn to $62.5bn. Adjusted earnings per share: $2.95 to $3.05, from $2.80 to $3.00.",
  good=["Products launched or bought in recent years grew 32% to $3.8bn.", "The forecast went up although it includes a $650m charge for a licence deal with Innovent."],
  watch=["Eliquis is the growth engine today and it loses US protection in 2028 by our estimate. Generics have already started in some countries.", "The 2026 forecast assumes about $1.1bn of sales lost to generics and biosimilars.", "The Prevnar vaccines fell 10%."],
  next="Ibrance and Xtandi lose US protection in 2027 by our estimate. Watch the 2027 forecast for the size of that gap.", sources=[("Pfizer, third-quarter 2026 results release, 3 November 2026", None)]),
 "Novo Nordisk": dict(period="Third quarter of 2026", date="2026-11-04", guide="Raised", rev="DKK 79.2bn", growth=4,
  line="The tablet is carrying the growth. Sales of both injections fell.",
  rows=[("Sales", "DKK 79.2bn", "+4%"), ("Ozempic injection", "DKK 29.7bn", "-5%"), ("Wegovy injection", "DKK 20.4bn", "-2%"), ("Wegovy tablet", "DKK 5.4bn", "new"), ("Operating profit, adjusted", "DKK 31.7bn", "+27%")],
  guidance="Adjusted sales growth for 2026: between -2% and +2%. Before, it was between -6% and 0%. Changes at constant exchange rates.",
  good=["The Wegovy tablet, launched in January, sold DKK 5.4bn in its third quarter on the market.", "Sales outside the US grew 8%, and the US returned to growth at 1%."],
  watch=["From 1 January 2027 the US list prices of Wegovy and Ozempic fall to $675, cuts of about 50% and 35%. Novo expects this to reduce cash flow in 2027.", "Medicare's negotiated price for semaglutide, $274 a month, also starts in 2027.",
         "Reported operating profit fell 9% because of DKK 8.7bn of write-downs."],
  next="The 2027 forecast in early February: the first one with the new US prices in it.", sources=[S_NVO]),
}
