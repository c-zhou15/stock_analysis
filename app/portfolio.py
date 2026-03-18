# app/portfolio.py
from flask import Blueprint, render_template, request, jsonify
from app.models import StockDailyHistory  # 根据项目实际导入路径调整
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

bp = Blueprint('portfolio', __name__, template_folder='templates')

@bp.route('/portfolio')
def portfolio_page():
    return render_template('portfolio.html')

@bp.route('/api/portfolio/analyze', methods=['POST'])
def analyze():
    data = request.get_json() or request.form
    ts_codes_raw = data.get('ts_codes', '')
    start_date = data.get('start_date')
    end_date = data.get('end_date')
    rf = data.get('rf')
    interval = data.get('interval')  # '1', '15', '30'

    # 校验必填参数
    if not (ts_codes_raw and start_date and end_date and rf and interval):
        return jsonify({'error': '未输入必输参数'}), 400

    try:
        ts_codes = [s.strip() for s in ts_codes_raw.split(',') if s.strip()]
        start_dt = datetime.strptime(start_date, '%Y-%m-%d').date()
        end_dt = datetime.strptime(end_date, '%Y-%m-%d').date()
        rf = float(rf)
        interval = int(interval)
    except Exception as e:
        return jsonify({'error': f'参数格式错误: {str(e)}'}), 400

    # 为了保证有足够的数据，向前扩展 interval 天查询（如果需要）
    extended_start = start_dt - timedelta(days=interval)

    # 查询 StockDailyHistory（SQLAlchemy）
    history_query = StockDailyHistory.query.filter(
        StockDailyHistory.ts_code.in_(ts_codes),
        StockDailyHistory.trade_date >= extended_start.strftime('%Y-%m-%d'),
        StockDailyHistory.trade_date <= end_dt.strftime('%Y-%m-%d')
    ).order_by(StockDailyHistory.ts_code, StockDailyHistory.trade_date)

    # 将查询结果转换为 DataFrame
    rows = []
    for row in history_query:
        # 假设 StockDailyHistory 有字段: ts_code, trade_date, close
        rows.append({
            'ts_code': row.ts_code,
            'trade_date': row.trade_date,
            'close': float(row.close)
        })

    if not rows:
        return jsonify({'error': '没有找到匹配的历史数据'}), 404

    df = pd.DataFrame(rows)
    # 标准化日期
    df['trade_date'] = pd.to_datetime(df['trade_date'])
    df = df.pivot(index='trade_date', columns='ts_code', values='close')
    df = df.sort_index()

    # 只保留日期范围内（从 start_dt 开始）的数据
    df = df[df.index.date >= start_dt]
    df = df[df.index.date <= end_dt]

    # 计算 k 天收益率: pct_change(periods=k)
    # 因为不是每个交易日都出现所有股票，pct_change 会产生 NaN，之后按行 dropna
    returns = df.pct_change(periods=interval).dropna(how='all')

    # 对齐：只保留所有股票在同一行都有值的行（可用 dropna 来保证协方差计算正确）
    returns_aligned = returns.dropna(how='any')
    if returns_aligned.empty:
        return jsonify({'error': '按给定间隔对齐后没有足够数据'}), 400

    # 计算每支股票的年化或周期化收益率/波动率
    # 这里我们按 interval 天为一个周期，所以周期收益的均值与标准差直接用样本均值/样本标准差
    mean_returns = returns_aligned.mean()  # 平均周期收益
    std_returns = returns_aligned.std(ddof=1)  # 周期标准差

    # 协方差矩阵
    Sigma = returns_aligned.cov()

    # 最小方差组合权重： w = Sigma^{-1} 1 / (1^T Sigma^{-1} 1)
    ones = np.ones(len(Sigma))
    try:
        invSigma = np.linalg.inv(Sigma.values)
    except np.linalg.LinAlgError:
        return jsonify({'error': '协方差矩阵不可逆，请尝试增加样本或改变间隔'}), 400

    w_unnorm = invSigma.dot(ones)
    denom = ones.dot(w_unnorm)
    w = w_unnorm / denom

    weights = dict(zip(Sigma.columns.tolist(), w.tolist()))

    # 投资组合周期收益与波动率
    mu_p = mean_returns.values.dot(w)  # 组合平均周期收益
    sigma_p = np.sqrt(w.dot(Sigma.values).dot(w))

    # 如果用户希望年化，可根据交易日数换算（可选）
    result = {
        'per_stock': [],
        'portfolio': {
            'mean_return': float(mu_p),
            'volatility': float(sigma_p),
            'rf': rf
        }
    }

    for code in Sigma.columns:
        result['per_stock'].append({
            'ts_code': code,
            'mean_return': float(mean_returns[code]),
            'volatility': float(std_returns[code]),
            'weight': float(weights[code])
        })
        
    # 模拟有效前沿（假设不同目标收益下的最小方差）
    efficient_points = []
    for target in np.linspace(mean_returns.min(), mean_returns.max(), 20):
        A = ones.dot(invSigma).dot(ones)
        B = ones.dot(invSigma).dot(mean_returns)
        C = mean_returns.dot(invSigma).dot(mean_returns)
        lam = (C - B * target) / (A * C - B ** 2)
        gam = (A * target - B) / (A * C - B ** 2)
        w_eff = lam * invSigma.dot(ones) + gam * invSigma.dot(mean_returns)
        var_p = w_eff.dot(Sigma).dot(w_eff)
        efficient_points.append({'ret': float(target), 'vol': float(np.sqrt(var_p))})

    result['efficient_frontier'] = efficient_points

    return jsonify(result)