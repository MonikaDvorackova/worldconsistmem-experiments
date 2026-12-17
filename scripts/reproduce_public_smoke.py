"""Reproduce the public symbolic smoke benchmark without overwriting frozen data."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
from tempfile import TemporaryDirectory
from generate_smoke import build_smoke
from worldconsistmem.baselines.load import assert_frozen_smoke, smoke_checksum


def run():
    before=assert_frozen_smoke()
    with TemporaryDirectory() as temp:
        root=Path(temp)
        outputs=[]
        for i in range(2):
            data=root/str(i)/"data"
            metrics=root/str(i)/"metrics"
            result=build_smoke(out_data=data,out_metrics=metrics)
            outputs.append({"digest":smoke_checksum(data),
                "metrics_sha256":hashlib.sha256((metrics/"smoke_metrics.json").read_bytes()).hexdigest(),
                "verdict":result["verdict"],"scale":result["scale"]})
        if outputs[0]!=outputs[1]:
            raise RuntimeError("fresh smoke runs disagree")
        if outputs[0]["verdict"]=="INVALID":
            raise RuntimeError("fresh smoke failed validation")
    after=assert_frozen_smoke()
    if before!=after:
        raise RuntimeError("frozen fixture changed")
    return {"frozen_sha256":before,"fresh_runs":outputs,"python":platform.python_version(),
            "scope":"symbolic smoke only; not a new LLM experiment"}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(run(),indent=2)+"\n")
