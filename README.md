# Mostly air

> **Which part of an air fryer should be made in India first?** The big, cheap shell. Choosing by payback saves ₹9.6 crore, against ₹7.4 crore for the dearest part first.

A brand imports its air fryers, and every container carries mostly air. Now it wants to make them in India. It has two teams and two years, and nine parts to choose from. Which parts come first?

**[Take the air fryer apart](https://harshpaswanpro.github.io/mostly-air/)**

![An air fryer taken apart between granite boulders, next to shipping containers](assets/fryer.jpg)

**Plan two years.** Each time a team is free, choose the part that will be made in India next, or leave the rest imported. The containers in the yard show how much still comes by sea. Then compare four rules.

![Choosing the next part](assets/choose.jpg)
![One rule month by month, with the parts made in India in green](assets/compare.jpg)

## Why I made it

In December 2026 a home appliance brand from Hyderabad [raised ₹250 crore](https://inc42.com/buzz/home-appliances-brand-solara-bags-%E2%82%B9250-cr-for-manufacturing-offline-expansion/), partly to build its own manufacturing. Until now it has [relied on others to make its products](https://www.retailtribe.in/consumer-brands/hyderabad-brand-solara-modern-indian-kitchen). I asked myself where such a brand should start. I do not know its suppliers, its costs or its plan.

## What it found

Average of 400 simulated futures, 10,000 air fryers a month, after paying for the moulds:

| Which part goes next | Saved in two years | Cost still imported at the end |
|---|---|---|
| Dearest part first | ₹7.4 crore | almost none |
| Cheapest mould first | ₹6.7 crore | almost none |
| Biggest part first | ₹8.8 crore | 2% |
| **Best payback, then stop** | **₹9.6 crore** | **45%** |

- **The dearest part is a poor start.** The control board costs the most, but making it here saves about ₹7 a piece. The outer shell costs less and saves about ₹125, because it ships air and pays duty.
- **Making everything here is not the cheapest plan.** The best rule leaves the board, the motor and the heating coil abroad.
- **A simple rule, "biggest part first", gets 92% of the best result** without any calculation.
- **When sea freight triples,** the order hardly changes, but every month of delay costs more.

![What each part costs today and what is saved by making it here](assets/parts.png)

## How it works

- `src/local/model.py` adds up price, import duty, container space, local price, moulds and approval time for each part, month by month.
- The payback rule takes the money that a part still saves until month 24, minus its mould, for each month of a team. It works this out again after every choice.
- Freight, demand, local prices and delays are random in each future. The rules only see the plan.
- `web/` runs the same model in the browser. A test checks that it matches Python.

```
pip install -e ".[dev]"
python -m local        # writes reports/, assets/parts.png and web/data.json
pytest -q
npm install && npm run build
```

## Limits

Every price, mould, duty and sales figure is my guess (`config.yml`). Safety approval, warranty costs, stock and the wish not to depend on one country are left out, and each of them could change the order. A real plan would start by taking one air fryer apart, weighing and measuring each part, and asking three local suppliers for a price.

A practice project by Harsh Paswan. Not connected to any company.

**[See all my projects](https://harshpaswanpro.github.io/)** in one room.
