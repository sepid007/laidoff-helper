# Contract: Closed Research Flow

## Later Research and drafts on the same job

1. The user starts Research and drafts on a job that already has research.
2. The posting safety check runs as it does today.
3. Waiting research items are removed. Approved and discarded research items stay.
4. Each section already approved or discarded on this job is closed. The run does not search it and does not save a new item for it.
5. Each open section is searched: waiting, failed, or never searched.
6. Cash-in may still copy kept company research from other jobs for topics that are not already kept on this job.
7. Fit is scored. The run stops. Continue to drafting stays the only way to start drafts.

## Discard or approve, then search again

1. Layoffs comes back as Nothing found.
2. The user discards it or approves the empty result.
3. The user runs Research and drafts again.
4. Layoffs is not searched. A discarded Layoffs section stays Discarded. An approved empty Layoffs section stays Approved and Nothing found.
5. Any research section that still has Approve or Discard open is searched.

## Retry

1. A failed section still offers Retry.
2. Retry searches only that failed section.
3. A closed section offers no Retry.

## Other jobs

1. Discarding Layoffs on one job does not close Layoffs on a different job.
2. A later job at the same company still follows the cash-in reuse rules for topics that later job has not closed.

## Limits

Skipped closed searches do not count as searches used. Searches that still run stay within the existing search, time, and action limits. Nothing is applied for or sent.
