#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速验证脚本 - 回测前10个交易日
用于验证环境配置和策略逻辑是否正常运行
"""
import sys
import os
sys.dont_write_bytecode = True

# 确保能导入主脚本
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import subprocess

# 直接调用主脚本的 --days 10 参数
script = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                      'overnight_arbitrage.py')
result = subprocess.run(
    [sys.executable, '-X', 'utf8', script, '--days', '10', '--stocks', '200'],
    cwd=os.path.dirname(os.path.abspath(__file__))
)
sys.exit(result.returncode)
