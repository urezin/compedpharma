"""CompePharma stories. Each one is reported from primary records (company filings, FDA, CMS) or from our own data set, and
each one has a chart drawn from the same numbers as the text. To publish a story, add an entry at the top of STORIES with an
`art` entry (kind and data, see news_art.py). Keep headlines factual. `date` is ISO; `topics` are keys of TOPICS."""
from guides_data import table

TOPICS = {"markets": "Sales and markets", "pricing": "Pricing and policy", "launches": "Approvals", "deals": "Deals", "legal": "Patents"}
S_DATA = ("CompePharma, the 100 best-selling medicines, with a source for each figure", "/data/best-selling-drugs")
S_LLY = ("Eli Lilly, third-quarter 2026 results, filed with the SEC on 29 October 2026", "https://www.sec.gov/Archives/edgar/data/59478/000005947826000104/q326lillysalesandearningsp.htm")
S_MRK = ("Merck & Co, third-quarter 2026 results, filed with the SEC on 29 October 2026", "https://www.sec.gov/Archives/edgar/data/0000310158/000110465926119825/tm2628203d1_ex99-1.htm")
S_CMS = ("CMS, Negotiated prices for 2027, fact sheet", "https://www.cms.gov/files/document/fact-sheet-negotiated-prices-ipay-2027.pdf")
S_CMSL = ("CMS, Selected drugs and negotiated prices, including drugs leaving the programme", "https://www.cms.gov/initiatives/medicare-prescription-drug-affordability/overview/medicare-drug-price-negotiation-program/selected-drugs-negotiated-prices")
S_FDA26 = ("FDA, Novel drug approvals for 2026, content current as of 21 December 2026", "https://www.fda.gov/drugs/novel-drug-approvals-fda/novel-drug-approvals-2026")
S_FDA25 = ("FDA, Novel drug approvals for 2025", "https://www.fda.gov/drugs/novel-drug-approvals-fda/novel-drug-approvals-2025")
S_FDA24 = ("FDA, Novel drug approvals for 2024, and the yearly lists before it", "https://www.fda.gov/drugs/new-drugs-fda-cders-new-molecular-entities-and-new-therapeutic-biological-products/novel-drug-approvals-2024")
S_SNY = ("Sanofi, announcement of the Insmed agreement, 24 November 2026", "https://www.sanofi.com/en/media-room/press-releases/2026/2026-11-24-06-30-00-3409002")
S_INSM = ("Insmed, Form 8-K, 24 November 2026", "https://www.sec.gov/Archives/edgar/data/0001104506/000114036126045364/ef20086426_ex99-1.htm")
S_APGE = ("Apogee Therapeutics, second-quarter 2026 results, filed with the SEC", "https://www.sec.gov/Archives/edgar/data/0001974640/000119312526341239/apge-ex99_1.htm")
S_SUN = ("Sun Pharma and Organon, joint announcement, 26 April 2026", "https://www.businesswire.com/news/home/20260426881370/en")
S_DYN = ("Dyne Therapeutics, second-quarter 2026 results, filed with the SEC", "https://www.sec.gov/Archives/edgar/data/0001818794/000119312526323940/dyn-ex99_1.htm")
S_PRAX = ("Praxis Precision Medicines, FDA acceptance of ulixacaltamide, 14 April 2026", "https://ir.praxismedicines.com/news-releases/news-release-details/praxis-precision-medicines-announces-fda-acceptance-new-drug")
S_BIO = ("BIO, QLS Advisors and Informa, Clinical Development Success Rates 2011 to 2020", "https://www.bio.org/clinical-development-success-rates-and-contributing-factors-2011-2020")

