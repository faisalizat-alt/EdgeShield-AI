# EdgeShield-AI

Faisal Rahman · Offline telecom edge monitoring experiment

Can a model that learns normal behavior for each gateway find unusual activity that a single set of thresholds misses?

## Explore

Open index.html in a browser. No installation, login or network connection is required. Choose **Disagreements** and **Resource strain** in the review queue. Click a gateway ID to inspect the readings. Change the percentile to explore the trade-off between missed anomalies and false alerts. Export all scores to compare windows in a spreadsheet.

## Reproduce

In a Python 3.12 virtual environment run the following commands from the extracted folder. The last check requires Node.js 20 or later.

```sh
python -m pip install -r requirements.txt
python build.py
python -m unittest -v
node test.cjs
```

The build script generates data, trains the model and embeds scored windows into dashboard.in to produce index.html. The browser filters those scores locally. The tests check model inputs, decision rules, overlap, summary counts, filters, CSV structure and navigation with a simulated page.

## Experiment

Thirty simulated gateways have distinct traffic and CPU baselines. Each observation represents five minutes. Standardization uses each gateway’s training mean and standard deviation. One Isolation Forest with 150 trees (seed 51) learns from 5,760 normal windows (seed 11). Another 2,880 normal windows (seed 22) define the percentile scale. Higher ranks indicate more unusual behavior.

The test set (seed 33) contains 1,440 windows from those same simulated devices. The three injected conditions are login surge, egress surge and resource strain. Ordinary and busy periods count as benign. These are synthetic labels, not confirmed security incidents.

| Default method | Detected out of 110 | Missed | False alarms out of 1,330 benign windows |
| --- | ---: | ---: | ---: |
| Isolation Forest at percentile 98 | 54 | 56 | 50 |
| Fixed rules | 54 | 56 | 2 |

A rule fires for CPU ≥ 90%, outbound ≥ 150 Mbps, at least 8 failed logins or packet loss ≥ 3%. Both methods caught 30 of the same injected anomalies. Each caught 24 additional anomalies that the other missed. The model caught 33 of 37 resource strain windows versus 11 for the rules. It also flagged 26 of 62 benign busy periods versus 2 for the rules. In this run the rules generated fewer false alarms at equal overall recall.

## Limits

The generator samples independent windows. It does not model persistent events or changing traffic over time. Results depend on the simulator and the selected thresholds. Before drawing operational conclusions, freeze thresholds on separate development data and evaluate on authorized, de-identified measurements from unseen gateways and later dates. Compare at equal alert budgets and track false alarms per device-day. Independent field validation is pending.
