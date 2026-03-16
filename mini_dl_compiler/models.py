from __future__ import annotations

import torch
from torch import nn

# 一个简单的多层感知机模型
# TinyMLP继承自nn.Module，这是Pytorch中所有神经网络模块的基类
# 一个非常简单的两层全连接神经网络
""" 理解MLP如何提取特征
关键从“数据变换”的角度出发
1. 什么是特征？
    - ML中，特征是数据中对任务有意义的信息
    - 如识别手写数字：笔画的边缘，封闭的轮廓
    - 预测房价：面积，位置，楼层
原始数据（如像素值，原始特征）往往是零散的，MLP通过多层变换，将零散信息“整合”为有意义的特征

2. MLP特征提取原理：分层变换：
    - 线性变换——权重矩阵
    - 非线性激活
（1）输入层：接收原始数据，不做任何变换
    - 如手写数字图片28x28像素，平展为784维向量

3. 关于“非线性激活是不是不平滑、像不像曲线”
    - 常见激活如ReLU: f(x)=max(0, x)
    - 直观上就是：超过阈值(0)就保留，否则变为0
    - 单个ReLU神经元对应的是“分段线性”函数，在0点不平滑(有拐点)
    - 但它依然是非线性的，因为它不满足整体线性映射的性质
    - 一层时通常更像折线/分段函数；多层线性+激活叠加后，
      会形成更多分段，函数表达能力大幅提升，能逼近看起来平滑的曲线
    - 如果希望单层就更平滑，可考虑tanh/sigmoid/gelu/softplus等激活
"""
class TinyMLP(nn.Module):
    """A minimal model supported by the first compiler version."""

    # in_features: 输入特征维度数，它是Int而不是向量
    # hidden_features: 隐藏层特征维度
    # out_features: 输出特征维度
    def __init__(self, in_features: int, hidden_features: int, out_features: int):
        super().__init__()
        self.fc1 = nn.Linear(in_features, hidden_features)
        self.fc2 = nn.Linear(hidden_features, out_features)

    # 前向传播
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x先通过第一个线性激活层
        x = self.fc1(x)
        # 激活函数进行·非线性变换·
        x = torch.relu(x)
        x = self.fc2(x)
        return x

# 残差连接 residual connection
# 基本形式：y = x + F(x)
# - x是“直连分支”(identity skip)，F(x)是“可学习分支”
# - 即使F(x)暂时学得不好，x也能直接传递，信息不容易被破坏
# - 反向传播时有一条直通梯度路径，能缓解深层网络的梯度衰减/消失
# - 训练目标会自动决定“跳过多少”：
#   若这层暂时没用，参数会把F(x)学到接近0，此时y≈x（近似跳过）
#   若这层有用，参数会把F(x)学大一些，此时在x基础上做有效增量修正
# 直观理解：残差块不是“每层都重学全部表示”，而是学习“在原表示上改多少”
class ResidualMLP(nn.Module):
    """A small residual MLP: Linear -> ReLU -> Linear -> Add -> ReLU -> Linear."""

    def __init__(self, in_features: int, hidden_features: int, out_features: int):
        super().__init__()
        self.fc1 = nn.Linear(in_features, hidden_features)
        self.fc2 = nn.Linear(hidden_features, hidden_features)
        self.fc3 = nn.Linear(hidden_features, out_features)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h = torch.relu(self.fc1(x))
        h2 = self.fc2(h)
        # 残差相加：h <- h + h2，网络学习的是“增量”而不是完全重构
        h = torch.relu(h + h2)
        return self.fc3(h)


class ResidualBlock(nn.Module):
    def __init__(self, hidden_features: int):
        super().__init__()
        self.fc1 = nn.Linear(hidden_features, hidden_features)
        self.fc2 = nn.Linear(hidden_features, hidden_features)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        residual = x
        x = torch.relu(self.fc1(x))
        x = self.fc2(x)
        # identity skip: 当fc分支贡献小(≈0)时，输出近似保留原输入
        x = torch.relu(x + residual)
        return x


class DeepResidualMLP(nn.Module):
    """A deeper residual stack for more noticeable optimization opportunities."""

    def __init__(
        self,
        in_features: int,
        hidden_features: int,
        out_features: int,
        depth: int = 4,
    ):
        super().__init__()
        if depth < 1:
            raise ValueError("depth must be >= 1")
        self.stem = nn.Linear(in_features, hidden_features)
        self.blocks = nn.ModuleList([ResidualBlock(hidden_features) for _ in range(depth)])
        self.head = nn.Linear(hidden_features, out_features)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = torch.relu(self.stem(x))
        for block in self.blocks:
            x = block(x)
        return self.head(x)


def build_model(
    name: str,
    in_features: int,
    hidden_features: int,
    out_features: int,
    depth: int = 4,
) -> nn.Module:
    if name == "tiny_mlp":
        return TinyMLP(in_features, hidden_features, out_features)
    if name == "residual_mlp":
        return ResidualMLP(in_features, hidden_features, out_features)
    if name == "deep_residual_mlp":
        return DeepResidualMLP(in_features, hidden_features, out_features, depth=depth)
    raise ValueError(f"Unknown model name: {name}")