MFP = [("Ozempic, Rybelsus, Wegovy", "Novo Nordisk", 959, 274, 15.162), ("Trelegy Ellipta", "GSK", 654, 175, 5.297), ("Xtandi", "Astellas", 13480, 7004, 3.401),
       ("Pomalyst", "Bristol Myers Squibb", 21744, 8650, 2.151), ("Ofev", "Boehringer Ingelheim", 12622, 6350, 2.087), ("Ibrance", "Pfizer", 15741, 7871, 2.036),
       ("Linzess", "AbbVie", 539, 136, 1.983), ("Calquence", "AstraZeneca", 14228, 8600, 1.703), ("Austedo, Austedo XR", "Teva", 6623, 4093, 1.675),
       ("Breo Ellipta", "GSK", 397, 67, 1.428), ("Xifaxan", "Salix", 2696, 1000, 1.159), ("Vraylar", "AbbVie", 1376, 770, 1.137),
       ("Tradjenta", "Boehringer Ingelheim", 488, 78, 1.128), ("Janumet, Janumet XR", "Merck &amp; Co", 526, 80, 1.068), ("Otezla, Otezla XR", "Amgen", 4722, 1650, 1.045)]
APPROVALS = [(2018, 59), (2019, 48), (2020, 53), (2021, 50), (2022, 37), (2023, 55), (2024, 50), (2025, 46), (2026, 61)]
CLIFF = [(2026, 30.6, 6), (2027, 26.7, 6), (2028, 33.1, 5), (2029, 80.9, 8), (2030, 2.2, 1), (2031, 38.9, 5)]
DEALS = [("Sanofi", "Insmed", 41.0), ("CVC and GBL", "Recordati", 12.4), ("Sun Pharma", "Organon", 11.75), ("Merck KGaA", "Bio-Techne", 11.3), ("AbbVie", "Apogee", 10.9), ("GSK", "Nuvalent", 10.6), ("Vertex", "Crinetics", 10.0)]

