"""实验三：BP 神经网络质量预测（PDF 第 26–29 页）。

2–6–1 网络，tanh 隐含层、线性输出层，手写均方误差反向传播。
400 条教学模拟数据，随机划分 320/80；标准化仅使用训练集。
课件未给出数据生成公式，本文件明确补充公式，结果不冒充课件原数据。
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np


def generate_data(rng):
    temperature = rng.uniform(160, 200, 400)
    pressure = rng.uniform(3, 7, 400)
    t = (temperature - 180) / 20
    p = (pressure - 5) / 2
    # 教学模拟关系：趋势 + 非线性 + 温压交互 + 测量噪声，非真实生产数据。
    quality = 72 + 8 * t + 4 * p - 6 * t**2 + 3 * t * p + 2 * np.sin(np.pi * p)
    quality += rng.normal(0, 0.6, 400)
    return np.column_stack([temperature, pressure]), quality.reshape(-1, 1)


def initialize_weights(rng, hidden_size=6):
    return (rng.normal(0, 0.4, (2, hidden_size)), np.zeros((1, hidden_size)),
            rng.normal(0, 0.4, (hidden_size, 1)), np.zeros((1, 1)))


def forward(X, weights):
    W1, b1, W2, b2 = weights
    hidden = np.tanh(X @ W1 + b1)
    return hidden, hidden @ W2 + b2


def gradients(X, y, weights):
    """所有梯度基于同一组旧权值计算，之后统一更新。"""
    W1, b1, W2, b2 = weights
    hidden, prediction = forward(X, weights)
    d_out = 2 * (prediction - y) / len(X)
    d_hidden = (d_out @ W2.T) * (1 - hidden**2)
    return (X.T @ d_hidden, d_hidden.sum(axis=0, keepdims=True),
            hidden.T @ d_out, d_out.sum(axis=0, keepdims=True))


def train(X, y, weights, epochs=5000, learning_rate=0.03, on_step=None):
    losses = [float(np.mean((forward(X, weights)[1] - y)**2))]
    if on_step is not None:
        on_step(0, weights)
    for epoch in range(1, epochs + 1):
        updates = gradients(X, y, weights)
        weights = tuple(w - learning_rate * g for w, g in zip(weights, updates))
        loss = float(np.mean((forward(X, weights)[1] - y)**2))
        if not np.isfinite(loss):
            raise ValueError('训练发散，请减小学习率')
        losses.append(loss)
        # 每 50 轮保留一帧，既能观察学习过程，也不会创建 5000 帧。
        if on_step is not None and (epoch % 50 == 0 or epoch == epochs):
            on_step(epoch, weights)
    return weights, np.asarray(losses)


def run_experiment(seed=42, epochs=5000, learning_rate=0.03, on_step=None):
    if epochs < 1 or not np.isfinite(learning_rate) or learning_rate <= 0:
        raise ValueError('要求 epochs >= 1、learning_rate 为正有限数')
    rng = np.random.default_rng(seed)
    X, y = generate_data(rng)
    order = rng.permutation(len(X))
    train_ids, test_ids = order[:320], order[320:]
    X_train, y_train = X[train_ids], y[train_ids]
    # 严禁使用测试集计算标准化参数或参与权值更新。
    x_mean, x_std = X_train.mean(axis=0), X_train.std(axis=0)
    y_mean, y_std = y_train.mean(axis=0), y_train.std(axis=0)
    X_scaled = (X_train - x_mean) / x_std
    y_scaled = (y_train - y_mean) / y_std
    weights, losses = train(X_scaled, y_scaled, initialize_weights(rng), epochs, learning_rate, on_step)
    prediction = forward((X[test_ids] - x_mean) / x_std, weights)[1] * y_std + y_mean
    errors = prediction - y[test_ids]
    metrics = {'seed': seed, 'epochs': epochs, 'learning_rate': learning_rate,
               'train_count': len(train_ids), 'test_count': len(test_ids),
               'initial_standardized_mse': float(losses[0]), 'final_standardized_mse': float(losses[-1]),
               'test_mae': float(np.mean(np.abs(errors))),
               'test_rmse': float(np.sqrt(np.mean(errors**2))),
               'test_r2': float(1 - np.sum(errors**2) / np.sum((y[test_ids] - y[test_ids].mean())**2)),
               'data_source': '教学模拟数据，公式见 generate_data；并非课件未提供的原始数据'}
    return dict(X=X, y=y, train_ids=train_ids, test_ids=test_ids, weights=weights,
                losses=losses, prediction=prediction, metrics=metrics,
                x_mean=x_mean, x_std=x_std, y_mean=y_mean, y_std=y_std)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--epochs', type=int, default=5000)
    parser.add_argument('--learning-rate', type=float, default=0.03)
    parser.add_argument('--show', action='store_true', default=True, help='显示训练动画（默认开启）')
    parser.add_argument('--no-show', dest='show', action='store_false', help='仅保存结果，不弹窗')
    parser.add_argument('--interval', type=int, default=100, help='动画每帧间隔，毫秒')
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent.parent / 'results' / '03_bp_network')
    args = parser.parse_args()
    if args.interval <= 0:
        parser.error('--interval 必须大于 0')
    snapshots = []
    def record(epoch, weights):
        snapshots.append((epoch, tuple(w.copy() for w in weights)))
    try:
        result = run_experiment(args.seed, args.epochs, args.learning_rate, record if args.show else None)
    except ValueError as exc:
        parser.error(str(exc))
    import matplotlib
    matplotlib.use('TkAgg' if args.show else 'Agg')
    import matplotlib.pyplot as plt
    plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    args.output.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), layout='constrained')
    axes[0].plot(result['losses'])
    axes[0].set(xlabel='训练轮数', ylabel='标准化质量的 MSE', title='训练误差（含初始误差）')
    actual = result['y'][result['test_ids']].ravel()
    prediction = result['prediction'].ravel()
    axes[1].scatter(actual, prediction, s=20, alpha=0.75)
    low, high = min(actual.min(), prediction.min()), max(actual.max(), prediction.max())
    axes[1].plot([low, high], [low, high], '--', color='gray', label='理想预测')
    axes[1].set(xlabel='模拟真实质量评分', ylabel='预测质量评分', title='独立测试集（80 条）')
    axes[1].legend()
    for ax in axes:
        ax.grid(alpha=0.2)
    fig.savefig(args.output / 'bp_network.png', dpi=180)
    with (args.output / 'samples.csv').open('w', newline='', encoding='utf-8-sig') as stream:
        writer = csv.writer(stream)
        writer.writerow(['sample_id', 'temperature_C', 'pressure_MPa', 'quality', 'split'])
        train_ids = set(result['train_ids'].tolist())
        for i, (inputs, target) in enumerate(zip(result['X'], result['y'])):
            writer.writerow([i, *inputs, target[0], 'train' if i in train_ids else 'test'])
    np.savetxt(args.output / 'predictions.csv',
               np.column_stack([result['test_ids'], actual, prediction]), delimiter=',',
               header='sample_id,actual,predicted', comments='')
    np.savetxt(args.output / 'loss.csv', np.column_stack([np.arange(len(result['losses'])), result['losses']]),
               delimiter=',', header='epoch,standardized_mse', comments='')
    np.savez_compressed(args.output / 'model.npz', **dict(zip(['W1', 'b1', 'W2', 'b2'], result['weights'])),
                        **{key: result[key] for key in ['x_mean', 'x_std', 'y_mean', 'y_std']})
    (args.output / 'metrics.json').write_text(json.dumps(result['metrics'], ensure_ascii=False, indent=2), encoding='utf-8')
    metrics = result['metrics']
    print(f"测试集 MAE：{metrics['test_mae']:.3f} 分；RMSE：{metrics['test_rmse']:.3f} 分；R²：{metrics['test_r2']:.3f}")
    print('数据为教学模拟数据，具体公式见本文件 generate_data 函数。')
    print(f'结果目录：{args.output.resolve()}')
    if args.show:
        from matplotlib.animation import FuncAnimation
        line = axes[0].lines[0]
        points = axes[1].collections[0]
        X_test_scaled = (result['X'][result['test_ids']] - result['x_mean']) / result['x_std']
        predictions = [
            (forward(X_test_scaled, weights)[1] * result['y_std'] + result['y_mean']).ravel()
            for _, weights in snapshots
        ]
        # 固定坐标范围覆盖所有帧，避免初期预测被裁掉或轴不断跳动。
        low = min(actual.min(), min(p.min() for p in predictions))
        high = max(actual.max(), max(p.max() for p in predictions))
        margin = max(1, (high - low) * 0.05)
        axes[1].set_ylim(low - margin, high + margin)
        def update(frame):
            epoch = snapshots[frame][0]
            line.set_data(np.arange(epoch + 1), result['losses'][:epoch + 1])
            points.set_offsets(np.column_stack([actual, predictions[frame]]))
            axes[0].set_title(f'第 {epoch} 轮，MSE={result["losses"][epoch]:.4f}')
            axes[1].set_title(f'第 {epoch} 轮的测试集预测（仅展示，不参与训练）')
            return line, points
        animation = FuncAnimation(fig, update, frames=len(snapshots), init_func=lambda: update(0),
                                  interval=args.interval, repeat_delay=1500, cache_frame_data=False)
        print('正在循环播放训练过程（每 50 轮一帧），关闭图窗结束。')
        plt.show()
    plt.close(fig)


if __name__ == '__main__':
    main()
