# ServeMap

[Sports Data Pilots](../../README.md) · 16 / 20 · Python package 0.1.1

Estimate score-dependent tennis serve direction distributions.

**Research preview 0.1.1 · Empirical pilot.** The point sample and charting coverage may be selective. Execute only on authorized input. The optional Tennis Abstract input is CC BY-NC-SA 4.0. No points or player models included.

## Use the tool

In this pilot directory, use an isolated Python 3.10 environment. Install once and run the offline example.

~~~shell
python -m pip install .
python example.py
~~~

### Try a different input

Edit [example.py](example.py) and run it again. The example uses synthetic data.

~~~python
from servemap import demo, run

data = demo()
data["query"] = [["A", "deuce", "30-30"]]
result = run(data)
print(result[0]["directions_456"])
~~~

Use stable anonymous server IDs and exactly matching score strings. Probabilities follow code order 4, 5, 6. Check n for the number of matching serves. When n is zero, the estimate falls back to the reference distribution.

### Input

train rows are [server, side, score, direction]. Use three direction codes 4, 5 and 6. query rows omit direction. side and score are categorical strings.

### Run with your own JSON file

Export a template, replace its synthetic values with your own data, then run the second command. Use UTF-8 and JSON `null` for any permitted missing values.

~~~shell
python -m servemap --example --output sample.json
python -m servemap sample.json --output report.json
~~~

Each run computes the result from the supplied data. No model weights or source datasets are bundled. Keep sensitive data and output files outside version control. Test the method on independent observations before using it for decisions.

### Method

An empirical Bayes model smooths player-side frequencies toward the global rate, then score-specific rates toward player-side rates. Report sample size and posterior change for each context.

## Evaluation

Score-conditioned log loss was 0.92065 compared with 0.92264 for the player-side reference on 90,301 points. The small gain warrants testing on more seasons before drawing tactical conclusions.

Noncommercial research example using crowdsourced shot-by-shot professional tennis data by the Tennis Abstract Match Charting Project (https://www.tennisabstract.com/charting/), CC BY-NC-SA 4.0. Use charting-m-points-2020s.csv. Train through 2024, evaluate 2025 first serves with known direction and standard point scores. Match-ID parsing assumes the last two fields name the players. Check identifiers for aliases and hyphens.

The results below are from [benchmark.py](benchmark.py). The command-line example is a separate functional check. Obtain authorized inputs from the cited sources and use the local filenames shown below. [Input hashes](inputs.sha256) identify the exact files used. Changing data revisions can change the results.

~~~shell
python -m pip install -r requirements-test.txt
python -m pytest -q
python benchmark.py data/tennis.csv
~~~

~~~json
{
  "train": 400861,
  "test": 90301,
  "log_loss": 0.9206475371090974,
  "player_side_loss": 0.9226447786296191
}
~~~

## Sources and reuse

* [Source](https://github.com/JeffSackmann/tennis_MatchChartingProject)
* [Related work](https://pubmed.ncbi.nlm.nih.gov/27189847/)
* [Dataset license and attribution](https://creativecommons.org/licenses/by-nc-sa/4.0/)

This pilot contains original code and aggregate metrics. Source datasets retain their own terms. Keep all raw files outside version control. The implementation and tests were developed with OpenAI Codex assistance. Use the evaluation scope above when reporting results.

## Citation and reuse

Cite [Sports Data Pilots](../../CITATION.cff) and identify this pilot by name. [Juhani Merilehto](https://github.com/juhanimerilehto) maintains the collection. [MIT](LICENSE) covers the software. Retain the copyright and permission notice when redistributing the code. External datasets and publications retain their own terms.
