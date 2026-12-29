# The Android app

OrchestrANT's window also runs on Android, on Python 3.15 like everything else here. It has three pages: photos, the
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
     --library arm64-v8a=/opt/android/onnxruntime/lib/libonnxruntime.so
   ```

3. Build the package:

   ```bash
   cd build/android
   PIP_FIND_LINKS="$PWD/wheels /opt/flet/wheels" flet-build build apk --yes --arch arm64-v8a x86_64
   ```

The package is signed with a debug key. An installable release needs a key of its own.

## What was tested

On 2026-12-29 on an Android 15 emulator (x86_64): the app starts, and the example photo shows both cats, 94 % and 52 %, in
3.5 seconds on tract. No real phone, no language model and no ONNX Runtime was tested there yet.
