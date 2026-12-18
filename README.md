# Who Still Has the Keys?

**A staff member leaves. Can they still see the diary, the business inbox or the shop’s Instagram?**

This Cyber Friendly demo compares a fictional shop’s staff roster with its account list. It gives the owner a short, prioritised list of what to check, remove or hand over. [See the sample report](SAMPLE-REPORT.md) without running anything.

## Run the demo

Requires Python 3.9 or later. No packages, accounts or network connection required.

```sh
python3 review.py sample.json
python3 -m unittest -v
```

| Flag | What it means |
| --- | --- |
| REMOVE | A named account is assigned to someone marked as having left. Confirm departure and preserve business access before revoking it. |
| CHECK | A named account is missing an owner or can’t be matched to the roster. |
| REPLACE | A shared login should move to named access where supported. |
| ASSIGN | A shared account has no active person responsible for it. |

## Make the review useful

Copy the structure of `sample.json` into a **private local file**. Match each account’s owner to a roster ID, or use `null` if it’s unknown. Include only the minimum needed: an account label, its service, whether it is named or shared, and an owner ID. Never include passwords, recovery codes or customer data. Don’t commit real inventories or reports to GitHub.

The tool reads only the inventory you give it. It cannot see live permissions, revoke access or guarantee that your list is complete. Check each finding with the system owner before acting. The example is a simulation, not a client case study.

Run a salon or barbershop and want help with access handovers? Message Luke Dolan on [LinkedIn](https://www.linkedin.com/in/luke-dolan-6b22956/) with **ACCESS**.
