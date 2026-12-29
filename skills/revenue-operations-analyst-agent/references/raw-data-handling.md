# Raw data handling and export cleaning

## Where raw files live

- Keep them outside the repo. If they must sit inside it, use a folder whose ignore file covers every file in it.
- Run `git check-ignore <file>` on each raw file. No output means git would track it. Fix that first.
- Commit only the script, a small state file and notes without names, emails, phones or ID numbers.
- Before merging any branch that pulled data, run `git log --name-only <base>..<branch>` and read the list for any CSV, sheet export or dump.
- If a raw file was committed, stop. Rewrite the branch before any push and tell the security owner.

## Cleaning a visitor or event export into a call list

1. **Write the fit lens first.** One paragraph: who we sell to, who we never call. Show it to the owner before you
   sort a single row. A lens that is too narrow loses good accounts. Widen it when the owner says so.
2. **Sort every row.** Keep or remove. Every removed row gets a short reason: competitor, consumer only, too small,
   junk domain, global company with its own buying team, already a customer.
3. **Read intent from the entry page.** Which page they landed on says more than time on site, which visitor tools
   often record poorly.
4. **Tier the keepers.** Priority, qualify first and large accounts. Say why for each.
5. **Contacts.** Pull only from sources the team is allowed to use. Mark any title you could not confirm as
   unconfirmed.
6. **Deliver** in a shared sheet with access control, not in a repo: a keep tab, a removed tab and a summary tab.
