#!/usr/bin/env python3
"""有向图单源最短路查询求解器。

读 /input/<id>.in，写 /output/<id>.out；/input 不存在时读标准输入、
写标准输出（本地测试用）。标准输入在评分时是关闭的，只打印答案
会得零分，所以必须走文件。

方法：查询按源点分组，每源点跑一次 Dijkstra（heapq，精确整数），
该源点的目标全部 settle 即停；重复的查询对只算一次。
- 平行边只留权重最小的一条
- 0 权边保留（Dijkstra 只要求非负权）
- s=t 答案 0；不可达 -1
只用标准库，无网络。
"""

import os
import sys
from heapq import heappush, heappop


def solve_nums(a):
    """a: 输入全部整数。返回答案整数列表。"""
    it = iter(a)
    n = next(it)
    m = next(it)
    q = next(it)
    # 平行边去重，保留最小权重；键用 u*n+v 的整数，比元组键快。
    best = {}
    for _ in range(m):
        u = next(it)
        v = next(it)
        w = next(it)
        k = u * n + v
        old = best.get(k)
        if old is None or w < old:
            best[k] = w
    # 邻接表
    adj = [[] for _ in range(n)]
    for k, w in best.items():
        u, v = divmod(k, n)
        adj[u].append((v, w))
    # 查询按源点分组；同一源点内按目标分组（重复查询对只算一次）。
    by_src = {}
    for i in range(q):
        s = next(it)
        t = next(it)
        d = by_src.get(s)
        if d is None:
            by_src[s] = {t: [i]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [i]
            else:
                lst.append(i)
    ans = [-1] * q
    # 每源点一次 Dijkstra。dist/seen 用“时间戳”数组：只分配一次，
    # 每源点换一个 token，避免源点多时每源点建一张 O(N) 的表，也
    # 比 dict 更快（列表下标代替字典查找）。
    dist = [0] * n
    seen = [0] * n
    token = 0
    for s, targets in by_src.items():
        remaining = len(targets)
        # s=t 的答案是 0，直接记下并从目标里去掉。
        if s in targets:
            for i in targets.pop(s):
                ans[i] = 0
            remaining -= 1
        if remaining == 0:
            continue
        token += 1
        dist[s] = 0
        seen[s] = token
        heap = [(0, s)]
        while heap and remaining:
            du, u = heappop(heap)
            if seen[u] != token or du != dist[u]:
                continue
            lst = targets.get(u)
            if lst is not None:
                for i in lst:
                    ans[i] = du
                remaining -= 1
                if remaining == 0:
                    break
            for v, w in adj[u]:
                nd = du + w
                if seen[v] != token or nd < dist[v]:
                    dist[v] = nd
                    seen[v] = token
                    heappush(heap, (nd, v))
    return ans


def main():
    in_dir = os.environ.get("SP_INPUT_DIR", "/input")
    out_dir = os.environ.get("SP_OUTPUT_DIR", "/output")
    in_path = None
    out_id = None
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = None
    if names:
        for name in names:
            if name.endswith(".in"):
                in_path = os.path.join(in_dir, name)
                out_id = name[:-3]
                break
    if in_path is not None:
        with open(in_path, "rb") as f:
            data = f.read()
        answers = solve_nums(list(map(int, data.split())))
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, out_id + ".out"), "w") as f:
            f.write("\n".join(map(str, answers)))
            f.write("\n")
    else:
        data = sys.stdin.buffer.read()
        if not data:
            return
        answers = solve_nums(list(map(int, data.split())))
        sys.stdout.write("\n".join(map(str, answers)))
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
