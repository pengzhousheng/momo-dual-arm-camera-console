"""Run the Momo workbench with two local P7 simulators."""

import argparse
import json
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request


LOOPBACK = "127.0.0.1"
SOURCE = Path(__file__).resolve().parent.parent / "source"


def check_ports(ports):
    for port in ports:
        with socket.socket() as probe:
            try:
                probe.bind((LOOPBACK, port))
            except OSError as error:
                raise RuntimeError(f"端口 {port} 已占用，请用 --port 选择另外三个连续端口。") from error


def configure(primary_port, secondary_port):
    factory = SOURCE / "shared/robot/p7/defaults/robot_config.json"
    if not factory.is_file():
        raise RuntimeError("请先运行 git submodule update --init --recursive。")
    if not (SOURCE / "computer/web/dist/index.html").is_file():
        raise RuntimeError("请先在 source/computer/web 安装依赖并运行 npm run build。")

    cache = SOURCE / "data/computer"
    settings = cache / "settings.json"
    wanted = {"pi_host": LOOPBACK, "pi_port": primary_port,
              "sim_secondary_port": secondary_port, "board": "p7"}
    if settings.exists():
        current = json.loads(settings.read_text(encoding="utf-8"))
        if any(current.get(field) != value for field, value in wanted.items()):
            raise RuntimeError("现有连接设置与本机双仿真不同。请使用新检出的作品库目录，或使用现有设置对应的端口。")
    else:
        cache.mkdir(parents=True, exist_ok=True)
        settings.write_text(json.dumps(wanted, indent=2) + "\n", encoding="utf-8")

    for directory in (cache, cache / "sim_arm_2", SOURCE / "data/pi", SOURCE / "data/pi_sim_2"):
        directory.mkdir(parents=True, exist_ok=True)
        config = directory / "robot_config.json"
        if not config.exists():
            shutil.copyfile(factory, config)


def wait_ready(process, address, verify_sim=False):
    deadline = time.monotonic() + 45
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"服务提前退出（{process.returncode}），请查看上方启动日志。")
        try:
            with urllib.request.urlopen(address, timeout=1) as response:
                if not verify_sim or json.load(response).get("is_sim") is True:
                    return
        except (OSError, ValueError, urllib.error.URLError):
            pass
        time.sleep(0.25)
    raise RuntimeError(f"服务启动超时：{address}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", default=8070, type=int, help="工作台端口，两台仿真依次使用后面的两个端口")
    args = parser.parse_args()
    if not 1024 <= args.port <= 65533:
        parser.error("--port 需在 1024 到 65533 之间")

    web, primary, secondary = range(args.port, args.port + 3)
    check_ports((web, primary, secondary))
    configure(primary, secondary)
    services = []
    arm_args = ["-m", "pi.service", "--driver", "sim", "--arm", "p7", "--host", LOOPBACK, "--port"]

    try:
        for port, extra in ((primary, []), (secondary, ["--secondary-sim"])):
            process = subprocess.Popen([sys.executable, *arm_args, str(port), *extra], cwd=SOURCE)
            services.append(process)
        for port, process in zip((primary, secondary), services):
            wait_ready(process, f"http://{LOOPBACK}:{port}/api/status", verify_sim=True)

        console = subprocess.Popen(
            [sys.executable, "-m", "computer.service", "--host", LOOPBACK, "--port", str(web)], cwd=SOURCE
        )
        services.append(console)
        address = f"http://{LOOPBACK}:{web}/"
        wait_ready(console, address)
        print(f"Momo 定制工作台 · {address}", flush=True)
        while all(process.poll() is None for process in services):
            time.sleep(0.5)
        raise RuntimeError("有服务已退出，请查看上方日志。")
    except KeyboardInterrupt:
        pass
    finally:
        for process in reversed(services):
            if process.poll() is None:
                process.terminate()
        for process in reversed(services):
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError) as error:
        raise SystemExit(str(error)) from None
