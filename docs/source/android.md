# The Android app

OrchestrANT's window also runs on Android 14 and newer, on Python 3.15 like everything else here. It has three pages: photos, the
assistant and the owner's page. The window and its widgets are the desktop's ([the window](window.md)).

## What differs from the desktop

| | desktop | Android |
| --- | --- | --- |
| objects are found by | OxidANT, or Python with `--engine python` | OxidANT alone |
| a photo is read by | OpenCV | OxidANT (`read_picture`) |
| live camera, devices, profiling | yes | not yet |
| a board on a cable | yes | no, Android gives the bridge no serial port |

No index has a wheel of OpenCV or psutil for Python 3.15 on Android. `orchestrant/phone.py` therefore starts the app without
them and without numpy. `tests/unit/test_phone.py` keeps it that way: an import of one of them in a shared module fails there.

## Build it

The build needs the Android image (`:latest-android`) with Python 3.15, which comes with its next build
([why](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/android-python.md)). Inside it:

1. Build OxidANT's module for each processor type with the NDK and `PYO3_CONFIG_FILE=/opt/android/python/<abi>/pyo3-config.txt`:
   `cargo build --release --manifest-path native/Cargo.toml --target aarch64-linux-android`, or `x86_64-linux-android`.
2. Lay out the app:

   ```bash
   python3 scripts/android/stage_app.py --out build/android \
     --module arm64-v8a=<lib_oxidant.so> --module x86_64=<lib_oxidant.so> \
     --library arm64-v8a=/opt/android/onnxruntime/lib/libonnxruntime.so \
     --library arm64-v8a=/opt/android/onnxruntime/lib/libonnxruntime-genai.so \
     --library x86_64=/opt/android/onnxruntime/x86_64/lib/libonnxruntime.so \
     --library x86_64=/opt/android/onnxruntime/x86_64/lib/libonnxruntime-genai.so
   ```

   The libraries are optional: without the first OxidANT finds objects with tract, without the second the assistant has no
   local model. The script stops if a library is built for a newer Android than the app installs on
   (`min_sdk_version` in `packaging/android/pyproject.toml`).

3. Build the package:

   ```bash
   cd build/android
   PIP_FIND_LINKS="$PWD/wheels /opt/flet/wheels" flet-build build apk --yes --arch arm64-v8a x86_64
   ```

The package is signed with a debug key. An installable release needs a key of its own.

## What was tested

On 2026-12-29 on an Android 15 emulator (x86_64), with ONNX Runtime and GenAI packed in:

- The example photo shows both cats, 94 % and 52 %, in 0.6 seconds on ONNX Runtime (XNNPACK).
- The assistant downloads SmolLM2 135M and Qwen3 0.6B and answers with both. Qwen3 wrote 32 tokens a second, and as an agent
  it got 17 times 23 right.

No real phone was tested yet. Start the emulator with `-qemu -cpu host`: its own processor has no AVX2, and SmolLM2 wrote 0.4
tokens a second there.
