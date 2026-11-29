"""依据 PPT 正文和备注重建 BP 教学实例。数据为模拟值。"""
from pathlib import Path
import json
import numpy as np

SEED, HIDDEN_SIZE, LEARNING_RATE, EPOCHS = 42, 6, 0.03, 5000


def make_samples(rng):
    temperature = rng.uniform(160, 200, 400)
    pressure = rng.uniform(3, 7, 400)
    t = (temperature - 180) / 20
    p = (pressure - 5) / 2
    quality = 80 + 8*t + 6*p - 10*t**2 - 7*p**2 + 4*t*p
    quality += rng.normal(0, 0.6, 400)
    return np.column_stack([temperature, pressure]), quality[:, None]


def initialize_weights(rng):
    W1 = rng.normal(0, 0.4, (2, HIDDEN_SIZE))
    b1 = np.zeros((1, HIDDEN_SIZE))
    W2 = rng.normal(0, 0.4, (HIDDEN_SIZE, 1))
    b2 = np.zeros((1, 1))
    return W1, b1, W2, b2


def forward(X, weights):
    W1, b1, W2, b2 = weights
    hidden = np.tanh(X @ W1 + b1)
    prediction = hidden @ W2 + b2
    return hidden, prediction


def gradients(X, y, weights):
    W1, b1, W2, b2 = weights
    hidden, prediction = forward(X, weights)
    d_out = 2 * (prediction-y) / len(X)
    d_hidden = (d_out @ W2.T) * (1-hidden**2)
    return (X.T @ d_hidden, d_hidden.sum(axis=0, keepdims=True),
            hidden.T @ d_out, d_out.sum(axis=0, keepdims=True))


def train():
    rng = np.random.default_rng(SEED)
    X, y = make_samples(rng)
    order = rng.permutation(len(X))
    train_ids, test_ids = order[:320], order[320:]
    x_mean, x_std = X[train_ids].mean(0), X[train_ids].std(0)
    y_mean, y_std = y[train_ids].mean(0), y[train_ids].std(0)
    X_train = (X[train_ids]-x_mean)/x_std
    y_train = (y[train_ids]-y_mean)/y_std
    X_test = (X[test_ids]-x_mean)/x_std
    weights = initialize_weights(rng)
    history, snapshots = [], {}
    for epoch in range(EPOCHS+1):
        _, prediction = forward(X_train, weights)
        mse = float(np.mean((prediction-y_train)**2))
        history.append(dict(epoch=epoch, mse=mse))
        if epoch in [0, 100, 1000, 5000]:
            snapshots[epoch] = forward(X_test, weights)[1]*y_std+y_mean
        if epoch < EPOCHS:
            updates = gradients(X_train, y_train, weights)
            weights = tuple(w-LEARNING_RATE*g for w, g in zip(weights, updates))
    actual, prediction = y[test_ids], snapshots[EPOCHS]
    error = prediction-actual
    summary = dict(mae=float(np.mean(abs(error))), rmse=float(np.sqrt(np.mean(error**2))),
                   r2=float(1-np.sum(error**2)/np.sum((actual-actual.mean())**2)),
                   initial_mse=history[0]["mse"], final_mse=history[-1]["mse"])
    return dict(actual=actual, prediction=prediction, snapshots=snapshots,
                history=history, summary=summary)


if __name__ == "__main__":
    result = train()
    folder = Path(__file__).resolve().parent / "运行数据"
    folder.mkdir(exist_ok=True)
    (folder / "bp_results.json").write_text(json.dumps(
        dict(summary=result["summary"], history=result["history"]), indent=2), encoding="utf-8")
    np.savez(folder / "bp_predictions.npz", actual=result["actual"],
             **{f"epoch_{i}": x for i, x in result["snapshots"].items()})
    print(result["summary"])
