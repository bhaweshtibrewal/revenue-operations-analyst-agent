# One list: get the files, act on the result, stop it from happening again

## Get the files

Export each as CSV into a folder that git ignores, for example `private/`. Do not paste them into a chat.

| Flag | What | Columns that help |
|---|---|---|
| `--forms` | contact form, waiting list, sign-ups | email, date, source or utm_source, name |
| `--calls` | bookings from the calendar tool | invitee email, date, name |
| `--paid` | payments, failed ones too | customer email, amount, status, date, name |
| `--news` | newsletter, with the people who left | email, status or unsubscribed, date |
| `--crm` | contacts, or the sheet you use as one | email, phone, status, source |
| `--stop` | anybody who said no by email or phone | one address on each line is enough |

Give failed payments and people who unsubscribed too. Without them the two most useful answers stay empty.

## Act on it, in this order

1. **Said stop, still active.** Take them out of every list today. Laws on marketing messages differ by country, a
   professional checks yours. Keeping a no is right in all of them.
2. **Tried to pay, it failed.** Write by hand:
   > Hi [name], your payment on [day] did not go through. I only see it now. Here is a new link: [link]. If something
   > held you back, tell me and I fix it.
3. **Paid, but you still sell to them.** Set the status to customer. Then stop every automatic sales message for that status.
4. **Asked, and are in no other list.** Newest first. Older than a month, say so:
   > Hi [name], you wrote on [day] about [what]. I missed it. Is it still open? If yes, I have [day and hour].
5. **Same name, two addresses.** Open both rows. Same person: note the second address in the first record.
6. **Where the buyers first came from.** Compare people with buyers, not only people. Under about 10 buyers it is a hint and not a
   result: do not move a budget because of it. That number is a rule of thumb.

## Stop it from happening again: carry the person into the payment

Most "not known" sources are lost between the form and the checkout. Read on 31 December 2026:

| Tool | What to add | What you get |
|---|---|---|
| Stripe payment link | `?client_reference_id=[your own id for the person]`, letters, digits, dashes and underscores, up to 200 | The id comes back with the finished checkout. [Stripe: track a payment link](https://docs.stripe.com/payment-links/url-parameters) |
| Stripe payment link, source | `&utm_source=podcast` | Only handed on to your own thank-you page, when the link is set to redirect. Same page |
| Paddle checkout | `customData` with your id and `customer.email` in `Paddle.Checkout.open()` | The id is kept with the payment and is in its webhooks. [Paddle: custom data](https://developer.paddle.com/build/transactions/custom-data) |
| Your own form | a hidden field `utm_source` filled from the page address and a visible "How did you hear of us?" | The only two places where the source is ever known |

Put an id in the link, never an address or a name: links are copied and logged.

Then run the script on the first of each month. The list "not known" gets shorter or something is broken.