STORIES = [
 dict(slug="ema-chmp-2026-new-medicines", art=dict(photo="ema", big="89", cap="new medicines backed by the EMA committee in 2026", tone="sky", kind="columns", hot="2026", rows=[("2025", 104, "104"), ("2026", 89, "89")],
           label="Positive opinions on new medicines from the EMA committee: 104 in 2025 and 89 in 2026"), date="2027-01-01", topics=["launches"],
  title="The EMA's committee backed 89 new medicines in 2026, fifteen fewer than in 2025",
  seo="EMA CHMP 2026: 89 new medicines recommended",
  dek="Fewer new medicines, but many more new uses for existing ones. The December meeting added ten, among them the first cholesterol pill of its kind and an mRNA flu vaccine.",
  points=["89 positive opinions on new medicines in 2026, against 104 in 2025.", "New uses for existing medicines went the other way: 117, up from 89.", "The committee meets next from 25 to 28 January."],
  sources=[("EMA, Meeting highlights from the CHMP, 7 to 10 December 2026", "https://www.ema.europa.eu/en/news/meeting-highlights-committee-medicinal-products-human-use-chmp-7-10-december-2026"),
           ("EMA, Meeting highlights from the CHMP, 8 to 11 December 2025", "https://www.ema.europa.eu/en/news/meeting-highlights-committee-medicinal-products-human-use-chmp-8-11-december-2025"),
           ("EMA, CHMP meetings in 2027 and 2028", "https://www.ema.europa.eu/system/files/documents/other/final-chmp-dates-2027-2028_en.pdf")],
  rel=["eu-data-exclusivity-new-rules", "chance-of-approval-by-phase"], tool="eu-exclusivity-calculator",
  body="""<p class="lead">The European Medicines Agency's committee for human medicines, the CHMP, closed 2026 with 89 positive opinions on new medicines. A year earlier the count stood at 104.</p>
<p>Both figures come from the statistics the EMA publishes after each monthly meeting. The December notes carry the running total for the year, so the two Decembers can be set side by side.</p>
<div class="tw"><table><caption>The committee's year, as counted in the December meeting notes</caption><thead><tr><th>Opinions and applications</th><th>2025</th><th>2026</th></tr></thead><tbody>
<tr><td>Positive opinions on new medicines</td><td>104</td><td>89</td></tr><tr><td>Negative opinions on new medicines</td><td>7</td><td>9</td></tr>
<tr><td>New uses for medicines already authorised</td><td>89</td><td>117</td></tr><tr><td>Applications for new medicines withdrawn</td><td>22</td><td>12</td></tr></tbody></table></div>
<h2>Fewer new names, more new uses</h2>
<p>New medicines fell by 15, or 14%. New uses for medicines that already have an EU authorisation rose by 28, or 31%. Companies are getting more out of what they already sell. In December alone the committee backed wider use of Keytruda, Eliquis and six other medicines.</p>
<p>The count is broader than the FDA's. It includes generics and biosimilars, which the FDA's list of 61 novel medicines leaves out, so the two numbers cannot be compared directly.</p>
<p>Companies also gave up less often. Twelve applications for new medicines were withdrawn during the year, against 22 in 2025. The committee said no nine times, twice more than the year before.</p>
<h2>What December added</h2>
<p>Ten positive opinions came out of the meeting of 7 to 10 December. Nine are listed here. The tenth is a biosimilar.</p>
<div class="tw"><table><caption>Positive opinions on new medicines, December 2026</caption><thead><tr><th>Medicine</th><th>Company</th><th>For</th></tr></thead><tbody>
<tr><td>Lipfendra and Secorzio (enlicitide)</td><td>MSD</td><td>High cholesterol. One medicine under two names</td></tr>
<tr><td>mFlusiva (mRNA flu vaccine)</td><td>Moderna</td><td>Preventing flu in adults aged 50 and over</td></tr>
<tr><td>Beqalzi (sonrotoclax)</td><td>BeOne</td><td>Mantle cell lymphoma that has come back. Conditional</td></tr>
<tr><td>Talemqi (taletrectinib)</td><td>Eisai</td><td>Advanced lung cancer with a ROS1 change</td></tr>
<tr><td>Pasatru (garetosmab)</td><td>Regeneron</td><td>FOP, a rare disease that turns muscle into bone</td></tr>
<tr><td>Yorlivi (norucholic acid)</td><td>Dr. Falk Pharma</td><td>Primary sclerosing cholangitis, a rare liver disease. Conditional</td></tr>
<tr><td>Tachymist (etripamil)</td><td>FGK Representative Service</td><td>Stopping episodes of a fast heart rhythm (PSVT)</td></tr>
<tr><td>Ambelvist (gadoquatrane)</td><td>Bayer</td><td>Contrast for MRI scans</td></tr></tbody></table></div>
<p>Enlicitide stands out. It lowers cholesterol through PCSK9, a target that until now was reached only by injection, and it is a pill. Pasatru had its FDA approval in August, so Europe follows about four months behind.</p>
<p>One application failed. The committee gave a negative opinion on Pimjetmi (pimicotinib), from Merck of Germany, for a rare tumour of the joints.</p>
<h2>What to watch</h2>
<p>A positive opinion is a recommendation. The European Commission grants the authorisation, usually within about two months, so the December medicines should be authorised by the middle of February. After that each country sets its own price and decides on reimbursement, which can take far longer.</p>
<p>The committee meets next from 25 to 28 January. Our <a href="/calendar">calendar</a> lists its meetings for the whole of 2027 next to the FDA's dates.</p>"""),
 dict(slug="mounjaro-passes-keytruda", art=dict(big="$29.3bn", cap="Mounjaro sales, January to September 2026", tone="butter", kind="slope", hot="Mounjaro", lo="#8a94a6", rows=[("Keytruda", 23.3, 25.0, "$23.3bn", "$25.0bn"), ("Mounjaro", 15.6, 29.3, "$15.6bn", "$29.3bn")], **{"from": "Jan to Sep 2025", "to": "Jan to Sep 2026"},
           label="Mounjaro rises from 15.6 to 29.3 billion dollars and passes Keytruda, which rises from 23.3 to 25.0"), date="2027-01-01", topics=["markets"],
  title="Mounjaro has passed Keytruda as the world's best-selling medicine",
  seo="Mounjaro passes Keytruda as the best-selling medicine",
  dek="Lilly's diabetes medicine sold $29.3bn in the first nine months of 2026. Merck's cancer medicine, first in 2025, sold $25.0bn.",
  points=["Mounjaro: $29.3bn in nine months, up 89%. Keytruda: $25.0bn, up 7%.", "More than half of Mounjaro's third-quarter sales now come from outside the US.", "Volume is doing the work. Lilly's average prices fell 15% in a year."],
  sources=[S_LLY, S_MRK, S_DATA], rel=["how-to-read-pharma-results", "gross-to-net-explained"], tool="rnpv-calculator",
  body="""<p class="lead">For the whole of 2025 it was not close. Keytruda sold $31.7bn and Mounjaro $23.0bn. Nine months into 2026 the order has turned round.</p>
<p>Lilly reported Mounjaro sales of $29.3bn for January to September, up from $15.6bn a year earlier. Merck reported $23.6bn for Keytruda and another $1.4bn for Keytruda Qlex, the version injected under the skin. Together that makes $25.0bn.</p>
<p>The gap is widening. In the third quarter alone Mounjaro sold $10.7bn and the two forms of Keytruda $8.6bn.</p>
<h2>The same ingredient has a second name</h2>
<p>Mounjaro is tirzepatide for type 2 diabetes. Zepbound is tirzepatide for obesity. Count them as one medicine and the nine-month total is $43.8bn, more than Keytruda sold in any full year.</p>"""
  + table("Sales in billions of US dollars", ["Medicine", "Jan to Sep 2025", "Jan to Sep 2026", "Change"], [["Mounjaro", "15.6", "29.3", "+89%"], ["Zepbound", "9.3", "14.4", "+56%"], ["Keytruda, both forms", "23.3", "25.0", "+7%"]])
  + """<h2>More patients, lower prices</h2>
<p>Mounjaro grew 41% in the US in the third quarter, to about $5.0bn, and 93% elsewhere, to about $5.7bn. One reason is China, where Mounjaro joined the national reimbursement list early in 2026. That brings many more patients and a much lower price: across all its medicines, Lilly's prices outside the US fell 29% in a year.</p>
<p>Worldwide, Lilly's volume rose 53% and its prices fell 15%. Revenue still grew 39%. The company now expects $91bn to $92bn for the full year, up from $85bn to $87bn before.</p>
<h2>Keytruda is not shrinking yet</h2>
<p>Merck's medicine still grew 6% in the quarter. Its problem is the date. We expect US protection to start ending in December 2028, and the under-the-skin version is Merck's main way to hold on to patients after that. It made $830m in the quarter, about a tenth of the total.</p>
<h2>Our own forecast was too low</h2>
<p>The scenarios we published in November put Mounjaro at $28.9bn for all of 2026 in the base case. It passed that in nine months. Please read our 2026 figure for Mounjaro as out of date until we rebuild the model on full-year results.</p>
<h2>What to watch</h2>
<ul><li>Full-year results from both companies, due in the coming weeks.</li><li>Medicare's new price for the rival semaglutide, <a href="/news/medicare-prices-2027">in force since today</a>.</li><li>Foundayo, Lilly's obesity tablet, approved in April 2026. It sold $184m in the third quarter.</li></ul>"""),
 dict(slug="medicare-prices-2027", art=dict(photo="pen", big="$274", cap="a month for Ozempic under Medicare, from $959", tone="cobalt", kind="bars", hot="Ozempic", title="New price as a share of the 2024 list price", rows=[(n.split(",")[0], d / c, f"-{round((1 - d / c) * 100)}%") for n, _, c, d, _v in sorted(MFP, key=lambda r: r[3] / r[2])],
           label="The new Medicare price as a share of the list price for 15 medicines. Cuts run from 38 to 85 percent"), date="2027-01-01", topics=["pricing"],
  title="Medicare's new prices start today: 15 medicines, cut by 38% to 85%",
  seo="Medicare negotiated prices 2027: all 15 medicines",
  dek="Ozempic and Wegovy fall to $274 a month from a list price of $959. Four medicines from the first round leave the list on the same day.",
  points=["15 negotiated prices apply from 1 January 2027, on top of those from 2026.", "Semaglutide alone is more than a third of the spending concerned.", "Entresto, Stelara, Xarelto and NovoLog/Fiasp lose their negotiated price today."],
  sources=[S_CMS, S_CMSL, S_DATA], rel=["medicare-drug-price-negotiation", "gross-to-net-explained"], tool="gross-to-net-calculator",
  body="""<p class="lead">The second round of Medicare price negotiation took effect this morning. It covers 15 medicines, or groups of medicines with the same ingredient, that 5.3 million people used in 2024.</p>
<p>The biggest name is semaglutide, sold by Novo Nordisk as Ozempic, Wegovy and Rybelsus. Its price for 30 days is now $274. The list price in 2024 was $959.</p>"""
  + table("Price for 30 days, in US dollars", ["Medicine", "Company", "List price 2024", "Price from today", "Cut"], [[a, b, f"{c:,}", f"{d:,}", f"{round((1 - d / c) * 100)}%"] for a, b, c, d, _ in MFP])
  + """<h2>One ingredient carries the round</h2>
<p>Medicare's drug plans spent $42.5bn on these medicines in 2024, before rebates. Semaglutide was $15.2bn of that, or 36%. The next one, GSK's inhaler Trelegy Ellipta, was $5.3bn.</p>
<h2>Why the headline cut is not the real loss</h2>
<p>A 71% cut from the list price does not take 71% of a company's income from Medicare. Companies were already paying large rebates, so the net price was well below the list price before today. CMS, the agency that runs Medicare, compares like with like: with these prices in 2024, net spending would have been about 44% lower, a saving of $12bn.</p>
<p>That is also why the cuts look so uneven. Diabetes tablets such as Janumet (85%) and Tradjenta (84%) usually carry big rebates. Cancer medicines such as Calquence (40%) usually do not.</p>
<h2>What patients pay</h2>
<p>CMS expects people with Medicare drug cover to save $685m out of pocket in 2027. The saving for one person depends on the plan: the negotiated price is the price of the medicine, and the patient pays only a part of it.</p>
<h2>Four medicines leave</h2>
<p>Entresto, Stelara, Xarelto and NovoLog/Fiasp had negotiated prices in 2026 and no longer do. The law takes a medicine off the list once a generic or biosimilar is approved and really on the market. From then on, competition is meant to set the price. Farxiga, Januvia, Janumet, Ofev and Pomalyst follow on 1 January 2028, so three medicines priced today keep that price for a single year.</p>
<h2>What to watch</h2>
<ul><li>By 1 February, CMS has to name the medicines for 2029.</li><li>Prices for the third round, 2028, are already published. Our <a href="/guides/medicare-drug-price-negotiation">guide to the negotiation</a> explains how to put them in a forecast.</li></ul>"""),
 dict(slug="sanofi-insmed-biggest-deal-2026", art=dict(big="$41bn", cap="Sanofi for Insmed, the largest deal of 2026", tone="mint", kind="tablets", rows=[(t, v, f"${v:g}bn") for _, t, v in DEALS], label="Tablets sized by deal value. Insmed at 41 billion dollars is far larger than six others between 10 and 12.4 billion"), date="2027-01-01", topics=["deals"],
  title="Sanofi's $41bn for Insmed was more than three times any other deal of 2026",
  seo="Biggest pharma deals of 2026: Sanofi and Insmed",
  dek="Six other takeovers worth $10bn or more were announced in the year. None came near it. An FDA decision this month is the first test.",
  points=["Sanofi pays $175 a share in cash, about 46% above the price on 18 November.", "Insmed's main medicine has sold $1.09bn since its launch in August 2025.", "Dupixent, Sanofi's largest medicine, is the background to the purchase."],
  sources=[S_SNY, S_INSM, S_SUN, S_APGE, ("GSK, Merck KGaA, Vertex and the CVC group: values as announced and widely reported in June and July 2026", None), S_DATA], rel=["licensing-deals-biobucks", "rnpv-explained"], tool="deal-value-calculator",
  body="""<p class="lead">Large buyers came back in 2026. At least seven takeovers worth $10bn or more were announced, and one of them stands apart.</p>"""
  + table("Takeovers of $10bn or more announced in 2026", ["Buyer", "Target", "Value", "What it gets"], [
      ["Sanofi", "Insmed", "$41.0bn", "Lung medicines"], ["CVC and GBL", "Recordati", "about $12.4bn (EUR 10.7bn)", "Rare disease and speciality care"], ["Sun Pharma", "Organon", "$11.75bn", "Women's health, biosimilars"],
      ["Merck KGaA", "Bio-Techne", "about $11.3bn", "Laboratory tools"], ["AbbVie", "Apogee", "$10.9bn", "Eczema and asthma, in trials"], ["GSK", "Nuvalent", "$10.6bn", "Lung cancer"], ["Vertex", "Crinetics", "about $10.0bn", "Hormone diseases"]])
  + """<p class="na">Values are not fully comparable. Sun Pharma and Merck KGaA gave enterprise value, which includes debt. Most others gave the value of the shares.</p>
<h2>What Sanofi is buying</h2>
<p>Insmed has two medicines on the market. Brinsupri treats bronchiectasis, a lasting lung disease, and was the first medicine approved for it. It reached the US market in August 2025 and had sold $1.09bn by the end of September 2026. Arikayce treats a rare lung infection and sold $434m in 2025.</p>
<p>A third product, for high blood pressure in the lungs, is in phase 3. Sanofi says it could matter most after 2030.</p>
<h2>Why now</h2>
<p>Look at Dupixent. Sanofi and its partner Regeneron sold $17.8bn of it in 2025, which makes it the fourth-largest medicine in the world. We expect it to lose US protection around 2031. A company with one product of that size has to buy or build the next one well before then.</p>
<p>The price shows how much is still hope. Sanofi is paying $41bn for two medicines that together sell well under $3bn a year. It expects the deal to add to earnings per share only by the end of 2028.</p>
<h2>What could still go wrong</h2>
<p>Insmed's shareholders and the competition authorities have to agree. Sanofi expects to close in the first half of 2027. Before that, on 28 January, the FDA is due to decide whether Arikayce can be used in more patients and move from accelerated to full approval.</p>
<h2>What to watch</h2>
<ul><li>28 January: the <a href="/news/fda-decisions-january-2027">FDA decision on Arikayce</a>.</li><li>Insmed's shareholder vote.</li><li>Sun Pharma's purchase of Organon, which the companies expect to close early in 2027.</li></ul>"""),
 dict(slug="fda-approvals-2026-record", art=dict(big="61", cap="new medicines approved by the FDA in 2026", tone="lilac", kind="columns", hot="2026", rows=[(str(y), n, str(n)) for y, n in APPROVALS], label="New medicines approved by the FDA each year from 2018 to 2026. 2026 is highest with 61"), date="2027-01-01", topics=["launches"],
  title="The FDA approved 61 new medicines in 2026, and rivals kept arriving in pairs",
  seo="FDA approvals 2026: 61 new medicines",
  dek="It is the highest yearly total on the FDA's list, above the 59 of 2018. For patients the competition may matter more than the record.",
  points=["61 new medicines by 21 December, against 46 in all of 2025.", "November was the busiest month, with 10.", "Three pills for the same breast cancer mutation were approved within seven months."],
  sources=[S_FDA26, S_FDA25, S_FDA24], rel=["chance-of-approval-by-phase", "pdufa-dates-explained"], tool="pdufa-date-calculator",
  body="""<p class="lead">The FDA's drug centre ended the year with 61 names on its list of novel medicines. The previous high was 59, in 2018. In 2025 there were 46.</p>
<p>We went through the list entry by entry. What stands out is how often two or three companies got to the same place at nearly the same time.</p>"""
  + table("Rivals approved in the same year", ["For", "Medicines and approval dates"], [
      ["Breast cancer with an ESR1 mutation", "Veppanu (1 May), Etcamah (4 September), Wilserdly (16 November)"], ["High blood pressure, as an add-on", "Baxfendy (15 May), Lohypto (18 December)"],
      ["Type 2 diabetes, insulin once a week", "Awiqli (26 March), Onswik (23 September)"], ["Myasthenia gravis, a muscle disease", "Klygefa (13 November), Livsayis (18 November)"],
      ["FOP, which turns muscle into bone", "Pasatru (19 August), Atebrioz (25 September)"]])
  + """<h2>Why pairs matter</h2>
<p>A medicine that is alone in its field has a strong hand when it negotiates with insurers. Two medicines approved five days apart, as happened in myasthenia gravis, do not. Each now has to offer a better price, a better result or an easier way to take it. Forecasts that assume years without a rival should be read again.</p>
<p>FOP shows it most clearly. It is one of the rarest diseases known, and it gained two treatments in five weeks.</p>
<h2>Tablets where there were injections</h2>
<p>Two approvals of 2026 could move large markets. Foundayo is Lilly's daily tablet for obesity, approved on 1 April, in a field that injections still lead. Lipfendra, approved on 15 July, is Merck's tablet for lowering LDL cholesterol. Earlier medicines with the same target had to be injected.</p>
<h2>What the number leaves out</h2>
<p>The list counts active ingredients that were never approved before by the FDA's drug centre. It does not include vaccines and gene therapies, which another centre handles, or new uses of older medicines. It was last updated on 21 December, so a late approval could still be added.</p>
<p>A high count is not a forecast for 2027 either. The total fell from 59 to 48 after the last record.</p>"""),
 dict(slug="fda-decisions-january-2027", art=dict(big="4", cap="dated FDA decisions in January 2027", tone="coral", kind="month", year=2027, month=1, marks={21: "Muscle", 28: "Lung", 29: "Tremor", 30: "Immune"}, label="January 2027 as a blister pack with four FDA target dates: 21, 28, 29 and 30 January"), date="2027-01-01", topics=["launches"],
  title="FDA in January: four dated decisions, and two medicines asking for a first approval",
  seo="FDA decisions January 2027: dates and what to know",
  dek="Duchenne on the 21st, a lung infection on the 28th, essential tremor on the 29th and a rare immune disease on the 30th.",
  points=["Two of the four, from Dyne and Praxis, have never been approved for anything.", "Dyne asks for accelerated approval on a protein measured in muscle, not on proven benefit.", "These are target dates. The FDA can answer earlier or later."],
  sources=[S_DYN, S_PRAX, S_SNY, S_BIO, ("Pharming and Insmed: target dates as disclosed by the companies", None)], rel=["pdufa-dates-explained", "chance-of-approval-by-phase"], tool="pdufa-date-calculator",
  body="""<p class="lead">The FDA does not publish its own deadlines. Companies announce them. These are the decisions that companies have dated for January.</p>"""
  + table("Target dates in January 2027", ["Date", "Medicine and company", "For", "Request"], [
      ["21 January", "z-rostudirsen, Dyne", "Duchenne muscular dystrophy, exon 51", "First approval, accelerated"], ["28 January", "Arikayce, Insmed", "MAC lung infection", "Wider use and full approval"],
      ["29 January", "ulixacaltamide, Praxis", "Essential tremor in adults", "First approval"], ["30 January", "Joenja, Pharming", "APDS, an immune disease, in younger children", "Younger age group"]])
  + """<p>Roche also expects a decision in January on Enspryng for MOGAD, a rare disease of the nerves. We have not confirmed a day for it.</p>
<h2>21 January: Dyne and a protein count</h2>
<p>Boys with Duchenne lack dystrophin, a protein that keeps muscle cells intact. Dyne's medicine helps the body skip a faulty piece of the gene, exon 51, and make some of it. The company wants accelerated approval because its trial showed more dystrophin in muscle. Whether that slows the disease is what its phase 3 trial, started in May 2026, has to show.</p>
<p>Dyne has money for either answer. It said in the summer that its cash should last into the second quarter of 2028.</p>
<h2>28 January: Arikayce, with a buyer waiting</h2>
<p>Arikayce has had accelerated approval for years. Insmed now asks for full approval and use in more patients. The decision falls in the middle of <a href="/news/sanofi-insmed-biggest-deal-2026">Sanofi's $41bn takeover</a>.</p>
<h2>29 January: Praxis needs this one</h2>
<p>Essential tremor is one of the most common movement disorders. The FDA said in April that it did not plan to call outside experts, which often means it sees no large open question. But in December it turned down another Praxis medicine, relutrigine, so this is now the company's first chance at an approval.</p>
<h2>How likely is a yes?</h2>
<p>Between 2011 and 2020, about 91% of applications for new medicines that reached the FDA were approved in the end. That is an average over all diseases and includes second attempts. It says little about one file, and less about one date.</p>
<p>The live list, with every date we know of, is on our <a href="/calendar">FDA calendar</a>.</p>"""),
 dict(slug="patent-cliff-2029", art=dict(big="$81bn", cap="of sales lose US protection in 2029", tone="ink", kind="columns", hot="2029", rows=[(str(y), v, f"${v:.0f}bn") for y, v, _ in CLIFF], label="2025 sales by year of losing US protection. 2029 is highest with 81 billion dollars"), date="2027-01-01", topics=["legal", "markets"],
  title="Forget 2026. The patent cliff that matters is 2029",
  seo="Patent cliff 2026 to 2031: the year that matters is 2029",
  dek="We counted what the 100 best-selling medicines earn in the year they lose US protection. One year holds $81bn of the $212bn.",
  points=["31 of the 100 lose US protection between 2026 and 2031, by our estimate.", "2029 alone holds $81bn of sales, led by Keytruda.", "82% of Merck's sales within the top 100 are exposed by 2031."],
  sources=[S_DATA, ("CompePharma, the top 100 drugs, five-year outlook and method", "/market-analysis/top-100-drugs")], rel=["us-drug-exclusivity", "eu-data-exclusivity-new-rules"], tool="loss-of-exclusivity-calculator",
  body="""<p class="lead">Every year gets called a patent cliff. We looked at our database of the 100 best-selling medicines and added up 2025 sales by the year in which we expect each one to face competition in the US.</p>"""
  + table("2025 sales of medicines losing US protection, by year", ["Year", "Medicines", "Sales in 2025", "Largest"], [
      ["2026", "6", "$30.6bn", "Farxiga, Eylea, Xolair"], ["2027", "6", "$26.7bn", "Xtandi, Xarelto, Ofev"], ["2028", "5", "$33.1bn", "Eliquis, Opdivo"],
      ["2029", "8", "$80.9bn", "Keytruda, Darzalex, Jardiance"], ["2030", "1", "$2.2bn", "Tafinlar with Mekinist"], ["2031", "5", "$38.9bn", "Dupixent, Vyndaqel"]])
  + """<p>The total is $212bn, or 39% of what the 100 medicines earned in 2025.</p>
<h2>Why 2029 is different</h2>
<p>It is not only the amount. Of the eight medicines, five are given by injection or infusion: Keytruda, Darzalex, Ocrevus, Cosentyx and Enbrel. Copies of these are called biosimilars. They are costly to develop, few companies make them, and sales tend to fall more slowly than with tablets.</p>
<p>In our starting curves a tablet keeps 28% of its US sales in the second year after generics arrive, and a biological medicine 62%. So $81bn exposed does not mean $81bn lost. You can test your own assumptions in the <a href="/tools/loss-of-exclusivity-calculator">patent cliff calculator</a>.</p>
<h2>Who is most exposed</h2>
<p>Merck &amp; Co has $41.9bn of sales in the top 100, and $34.2bn of it is in medicines that lose protection by 2031. For Roche it is $16.3bn of $28.8bn, and for Johnson &amp; Johnson $16.7bn of $38.0bn.</p>
<p>At the other end, Novo Nordisk and Gilead have no medicine in the top 100 that we expect to lose US protection in the period. Novo's pressure comes from <a href="/news/medicare-prices-2027">Medicare's new prices</a> instead.</p>
<h2>How sure are these dates?</h2>
<p>Less sure than they look. A settlement, a lost court case or a new patent can move a date by years. We list one expected year for each medicine and say in the <a href="/data/best-selling-drugs">database</a> where each sales figure comes from. Treat the years as our estimates, not as legal findings.</p>"""),
]
STORY = {s["slug"]: s for s in STORIES}
