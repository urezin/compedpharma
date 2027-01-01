# CompePharma newsroom handbook

Stories live in `news_data.py` (newest first). The front page, story page, topic page, RSS, news sitemap and the daily email pick them up by themselves. A push to `main` publishes them on Render in about 5 minutes.

## What is a story
A story has to add something to the document it is based on: a comparison, a calculation, a pattern across several documents, or figures from our own database (`reports/top100_2025.json`). If it does not, it stays in the newswire. Google refused ads on this site once (December 2026) because it was full of short AI rewrites of press releases. One good story is worth more than five thin ones. **If there is no good story today, publish nothing.**

Good starting points: quarterly results read against the database, an FDA decision and what it changes for rivals, a deal measured with the deal calculator, a price or patent event, a pattern in the FDA's approval list, what the week ahead holds and why it matters, a forecast of ours that turned out wrong.

## Facts
- Work from primary records: SEC filings, company announcements, FDA, EMA, CMS, EUR-Lex. Trade press only to find a lead. Link only to primary records and our own pages; name other sources without a link.
- Open every source you cite. Check each figure, date, unit and name against it. Do the arithmetic in Python, not in your head.
- Do not copy sentences. Do not quote people unless the quote is in the source, and then keep it under 15 words.
- Say what is our estimate. Say when two sources disagree or when we could not confirm something.
- No advice to buy or sell, no price targets, no medical advice. Nothing about private individuals.
- Conflict of interest: do not write stories about Samsung Bioepis, its products or their direct rivals. Leave those to the editor.

## Words
Plain English for a reader who did not study finance or pharmacy. Explain each technical term the first time. Short sentences, subject and verb first. No en or em dashes, no "X, not Y" constructions, no hype. 400 to 800 words plus at least one table. End with "What to watch".

## The entry
Copy an existing entry. Fields: `slug`, `title` (up to 95 characters, says what happened), `seo` (up to 60), `dek` (110 to 200), `date`, `topics`, three `points`, `sources`, `rel` (two guide slugs), `tool` (one calculator slug), `body`, and `art`.

`art` needs no drawing code: choose a `kind` (columns, bars, slope, tablets, month) and a `tone` (butter, cobalt, mint, lilac, coral, ink, sky, foil) that differs from the last two stories, and give it the numbers that are in the text. `label` describes the chart for people who cannot see it. Look at the picture before publishing: nothing may overlap or be cut off.

## Before publishing
1. `python scripts/news_images.py` makes the share picture. Look at it.
2. `python scripts/check_stories.py` must say "all checks pass".
3. Read the story once more against its sources.
4. If a published story was wrong, correct it, and say what was changed at the top of its text.

## Results of listed companies
`stocks_data.py` holds our reading of each company's latest quarter (EARNINGS). When a company in LISTED reports, replace its entry: the headline line, four to six rows from the release, what went well, what to be careful about, the forecast (old and new), what to watch next, and the source. Use the company's own release or filing only. Never write buy, sell, hold, cheap, expensive, a price target or a prediction of the share price. The stock picker is arithmetic on stated facts and must stay that way.

## Story pictures
Lists and the front page show an illustration from `news_pics.py` (pen, bottle, deal, stamp, calendar, cliff, flask, gavel), chosen from the story's first topic. To choose another, add `pic="flask"` (or another name) to the story's `art`. The story page and the share picture keep the chart. Use gavel for court cases and flask for research and trial results.
Give every story a key figure for its picture: `big="89"` (at most 7 characters) and `cap="new medicines backed by the EMA committee in 2026"` (at most 60 characters) inside `art`. Cover the EMA as well as the FDA: the monthly CHMP meeting notes (new medicines, new uses, negative opinions, running totals) and PRAC safety recommendations are primary sources.
