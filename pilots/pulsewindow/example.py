import numpy as np
from pulsewindow import describe
from pulsewindow import demo, run

data = demo()
bvp = np.sin(2 * np.pi * 1.5 * np.arange(512) / 64)
acc = np.zeros((256, 3))
rate, features = describe(bvp, acc)
data["query"] = [features]
data["tolerance"] = 5
result = run(data)
print(result[0])
