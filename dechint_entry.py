# -*- coding: utf-8 -*-
"""
DecHint — IDA 9.x directory plugin entry point.

Deployment:
  Copy the dechint folder to IDA's plugins directory:
    <IDA_INSTALL>/plugins/dechint/
  IDA 9.x auto-discovers ida-plugin.json and loads the plugin.
"""

import sys
import os

# 确保插件自身目录在 sys.path 中, 使内部模块可以用绝对导入
# 这里的 __file__ 指向 dechint/dechint_entry.py
# _PLUGIN_DIR 就是 dechint/ 目录本身
_PLUGIN_DIR = os.path.dirname(os.path.abspath(__file__))
if _PLUGIN_DIR not in sys.path:
    sys.path.insert(0, _PLUGIN_DIR)

from dh_core.plugin import DecHintPlugin


def PLUGIN_ENTRY():
    """Called by IDA to instantiate the plugin."""
    return DecHintPlugin()
