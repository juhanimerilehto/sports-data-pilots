# BikeBalance

[Sports Data Pilots](../../README.md) · 06 / 20 · Python package 0.1.1

Rank city bike stations by expected morning net departures.

**Research preview 0.1.1 · Empirical pilot.** The output describes recorded trips. Rebalancing, occupancy and unmet demand are unobserved. Seven residuals per station give a coarse range.

## Use the tool

In this pilot directory, use an isolated Python 3.10 environment. Install once and run the offline example.

~~~shell
python -m pip install .
python example.py
~~~

### Try a different input

Edit [example.py](example.py) and run it again. The example uses synthetic data.

~~~python
from bikebalance import demo, run

data = demo()
data["history"] = {
    "library": [6, 8, 7, 5, 6, -2, -3] * 6,
    "park": [-6, -8, -7, -5, -6, 2, 3] * 6,
}
result = run(data)
print([(row["station"], round(row["net"], 1)) for row in result])
~~~

Use the same time of day at every station and keep dates aligned. Positive net values indicate expected bike depletion on the next day. The rows are sorted by absolute imbalance. The low and high bounds use only the last seven daily errors.

### Input

history maps station IDs to equally spaced daily departures minus arrivals. start_weekday is the weekday of the first observation (Monday 0). Supply at least 28 consecutive days per station.

### Run with your own JSON file

Export a template, replace its synthetic values with your own data, then run the second command. Use UTF-8 and JSON `null` for any permitted missing values.

~~~shell
python -m bikebalance --example --output sample.json
python -m bikebalance sample.json --output report.json
~~~

Each run computes the result from the supplied data. No model weights or source datasets are bundled. Keep sensitive data and output files outside version control. Test the method on independent observations before using it for decisions.

### Method

Pool stations and fit a gradient boosting model to lagged net flows, weekday, weekly imbalance and volatility. Use the recent absolute prediction error on a reserved week to form an empirical range.

## Evaluation

Over four test mornings, station MAE was 5.23 bikes versus 6.66 for a one-week lag. On average seven of the ten largest absolute net flows appeared in the predicted top ten. The four dates do not represent a full season.

HSL city bike OD trips, CC BY 4.0, April–June 2021 monthly files in order. Count departures and returns independently at 06:00–09:59 local time. Evaluate June 10, 17, 24 and 30 on stations with at least 30 prior nonzero days. Missing activity is coded as zero.

The results below are from [benchmark.py](benchmark.py). The command-line example is a separate functional check. Obtain authorized inputs from the cited sources and use the local filenames shown below. [Input hashes](inputs.sha256) identify the exact files used. Changing data revisions can change the results.

~~~shell
python -m pip install -r requirements-test.txt
python -m pytest -q
python benchmark.py data/hsl4.csv data/hsl5.csv data/hsl6.csv
~~~

~~~json
{
  "mornings": 4,
  "mae": 5.225944486405398,
  "week_lag_mae": 6.663922163121192,
  "top10_overlap": 0.7
}
~~~

## Sources and reuse

* [Source](https://avoindata.suomi.fi/data/fi/dataset/helsingin-ja-espoon-kaupunkipyorilla-ajatut-matkat)
* [Related work](https://github.com/kchardon/Happier-city-bike-riders-in-Helsinki)
* [Dataset attribution license](https://creativecommons.org/licenses/by/4.0/)

This pilot contains original code and aggregate metrics. Source datasets retain their own terms. Keep all raw files outside version control. The implementation and tests were developed with OpenAI Codex assistance. Use the evaluation scope above when reporting results.

## Citation and reuse

Cite [Sports Data Pilots](../../CITATION.cff) and identify this pilot by name. [Juhani Merilehto](https://github.com/juhanimerilehto) maintains the collection. [MIT](LICENSE) covers the software. Retain the copyright and permission notice when redistributing the code. External datasets and publications retain their own terms.
