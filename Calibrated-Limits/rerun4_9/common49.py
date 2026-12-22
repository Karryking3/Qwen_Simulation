"""Shared paths. Only import frozen 4.8 components, leave its results untouched."""
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
OLD=ROOT/'rerun4_8'
if str(OLD) not in sys.path:
    sys.path.insert(1,str(OLD))

import dataset
import engine
import service48
import comm
import roof

SCENARIOS=('slow','target','fast')
CASES=[(m,h,t) for m in dataset.MODELS for h in dataset.MTPS for t in dataset.TAGS]
