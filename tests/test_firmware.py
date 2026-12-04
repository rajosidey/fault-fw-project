import subprocess
import sys
import re

EXPECTED_RESULTS = {
    "healthy": (0, 0),
    "stuck_high": (3, 1),
    "stuck_low": (3, 1),
    "intermittent": (3, 1)
}

def extract_results(output,mode):
    faults_match = re.search(r"Total faults:\s*(\d+)", output)
    persistent_match = re.search(
        r"Persistent fault events:\s*(\d+)", output
    )

    if not faults_match or not persistent_match:
        return None

    total_faults = int(faults_match.group(1))
    persistent_events = int(persistent_match.group(1))
    fault_messages = output.count("[FAULT] sample=")
    fallback_values = re.findall(r"-> fallback=(\d+)", output)
    corrected_values = re.findall(
        r"Verified corrected value=(\d+)", output
    )
    persistent_messages = output.count(
        "[PERSISTENT FAULT] Sensor failure confirmed!"
    )
    boot_messages = output.count(
        "Boot OK: Cortex-M3 Fault-Injection Demo"
    )

    checks = {
        "boot_exactly_once": boot_messages == 1,
    }

    if mode == "healthy":
        checks.update({
            "no_faults": total_faults == 0 and fault_messages == 0,
            "no_fallbacks": len(fallback_values) == 0,
            "no_corrected_values": len(corrected_values) == 0,
            "no_persistent_faults": persistent_messages == 0,
        })

    else:
        checks.update({
            "exactly_three_faults": total_faults == 3 and fault_messages == 3,
            "exactly_three_fallbacks": len(fallback_values) == 3,
            "exactly_three_corrections": len(corrected_values) == 3,
            "all_fallbacks_are_25": all(
                int(value) == 25 for value in fallback_values
            ),
            "all_corrections_are_25": all(
                int(value) == 25 for value in corrected_values
            ),
            "exactly_one_persistent_event": (
                persistent_events == 1 and persistent_messages == 1
            ),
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

    actual = extract_results(output,mode)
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
