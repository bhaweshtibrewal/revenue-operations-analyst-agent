# Entry stamp and lead-quality ledger

## The stage stamp

Every new lead gets three fields the moment it arrives:

| Field | Values | Rule |
|---|---|---|
| Audience | your own segments, for example small firms and mid-sized firms | from the form's answers or the account record |
| Stage at entry | cold, in the funnel, existing, unclear | see below |
| Stage reason | one short line | the fact that decided the stage |

- **Existing:** the person or their account has at least one purchase.
- **In the funnel:** a journey event (viewed, started, submitted, quoted) but no purchase.
- **Cold:** no journey event and no purchase.
- **Unclear:** the data cannot decide. Say why.

Where it runs: inside your own form handler or the CRM's own workflow rules. No paid lookup per lead. The delay target
(`stamp_delay_seconds`) is yours to set. Write the stamp onto the CRM lead record so sales and every dashboard read the
same value.

## Contact fill precedence

Fill a missing phone or email in a fixed order you write down, for example:

1. The value the person typed on this form.
2. The account record in the CRM.
3. Your product's own sign-up record.
4. An outside lookup, labelled `outside: <source>` and never used for messaging until a person confirms it.

Log every value that lost a conflict. Never guess an address from a name and a domain.

## Who is not a lead

Partners, affiliates, suppliers, job seekers and press are not leads. Route them to their own queue so they do not
inflate lead counts.

## Stage words

| Word | Set when | Set by |
|---|---|---|
| Lead | a person leaves contact details | the form |
| Marketing-qualified | the person replies or asks for contact | the system |
| Interested | after a sales call confirms need | the salesperson |
| Won or lost | the deal closes | the salesperson |

## The lead-quality ledger

One table per paid campaign, kept in a git-ignored folder:

| Column | Meaning |
|---|---|
| lead_ref | an internal id, never a name in shared copies |
| form | which ad form or landing page |
| on_target | yes or no against your written on-target test |
| called | yes or no |
| sales_remark | the salesperson's short note |
| entered_journey | yes if a journey event happened after the ad and inside `grace_days` |
| converted | yes or no |

Summary on top: leads, on-target share, called share, entered journey, converted. Every count recomputes from the rows.
A lead that was in the journey before the ad is marked "already in journey" and not credited.

Parameters: `stamp_delay_seconds`, `grace_days`, `min_leads_to_judge`, the on-target test and the precedence order.
