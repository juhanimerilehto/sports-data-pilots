# Sports Data Pilots

[Suomeksi](README.md) · Pilots 01–20 · [DOI 10.5281/zenodo.25854236](https://doi.org/10.5281/zenodo.25854236) · [Citation](CITATION.cff)

**Can nearby bicycle counters help reconstruct a missing hour? How can you spot two swapped accelerometers?** Explore 20 small Python tools for data analysis and machine learning in sport and physical activity. Each pilot comes with a worked example, an evaluation and source notes.

[Download the interactive guide · HTML](https://github.com/juhanimerilehto/sports-data-pilots/releases/download/v1.0.0/Sports-Data-Pilots.html) · [Download the collection · ZIP](https://github.com/juhanimerilehto/sports-data-pilots/releases/download/v1.0.0/Sports-Data-Pilots-1.0.0.zip) · [Illustrated PDF in Finnish](guide/Sports-Data-Pilots.pdf) · [Editable slides](guide/Sports-Data-Pilots.pptx) · [Evaluation](EVALUATION.md)

## Explore in a browser

Open the downloaded HTML file in a browser. If you downloaded the whole collection, extract the ZIP and open `guide/Sports-Data-Pilots.html`. The PDF guide is included in the ZIP. Select EN. Browse by topic, read the results and download example inputs and outputs. The guide works offline without setup.

Append `?pilot=06&lang=en` to the local guide address to open BikeBalance in English.

The worked examples use synthetic data. Each pilot also has a separate benchmark. Open its README for evaluation design, source credits, usage conditions and limitations.

## Run a pilot

Use an isolated Python environment. The reference experiments used Python 3.10.9. The collection targets Python 3.10–3.12. Run the following in the root directory. Installation may fetch dependencies.

~~~sh
python -m pip install .
python -m sports_data_pilots list
python -m sports_data_pilots run BikeBalance
~~~

This estimates which bike stations will lose bikes to departures in the morning. To try your own observations, generate a sample, edit it and run the final command. Use new file names. The CLI protects existing output files.

~~~sh
python -m sports_data_pilots describe 06
python -m sports_data_pilots example 06 --output sample.json
python -m sports_data_pilots run 06 sample.json --output report.json
~~~

To run the same analysis from Python

~~~python
from sports_data_pilots import demo, run

data = demo("BikeBalance")
result = run("BikeBalance", data)
print(result[0])
~~~

You can also install the [collection wheel](release/sports_data_pilots-1.0.0-py3-none-any.whl) directly. For a single pilot, use `python -m pip install ./pilots/bikebalance` and then `python -m bikebalance`. The collection installation uses the `sports_data_pilots` namespace.

## Choose a pilot

| No. | Pilot | Task | Benchmark |
|---|---|---|---|
| 01 | [CycleGap](pilots/cyclegap/README.md) | Reconstruct missing hourly bicycle counts with an abstention rule | [JSON](pilots/cyclegap/results.json) |
| 02 | [SkiSwitch](pilots/skiswitch/README.md) | Flag uncertain skating gear cycles from pose tracks | [JSON](pilots/skiswitch/results.json) |
| 03 | [StepGap](pilots/stepgap/README.md) | Estimate daily step totals and peak-hour uncertainty across a missing block | [JSON](pilots/stepgap/results.json) |
| 04 | [LajiLuokka](pilots/lajiluokka/README.md) | Suggest Finnish sports facility codes from names | [JSON](pilots/lajiluokka/results.json) |
| 05 | [TurnOrRest](pilots/turnorrest/README.md) | Separate pool turns from other wrist-motion windows | [JSON](pilots/turnorrest/results.json) |
| 06 | [BikeBalance](pilots/bikebalance/README.md) | Rank city bike stations by expected morning net departures | [JSON](pilots/bikebalance/results.json) |
| 07 | [SitBreak](pilots/sitbreak/README.md) | Locate sit-to-stand and stand-to-sit events in continuous waist IMU data | [JSON](pilots/sitbreak/results.json) |
| 08 | [SensorBudget](pilots/sensorbudget/README.md) | Select wearable placements under a sensor budget | [JSON](pilots/sensorbudget/results.json) |
| 09 | [RegainClock](pilots/regainclock/README.md) | Score fast team returns following a football turnover | [JSON](pilots/regainclock/results.json) |
| 10 | [InningsRange](pilots/inningsrange/README.md) | Estimate a T20 first-innings score distribution at six or ten overs | [JSON](pilots/inningsrange/results.json) |
| 11 | [StrideCheck](pilots/stridecheck/README.md) | Estimate reliability of stride-level braking force predictions | [JSON](pilots/stridecheck/results.json) |
| 12 | [HoldTrace](pilots/holdtrace/README.md) | Rank missing climbing holds using route-specific movement sequences | [JSON](pilots/holdtrace/results.json) |
| 13 | [SetBoundary](pilots/setboundary/README.md) | Locate sustained repetitions in arm acceleration streams | [JSON](pilots/setboundary/results.json) |
| 14 | [SensorSwap](pilots/sensorswap/README.md) | Audit wrist, chest and ankle channel order | [JSON](pilots/sensorswap/results.json) |
| 15 | [RallySearch](pilots/rallysearch/README.md) | Find badminton rallies by ordered stroke patterns | [JSON](pilots/rallysearch/results.json) |
| 16 | [ServeMap](pilots/servemap/README.md) | Estimate score-dependent tennis serve direction distributions | [JSON](pilots/servemap/results.json) |
| 17 | [KenttaPari](pilots/kenttapari/README.md) | Prioritize possible duplicate Finnish sports facilities for human review | [JSON](pilots/kenttapari/results.json) |
| 18 | [VolleyRepair](pilots/volleyrepair/README.md) | Rank plausible replacements in a volleyball rally log | [JSON](pilots/volleyrepair/results.json) |
| 19 | [BracketLab](pilots/bracketlab/README.md) | Compare tournament schedules under a fixed match budget | [JSON](pilots/bracketlab/results.json) |
| 20 | [PulseWindow](pilots/pulsewindow/README.md) | Flag wrist pulse windows with likely spectral estimation error | [JSON](pilots/pulsewindow/results.json) |

## Use and attribution

Check the sampling interval, units and measurement protocol before applying a method. Evaluate on independent data, keep identifiers and raw files out of version control and use PulseWindow only for research quality checks.

Collection maintainer · Juhani Merilehto · University of Turku - Faculty of Technology

Cite [this collection](CITATION.cff) and include the pilot name and version. Development and documentation were AI-assisted. The software is available under the [MIT license](LICENSE). Third-party data and research are governed by their own terms. Illustrations were generated for this collection using AI.

The next 20 pilots are in [Liikelabra](https://github.com/juhanimerilehto/liikelabra). It supports local analysis of your own spreadsheets in the browser.
