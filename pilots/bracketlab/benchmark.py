from bracketlab import demo, run
import json

print(
    json.dumps(
        {
            link: run(dict(demo(), link=link, trials=500))
            for link in ["logistic", "normal"]
        }
    )
)
