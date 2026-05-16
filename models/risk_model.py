import numpy as np
from sklearn.linear_model import LinearRegression

X = np.array([
    [3, 20, 10],
    [5, 50, 25],
    [7, 100, 50],
    [9, 200, 80]
])

y = np.array([2, 4, 7, 9])

model = LinearRegression()
model.fit(X, y)


def predict_risk(severity, victims, rescued):
    return model.predict([[severity, victims, rescued]])[0]