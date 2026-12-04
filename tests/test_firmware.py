import subprocess
import sys
import re

EXPECTED_RESULTS = {
    "healthy": (0, 0),
    "stuck_high": (3, 1),
    "stuck_low": (3, 1),
    "intermittent": (3, 1)
}

def extract_results(output):
    faults_match = re.search(r"Total faults:\s*(\d+)", output)
    persistent_match = re.search(
        r"Persistent fault events:\s*(\d+)", output
    )

    if not faults_match or not persistent_match:
        return None

    total_faults = int(faults_match.group(1))
    persistent_events = int(persistent_match.group(1))

    checks = {
        "boot": "Boot OK: Cortex-M3 Fault-Injection Demo" in output,
    }

    if total_faults > 0:
        checks.update({
            "fault_detection": "[FAULT] sample=" in output,
            "fallback_recovery": "-> fallback=" in output,
            "corrected_value": "Verified corrected value=" in output,
        })
    else:
        checks.update({
            "no_false_faults": "[FAULT] sample=" not in output,
            "no_unnecessary_recovery": "-> fallback=" not in output,
        })

    if not all(checks.values()):
        print("\nVALIDATION CHECKS:")
        for name, passed in checks.items():
            print(f"{name}: {'PASS' if passed else 'FAIL'}")
        return None

    return total_faults, persistent_events

def build_firmware(mode):
    print(f"\nBuilding firmware mode: {mode}")

    result = subprocess.run(
        ["make", mode],
        capture_output=True,
        text=True
    )

    print(result.stdout)

    if result.returncode != 0:
        print(f"BUILD FAILED: {mode}")
        print(result.stderr)
        sys.exit(1)

    print(f"BUILD SUCCESSFUL: {mode}")

def run_firmware():
    print("\nStarting QEMU...")

    try:
        result = subprocess.run(
            [
                "qemu-system-arm",
                "-M", "mps2-an385",
                "-nographic",
                "-kernel", "build/firmware.elf"
            ],
            capture_output=True,
            text=True,
            timeout=5
        )

        return result.stdout + result.stderr

    except subprocess.TimeoutExpired as error:
        stdout = error.stdout or ""
        stderr = error.stderr or ""

        if isinstance(stdout, bytes):
            stdout = stdout.decode("utf-8", errors="replace")

        if isinstance(stderr, bytes):
            stderr = stderr.decode("utf-8", errors="replace")

        return stdout + stderr
def test_firmware_mode(mode):
    print(f"\n========== TESTING {mode.upper()} ==========")

    build_firmware(mode)

    output = run_firmware()

    print("\nFirmware output:")
    print(output)

    actual = extract_results(output)
    expected = EXPECTED_RESULTS[mode]

    if actual == expected:
        print(f"PASS: {mode}")
        return True

    print(f"FAIL: {mode}")
    print(f"Expected: {expected}")
    print(f"Actual:   {actual}")

    return False

def main():
    modes = ["healthy", "stuck_high", "stuck_low", "intermittent"]

    passed = 0
    failed = 0

    for mode in modes:
        if test_firmware_mode(mode):
            passed += 1
        else:
            failed += 1

    print("\n========== FINAL TEST SUMMARY ==========")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")

    if failed > 0:
        sys.exit(1)

    print("\nALL TESTS PASSED!")

if __name__ == "__main__":
    main()
