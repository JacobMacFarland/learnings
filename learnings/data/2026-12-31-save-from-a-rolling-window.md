# Saving data from an API that forgets

> If a service only returns recent items, check often enough that two checks overlap. The overlap is your proof that nothing was missed.

```mermaid
flowchart TD
  F["Fetch the newest items"] --> Q{"Is at least one<br/>already saved?"}
  Q -->|"Yes: the checks overlap"| S["Save only the new ones"]
  Q -->|"No, and there are saved items"| G["Save them all and<br/>log a possible gap"]
  Q -->|"No, first ever check"| A["Save them all"]
  S --> W["Wait, then check again"]
  G --> W
  A --> W
  W --> F
```

Plenty of services keep only a recent window: the last 100 items, or the last 14 days. To see further back, you have to save each item before it falls out.

This repo does it too. GitHub shows visitor counts for 14 days, so a daily job adds them to [a file](../../visits/daily.csv).

## How often to check

Take the shortest time in which the window could fill up, and check several times within it. If 100 items is the limit and a busy day makes 40, a daily check leaves room for a missed one.

## Make it safe to repeat

- **Use the item's own ID as the unique key.** Seeing an item twice then changes nothing, and a failed run can simply be run again.
- **Save as you go.** If the connection drops halfway, keep what arrived.
- **Log a possible gap.** If nothing in the window was already saved, some items may have come and gone.

## Your copy is now the only one

Once an item leaves the window, it can't be downloaded again. Back up the database, and practise restoring it.

## Read more

- [Repository traffic on GitHub](https://docs.github.com/en/repositories/viewing-activity-and-data-for-your-repository/viewing-traffic-to-a-repository)
