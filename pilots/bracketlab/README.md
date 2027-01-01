# BracketLab

[Sports Data Pilots](../../README.md) · 19 / 20 · Python package 0.1.1

Compare tournament schedules under a fixed match budget.

**Research preview 0.1.1 · Simulation only.** Simulation only. This compares pairing policies over complete rounds. Byes, elimination brackets, simultaneous court constraints and player experience are outside this model.

## Use the tool

In this pilot directory, use an isolated Python 3.10 environment. Install once and run the offline example.

~~~shell
python -m pip install .
python example.py
~~~

### Try a different input

Edit [example.py](example.py) and run it again. The example uses synthetic data.

~~~python
from bracketlab import demo, run

data = demo()
data["strengths"] = [-1.0, -0.5, 0.5, 1.0]
data["budget"] = 6
data["trials"] = 100
result = run(data)
print({k: round(v["close_fraction"], 3) for k, v in result.items()})
~~~

Set strengths on a common scale for at least four teams. Only full rounds count towards the budget. A close match has a simulated win probability from 0.30 to 0.70. Compare the fraction across scheduling rules under several assumptions about team strength.

### Input

strengths contains latent strengths for an even number of teams. budget is an upper bound on games. trials controls replications and noise controls seed uncertainty. Optional link is logistic or normal.

### Run with your own JSON file

Export a template, replace its synthetic values with your own data, then run the second command. Use UTF-8 and JSON `null` for any permitted missing values.

~~~shell
python -m bracketlab --example --output sample.json
python -m bracketlab sample.json --output report.json
~~~

Each run computes the result from the supplied data. No model weights or source datasets are bundled. Keep sensitive data and output files outside version control. Test the method on independent observations before using it for decisions.

### Method

Simulate random pairings, noisy seed pairings and adaptive pairings. Online Bradley–Terry gradient updates learn strengths after each result. Prefer unused pairings and report rematches. A close match has latent win probability between 30 and 70 percent.

## Evaluation

With 30 games across 12 teams, adaptive pairing delivered a 51.6% close-match rate in the logistic simulation, compared with 48.9% for noisy seeding and 32.1% for random pairing. Adaptive pairing also produced more rematches than the random policy.

Synthetic tournament with 12 teams and 32 available slots. Use 500 trials for each pairing policy under logistic and Gaussian win mechanisms. Report actual games and rematches.

The results below are from [benchmark.py](benchmark.py). The command-line example is a separate functional check. Obtain authorized inputs from the cited sources and use the local filenames shown below. [Input hashes](inputs.sha256) identify the exact files used. Changing data revisions can change the results.

~~~shell
python -m pip install -r requirements-test.txt
python -m pytest -q
python benchmark.py
~~~

~~~json
{
  "logistic": {
    "random": {
      "matches": 30,
      "games_per_team": 5,
      "close_fraction": 0.32140000000000046,
      "mean_rematches": 0.846,
      "trial_sd": 0.07166151919498599
    },
    "seeded": {
      "matches": 30,
      "games_per_team": 5,
      "close_fraction": 0.48933333333333373,
      "mean_rematches": 4.0,
      "trial_sd": 0.1070908233437603
    },
    "adaptive": {
      "matches": 30,
      "games_per_team": 5,
      "close_fraction": 0.5157333333333326,
      "mean_rematches": 2.376,
      "trial_sd": 0.0783809500665392
    }
  },
  "normal": {
    "random": {
      "matches": 30,
      "games_per_team": 5,
      "close_fraction": 0.16993333333333402,
      "mean_rematches": 0.846,
      "trial_sd": 0.05766181097090562
    },
    "seeded": {
      "matches": 30,
      "games_per_team": 5,
      "close_fraction": 0.2710666666666665,
      "mean_rematches": 4.0,
      "trial_sd": 0.08518330561533488
    },
    "adaptive": {
      "matches": 30,
      "games_per_team": 5,
      "close_fraction": 0.30073333333333335,
      "mean_rematches": 2.374,
      "trial_sd": 0.06426953658875513
    }
  }
}
~~~

## Sources and reuse

* [Background](https://github.com/Ematrion/rstt)

This pilot contains original code and aggregate metrics. Source datasets retain their own terms. Keep all raw files outside version control. The implementation and tests were developed with OpenAI Codex assistance. Use the evaluation scope above when reporting results.

## Citation and reuse

Cite [Sports Data Pilots](../../CITATION.cff) and identify this pilot by name. [Juhani Merilehto](https://github.com/juhanimerilehto) maintains the collection. [MIT](LICENSE) covers the software. Retain the copyright and permission notice when redistributing the code. External datasets and publications retain their own terms.
