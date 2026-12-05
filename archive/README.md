# Original Q Lab record

Both public notebooks are sanitized derivatives. Cell numbers in this ledger start at zero. Metadata, private paths and the short notebook's vendor price preview were removed. Embedded plots were also extracted verbatim. The ZIP and separate Colab notebook survive as byte-preserved private copies. The ledger gives SHA-256 for inputs, relevant archive members and public copies.

|Colab cell|Saved evidence|
|---|---|
|5|SPY, adjusted Close, start 2005-01-01, 5,341 signed returns (2,956 nonnegative and 2,385 negative)|
|7|Counts [[1610,1346],[1346,1038]], 5,340 adjacent pairs|
|11|Ω .8, Δ −.3, γ 0, p .10294117647058823, squared error .000040761532677112426|
|15|Inclusive 2018-12-31 split, Markov test error .0003678397305559283, quantum .00043180810156421596|
|17|Fit to matrix powers 1–10, subsequently assessed on one-step test matrix, .00032347052690342114|
|19|756 observations/window and 126-observation stride; fit every third window|

The 13-row CSV came from the ZIP and has no gamma column. The Colab code would have written gamma. The separately named PNGs contain the same blank canvas. Consult the notebook-embedded plots instead. The exact raw adjusted price vintage and full dated label sequence are absent. The last rolling endpoint establishes only that window's endpoint. Original notebook code includes acquisition, installation and mount cells. Consult as historical source; use the project scripts for reproduction.

## A second saved sample in the short pipeline

The two notebooks record different samples. The short pipeline's cells 2–3 report 2,946 Bull and 2,369 Bear observations (5,315 total) and counts [[1608,1338],[1338,1030]]. Cell 6 reports loss 0.00006273985124273282 with the same grid parameters as the Colab run. Its cell 8 one-step test error is 0.0006346733629492315, cell 10 Markov drift is 0.0005275178667993574 and cell 12 gives 0.0005115497451962887 after fitting powers. Cell 14 reports rolling P(Bull | Bull) from 0.47222 to 0.58314 and P(Bull | Bear) from 0.50704 to 0.60568. These are separate saved outcomes. The analytical inverse and primary Split Experiment use only the Colab integer counts.
