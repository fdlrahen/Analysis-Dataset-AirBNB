# Analysis-Dataset-AirBNB
A Power BI dashboard and Python workflow that analyzes Airbnb listings in Hawaii to answer one business question: **where and at what price do short-term rentals earn the most per available night?**
# Short-Term Rental Market Analysis: Hawaii (Inside Airbnb)
## Business questions

1. What is the typical nightly price by island and area?
2. How often are listings occupied?
3. Which islands and room types earn the most revenue per available night (RevPAR)?
4. Does a higher price mean higher revenue, or does lower occupancy cancel it out?
5. When are the busy and quiet months?

## Data

- **Source:** [Inside Airbnb](https://insideairbnb.com/get-the-data/), Hawaii, scraped September 19-21, 2026.
- **Files used:** `listings.csv` (38,779 listings), `reviews.csv` (review dates, used as a demand proxy for seasonality).
- **Note on `calendar.csv`:** this release has no price column, so it could not be used for price seasonality. It only shows future availability, which is affected by how far ahead guests book.
- **Raw data is not included in this repository.** Inside Airbnb's data policy does not allow republishing the data. Please download it from the source above.

## Data preparation

| Step | What was done | Result |
|---|---|---|
| Select columns | Kept 18 of 90 columns (location, room type, price, availability, reviews, estimated occupancy and revenue) | Smaller, faster model |
| Parse price | Removed `$` and `,`, converted text to decimal number using US locale | Correct numeric prices |
| Remove missing prices | Dropped listings without a price | 3,654 listings removed |
| Remove outliers | Dropped listings priced above $5,000 per night (clearly data-entry errors, max was above $90,000) | 389 listings removed |
| Keep active listings | Kept listings with at least one review in the last 12 months | 22,427 listings remain |

The active-listing filter matters: 12,309 of the 34,736 listings with a valid price had zero estimated occupancy, which pulled the average occupancy down to about 15%. With active listings only, occupancy is about 23%.

## Metric definitions

| Metric | Formula | Meaning |
|---|---|---|
| ADR (Avg Daily Rate) | Estimated revenue ÷ estimated occupied nights | Average price actually earned per occupied night |
| Occupancy Rate | Estimated occupied nights ÷ (number of listings × 365) | Share of available nights that were booked |
| RevPAR | Estimated revenue ÷ (number of listings × 365) | Revenue per available night. Equals ADR × Occupancy Rate |

DAX measures used in Power BI:

```
Avg Daily Rate = DIVIDE(SUM(listings[estimated_revenue_l365d]), SUM(listings[estimated_occupancy_l365d]))
Occupancy Rate = DIVIDE(SUM(listings[estimated_occupancy_l365d]), COUNTROWS(listings) * 365)
RevPAR = DIVIDE(SUM(listings[estimated_revenue_l365d]), COUNTROWS(listings) * 365)
```

Occupancy and revenue are **estimates provided by Inside Airbnb**, not actual booking records.

## Key findings

| Island | Avg price | Occupancy | RevPAR | Avg rating |
|---|---|---|---|---|
| Kauai | ~$603 | ~20% | ~$104 | ~4.8 |
| Honolulu | ~$367 | ~31% | ~$103 | ~4.8 |
| Hawaii (Big Island) | ~$424 | ~23% | ~$80 | ~4.8 |
| Maui | ~$555 | ~17% | ~$73 | ~4.8 |

<!-- TODO: check these numbers against your final dashboard and update if they differ -->

**Finding 1: Kauai and Honolulu reach similar RevPAR by different routes.**
Kauai earns through high prices with low occupancy, while Honolulu earns through low prices with the highest occupancy.
*Possible reason:* Honolulu demand looks more price-sensitive, while Kauai depends on guests willing to pay more. Ratings are almost identical across islands, so quality alone does not explain the price gap.
*Recommendation:* test a small price increase in Honolulu (occupancy is high, so there may be room) and a small decrease in Kauai, then monitor occupancy and RevPAR.

**Finding 2: Maui has a high price but the lowest RevPAR.**
Its average price is second highest, yet occupancy is the lowest of the four islands.
*Possible reason:* prices are high enough to reduce the number of booked nights.
*Recommendation:* run a controlled price test (for example, a lower price on a sample of listings) and compare occupancy before and after.

**Finding 3: Private rooms in Kauai perform well compared to Maui.**
Kauai private rooms show higher RevPAR and a lower average price than Maui private rooms.
*Caution:* the sample is small (about 160 listings), so treat this as a hypothesis, not a conclusion.
*Recommendation:* check minimum-night rules before changing them, then test shorter minimum stays and see if occupancy rises.
<!-- TODO: verify the Finding 3 numbers in your dashboard (filter room_type = Private room) -->

## Seasonality

<!-- TODO: after running summarize_reviews.py, add the monthly chart screenshot and 2-3 sentences:
     which months are above the 8.3% line (busy), which are below (quiet), and what you would recommend for pricing. -->

Seasonality is estimated from the number of guest reviews per month, using 2022 onward (2020-2021 are skipped because of the pandemic). Each month is shown as a share of its year, so a perfectly flat year would be 8.3% per month.

## Limitations

- Occupancy and revenue are Inside Airbnb estimates, not real bookings.
- The data is a single snapshot (September 2026), so it cannot show year-over-year change.
- The data has no cost information, so this analysis is about **revenue**, not **profit**.
- Review counts are a proxy for demand because only some guests leave reviews.
- Only listings that are active today are included, so closed listings are not represented.
- Review ratings are almost identical across islands, so they are a weak signal for quality differences.

## Tools

Power BI Desktop (Power Query, DAX), Python (pandas), SQL <!-- TODO: add SQL only after the queries are done -->

## Repository structure

```
├── README.md
├── python/
│   ├── summarize_calendar.py   # summarizes the calendar file in chunks (low memory)
│   └── summarize_reviews.py    # monthly review counts per island for seasonality
├── sql/                        # TODO: queries for the same metrics
└── screenshots/                # dashboard images
```

The Power BI file (`.pbix`) is not included because it stores a copy of the Inside Airbnb data.

## How to reproduce

1. Download `listings.csv` and `reviews.csv` for Hawaii from Inside Airbnb and place them in one folder.
2. Install pandas: `python -m pip install pandas`
3. Run `python summarize_reviews.py` to create `monthly_reviews.csv`.
4. In Power BI, load `listings.csv`, apply the cleaning steps above, and create the three measures.

## Author

Ardiva Nugraheni Fadlilah · [Portfolio](https://ardivanf.site) · [LinkedIn](https://linkedin.com/in/ardivafadlilah)
