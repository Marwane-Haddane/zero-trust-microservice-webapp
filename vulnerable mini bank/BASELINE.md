# Baseline architecture and comparison

This folder documents the implicit-trust baseline from the course plan. It does
not contain a runnable vulnerable application or an attack script.

In the baseline design, a payments service asks an accounts service to mutate a
balance. If accounts treats network membership as sufficient authority, another
workload on the same network can make the same request. Network isolation alone
does not establish the caller's identity or authority.

The secured folder uses a signed, short-lived service JWT on the internal
ownership check and user authentication on public account and payment routes.
Payments repeats ownership checks under row locks inside an atomic PostgreSQL
transaction. This differs from the PDF's separate debit/credit endpoints: the
existing transaction preserves all-or-nothing transfers and avoids partial
debits if a later credit fails.

| Property | Implicit-trust baseline | Current secured implementation |
| --- | --- | --- |
| Caller identity | Network location | Required signed service token |
| Service authorization | Assumed | Explicit payments-service role |
| User ownership | Not established by network | Verified by the user session and database checks |
| Invalid service credentials | No check in the conceptual baseline | 401, then temporary 429 lockout |
| Balance updates | No assumed guarantees | Integer cents, stable row locks and one database transaction |
| Monitoring | Unspecified | JSON stdout, optional Elasticsearch queue |

Use synthetic diagrams and the secured tests as evidence of the controls.
No successful baseline compromise has been executed or captured in this project.
