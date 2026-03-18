import numpy as np
from sklearn.datasets import make_regression
from sklearn.feature_selection import SelectKBest, f_regression
import matplotlib.pyplot as plt

# 生成一个回归数据集：
# n_samples=200 个样本，n_features=10 个特征，其中有效特征只有 2 个
X, y = make_regression(
    n_samples=200,
    n_features=10,
    n_informative=2,   # 真正有用的特征只有 2 列
    noise=10.0,
    random_state=42
)
print(X.shape, y.shape)

# 我们希望通过特征选择，把最相关的 3 个特征挑出来
k = 3
selector = SelectKBest(score_func=f_regression, k=k)

# 用训练数据拟合选择器
X_new = selector.fit_transform(X, y)

print("原始特征数：", X.shape[1])   # 10
print("选择后特征数：", X_new.shape[1])  # 3

# 每个特征的 F 分数
print("F 分数：", selector.scores_)

# 被选中的特征索引（从 0 开始）
selected_idx = selector.get_support(indices=True)
print("被选中的特征索引：", selected_idx)

j = 0  # 看第 0 个特征
plt.scatter(X[:, j], y)
plt.xlabel(f"feature_{j}")
plt.ylabel("y")
plt.title("feature_0 vs y")
plt.show()
