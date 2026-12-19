"""Generate synthetic demo batch: 19 RT units, food-aid quota 397.

All household ids are synthetic (DEMO-xxxx). No real citizen data.
"""
import json
import random

random.seed(20261218)
RTS = [f"Krajan RT{i}/RW{j}" for j in (1, 2) for i in range(1, 8)] + \
      [f"Galih RT{i}/RW1" for i in range(1, 6)]
assert len(RTS) == 19

recipients = []
n = 0
for rt in RTS:
    for _ in range(random.randint(15, 28)):
        n += 1
        recipients.append({"household_id": f"DEMO-{n:05d}", "rt": rt,
                           "desil": random.choices(range(1, 8),
                                                   weights=[30, 25, 18, 12, 7, 5, 3])[0]})
# trim/pad to exact quota 397 eligible + 12 replaced (audit trail)
recipients = recipients[:397]
while len(recipients) < 397:
    n += 1
    recipients.append({"household_id": f"DEMO-{n:05d}", "rt": RTS[n % 19],
                       "desil": 2})
for i in range(12):
    n += 1
    recipients.append({"household_id": f"DEMO-{n:05d}", "rt": RTS[i % 19],
                       "desil": random.randint(5, 9), "status": "replaced"})

json.dump({"program": "Bapang", "period": "2026-12", "quota": 397,
           "recipients": recipients},
          open("data/demo_batch.json", "w"), indent=1)
print("recipients", len(recipients))
