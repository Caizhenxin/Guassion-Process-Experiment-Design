"""运行 python demo.py。仅使用组级标准差及模拟数据。"""
import math
import argparse
import numpy as np
from scipy.stats import f, ncf

# 18人预试，列为反应时优势(ms)、正确率优势(比例)、快慢端优势跨度(ms)
SD = np.array([[39.474,.080,75.229],[18.003,.098,44.890],
               [37.587,.103,71.523],[20.841,.108,96.274]])

def aipe(se=10):
    # 对每个指标向上取整，同一批人测三项，按每组最大值规划。
    return np.ceil((SD/[se,.03,30])**2).astype(int)

def power(n, effect=.244):
    # 每人一个差值，四组等大、独立、同方差。拒绝域取零假设下最右侧5%。
    critical = f.isf(.05,3,n-4)
    return ncf.sf(critical,3,n-4,n*effect**2)

def bfda(n, truth, tau=.5, threshold=10):
    # 独立教学例，单组标准化差值，已知总体标准差为1
    # H0: 均值0，H1: 均值服从 N(0,tau²)。固定样本、一次判断。
    # 在给定真值下模拟样本均值，直接求两种预测密度之比的对数。
    rng = np.random.default_rng(20261216)
    means = rng.normal(truth,1/math.sqrt(n),100000)
    v0, v1 = 1/n, 1/n+tau**2
    logbf = .5*(math.log(v0/v1)+means**2*(1/v0-1/v1))
    a = np.mean(logbf >= math.log(threshold))
    b = np.mean(logbf <= -math.log(threshold))
    return np.array([a,b,1-a-b])

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--se',type=float,default=10,help='RT目标标准误，毫秒')
    parser.add_argument('--effect',type=float,default=.244,help='四组差值效应量 f_D')
    parser.add_argument('--threshold',type=float,default=10,help='对称证据阈值')
    args=parser.parse_args()
    if not (args.se>0 and args.effect>0 and args.threshold>1):
        parser.error('标准误和效应量须为正，阈值须大于1')
    counts=aipe(args.se)
    print('AIPE 反应时、正确率、跨度所需人数')
    print(counts)
    print('各组人数',counts.max(axis=1),'总计',counts.max(axis=1).sum())
    print('四组交互检验力')
    for n in range(8,10001,4):
        if power(n,args.effect)>=.80:
            for k in range(max(8,n-4),n+1,4):
                print(k,'人',round(power(k,args.effect),4))
            break
    else:
        print('一万人内未达到目标')
    print('BFDA 教学模拟  样本量  真效应  支持H1%  支持H0%  证据不足%')
    for n in [50,100,200,400,800]:
        for truth in [0,.3]:
            print(n,truth,np.round(100*bfda(n,truth,threshold=args.threshold),1))
