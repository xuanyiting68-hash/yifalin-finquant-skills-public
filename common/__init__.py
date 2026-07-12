# -*- coding: utf-8 -*-
"""兼容垫片：`common` 已更名为 `finquant_common`。

本包仅为旧引用保留（repo 内相对引用场景），不随 pip 包分发。
请改用: from finquant_common.instruments import ...
"""
import warnings

warnings.warn(
    "`common` 已更名为 `finquant_common`，兼容垫片将在后续版本移除",
    DeprecationWarning,
    stacklevel=2,
)
