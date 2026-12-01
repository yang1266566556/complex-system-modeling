import numpy as np
def bp(seed=42):
    rng = np.random.default_rng(seed)
    temperature = rng.uniform(160, 200, 400)
    pressure = rng.uniform(3, 7, 400)
    t, p = (temperature-180)/20, (pressure-5)/2
    quality = 80 + 8*t + 6*p - 10*t**2 - 7*p**2 + 4*t*p
    y = (quality + rng.normal(0, 0.6, 400))[:, None]
    X = np.column_stack([temperature, pressure])
    order = rng.permutation(len(X))
    train, test = order[:320], order[320:]
    xm, xs = X[train].mean(0), X[train].std(0)
    ym, ys = y[train].mean(0), y[train].std(0)
    X_train, y_train = (X[train]-xm)/xs, (y[train]-ym)/ys
    X_test = (X[test]-xm)/xs
    W1 = rng.normal(0, 0.4, (2, 6))
    b1 = np.zeros((1, 6))
    W2 = rng.normal(0, 0.4, (6, 1))
    b2 = np.zeros((1, 1))
    learning_rate = 0.03
    for _ in range(5000):
        hidden = np.tanh(X_train @ W1 + b1)
        prediction = hidden @ W2 + b2
        d_out = 2 * (prediction-y_train) / len(X_train)
        d_hidden = (d_out @ W2.T) * (1-hidden**2)
        gW1 = X_train.T @ d_hidden
        gb1 = d_hidden.sum(axis=0, keepdims=True)
        gW2 = hidden.T @ d_out
        gb2 = d_out.sum(axis=0, keepdims=True)
        W1 = W1 - learning_rate * gW1
        b1 = b1 - learning_rate * gb1
        W2 = W2 - learning_rate * gW2
        b2 = b2 - learning_rate * gb2
    hidden_test = np.tanh(X_test @ W1 + b1)
    predicted = (hidden_test @ W2 + b2) * ys + ym
    return y[test], predicted
