# Findings

What the studies found. Each finding here says which layer caused it (BFO, IOF, SCRO, or us) and cites its
evidence, following the method in [the IOF layers study](../studies/iof-layers/README.md); copy
[_template.md](_template.md) to add one.

| | Finding | Study |
|---|---|---|
| [F-001](F-001.md) | In SCRO a shipment is the goods, not the shipping | IOF layers |
| [F-002](F-002.md) | BFO's OWL relations hold "at some time", and neither BFO file can say when | IOF layers |

The fuel study records its findings with its readings, where each one's tests are:

- [SCRO, as is](../studies/fuel/readings/iof-scro/README.md#findings): SCRO never recognizes a lot; it says which
  fuel, not when; a regrade and a downgrade look the same; re-batching has to become manufacturing; accountability
  attaches to the DFSP.
- [SCRO, with modeling fixes](../studies/fuel/readings/iof-scro-aligned/README.md): which of those careful modeling
  with the same terms fixes, and which it doesn't.
