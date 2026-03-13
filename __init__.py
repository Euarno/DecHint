# -*- coding: utf-8 -*-
"""
DecHint — Hex-Rays Pseudocode Expression Simplification Hints

Non-invasive annotation-style plugin for IDA Pro 9.x.
Analyzes Hex-Rays ctree AST to find mathematically equivalent simpler
expressions and displays them as comments / in a report window.

Deployment (IDA 9.x directory plugin):
    Copy the dechint folder to IDA's plugins directory:
        <IDA_INSTALL>/plugins/dechint/
    IDA 9.x auto-discovers ida-plugin.json and loads the plugin.

Requirements:
    - IDA Pro >= 9.0 with Hex-Rays decompiler
    - Python 3.x
"""

from __future__ import annotations

import sys
import os

_PLUGIN_DIR = os.path.dirname(os.path.abspath(__file__))
if _PLUGIN_DIR not in sys.path:
    sys.path.insert(0, _PLUGIN_DIR)

PLUGIN_NAME    = "DecHint"
PLUGIN_VERSION = "1.1.0"
PLUGIN_HOTKEY  = "Ctrl+Shift+H"
