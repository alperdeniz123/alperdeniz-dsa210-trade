# Red and Green Days of My Life

DSA210 Term Project, Sabancı University
Alper Deniz

## The Idea

I invest through Midas and I check the app many times a day. When my portfolio is up I'm in a good mood, and when it's down I feel it for the rest of the day. I think it changes more than my mood: on bad days I probably order food, stay home and sleep worse. For this project I want to check if that's actually true.

Research question: **Do my financial investments affect my life quality?**

## What I Expect

- H0: My daily portfolio performance is not related to my food orders, sleep or the places I go.
- H1: On days my portfolio goes down, I order more food, sleep less and go out less.

## What I'm Measuring

On one side is my portfolio, and on the other side are a few things that show how my day went. All the data is mine.

Portfolio:

- Midas: daily change in % and TL, and whether the day was up or down. If Midas doesn't give daily values, I'll calculate them from my transaction history and the closing prices of the stocks I hold.

Daily life:

- Food delivery: order history from Yemeksepeti, Getir and Trendyol Yemek (orders per day, money spent, late-night orders)
- Sleep: hours slept each night, from my phone or watch
- Going out: Google Maps Timeline (number of places visited, hours spent outside home)

I might add one of these too:

- Screen time (Screen Time / Digital Wellbeing): total minutes and number of pickups
- Spotify: listening minutes and the average valence (how happy the songs sound) per day

I'll also add weekday/weekend and the daily direction of BIST 100, so I can see if it's my portfolio or the whole market having a bad day.

Everything goes into one table, one row per day.

## How I'll Test It

1. Compare up days and down days for each life signal using box plots, then a t-test or Mann-Whitney U test.
2. Check if bigger moves have bigger effects with Pearson and Spearman correlation between the daily % change and each signal.
3. Shift the life data by one day, since a bad day in the market might only show up in that night's sleep or the next day's orders.
4. Label "bad days" (little sleep, more orders, staying home) and try to predict them with logistic regression and random forest.

Tools: Python, pandas, matplotlib, seaborn, scipy, scikit-learn

## Possible Problems

- It's only my data, so the results are about me, not investors in general.
- Even if there's a relationship, it doesn't prove causation. Exams, weather or plans with friends can affect both.
- Borsa is closed on weekends and holidays, so those days have no portfolio change. I'll either drop them or use the last trading day.
- Sleep and location data may have gaps on days I didn't have my phone or watch with me.

## Plan

- December: export the data and build the daily table
- Late December: first plots and exploration
- Early January: hypothesis tests
- Mid January: prediction models
- End of semester: final results

## Repo

```
alperdeniz-dsa210-trade/
├── README.md
├── data/
├── notebooks/
└── figures/
```

## Findings

Will be added later in the semester.
