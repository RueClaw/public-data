# Bloody Kernel (Ataraxy-Labs/bloodykernel)

**Repo:** [Ataraxy Labs](https://github.com/Ataraxy-Labs/bloodykernel) · [Interactive guide source](bloodykernel.html)
**License:** [MIT](https://github.com/Ataraxy-Labs/bloodykernel/blob/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d/LICENSE) — retain copyright and permission notices in copies or substantial portions; see [third-party notes](https://github.com/Ataraxy-Labs/bloodykernel/blob/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d/THIRD-PARTY.md).
**Reviewed:** 2026-12-30 UTC · **Revision:** [bec0f3be4b55642089fa7a29c36d2e1cdd123a4d](https://github.com/Ataraxy-Labs/bloodykernel/tree/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d), dated Dec 30.
**Scope:** Selected kernel entry, syscall and ext4 paths, build, benchmark, test and release files below. Static review and arithmetic only. No build, boot, upstream tests, recovery trials or benchmark runs.
**Stack:** Blood 0.0.24, LLVM 22, x86-64 Firecracker, ext4, Python and shell tooling.

## Verdict

📚 **Study it for disposable jobs that start a fresh machine. Keep Linux for persistent or general-purpose guests.** The authors report saving 250 ms at launch but just 1 ms on an already-running Git status check. Whether you can reuse a machine matters more to this decision than the headline speed ratio.

## What it is

A replacement guest kernel for cloud agents, not a replacement for Firecracker. The [build](https://github.com/Ataraxy-Labs/bloodykernel/blob/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d/kernel/build.sh#L1-L15) combines common and machine-specific Blood sources. The [entry point](https://github.com/Ataraxy-Labs/bloodykernel/blob/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d/kernel/x86/main.blood#L14-L28) reads job arguments and environment and creates the initial CPU and shared machine state. A [syscall dispatcher](https://github.com/Ataraxy-Labs/bloodykernel/blob/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d/kernel/src/sys.blood#L365-L446) translates operations such as rename and file sync into kernel routines. The aim is to run existing Linux binaries unchanged.

The [platform notes](https://github.com/Ataraxy-Labs/bloodykernel/blob/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d/README.md#L40-L43) specify Haswell/Zen or newer and an ext4 disk. The [application list](https://github.com/Ataraxy-Labs/bloodykernel/blob/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d/README.md#L101-L116) includes Python, Node, Git, Postgres and Docker. XFS, NFSv4 and much of eBPF are missing; GPUs, Wi-Fi and USB are outside the plan. The authors caution against relying on it for user separation or irreplaceable data.

## What did the clock measure?

[Author figures](https://github.com/Ataraxy-Labs/bloodykernel/blob/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d/README.md#L14-L35), same cloud host and two vCPUs, against Firecracker Linux 6.1. CPU protection settings differed, limiting attribution. Crucially, the [benchmark notes](https://github.com/Ataraxy-Labs/bloodykernel/blob/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d/bench/README.md) say the figures came from an earlier script. The current protocol explains the categories, not the exact historical samples.

| Reported measure | Linux | Bloody Kernel | Interpretation |
|---|---:|---:|---|
| Start | 365 ms | 115 ms | 3.17× ratio, not time to finish an agent job |
| Just started | 65 MB | 21 MB | 44 MB difference, not guaranteed capacity per VM |
| Loaded kernel | 23 MB | 5.7 MB | Image footprint, not another saving to add to 44 MB |
| Git status | 4.9 ms | 3.9 ms | 1 ms gap on the selected project |
| One Postgres query | 9.7 ms | 7.1 ms | Client invocation, not server throughput |

**Launch.** The [host runner](https://github.com/Ataraxy-Labs/bloodykernel/blob/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d/bench/run.py#L17-L68) alternates kernels, drops the first start and defaults to 11 measured starts per kernel with 1,024 MiB guest RAM. It times process launch through receipt of MACHINE-STARTS and reads host-side VmHWM (peak resident memory so far, KiB divided by 1,024). This is neither guest idle usage over time nor peak memory during a build. The runner does not derive the loaded-image row. I found no historical per-run samples in the benchmark directory to estimate variance.

**Commands.** The default three rounds use 4,096 MiB guests. The [guest script](https://github.com/Ataraxy-Labs/bloodykernel/blob/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d/bench/known.py#L7-L31) times shell commands, discards a warm-up and normally takes the middle of nine observations, then the host takes the middle across rounds. Git runs against a modified Python library copy. The answer check uses the last output of participating rows, not every repetition. [Postgres](https://github.com/Ataraxy-Labs/bloodykernel/blob/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d/bench/known.py#L44-L49) is already running when the client asks for SELECT 1. The authors report Linux wins on many-file copies, individual row saves and concurrent communication.

**Worked comparison.** Add one launch to one status call and the illustrative totals are 369.9 versus 118.9 ms. Reuse the VM and 250 of those 251 ms disappear. These sums combine separate tests with different memory defaults; they are not measured cold Git latencies.

## Compatibility is a sequence of operations

**Open → edit → save.** An otherwise acceptable ext4 volume without extents is [held read-only](https://github.com/Ataraxy-Labs/bloodykernel/blob/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d/kernel/x86/ext4.blood#L539-L595). Unsupported incompatible features can instead reject the mount; supported block sizes top out at 4 KiB. A reader might list the project and still be unable to create an edited file. Check the image features and intended write path, not just whether the shell starts.

**Sync → reopen.** For ordinary disk files the [sync calls](https://github.com/Ataraxy-Labs/bloodykernel/blob/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d/kernel/src/sys.blood#L445-L446) share a save path. The ext4 code describes [ordered updates](https://github.com/Ataraxy-Labs/bloodykernel/blob/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d/kernel/x86/ext4.blood#L1-L4) and implements [journal replay](https://github.com/Ataraxy-Labs/bloodykernel/blob/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d/kernel/x86/ext4.blood#L711-L772). That is evidence of persistence machinery, not proof of Linux-equivalent fsync semantics or successful recovery of every acknowledged transaction. A query returning 1 exercises neither guarantee.

**Run → compare.** The [test suite](https://github.com/Ataraxy-Labs/bloodykernel/blob/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d/tests/README.md) compares printed results with Linux 6.18 (6.12 for one case), distinct from the performance baseline and the stated 6.17 behavior target. [Lock tests](https://github.com/Ataraxy-Labs/bloodykernel/blob/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d/tests/programs/locks.py#L1-L14) cover more than program startup, including lock ranges and event ordering, but cannot establish every thread interleaving. The [status report](https://github.com/Ataraxy-Labs/bloodykernel/blob/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d/README.md#L109-L116) notes one unexplained program failure among 14 in the first of 36 runs and no serial login after systemd services start. Neither establishes a cause.

## Release and operating choice

[Release v0.1.1](https://github.com/Ataraxy-Labs/bloodykernel/releases/tag/v0.1.1) was published Dec 29 at [eb4ec74](https://github.com/Ataraxy-Labs/bloodykernel/commit/eb4ec74892cb23e9a0a504fd5bbf0e468b8c3136), not the reviewed tip. The [release checker](https://github.com/Ataraxy-Labs/bloodykernel/blob/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d/tools/check_release.py#L1-L10) describes shell, archive, comparison and benchmark checks. No GitHub Actions workflow appears in the [reviewed tree](https://github.com/Ataraxy-Labs/bloodykernel/tree/bec0f3be4b55642089fa7a29c36d2e1cdd123a4d/.github); a script is not a passing CI record.

For a fixed, disposable worker, compare one representative task from launch to verified output against the same task on a slim Linux Firecracker guest. Include a reused Linux guest if the workload allows it. Expect the launch advantage to matter most for short, fresh jobs. If the job needs persistent edits, broad filesystem support or dependable service administration, stay on Linux rather than extrapolating from command timings.

**Attribution:** Ataraxy Labs, bloodykernel (MIT). Figures and known failures are upstream reports; calculations and recommendation are independent.
