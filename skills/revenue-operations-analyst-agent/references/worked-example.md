# Worked example: five exports, twelve people

Invented founder, invented people. The files are in `examples/` in the repo.

```text
$ python3 scripts/one_list.py --forms form.csv --calls calendar.csv --paid payments.csv --news newsletter.csv --crm crm.csv
forms form.csv: 10 of 10 rows read
calls calendar.csv: 3 of 3 rows read
paid  payments.csv: 5 of 5 rows read
news  newsletter.csv: 4 of 4 rows read
crm   crm.csv: 5 of 5 rows read

27 rows are 12 people. 4 buyers.

1. SAID STOP, STILL ACTIVE (1). Take them out today, before the next message goes anywhere.
  said stop in newsletter.csv line 3, still active in crm.csv line 3

2. TRIED TO PAY, IT FAILED, NEVER PAID (1). The warmest people you have. Write today with a new payment link.
  payments.csv line 6, 2026-11-21

3. PAID, BUT YOU STILL SELL TO THEM (1). Mark them as customers.
  payments.csv line 5: still 'proposal sent' in crm.csv line 4

4. ASKED, AND ARE IN NO OTHER LIST (3). Newest first. Did anybody answer?
  form.csv line 11, 2026-12-28
  form.csv line 10, 2026-12-15
  form.csv line 7, 2026-10-19

5. LOOK: SAME NAME, TWO ADDRESSES (1). Often one person who paid with another address. Not joined, you decide.
  form.csv line 4 and payments.csv line 4: one of them paid

6. TWICE IN YOUR CRM (1). Keep the older one, move the notes.
  crm.csv line 4 = crm.csv line 5

7. WHERE THE BUYERS FIRST CAME FROM, all lists together:
  source                people  buyers       money
  not known                  2       1    1,190.00
  search                     3       2      980.00
  podcast                    3       1      490.00
  no buyer yet: ad (4)
  For 1 of 4 buyers no list says where they came from. Ask them: "How did you first hear of us?"
```

## What the founder heard

- One person unsubscribed and is still "contacted" in the CRM. Out, today.
- One card failed on 21 November. Nobody saw it: 490 that only needed a new link.
- Three people asked and are in no other list. The one from 28 December gets an answer now, the one from 19 October an honest
  "I missed it".

## The line that changed the plan

Search looked best: two buyers, 980. The largest payment, 1,190, had no source. LOOK said that the payer has the same name as
somebody from the form, with another address. The founder checked: same person, she paid with her private address and came from
the podcast.

| First source | Buyers | Money |
|---|---|---|
| podcast | 2 | 490 + 1,190 = 1,680 |
| search | 2 | 980 |
| ad | 0 of 4 people | 0 |

Four buyers prove nothing, and the founder did not stop anything because of them. But the question for January was now "a second
podcast?" and not "more ads?". And the payment link carries an id from now on, so that nobody has to guess.

## A second example: a small team with four sources and two campaigns

An invented company rents out event equipment to small and mid-sized organisers. Leads arrive from a contact form, a
price calculator and two paid lead-form campaigns. Every number below is invented.

**Intake.** Four sources. The calculator sets no source tag. Two partner resellers also use the contact form.

**Routing rule.** Email first, then phone. The simulation on 120 invented leads finds 14 that would have created a
duplicate account under the old setup. Under the one rule: 0 duplicates, 9 domain-only matches sent to review.

**Entry stamp.** Parameters set by the owner: stamp delay target 30 seconds, precedence form, CRM, sign-up record.

| Stage at entry | Count | Example reason |
|---|---|---|
| Cold | 71 | no journey event, no purchase |
| In the funnel | 32 | started a quote in the last month |
| Existing | 11 | one past order on the account |
| Unclear | 6 | phone only, matches two accounts |

4 more leads came from partners. They are not in these 120 and go to the partner queue.

**Ledger.** Grace period set by the owner: 14 days. Campaign A: 40 leads, 24 on target, 30 called, 9 entered the
journey, 3 converted. Campaign B: 38 leads, 11 on target, 25 called, 2 entered the journey, 0 converted, 5 already in
journey before the ad. The summary goes to the Paid Media Manager Agent with counts only.

**Hand-back.** The rule, the stamp rule, the plan summary, the definitions page, the ledger summary and five CRM
changes for a person to make.
