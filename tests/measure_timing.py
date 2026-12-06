import subprocess
import time

MODES = ["healthy", "stuck_high", "stuck_low", "intermittent"]

def build_firmware(mode):
    print(f"\nBuilding {mode} firmware...")

    result = subprocess.run(
        ["make", mode],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print(result.stderr)
        raise RuntimeError(f"Build failed for {mode}")


def measure_firmware(mode, runs=20):
    timings = []

    for run in range(runs):
        print(f"  Run {run + 1}/{runs}...")

        log_file = f"{mode}_timing_{run + 1}.log"

        start = time.perf_counter()

        process = subprocess.Popen(
            [
                "qemu-system-arm",
                "-M", "mps2-an385",
                "-nographic",
                "-serial", f"file:{log_file}",
                "-monitor", "none",
                "-kernel", "build/firmware.elf"
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

        try:
            completed = False

            while time.perf_counter() - start < 10:
                try:
                    with open(log_file, "r") as file:
                        if "Run complete." in file.read():
                            completed = True
                            break
                except FileNotFoundError:
                    pass

                time.sleep(0.01)

            elapsed = time.perf_counter() - start

            if not completed:
                raise RuntimeError(f"{mode} did not complete")

            timings.append(elapsed)

        finally:
            process.terminate()
            process.wait()

    average = sum(timings) / len(timings)
    print(f"{mode}: average = {average:.4f} seconds")
    return average


def main():
    results = {}

    for mode in MODES:
        build_firmware(mode)
        results[mode] = measure_firmware(mode)

    print("\n===== TIMING RESULTS =====")
    for mode, timing in results.items():
        print(f"{mode:12s}: {timing:.4f} seconds")


if __name__ == "__main__":
    main()

