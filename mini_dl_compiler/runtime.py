from __future__ import annotations

import ctypes
from pathlib import Path
from typing import Sequence

import numpy as np


def run_compiled(shared_lib: Path, input_array: np.ndarray, output_shape: Sequence[int]) -> np.ndarray:
    x = np.asarray(input_array, dtype=np.float32, order="C")
    y = np.empty(tuple(int(v) for v in output_shape), dtype=np.float32)

    lib = ctypes.CDLL(str(shared_lib))
    fn = lib.run_inference
    fn.argtypes = [
        ctypes.POINTER(ctypes.c_float),
        ctypes.POINTER(ctypes.c_float),
    ]
    fn.restype = None

    fn(
        x.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
        y.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
    )
    return y
