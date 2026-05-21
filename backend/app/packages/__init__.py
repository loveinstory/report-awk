# Package registry
from enum import Enum

class Package(str):
    P01 = "p01"
    P02 = "p02"

PACKAGES = [Package.P01, Package.P02]

PACKAGE_META = {
    Package.P01: {
        "label": "糖脂代谢综合评估健康管理报告",
        "short_label": "糖脂代谢",
    },
    Package.P02: {
        "label": "肠道功能综合评估健康管理报告",
        "short_label": "肠道功能",
    },
}

def get_package(name: str):
    """Dynamic import helper — avoids importlib overhead in hot paths."""
    import importlib
    return importlib.import_module(f"app.packages.{name}")