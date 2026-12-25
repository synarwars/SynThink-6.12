#!/usr/bin/env python3
"""Create a dependency-ordered module load list for POCO F1 beryllium.

The installer ships the complete modules_install tree. This list loads only
the beryllium platform modules selected below; unrelated architectures and
optional drivers remain packaged but are not force-loaded.
"""
from __future__ import annotations
import argparse
from pathlib import Path

ROOT_MODULES = (
    "kernel/drivers/gpu/msm/msm_kgsl.ko",
    "kernel/net/qrtr/qrtr-smd.ko",
    "kernel/drivers/net/ipa/ipa.ko",
    "kernel/drivers/net/ethernet/qualcomm/rmnet/rmnet.ko",
    "kernel/drivers/net/wireless/ath/ath10k/ath10k_snoc.ko",
    "kernel/drivers/bluetooth/btqcomsmd.ko",
    "kernel/drivers/remoteproc/qcom_q6v5_adsp.ko",
    "kernel/drivers/remoteproc/qcom_q6v5_mss.ko",
    "kernel/drivers/remoteproc/qcom_q6v5_pas.ko",
    "kernel/drivers/misc/fastrpc.ko",
    "kernel/sound/soc/qcom/snd-soc-sdm845.ko",
    "kernel/drivers/mfd/wcd934x.ko",
    "kernel/drivers/gpio/gpio-wcd934x.ko",
    "kernel/sound/soc/codecs/snd-soc-wcd934x.ko",
    "kernel/drivers/slimbus/slim-qcom-ngd-ctrl.ko",
    "kernel/sound/soc/qcom/snd-soc-lpass-cpu.ko",
    "kernel/sound/soc/qcom/snd-soc-lpass-platform.ko",
    "kernel/sound/soc/qcom/snd-soc-lpass-cdc-dma.ko",
    "kernel/drivers/pinctrl/qcom/pinctrl-lpass-lpi.ko",
    "kernel/drivers/clk/qcom/lpasscc-sdm845.ko",
    "kernel/drivers/media/platform/qcom/venus/venus-dec.ko",
    "kernel/drivers/media/platform/qcom/venus/venus-enc.ko",
    "kernel/sound/soc/qcom/qdsp6/q6routing.ko",
    "kernel/sound/soc/qcom/qdsp6/snd-q6apm.ko",
)

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--module-root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    root = args.module_root.resolve()
    depfile = root / "modules.dep"
    if not depfile.is_file():
        raise SystemExit(f"missing depmod database: {depfile}")
    deps: dict[str, list[str]] = {}
    for line in depfile.read_text().splitlines():
        module, sep, required = line.partition(":")
        if not sep:
            raise SystemExit(f"malformed modules.dep line: {line}")
        deps[module.strip()] = required.split()

    ordered: list[str] = []
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(module: str) -> None:
        if module in visited:
            return
        if module in visiting:
            raise SystemExit(f"module dependency cycle detected at {module}")
        if module not in deps or not (root / module).is_file():
            raise SystemExit(f"required beryllium module/dependency missing: {module}")
        visiting.add(module)
        for dependency in deps[module]:
            visit(dependency)
        visiting.remove(module)
        visited.add(module)
        ordered.append(module)

    for module in ROOT_MODULES:
        visit(module)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(ordered) + "\n")
    print(f"PASS: {len(ordered)} beryllium modules/dependencies ordered from {len(ROOT_MODULES)} device roots")
    for module in ordered:
        print(module)

if __name__ == "__main__":
    main()
