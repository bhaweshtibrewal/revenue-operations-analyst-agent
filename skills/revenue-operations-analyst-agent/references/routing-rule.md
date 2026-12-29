# The one routing rule

Every web lead source follows this rule. A new form or calculator joins it on day one.

## The rule

1. Normalise the lead: lower-case the email, keep only the digits of the phone.
2. Look for an existing account that holds the same email. If none, look for the same phone.
3. **Match found:** do not create an account. Create a task for that account's owner. The task says what the person
   did and when: the source, the page and the form message or tool inputs.
4. **No match:** create one account, assign one owner by the agreed method and create a first task for that owner.
5. **Company domain matches but the person is new:** do not merge on your own. Flag it for review. It may be a new
   buyer at a known customer. The owner wants to hear about that. It may also be a different company on a shared host.
6. **No source tag:** route it as above and also flag it. A lead you cannot trace weakens every report.

## Edge cases

| Case | What happens |
|---|---|
| Same new person twice in one batch | One account. The second entry becomes a task on it. |
| Free mail address (webmail providers) | Never match on domain. Email and phone only. |
| Owner has left | Reassign the account first, then route. Never assign a task to an inactive user. |
| Lead from an existing customer | A task for the customer's owner. Never a new account. |
| Test or junk entry | Drop it and log why. Do not create an account. |

## Owner assignment

Pick one method and write it down: round robin, territory or segment. Round robin is the default for small teams.
Keep the order in a file so the next run continues where the last one stopped.

## What the task must say

- Where they came from (source tag and page).
- What they did (the message or the tool inputs).
- When.
- What the owner should do next and by when.

## Example (invented)

A visitor fills the contact form. An account already holds the same email address and belongs to Owner B. Result: no new account, one task for Owner B: "Came back through the contact form on the pricing page.
Asked about annual terms. Reply within one working day."
