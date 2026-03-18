# import numpy as np
# import sys

# # 示例数据
# mu = np.array([0.10, 0.12, 0.08])        # 三支股票的期望收益
# sigma = np.array([0.15, 0.20, 0.10])     # 波动率
# corr = np.array([
#     [1.0, 0.2, 0.1],
#     [0.2, 1.0, 0.3],
#     [0.1, 0.3, 1.0]
# ])

# # 协方差矩阵
# Sigma = np.outer(sigma, sigma) * corr

# # 无风险利率
# rf = 0.03

# # 计算最大夏普比率投资组合
# w_tan = np.linalg.inv(Sigma) @ (mu - rf)
# w_tan = w_tan / np.sum(w_tan)

# print("最优权重：", w_tan)

# input = sys.stdin.readline

# list = {}
# list[1] = 1
# print(list.get(1))
# print(list)

import sys
sys.setrecursionlimit(200000)


def main():
    input = sys.stdin.readline

    n = int(input().strip())
    # 颜色从 1 开始，下标对齐：colors[1] 是 1 号点的颜色
    colors = [0] + list(map(int, input().split()))

    # 建树（无向边转邻接表）
    adj = [[] for _ in range(n + 1)]
    for _ in range(n - 1):
        u, v = map(int, input().split())
        adj[u].append(v)
        adj[v].append(u)

    ans = 0  # 全局最大异或值

    def dfs(u: int, parent: int):
        nonlocal ans

        # big: 当前子树（以 u 为根）的颜色计数表
        # 使用“小的往大的里合并”，减少拷贝
        big = {}  # color -> count

        # 先处理子节点
        for v in adj[u]:
            if v == parent:
                continue
            child_map = dfs(v, u)  # 得到以 v 为根的子树颜色统计

            # small-to-large：把小 dict 合并到大 dict
            if len(child_map) > len(big):
                big, child_map = child_map, big

            for col, cnt in child_map.items():
                big[col] = big.get(col, 0) + cnt

        # 把当前节点自己的颜色算进去
        c = colors[u]
        big[c] = big.get(c, 0) + 1

        # 现在 big 里就是以 u 为根的整棵子树的颜色频次
        # 第一步：找最大出现次数 maxFreq
        maxFreq = 0
        for cnt in big.values():
            if cnt > maxFreq:
                maxFreq = cnt

        # 第二步：计算：
        #  oddXor      = 所有出现次数为奇数的颜色的异或和
        #  maxOddXor   = 在“出现次数为 maxFreq 的颜色”中，且次数为奇数的颜色的异或和
        # 结果 = oddXor ^ maxOddXor（把这些“最多且奇数”的颜色从 oddXor 里扣掉）
        oddXor = 0
        maxOddXor = 0

        for col, cnt in big.items():
            if cnt & 1:         # 奇数次才有异或贡献
                oddXor ^= col
            if cnt == maxFreq and (cnt & 1):
                maxOddXor ^= col

        val = oddXor ^ maxOddXor

        if val > ans:
            ans = val

        return big

    # 题目给的是 1 号点为根，我们从 1 开始 DFS
    dfs(1, 0)

    print(ans)

def test():
   
    line = sys.stdin.readline().strip()
    if not line:
        return
    n = int(line)

    # 把 n 转成 32 位补码对应的非负数
    if n < 0:
        # n = (1 << 32) + n  # 等价于 n & 0xffffffff
        print((1<<32))
        print((1<<32) + n)

        print( format((1 << 32), '032b') )
        print( format((1 << 32) + n, '032b') )
        print(format(n & 0xffffffff, '032b'))
        print(bin(n))
        binary_str = format(n & 0xffffffff, '032b')
        print(binary_str)
        print(format((1 << 32) + n, '032b'))
        print(format(n, '032b'))
    print(n ^ 0xffffffff)
    print(n ^ 0xffffffff | 1)
    print(format((n ^ 0xffffffff) + 1, '032b'))
    b = bytes(127)
    print(b + 1)

def test2():
    #!/usr/bin/python
 
    tinydict = {'Name': 'Zara', 'Age': 7, 'Class': 'First'}
    
    print ("tinydict['Name']: ", tinydict['Name'])
    print ("tinydict['Age']: ", tinydict['Age'])
    print('Name' in tinydict)
    print('Zara' in tinydict)


if __name__ == "__main__":
    # main()
    test2()
