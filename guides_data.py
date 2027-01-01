"""Reference guides. Original texts written for CompePharma with AI assistance; facts checked against the listed
sources on the date in CHECKED. Examples marked as invented are invented. Keep `tool` in step with hub.TOOLS."""
CHECKED = "1 January 2027"

S_PDUFA = ("FDA, PDUFA VII goals letter, fiscal years 2023 to 2027", "https://www.fda.gov/media/151712/download")
S_PDUFA_T = ("FDA, PDUFA performance goals table", "https://www.fda.gov/media/193977/download")
S_BIO = ("BIO, QLS Advisors and Informa, Clinical Development Success Rates 2011 to 2020", "https://www.bio.org/clinical-development-success-rates-and-contributing-factors-2011-2020")
S_EX = ("FDA, Frequently asked questions on patents and exclusivity", "https://www.fda.gov/drugs/development-approval-process-drugs/frequently-asked-questions-patents-and-exclusivity")
S_PED = ("FDA, Qualifying for pediatric exclusivity", "https://www.fda.gov/Drugs/DevelopmentApprovalProcess/DevelopmentResources/ucm077915.htm")
S_PEDBIO = ("FDA, SOPP 8421 on paediatric requirements for biologics", "https://www.fda.gov/media/160734/download")
S_REG = ("Regulation (EU) 2026/2648, Official Journal, 3 December 2026", "https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=OJ%3AL_202602648")
S_DIR = ("Directive (EU) 2026/2649, Official Journal, 3 December 2026", "http://data.europa.eu/eli/dir/2026/2649/oj")
S_COUNCIL = ("Council of the EU, adoption of the pharma package, 28 September 2026", "https://www.consilium.europa.eu/en/press/press-releases/2026/09/28/pharma-package-council-adopts-new-rules-for-a-fairer-and-more-competitive-eu-pharmaceutical-sector/")
S_SPC = ("European Commission, Supplementary protection certificates", "https://single-market-economy.ec.europa.eu/industry/strategy/intellectual-property/patent-protection-eu/supplementary-protection-certificates-pharmaceutical-and-plant-protection-products_en")
S_SPCREG = ("Regulation (EC) No 469/2009 on the supplementary protection certificate", "https://eur-lex.europa.eu/eli/reg/2009/469/oj/eng")
S_CMS28 = ("CMS, Negotiated prices for 2028, fact sheet", "https://www.cms.gov/files/document/fact-sheet-negotiated-prices-ipay-2028.pdf")
S_CMSG = ("CMS, Final guidance for 2028", "https://www.cms.gov/files/document/ipay-2028-final-guidance.pdf")
S_KFF = ("KFF, Key facts about Medicare drug price negotiation", "https://www.kff.org/medicare/key-facts-about-medicare-drug-price-negotiation/")
S_S3 = ("SEC, Revisions to the eligibility requirements for Forms S-3 and F-3 (2007)", "https://www.sec.gov/files/rules/final/2007/33-8878.pdf")
S_REF = ("SEC, Registered Offering Reform, proposed rule (2026)", "https://www.sec.gov/files/rules/proposed/2026/33-11418.pdf")
S_REC = ("FDA, FDA's role in drug recalls", "https://www.fda.gov/drugs/drug-recalls/fdas-role-drug-recalls")
S_RECEU = ("EMA, Management and classification of reports of suspected quality defects (in force May 2026)", "https://www.ema.europa.eu/system/files/documents/regulatory-procedural-guideline/management-classification-reports-qd_rev1-en.pdf")
S_RECEU2 = ("EMA, Analysis of quality product defects in the centralised procedure", "https://www.ema.europa.eu/documents/regulatory-procedural-guideline/analysis-quality-product-defects-centralised-procedure_en.pdf")
S_DATA = ("CompePharma, the 100 best-selling medicines, with a source for each figure", "/data/best-selling-drugs")


