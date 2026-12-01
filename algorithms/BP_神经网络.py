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



def main():
    import argparse
    import csv
    import matplotlib
    parser = argparse.ArgumentParser(description='课件 BP 实验：2-6-1 网络，教学模拟数据，种子 42。')
    parser.add_argument('--no-show', action='store_true', help='仅保存结果，不弹窗')
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent.parent / 'results' / 'ppt_algorithms' / 'BP')
    args = parser.parse_args()
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.sans-serif': ['Microsoft YaHei', 'SimHei', 'DejaVu Sans'],
                         'axes.unicode_minus': False})
    result = train()
    args.output.mkdir(parents=True, exist_ok=True)
    actual = result['actual'].ravel()
    epochs = list(result['snapshots'])
    predictions = [result['snapshots'][i].ravel() for i in epochs]
    values = np.concatenate([actual] + predictions)
    limits = (values.min() - 1, values.max() + 1)
    fig, axes = plt.subplots(1, 4, figsize=(14, 3.6), layout='constrained')
    for ax, epoch, predicted in zip(axes, epochs, predictions):
        ax.scatter(actual, predicted, s=15)
        ax.plot(limits, limits, 'r--')
        ax.set(xlim=limits, ylim=limits, title=f'训练 {epoch} 轮', xlabel='真实评分', ylabel='预测评分')
    fig.savefig(args.output / 'BP_迭代关键帧.png', dpi=180)
    plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), layout='constrained')
    losses = [h['mse'] for h in result['history']]
    axes[0].plot(losses)
    axes[0].set(xlabel='训练轮数', ylabel='标准化 MSE', title='训练误差')
    axes[1].scatter(actual, result['prediction'], s=20)
    axes[1].plot(limits, limits, 'r--')
    axes[1].set(xlabel='真实评分', ylabel='预测评分', title='80 条独立测试样本')
    fig.savefig(args.output / 'BP_训练与测试结果.png', dpi=180)
    plt.close(fig)
    (args.output / 'BP_结果.json').write_text(json.dumps(result['summary'], ensure_ascii=False, indent=2), encoding='utf-8')
    with (args.output / 'BP_训练误差.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=['epoch', 'mse'])
        writer.writeheader()
        writer.writerows(result['history'])
    np.savetxt(args.output / 'BP_预测.csv', np.c_[actual, result['prediction'].ravel()],
               delimiter=',', header='actual,predicted', comments='')
    np.savez_compressed(args.output / 'BP_预测快照.npz', actual=actual,
                        **{f'epoch_{i}': p for i, p in result['snapshots'].items()})
    print('BP 测试结果：', result['summary'])
    print('结果目录：', args.output)
    if not args.no_show:
        try:
            plt.switch_backend('TkAgg')
        except ImportError as exc:
            print(f'图窗不可用：{exc}。可直接查看已保存的关键帧。')
            return result
        from matplotlib.animation import FuncAnimation
        fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), layout='constrained')
        line, = axes[0].plot([], [])
        axes[0].set(xlim=(0, EPOCHS), ylim=(0, max(losses)*1.05), xlabel='训练轮数', ylabel='标准化 MSE')
        dots = axes[1].scatter(actual, predictions[0], s=20)
        axes[1].plot(limits, limits, 'r--')
        axes[1].set(xlim=limits, ylim=limits, xlabel='真实评分', ylabel='预测评分')
        def update(frame):
            epoch = epochs[frame]
            line.set_data(np.arange(epoch+1), losses[:epoch+1])
            dots.set_offsets(np.c_[actual, predictions[frame]])
            fig.suptitle(f'BP 实际训练快照：第 {epoch} 轮')
            return line, dots
        animation = FuncAnimation(fig, update, frames=4, interval=1200,
                                  init_func=lambda: update(0), repeat_delay=1500)
        print('播放第 0、100、1000、5000 轮快照；关闭窗口结束。')
        plt.show()
        plt.close(fig)
    return result


if __name__ == '__main__':
    main()
