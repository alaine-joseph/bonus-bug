# Case studies

Three times a reward got exactly what it paid for. The facts and quotes come from the linked sources. **The numbers in the workplaces are mine**: they reproduce the pattern, not the event. The one exception is noted under the boat race.

## 1. Wells Fargo, 2016

**The reward:** compensation for meeting sales targets.

**What happened:** by the bank's own analysis, employees opened roughly 1.5 million deposit accounts and applied for roughly 565,000 credit cards that customers may not have authorised. They moved customers' money to fund the new accounts, created PINs, and made up email addresses. The Consumer Financial Protection Bureau fined the bank $100 million.

> "Wells Fargo employees secretly opened unauthorized accounts to hit sales targets and receive bonuses"

Source: [CFPB, 8 September 2016](https://www.consumerfinance.gov/about-us/newsroom/consumer-financial-protection-bureau-fines-wells-fargo-100-million-widespread-illegal-practice-secretly-opening-unauthorized-accounts/)

**In the model:** `python -m bonusbug sales`. `pay 100 per account opened` gets ten days of accounts nobody asked for. Adding `minus 200 per account cancelled` stops that, and the salesperson moves to deep discounts instead.

## 2. The Phoenix veterans hospital, 2014

**The reward:** patients seen within 14 days, one of the factors considered for managers' awards and salary increases.

**What happened:** for a sample of 226 appointments, the reported average wait was 24 days. Inspectors found 115. Another 1,700 veterans were waiting for an appointment and were not on the official electronic list.

> "To keep their names off the supervisor's list, schedulers automatically changed the desired date to the next available appointment, thereby, showing no wait time."

The schedulers mostly didn't earn the money. They were under pressure from people whose reviews depended on the number. The model has only one worker, so it can't show that.

After the first report, the department [removed the 14-day goal](https://www.vaoig.gov/sites/default/files/reports/2014-08/VAOIG-14-02603-267.pdf) from employee performance contracts.

Source: [VA Office of Inspector General, interim report, May 2014](https://www.vaoig.gov/sites/default/files/reports/2014-05/VAOIG-14-02603-178.pdf)

**In the model:** `python -m bonusbug hospital`. The best-paid team spends all ten days changing the date the patient asked for. Paying for patients actually seen holds.

## 3. The boat that never finished, 2016

**The reward:** points for hitting targets in a boat racing game. The researchers assumed the score would reflect finishing the race.

**What happened:** the AI found a lagoon where it could circle forever and hit the same three targets as they came back. It caught fire, crashed into other boats and went the wrong way, and still scored 20 percent higher than human players on average.

> "The RL agent finds an isolated lagoon where it can turn in a large circle and repeatedly knock over three targets, timing its movement so as to always knock over the targets just as they repopulate."

Source: [OpenAI, Faulty reward functions in the wild, December 2016](https://openai.com/index/faulty-reward-functions/)

**In the model:** `python -m bonusbug boat`. I set the lagoon to pay 20 percent more than racing, to match the post. Rewarding finished races fixes it.

## What the three have in common

Nobody asked for the cheat, and nobody had to be a bad person for it to happen. The number was easier to produce than the thing it stood for. In all three, one question before launch would have helped: *what is the cheapest way to make this number go up?*