def table(caption, head, rows):
    return ('<div class="tw"><table><caption>' + caption + "</caption><thead><tr>" + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>")


GUIDES = [
dict(slug="pdufa-dates-explained", seo="PDUFA dates explained: how the FDA sets its deadline", group="Regulators", tool="pdufa-date-calculator",
 title="PDUFA dates explained: how the FDA's deadline is set and why it moves",
 desc="How an FDA goal date is calculated, the difference between standard and priority review, what extends the date, and what the FDA can answer on the day.",
 short="How the FDA's goal date is set, what moves it, and what can happen on the day.",
 sources=[S_PDUFA, S_PDUFA_T],
 body="""<p class="lead">A PDUFA date is the day by which the FDA aims to answer an application for a medicine. It is a target for the agency, not a promise to the company, and the answer can be no.</p>
<p>The name comes from the Prescription Drug User Fee Act. Companies pay fees when they apply, and in return the FDA agrees to performance goals. The current goals cover fiscal years 2023 to 2027. The FDA commits to acting on 90 percent of applications by their goal date, so a small share of late answers is built into the system.</p>
<h2>How the date is counted</h2>
<p>Two questions decide the date: is the medicine new, and is the review standard or priority?</p>
""" + table("FDA goals for applications and resubmissions", ["Application", "Standard", "Priority"], [
 ["New molecular entity, or original biologic", "10 months after the 60-day filing date", "6 months after the 60-day filing date"],
 ["Other new drug applications", "10 months after receipt", "6 months after receipt"],
 ["Resubmission, class 1", "2 months after receipt", "2 months after receipt"],
 ["Resubmission, class 2", "6 months after receipt", "6 months after receipt"]]) + """
<p>The 60-day filing date explains a common confusion. For a truly new medicine the clock for the 10 or 6 months starts only after the FDA has had 60 days to decide whether the application is complete enough to review. Counted from the day the company applied, a standard review therefore takes about 12 months and a priority review about 8.</p>
<h3>Worked example</h3>
<p>An invented company sends its application for a new molecular entity on 15 January 2026. The 60-day filing date is 16 March 2026. With standard review the goal date is 16 January 2027. With priority review it is 16 September 2026. The same application for a new tablet strength of an old medicine would be counted from 15 January itself.</p>
<h2>What moves the date</h2>
<p>If the company sends a large package of new information during the review, known as a major amendment, the FDA may add three months. It can do this once in a review cycle. The goals letter says that the extension should normally be used when the new information could solve open problems and lead to approval in the same cycle.</p>
<p>That makes an extension hard to read from outside. It means that the FDA asked for, or received, something important. It also means that the agency chose to keep working on the file and did not simply turn it down. A three-month extension can also follow when the FDA has to inspect a manufacturing site that the application did not list properly.</p>
<p>The FDA can act early, and sometimes does, above all with priority reviews of medicines for serious illness. It can also miss the date, for example when an inspection could not take place.</p>
<h2>What can happen on the day</h2>
<ul><li><b>Approval.</b> Read the label and not only the headline. The approved group of patients may be smaller than the company had hoped for, and a boxed warning or a safety programme changes the sales outlook.</li>
<li><b>A complete response letter.</b> The FDA lists what stands in the way of approval. The company can answer with a resubmission, which starts a new clock of two or six months.</li>
<li><b>No decision yet.</b> The company usually reports that the review is still going on. Ask whether a reason was given, such as an inspection.</li></ul>
<p>A class 1 resubmission covers small matters such as final labelling. Class 2 is everything larger, and most returns after a complete response fall into it. When a company announces a goal date about six months after its resubmission, you are almost certainly looking at class 2.</p>
<h2>How to read a company's announcement</h2>
<ol><li>Look for the words "accepted for filing". Before that, there is an application but no goal date.</li>
<li>Check whether it says priority or standard. Priority review shortens the time. It does not raise the standard of evidence or the chance of approval by itself.</li>
<li>Look for an advisory committee. If the FDA plans a public meeting of outside experts, it usually takes place some weeks before the goal date.</li>
<li>Count the months yourself. If the company's date does not match the rule, there is often a reason in the filing that the press release leaves out.</li>
<li>Compare the date with the company's cash. A decision in ten months is of little use to a company with money for eight.</li></ol>
<h2>What the date does not tell you</h2>
<p>A goal date says nothing about how the review is going. Companies see some of the questions that the FDA asks and rarely publish them. Treat the date as the day on which an uncertain event becomes known, and plan for both answers.</p>"""),

dict(slug="chance-of-approval-by-phase", seo="Drug development success rates, phase by phase", group="Valuing a medicine", tool="rnpv-calculator",
 title="What are the odds? Success rates in drug development, phase by phase",
 desc="Only about 8 in 100 medicines that enter phase 1 reach approval. Where the other 92 stop, why phase 2 is the hardest step, and how to use the averages without being misled.",
 short="Where medicines fail, why phase 2 is the hardest step, and how to use averages with care.",
 sources=[S_BIO],
 body="""<p class="lead">Of 100 medicines that enter a first trial in humans, about 8 are eventually approved in the United States. The losses are not spread evenly, and knowing where they fall changes how you read almost every announcement.</p>
<p>The most quoted figures come from a study by the trade association BIO with QLS Advisors and Informa. It followed 9,704 development programmes at 1,779 companies from 2011 to 2020 and counted how often a programme moved from one phase to the next.</p>
<h2>The four steps</h2>
""" + table("Out of 100 medicines entering phase 1, 2011 to 2020 averages", ["Step", "Share that passes", "Still alive afterwards"], [
 ["Phase 1: is it safe enough to go on?", "52.0%", "52"], ["Phase 2: does it seem to work?", "28.9%", "15"],
 ["Phase 3: is it proven in many patients?", "57.8%", "9"], ["Review by the FDA", "90.6%", "8"]]) + """
<p>The right-hand column is simple multiplication: 100 times 0.52 is 52, and 29 percent of that is 15. Of the 92 medicines that fail, about 85 are gone before phase 3 begins.</p>
<h2>Why phase 2 is the cliff</h2>
<p>Phase 1 mostly asks about safety and dose, often in a small number of people. Phase 2 is the first time that a medicine has to do something for patients. An idea that worked in mice and looked sensible on paper meets the disease, and about seven in ten stop there.</p>
<p>That gives a practical rule. Good phase 1 news removes little of the risk. Good phase 2 news removes a great deal of it. A company that describes early safety data as "validation" is asking you to skip the hardest step.</p>
<h2>Averages hide large differences</h2>
<p>In the same study, medicines for blood disorders reached approval from phase 1 about 24 percent of the time. For cardiovascular medicines the figure was about 5 percent, and for cancer about 5 percent. Programmes in rare diseases did about twice as well as the average.</p>
<p>There are understandable reasons. In many rare diseases a single faulty gene is known, so the medicine aims at a clear target. In heart disease, trials need thousands of patients to show a small difference over treatments that already work.</p>
<h2>Four ways to misuse these numbers</h2>
<ul><li><b>Using phase 1 odds for a phase 3 medicine.</b> Start at the phase where the medicine is today. From phase 3, the chance is 57.8 times 90.6 percent, which is about 52 percent.</li>
<li><b>Treating a failed trial as the only way to fail.</b> Companies also stop programmes because money ran out or a competitor was better. These count as failures too.</li>
<li><b>Applying an average to a special case.</b> A medicine with a second, independent trial behind it is not average. Neither is one whose first trial missed its main goal.</li>
<li><b>Forgetting that new uses are easier.</b> A medicine that is already approved for one illness has shown that it can be made and tolerated. Its odds in a second illness differ from those of an unknown molecule.</li></ul>
<h2>Worked example</h2>
<p>An invented company has one medicine in phase 2 and says that peak sales could reach 1 billion dollars. Start with the average odds: 28.9 percent, times 57.8, times 90.6, which gives about 15 percent. The expected peak is then 150 million dollars and not 1 billion, before you take off the cost of two more phases and years of waiting. The opportunity may still be attractive. It is simply a different size from the one in the presentation.</p>
<h2>How we suggest using them</h2>
<p>Write the average down first, and then move it, with a reason for each move: up for strong human genetic evidence, down for a small trial without a control group. If your number ends at twice the average, you should be able to name what the others lacked. Our calculator uses these averages as a starting point, and you can change each of them.</p>"""),

dict(slug="rnpv-explained", seo="rNPV explained: how to value a drug in development", group="Valuing a medicine", tool="rnpv-calculator",
 title="Risk-adjusted value: how to price a medicine that does not exist yet",
 desc="rNPV in plain words: how to combine the chance of success, the cost of development, future sales and time into one number, with a full worked example.",
 short="One number from odds, cost, sales and time, with a full worked example.",
 sources=[S_BIO],
 body="""<p class="lead">A medicine in development is worth its future profits, reduced for two things: you must wait for them, and they will probably never come. Risk-adjusted net present value, or rNPV, is the standard way of doing both at once.</p>
<h2>The idea in three steps</h2>
<ol><li><b>Estimate the profits</b> that the medicine would earn each year if it reached the market.</li>
<li><b>Shrink them for time.</b> Money in twelve years is worth less than money now. With a discount rate of 10 percent, one dollar in twelve years is worth about 32 cents today.</li>
<li><b>Shrink them for risk.</b> Multiply by the chance of reaching the market. Then take off the costs of development, each multiplied by the chance that you will actually have to pay it.</li></ol>
<p>The last point is easy to miss. If a phase 3 trial costs 150 million dollars, and there is only a 29 percent chance of getting that far, the expected cost today is about 43 million before discounting. You will only run the trial if phase 2 works.</p>
<h2>A worked example</h2>
<p>Take an invented medicine at the start of phase 3. The trial takes three years and costs 120 million dollars. The review takes one year and costs 10 million. The average odds are 57.8 percent for the trial and 90.6 percent for the review, so the chance of launch is about 52 percent.</p>
<p>If it is launched, sales grow to 400 million a year over five years, and the medicine has ten protected years. Of each dollar of sales, 35 cents remain as profit after production, selling and tax. The discount rate is 10 percent.</p>
""" + table("The same medicine with and without risk, in millions of dollars", ["", "If success were certain", "Risk-adjusted"], [
 ["Value today of ten years of profits", "450", "236"], ["Value today of development costs", "111", "108"], ["<b>Result</b>", "<b>339</b>", "<b>127</b>"]]) + """
<p>Both columns use the same medicine and the same forecast. Only the second is a sensible price, because only the second remembers that the trial can fail.</p>
<h2>Do not count the risk twice</h2>
<p>A very common mistake is to multiply by the chance of success and then also use a discount rate of 25 percent "because biotech is risky". The odds already contain the risk that the medicine fails. The rate should contain only the cost of money and the ordinary risk of business. Many practitioners use something between 8 and 15 percent.</p>
<h2>What moves the answer most</h2>
<p>Try it in the calculator and change one input at a time. You will usually find this order:</p>
<ul><li><b>The chance of success</b>, above all in the next phase.</li><li><b>Peak sales.</b> Ask how many patients there are, how many will be treated, at what price after rebates, and for how long.</li>
<li><b>The years on the market before generics.</b> A delay of a year costs twice: the money comes later, and one of the best years at the end is lost.</li>
<li><b>The discount rate</b>, especially for early projects, where everything lies far ahead.</li></ul>
<p>The cost of trials, which takes up much of the discussion in meetings, often matters less than a small change in the odds.</p>
<h2>What the number cannot do</h2>
<p>An rNPV looks exact and is not. It is a way to make assumptions visible, so that two people can find out where they disagree. Show a range and not a single figure. State the three assumptions that matter most, and say what would change your mind.</p>
<p>It also ignores options. After a good phase 2, a company may start trials in two more illnesses, and after a weak one it may stop early and save money. A simple rNPV assumes one straight road.</p>
<h2>Questions to ask about somebody else's model</h2>
<ul><li>Which success rate did you use, and why is it higher than the average?</li><li>Is the price before or after rebates?</li><li>What happens to sales in the year after the patent expires?</li><li>Who pays for the next trial, and with how many new shares?</li></ul>"""),

dict(slug="licensing-deals-biobucks", seo="Upfront, milestones, royalties: reading pharma deals", group="Deals and financing", tool="deal-value-calculator",
 title="Upfront, milestones, royalties: what a licensing deal is really worth",
 desc="Why a $1 billion licensing deal may bring $40 million. How to split a headline into what is paid now, what depends on success and what depends on sales.",
 short="Why a billion-dollar headline can mean forty million in the bank.",
 sources=[S_BIO],
 body="""<p class="lead">When a press release says that a deal is worth "up to" one billion dollars, the two most important words are the first two. Most of the money will only be paid if several unlikely things happen.</p>
<h2>The four parts of a deal</h2>
<ul><li><b>Upfront payment.</b> Paid at signing, and normally not returned. This is the only certain part, and the best sign of how much the buyer believes.</li>
<li><b>Development milestones.</b> Paid when the medicine reaches a step, such as the start of phase 3 or an approval.</li>
<li><b>Sales milestones.</b> Paid when yearly sales pass a line, for example 500 million dollars. They are often the largest item in the headline and the least likely to arrive.</li>
<li><b>Royalties.</b> A share of sales, often rising in steps. Headlines normally leave them out, although they can be the most valuable part of a successful medicine.</li></ul>
<p>Some deals add an equity investment or payment for research. A share purchase above the market price is partly an upfront payment with another name.</p>
<h2>Taking a headline apart</h2>
<p>An invented company licenses a phase 2 medicine. The release says "up to $800 million". Inside: 40 million at signing, 160 million for development and approval, and 600 million for sales. Use average odds and discount at 10 percent.</p>
""" + table("An invented deal, in millions of dollars", ["Part", "Headline", "Chance", "Paid in year", "Worth today"], [
 ["At signing", "40", "certain", "0", "40"], ["Start of phase 3", "30", "29%", "2", "7"], ["Approval", "130", "15%", "6", "11"],
 ["Sales above 500m", "200", "6%", "10", "5"], ["Sales above 1bn", "400", "2%", "12", "3"], ["<b>Total without royalties</b>", "<b>800</b>", "", "", "<b>65</b>"]]) + """
<p>The deal is worth about 65 million today, or eight cents for each dollar in the headline. Nobody has lied. The headline adds up everything that could happen, and the value asks how likely it is.</p>
<h2>What the upfront share tells you</h2>
<p>Divide the upfront payment by the headline. In our example it is 5 percent. A low share is normal for early science, where nobody knows much. For a medicine with good phase 3 results you would expect a much larger one. If the share is low although the data are said to be strong, the buyer may see a problem that the release does not mention.</p>
<h2>Terms that change the value</h2>
<ul><li><b>Who pays for the trials?</b> If the buyer takes over the cost of phase 3, this can be worth more to a small company than the upfront payment.</li>
<li><b>Territory.</b> Rights for one region leave the rest to sell again. Rights for the whole world do not.</li>
<li><b>Option or licence?</b> An option gives the buyer the right to decide later. Until then the seller holds a smaller payment and an uncertain partner.</li>
<li><b>Royalty reductions.</b> Contracts often cut the royalty when a generic arrives or when other patents must be licensed. A "double-digit royalty" can end as a single-digit one.</li>
<li><b>Return of rights.</b> Partners stop programmes for reasons of strategy. Check what the seller gets back, and in what state.</li></ul>
<h2>Where to look</h2>
<p>US-listed companies describe important agreements in a current report, Form 8-K, and in the notes to their quarterly accounts. The full contract may be filed as an exhibit, with the sensitive numbers blacked out. The accounts show what the press release does not: how much cash came in, and how much of it is counted as income now and how much later.</p>
<h2>Two honest sentences</h2>
<p>To compare deals, write two sentences for each. "The seller receives X now." "If the medicine is approved and sells Y, the seller will have received Z by year W." Deals that look alike in the headlines often look very different after that.</p>"""),

dict(slug="biotech-cash-runway", seo="Biotech cash runway: how to work it out", group="Reading a company", tool="cash-runway-calculator",
 title="Cash runway: how long can a biotech keep going?",
 desc="How to work out a biotech's runway from its accounts, what companies leave out when they quote it, and what usually happens when twelve months are left.",
 short="Work it out from the accounts, and know what the company's own figure leaves out.",
 sources=[("FASB Accounting Standards Codification 205-40, Going concern", ""), S_S3],
 body="""<p class="lead">Most biotechs have no product and no income. Their life is measured in months of cash. Runway is the simplest number in the accounts, and it explains more share sales than any scientific result.</p>
<h2>The calculation</h2>
<p>Add up cash, cash equivalents and short-term investments on the balance sheet. Divide by the cash that the company uses each quarter. Multiply by three to get months.</p>
<p>Take the cash used from the cash flow statement, under operating activities. Do not use the net loss. A loss contains items that cost no cash, such as share-based pay, and it can even turn into a profit when the value of old warrants changes.</p>
<h3>Worked example</h3>
<p>An invented company has 62 million dollars and used 15.5 million last quarter. That gives four quarters, or twelve months. But the quarter ended on 30 September and you read the report in the middle of November. Ten and a half months are left. If a phase 3 trial starts in January and doubles the spending, the true answer is nearer to eight.</p>
<h2>What the company's own figure leaves out</h2>
<p>Companies like to write that cash is "sufficient to fund operations into the second half of 2028". Read the small print around that sentence:</p>
<ul><li>Does it include money that has not arrived, such as a milestone or the rest of a loan?</li><li>Does it assume that a programme will be stopped or a partner found?</li>
<li>Does it cover the trial that everybody is waiting for, or only the time until it begins?</li><li>Is there a condition on a loan, such as a minimum balance? Cash that may not be used is not runway.</li></ul>
<h2>The twelve-month line</h2>
<p>Under US accounting rules, management must judge in every report whether there is substantial doubt that the company can meet its obligations for one year after the accounts are issued. If there is, the company must say so. This is the going-concern warning.</p>
<p>It does not mean that the company is about to close. Many carry the warning for years and raise money again and again. It does weaken them in any negotiation, because everybody at the table can read the same page.</p>
<h2>Why companies raise money early</h2>
<p>A company with eighteen months of cash can wait for a good day. One with five months takes the terms that it is offered. That is why many sell shares straight after good news, even when they do not need the money yet, and why the price often falls on the day of a success.</p>
""" + table("A rough reading of runway", ["Months left", "What it usually means"], [
 ["More than 24", "The company can choose when to raise, and can survive one failed trial"], ["12 to 24", "A raise is likely around the next result"],
 ["6 to 12", "Expect a going-concern warning, a loan, cuts or a sale of shares soon"], ["Under 6", "Terms are set by the investors. Look for warrants, a merger or the sale of a programme"]]) + """
<p>These bands are our own rule of thumb and not a standard.</p>
<h2>Runway and the next event</h2>
<p>The useful question is not how long the cash lasts. It is whether it lasts until the next event that can change the company's value, with six months to spare. A company whose cash ends in June, and whose trial reports in May, will raise money in the spring, whatever it says now.</p>
<h2>A five-minute check</h2>
<ol><li>Cash and short-term investments, from the balance sheet, with the date.</li><li>Cash used in operations in the last two quarters.</li><li>New debt and its conditions, from the notes.</li>
<li>The sentence on liquidity in the management discussion.</li><li>Any share sale after the end of the quarter, which companies report as a later event.</li></ol>
<p>Put the numbers in the calculator, add a rise in spending if a large trial is about to start, and compare the month with the date of the next result.</p>"""),

dict(slug="pipe-atm-registered-direct", seo="PIPE, ATM, registered direct: how biotechs raise money", group="Deals and financing", tool="offering-dilution-calculator",
 title="PIPE, ATM, registered direct: how small biotechs raise money, and who pays",
 desc="The common ways listed biotechs sell new shares, what warrants and pre-funded warrants do, the baby-shelf limit, and how to work out the dilution.",
 short="The ways listed biotechs sell shares, what warrants do, and how to count the dilution.",
 sources=[S_S3, S_REF],
 body="""<p class="lead">When a small company needs cash, it sells new shares. The names differ, and so do the speed, the price and the people who are allowed to take part. For existing shareholders the question is always the same: how much smaller is my slice, and what did we get for it?</p>
<h2>The main routes</h2>
""" + table("Four ways to sell new shares", ["Route", "How it works", "What to watch"], [
 ["Public offering", "Banks sell new shares to many investors, often overnight", "The discount to the last price"],
 ["Registered direct", "New, freely tradable shares go straight to a few chosen investors", "Warrants that come with the shares"],
 ["PIPE", "Private sale to investors by a listed company. The shares must be registered before they can be traded freely", "Who is buying. Known specialist funds have usually seen the data"],
 ["At-the-market programme (ATM)", "The company sells small amounts on the exchange over time at the current price", "Quiet and cheap. You see it only in the quarterly report"]]) + """
<h2>Warrants, and why they matter</h2>
<p>A warrant is the right to buy a share later at a fixed price. Investors in weak companies often receive one warrant, or even two, for each share they buy. If the price rises above the fixed price, they use the right and more shares appear. Good news then lifts the price less than it should, because everybody knows that new shares are waiting.</p>
<p>A <b>pre-funded warrant</b> is different. The investor has paid almost the whole price already, and the last cent is due on exercise. Funds use them to stay below an ownership limit. Count them as shares from the first day, even though the company's share count does not include them yet.</p>
<h3>Worked example</h3>
<p>An invented company has 30 million shares at 4.00 dollars. It sells 10 million new shares at 3.00 dollars, each with one warrant at 3.30 dollars. It receives 30 million dollars before fees.</p>
<ul><li>Existing holders owned everything and now own 30 of 40 million shares, or 75 percent.</li><li>If all the warrants are used, they own 30 of 50 million, or 60 percent.</li><li>The new shares were sold 25 percent below the last price, and the warrants came on top.</li></ul>
<h2>The baby-shelf limit</h2>
<p>The quickest registered sales use a short form, Form S-3. A company whose public float is below 75 million dollars may not sell more than one third of that float on this form in any twelve months. The public float is the value of the shares that are not held by insiders. This is the baby-shelf rule.</p>
<p>It explains odd amounts. A company with a float of 27 million can raise 9 million this way, and it may announce exactly that. It also explains sudden activity. When the share price jumps, the float grows, and room appears that was not there the day before.</p>
<p>The rule may not last. In 2026 the SEC proposed a reform of registered offerings that would remove the limit. On the date of our last check we had found no final rule, so the limit still has to be counted.</p>
<h2>Reading the announcement</h2>
<ol><li><b>How many shares now, and how many later?</b> Add shares, pre-funded warrants and ordinary warrants.</li><li><b>At what discount?</b> Compare with the closing price on the day before, and not with the price after the fall.</li>
<li><b>Who bought?</b> Insiders and specialist funds buying at the same price are a better sign than unnamed "institutional investors".</li>
<li><b>For how long?</b> Divide the net amount by the cash used each quarter. A raise that buys four months will be followed by another.</li><li><b>What is promised?</b> Companies often agree not to sell more shares for 60 or 90 days. Afterwards, they may.</li></ol>
<h2>Dilution is not always bad</h2>
<p>If a sale of shares pays for the trial that decides everything, 75 percent of a company with an answer can be worth more than all of a company without one. It is bad when it only pays for time. The test is simple: what will the company know at the end of this money that it does not know now?</p>"""),

dict(slug="eu-data-exclusivity-new-rules", seo="EU data exclusivity: 8+2+1 and the new rules for 2028", group="Patents and exclusivity", tool="eu-exclusivity-calculator",
 title="EU medicine exclusivity: the 8+2+1 rule, and what replaces it from December 2028",
 desc="How data and market protection work in the European Union today, what the new pharma law of December 2026 changes, which products are affected, and how SPCs fit in.",
 short="Today's 8+2+1 rule, the new law published in December 2026, and how SPCs fit in.",
 sources=[S_REG, S_DIR, S_COUNCIL, S_SPC, S_SPCREG],
 body="""<p class="lead">A new medicine in the European Union is protected by two systems that run side by side: patents, and a separate period of regulatory protection. The second one has just been rewritten. The new law was published on 3 December 2026, and for most medicines it changes nothing before the end of 2028.</p>
<h2>The rule today: 8 + 2 + 1</h2>
<ul><li><b>Eight years of data protection.</b> Counted from the first authorisation in the EU. During this time no other company can rely on the original maker's trial data to apply for a generic or a biosimilar.</li>
<li><b>Two years of market protection.</b> A generic can now be assessed and authorised, but not sold.</li>
<li><b>One more year</b>, if during the first eight years the medicine gains a new use that brings a significant clinical benefit.</li></ul>
<p>So the earliest normal date for a generic is ten years after authorisation, and eleven at most. Medicines for rare diseases have ten years of market exclusivity of their own.</p>
<h2>The new rule: 8 + 1, and extra years that must be earned</h2>
<p>The reform consists of Regulation (EU) 2026/2648 and Directive (EU) 2026/2649. Both entered into force in late December 2026. Most of the rules, including those on exclusivity, apply 24 months later, from 24 December 2028.</p>
""" + table("Regulatory protection before and after the reform", ["", "Current rules", "New rules"], [
 ["Data protection", "8 years", "8 years"], ["Basic market protection", "2 years", "1 year"],
 ["Extra years", "1, for a significant new use", "Up to 2, one year at a time, on conditions"], ["Normal maximum", "11 years", "11 years"],
 ["Basis", "Same for all", "Less at the start, more for medicines that meet public goals"]]) + """
<p>The extra years are linked to goals: meeting an unmet medical need, running comparative trials and applying early in the EU, or adding a new use with a significant benefit. For a company the baseline falls from ten years to nine, and it has to work to get back to ten or eleven.</p>
<p>For rare diseases, the flat ten years are replaced by a system with a nine-year base and a longer period for breakthrough products. The reform also creates a voucher worth one extra year for certain new antibiotics, which can be sold to another company.</p>
<h2>Which products are affected?</h2>
<p>The date of the application decides. Medicines whose application is filed before the new rules apply keep 8 + 2 + 1. A product authorised in 2024 keeps its ten or eleven years. A company that plans to apply around the end of 2028 should work out both versions before it chooses the month.</p>
<h2>Patents and SPCs run alongside</h2>
<p>A patent lasts twenty years from filing, and a medicine often needs ten or more of them to reach the market. A supplementary protection certificate, SPC, gives part of that time back. It adds at most five years, and patent and SPC together may not give more than fifteen years from the first authorisation in the European Economic Area. Studies in children under an agreed plan can add six months.</p>
<h3>Worked example</h3>
<p>An invented medicine has a patent filed on 1 June 2015 and is authorised on 1 June 2026. It applied in 2025, so the current rules count.</p>
<ul><li>Market protection ends on 1 June 2036, without an extra year.</li><li>The patent expires on 1 June 2035.</li><li>Eleven years passed between filing and authorisation. The rule takes off five, which leaves six, and the limit cuts this to five. The SPC runs until 1 June 2040.</li></ul>
<p>Here the SPC decides, and the change from ten to nine years would make no difference. For a medicine with a weak or old patent the regulatory protection decides, and then one year is worth a great deal. That is the group to look at when companies complain about the reform.</p>
<h2>Limits of a date</h2>
<p>SPCs are granted country by country, so dates differ. Courts can cancel patents early, and generics sometimes launch at risk. A calculated date is the start of the work and not its end. For a real decision, ask a patent attorney and read the act itself, which is linked below.</p>"""),

dict(slug="us-drug-exclusivity", seo="US drug exclusivity: 5, 7, 12 and 3 years explained", group="Patents and exclusivity", tool="us-exclusivity-calculator",
 title="US drug exclusivity: five, seven, twelve and three years explained",
 desc="The protections the FDA grants besides patents: new chemical entity, biologic, orphan, new clinical study and paediatric exclusivity, and how they combine.",
 short="The protections the FDA grants besides patents, and how they combine.",
 sources=[S_EX, S_PED, S_PEDBIO, ("USPTO and FDA, Drug patent and exclusivity study", "https://www.uspto.gov/sites/default/files/documents/USPTO_Drug_Patent_and_Exclusivity_Study_Report.pdf")],
 body="""<p class="lead">In the United States, patents come from the patent office and can be fought over in court. Exclusivity comes from the FDA with the approval. It cannot be challenged in the same way, and for some medicines it is the only protection that matters.</p>
<h2>The types</h2>
""" + table("FDA exclusivity at a glance", ["Type", "Length", "For", "What it blocks"], [
 ["New chemical entity (NCE)", "5 years", "Active ingredient never approved before", "Generic applications. With a patent challenge they may be filed after 4 years"],
 ["Biologic reference product", "12 years", "New biologics, such as antibodies", "Approval of biosimilars. Applications may be filed after 4 years"],
 ["Orphan", "7 years", "Diseases with fewer than 200,000 US patients", "The same drug for the same disease"],
 ["New clinical investigation", "3 years", "A new use, form or dose that needed new trials", "Approval of generics for that change only"],
 ["Paediatric", "6 months extra", "Studies in children requested by the FDA", "Added to protection that already exists"]]) + """
<p>A patent normally lasts twenty years from the filing of the application. Part of the time lost in trials and review can be restored, by up to five years, as long as no more than fourteen years remain after approval.</p>
<h2>They overlap, and the longest counts</h2>
<p>The periods are not added to one another. They start at approval and run at the same time. What matters is which one ends last, and what exactly it covers. Only the paediatric six months are truly an addition: they are placed on top of protection that is still running.</p>
<h3>Worked example: a tablet</h3>
<p>An invented tablet with a new active ingredient for a rare disease is approved on 10 March 2026. Its main patent runs until 1 January 2034. The company carries out the requested studies in children.</p>
<ul><li>NCE exclusivity: 10 March 2031, plus six months, gives 10 September 2031.</li><li>Orphan exclusivity: 10 March 2033, plus six months, gives 10 September 2033.</li><li>Patent: 1 January 2034, plus six months, gives 1 July 2034.</li></ul>
<p>The patent ends last. But a generic company may challenge it, and because of the four-year rule it can send its application with a challenge in March 2030. Expect the lawsuits then, and not in 2034.</p>
<h3>Worked example: a biologic</h3>
<p>The same dates for an antibody give a different picture. Twelve years lead to March 2038, and the children's studies to September 2038. For biologics the six months attach to the exclusivity and not to the patents. Here the FDA's protection lasts four years longer than the patent, which is a strong argument for developing biologics.</p>
<h2>Orphan exclusivity is narrow</h2>
<p>It protects the medicine for the rare disease, and not the disease for the company. A different medicine for the same disease can be approved at any time. The same substance can be approved for another disease. And if a rival shows that its version is clinically superior, the protection can fall.</p>
<h2>From the legal date to the real one</h2>
<p>The day on which a generic really arrives is often decided elsewhere:</p>
<ul><li><b>Settlements.</b> Many patent suits end with an agreed launch date, usually earlier than the last patent and later than the generic company wanted.</li>
<li><b>Later patents.</b> Companies protect new forms, doses and devices. Some of these patents hold and others do not.</li>
<li><b>The first generic.</b> The first company to challenge a patent successfully can gain 180 days in which no other generic is approved. Prices often fall deeply only after that.</li>
<li><b>Manufacturing.</b> For inhalers, injections and biologics, an approved competitor can still take years.</li></ul>
<h2>Where to look it up</h2>
<p>For small molecules the FDA publishes patents and exclusivity in the Orange Book. Biologics are in the Purple Book. Look for the product, and not only for the ingredient, and read the codes, which say which use is protected. Then read the latest annual report of the company, which often names the year in which it expects competition.</p>"""),

dict(slug="medicare-drug-price-negotiation", seo="Medicare drug price negotiation explained, 2026 to 2028", group="Prices", tool="gross-to-net-calculator",
 title="Medicare price negotiation: which drugs, which prices, from when",
 desc="How US Medicare negotiates drug prices, when a medicine becomes eligible, what was agreed for 2026, 2027 and 2028, and how to include it in a forecast.",
 short="When a medicine becomes eligible, what was agreed so far, and how to put it in a forecast.",
 sources=[S_CMS28, S_CMSG, S_KFF, S_DATA],
 body="""<p class="lead">Since January 2026 the US health programme for older people has paid negotiated prices for some of its most expensive medicines. Each year adds more. For a forecast this is now as important as the date of a patent.</p>
<h2>How a medicine gets on the list</h2>
<p>The Inflation Reduction Act of 2022 gave the agency CMS the power to negotiate. A medicine can be selected when it meets three conditions:</p>
<ol><li>It has been approved long enough: at least seven years for a small molecule and eleven for a biologic, counted to the day of selection.</li><li>No generic or biosimilar is on the market.</li><li>Medicare spends a great deal on it. CMS works down from the top of the list.</li></ol>
<p>Some medicines are left out, such as certain orphan drugs, products on which Medicare spends little, and products made from plasma. Small biotechs have an exception for a limited time. A law of 2025 widened the exclusion for orphan drugs, so lists made before then can be wrong.</p>
<p>The price takes effect about two years after the selection. This is why people speak of nine years for tablets and thirteen for biologics.</p>
<h2>What has been agreed so far</h2>
""" + table("The first three rounds", ["Prices apply from", "Selected", "What to know"], [
 ["1 January 2026", "10 medicines", "Medicines from the pharmacy (Part D)"], ["1 January 2027", "15 medicines", "Part D, including Ozempic and Wegovy"],
 ["1 January 2028", "15 medicines, 13 prices published", "First medicines given by doctors (Part B)"]]) + """
<p>The third round shows how a selection can change. CMS picked 15, one of them for a second negotiation. It published 13 prices. Two medicines dropped out because a generic or a biosimilar had arrived, and Botox is not treated as selected while a court case continues. CMS estimates that the 13 prices would have lowered net spending by about 45 percent, or 9.2 billion dollars, if they had applied in 2025.</p>
<h2>What the discount is measured against</h2>
<p>News reports often compare the new price with the list price and arrive at cuts of 60 or 70 percent. Medicare was not paying the list price before. It already received rebates. The real loss for the company is the difference between the new price and the old price after rebates, which is smaller. The 45 percent above is a comparison after rebates.</p>
<h2>Putting it into a forecast</h2>
<p>An invented tablet sells for 2 billion dollars a year in the US. About 40 percent of this is Medicare, so 800 million. Suppose the negotiated price is 35 percent below the old net price.</p>
<ul><li>Medicare sales fall by 280 million dollars.</li><li>Total US sales fall by 14 percent, and not by 35.</li><li>Add a small loss elsewhere if other payers use the public price as an argument.</li></ul>
<p>Then set the year next to the patent. If generics arrive in the same year, as for several large medicines, the negotiation takes only a few months of sales. If it comes five years earlier, it takes a large part of the value.</p>
<h2>Why tablets and biologics are treated differently</h2>
<p>The gap of four years between the two groups influences research. A company that can choose between a tablet and an antibody for the same disease has one more reason for the antibody. Supporters of a change call this the pill penalty and want the same period for both. Others answer that a longer wait would cost patients and taxpayers a great deal. Proposals have been made in Congress, so check the current state before you build a ten-year plan on today's rule.</p>
<h2>A checklist for one medicine</h2>
<ol><li>When was the <em>active ingredient</em> first approved? Later forms and strengths are normally counted together with it.</li><li>Is it a small molecule or a biologic under US law?</li><li>Does it have only orphan uses?</li><li>What share of its sales goes through Medicare?</li><li>Will a generic be on the market before the decision?</li></ol>
<p>Our table of best-selling medicines marks the year in which we expect each one to lose US exclusivity, which is the first half of the comparison.</p>"""),

dict(slug="gross-to-net-explained", seo="Gross-to-net in pharma explained with an example", group="Prices", tool="gross-to-net-calculator",
 title="Gross-to-net: why a $1,000 medicine may bring in $450",
 desc="Where the money goes between a US list price and a drugmaker's net sales: commercial rebates, Medicaid, 340B, distribution fees and copay help, with a worked example.",
 short="Where the money goes between the US list price and the company's net sales.",
 sources=[("Medicaid.gov, Medicaid Drug Rebate Program", "https://www.medicaid.gov/medicaid/prescription-drugs/medicaid-drug-rebate-program"), ("HRSA, 340B Drug Pricing Program", "https://www.hrsa.gov/opa")],
 body="""<p class="lead">The price of an American medicine that you read in the news is almost never the price that the manufacturer receives. The distance between the two is called gross-to-net, and for some products it takes more than half.</p>
<h2>From list to net</h2>
<p>The list price in the United States is the wholesale acquisition cost, WAC. It is what a wholesaler pays before discounts. Then the deductions begin:</p>
<ul><li><b>Commercial rebates.</b> Companies that manage drug benefits for insurers decide which medicine is preferred. Manufacturers pay them a rebate for a good place on the list. Where several similar medicines compete, as with insulin, rebates can be very large.</li>
<li><b>Medicaid.</b> The programme for people on low incomes receives a rebate by law. For most branded medicines it is at least 23.1 percent of the average manufacturer price, and more if the price has risen faster than inflation.</li>
<li><b>340B.</b> Hospitals and clinics that treat many poor patients buy at a reduced price, which is calculated from the same Medicaid rebate.</li>
<li><b>Medicare.</b> Rebates, discounts set by law and, since 2026, negotiated prices for some medicines.</li>
<li><b>Fees and help for patients.</b> Distribution fees, discounts for quick payment and cards that cover the patient's share.</li></ul>
<h2>A worked example</h2>
<p>An invented medicine has a list price of 1,000 dollars. Of its volume, 15 percent goes to Medicaid at a 55 percent discount and 15 percent to 340B hospitals at 50 percent. The other 70 percent carries an average rebate of 40 percent.</p>
""" + table("From list price to net price, per package", ["Step", "Calculation", "Left"], [
 ["List price", "", "$1,000"], ["Average rebate", "15% of 55, plus 15% of 50, plus 70% of 40, is 43.75%", "$562"],
 ["Distribution fees of 5%", "562 times 0.95", "$534"], ["Help with patients' share, 6%", "534 times 0.94", "$502"]]) + """
<p>The company reports about 502 dollars for each package, half of the list price. Raise the commercial rebate to 50 percent, as in a crowded market, and the result is about 440.</p>
<h2>Why prices can rise while income falls</h2>
<p>If a company raises the list price by 5 percent and gives 8 percent more in rebates, the newspapers report an increase and the company earns less. This is why you should never compare list prices between companies, and why careful companies report the change in net price separately.</p>
<h2>What it means for patients</h2>
<p>Patients often pay a share of the list price and not of the net price. Somebody with a high deductible may pay the full 1,000 dollars at the counter for a medicine that brings its maker 500. The rebate goes to the insurer or the company that manages the benefits. It may lower everybody's premium, and it does not help the person who is standing in the pharmacy.</p>
<h2>How to find it in the accounts</h2>
<ul><li>Look in the annual report for a table of sales deductions. Large companies show gross sales, each type of deduction and net sales.</li><li>Compare the percentage over several years. A rise of three or four points a year usually means competition.</li>
<li>Look for "changes in estimates". Companies estimate rebates before the bills arrive. When an old estimate was too high, the correction raises this quarter's sales without one extra patient.</li></ul>
<p>The last point deserves attention. A quarter that beats expectations because of a rebate correction is not a better quarter. Good analysts take it out, and honest companies name it.</p>
<h2>Outside the United States</h2>
<p>Europe has gross-to-net too. It simply looks different. A public price is set or negotiated by the state, and then come confidential discounts for hospitals, rebates required by law, and in several countries a payback, when total spending passes a limit. A company that sells in Greece, Italy or Portugal can lose more through paybacks than through the price itself. Public European prices are therefore as poor a guide to income as American list prices.</p>
<h2>Three questions for any forecast</h2>
<ol><li>Is this price before or after deductions?</li><li>Which share of patients is in Medicaid, 340B and Medicare?</li><li>How many competitors will fight for the same place on the list in three years?</li></ol>"""),

dict(slug="drug-recall-classes", seo="Drug recall classes 1, 2 and 3 in the US and EU", group="Regulators", tool="",
 title="Drug recalls: what class 1, 2 and 3 mean in the US and the EU",
 desc="How regulators grade recalls, who decides how far a recall reaches, why most are not dangerous, and what a recall means for the company behind it.",
 short="How regulators grade a recall, how far it reaches, and what it means for the company.",
 sources=[S_REC, S_RECEU, S_RECEU2],
 body="""<p class="lead">Recalls are routine. Most of them remove one batch because of a fault that will hurt nobody. A few are urgent. The class tells you which kind you are looking at, and the level tells you how far it reaches.</p>
<h2>Three classes, two systems</h2>
""" + table("How the risk is graded", ["Class", "United States (FDA)", "European Union"], [
 ["1", "Reasonable probability of serious harm or death. Urgent", "Potentially life-threatening or a serious risk to health"],
 ["2", "Temporary or reversible effects. Serious harm is unlikely", "Could cause illness or mistreatment, but not life-threatening or serious"],
 ["3", "Not likely to cause harm. For example, a small labelling error", "Unlikely to cause harm. Recalled for other reasons"]]) + """
<p>The two scales look alike and should not be mixed. In the US the FDA gives the class after the recall has begun, sometimes weeks later. In the EU the national authority classifies the defect first, and serious cases are sent to the other countries through a rapid alert. EU guidance on classifying quality defects was revised in 2026 and now sets time limits for the different types.</p>
<p>According to the FDA, most drug recalls are class II.</p>
<h2>How deep does it go?</h2>
<p>A recall has a level as well as a class. The level says who must send the product back:</p>
<ul><li><b>Wholesale.</b> Stocks are returned by distributors.</li><li><b>Pharmacy or hospital.</b> Packages are removed from shelves. Patients keep what they have.</li><li><b>Patient.</b> The public is asked to check and return packages. This is rare, and reserved for real danger.</li></ul>
<p>The two do not always go together. A class 2 defect in a medicine that patients inject at home may reach them, while a class 1 defect found before sale may not.</p>
<h2>What goes wrong</h2>
<p>The reasons come back again and again: bacteria in a product that should be sterile, particles in an injection, too much or too little active ingredient, tablets that dissolve too slowly, impurities, a wrong label or leaflet, and breaks in the cold chain. In the last case the product may be perfectly good, and nobody can prove it.</p>
<h2>If you take the medicine</h2>
<p>Do not stop on your own because of a headline. For many illnesses, stopping is more dangerous than the defect. Check the batch number on the package against the official notice, and ask your pharmacist or doctor. Official notices are published by the FDA and by the medicines agency in each European country.</p>
<h2>What a recall means for a company</h2>
<p>A single batch costs little. Look for signs of something larger:</p>
<ol><li><b>Repetition.</b> Several recalls from one site in a year point to a quality system that does not work.</li><li><b>The same cause at different products.</b> This suggests shared equipment or a supplier.</li>
<li><b>What follows.</b> Inspection findings, then a warning letter, then a ban on imports is a path on which every step costs more.</li><li><b>Dependence.</b> If one factory makes the company's most important product, or the only supply in a country, a pause is serious even if the defect is small.</li>
<li><b>Who owns the factory?</b> Many companies use contract manufacturers. One problem there can hit several brands at once.</li></ol>
<h2>Shortage is often the larger harm</h2>
<p>When a product has few makers, removing it can leave patients without treatment. Regulators weigh this. They sometimes allow an affected batch to be used under conditions, for example with a filter, because the alternative is nothing at all. A notice that reads as lenient may be the result of exactly that calculation.</p>
<h2>How to read a notice in one minute</h2>
<p>Look for five things: product and strength, batch numbers, reason, class and level. If the reason is missing, it has usually not been confirmed yet. And note the date, because old notices keep circulating on social media for years.</p>"""),

dict(slug="how-to-read-pharma-results", seo="How to read pharma quarterly results in ten minutes", group="Reading a company", tool="loss-of-exclusivity-calculator",
 title="How to read a drugmaker's quarterly results in ten minutes",
 desc="Where to look first in a pharma results release: constant currency, core profit, product tables, one-off items, guidance and the medicines about to lose protection.",
 short="Where to look first, and which figures are there to flatter.",
 sources=[S_DATA, ("SEC, EDGAR full text search for company filings", "https://www.sec.gov/edgar/search/")],
 body="""<p class="lead">A results release runs to forty pages, and the first is written by people whose job is to please you. Read it in a different order. The product table comes before the headline.</p>
<h2>Minute 1 to 3: the product table</h2>
<p>A large drugmaker is a collection of products with different ages. Total growth hides that. Find the table of sales by product and mark three groups: those growing by more than 20 percent, those that are large and stable, and those that are shrinking.</p>
<p>Then ask how much depends on the largest one. In our data for 2025, Keytruda earned 31.7 billion dollars for Merck & Co. Everything the company says about the future has to be read next to the year in which that product loses protection.</p>
<h2>Minute 4: currency</h2>
<p>A Swiss or Danish company sells in dollars and reports in its own money. When the dollar falls, reported sales fall, although no patient has stopped treatment. Look for growth "at constant exchange rates", often shortened to CER. Use it to judge the business. Use the reported figure to judge what shareholders received.</p>
<h2>Minute 5: which profit?</h2>
""" + table("Three kinds of profit", ["Name", "What it shows", "Be careful"], [
 ["Reported (GAAP or IFRS)", "Everything, by the official rules", "One write-down can turn a good quarter into a loss"],
 ["Core, adjusted or non-GAAP", "Without items the company calls unusual", "Each company chooses what to leave out"], ["Free cash flow", "Money that really came in", "Jumps with taxes and payments for deals"]]) + """
<p>Adjusted profit is useful and also convenient. Look for the page that leads from one to the other. If restructuring is "unusual" every year for ten years, it is a normal cost. Payments for new medicines in development are treated differently from company to company, so compare like with like.</p>
<h2>Minute 6: what will not come back</h2>
<p>Look for events that helped this quarter only:</p>
<ul><li>wholesalers that filled their stocks before a price rise,</li><li>a correction of old rebate estimates,</li><li>a large order from a government, common with vaccines,</li><li>income from the sale of a product or a legal settlement.</li></ul>
<p>The opposite happens too. A weak first quarter in the US is often seasonal, because insurance starts again in January.</p>
<h2>Minute 7 to 8: guidance</h2>
<p>The most important sentence is usually the forecast for the year. Compare it with the last one, word for word. "Expects growth in the high single digits" instead of "high single to low double digits" is a cut, even if the title says "confirms outlook". Check whether the change comes from the business, from currencies or from a purchase.</p>
<h2>Minute 9: the next hole</h2>
<p>For each large product, note the year in which protection ends and what is ready to replace it. Small molecules fall quickly in the US. In the model behind our table, a tablet keeps about 60 percent of its sales in the first year and 28 percent in the second. A biologic falls more slowly. A company that loses 10 billion of sales in 2028 needs products that exist already today, because anything in phase 1 will come too late.</p>
<h2>Minute 10: what is missing</h2>
<p>Compare the list of projects in development with the one from last quarter. Projects that failed are often removed without a word, or appear in a table at the back. Look for a product that used to have its own line and is now under "other". Silence is information.</p>
<h2>What to ignore</h2>
<ul><li>Whether the company "beat expectations" by one percent. Expectations are an average of forecasts and not a measure of quality.</li><li>Quotations from the chief executive.</li><li>Peak sales estimates without a year, a patient number or a price.</li></ul>
<h2>Write three lines</h2>
<p>End with three lines of your own: what is growing and why, what is about to shrink and when, and what has to go well in the next twelve months. Keep them. Next quarter they will tell you more than the press release."""),
]
GUIDES[-1]["body"] += "</p>"
