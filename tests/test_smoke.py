# -*- coding: utf-8 -*-
"""CI 冒烟测试：确认分发包 finquant_common 在 clean 环境可导入。

不测业务逻辑，仅验证打包/安装管道通（`pip install -e .` 后包可 import）。
"""


def test_finquant_common_importable():
    import finquant_common  # noqa: F401


def test_finquant_common_modules_importable():
    from finquant_common import instruments, calendars  # noqa: F401
