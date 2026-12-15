//! `orchestrant._oxidant`: OxidANT's `kataglyphis_py_bridge` for Python, each class and function one call into its area,
//! with the GIL released around inference. The Rust behind it is OxidANT's and tested there; this crate only converts.
#![forbid(unsafe_code)]

use std::path::PathBuf;
use std::sync::{Mutex, MutexGuard};

use pyo3::create_exception;
use pyo3::exceptions::{PyException, PyRuntimeError, PyValueError};
use pyo3::prelude::*;
use pyo3::pybacked::PyBackedBytes;
use pyo3::types::PyDict;

use kataglyphis_py_bridge::detect;

create_exception!(
    _oxidant,
    TextFailure,
    PyException,
    "A failed load or generation: args are (kind, message, genai)."
);

/// A detection as `(x1, y1, x2, y2, score, class_id)` in the frame's pixels.
type Row = (f32, f32, f32, f32, f32, i64);

fn lock<T>(mutex: &Mutex<T>) -> MutexGuard<'_, T> {
    mutex.lock().unwrap_or_else(|e| e.into_inner())
}

fn runtime(error: &anyhow::Error) -> PyErr {
    PyRuntimeError::new_err(format!("{error:#}"))
}

/// Every device name `Detector` takes on this build: `auto`, the ORT devices, then `tract`.
#[pyfunction]
fn devices() -> Vec<&'static str> {
    detect::devices()
}

/// The detector's class names, at their class ids.
#[pyfunction]
fn detector_labels() -> Vec<String> {
    detect::labels()
}

/// OxidANT's detector over one model on one device.
#[pyclass(name = "Detector", module = "orchestrant._oxidant", frozen)]
struct PyDetector {
    inner: Mutex<detect::Detector>,
    #[pyo3(get)]
    device: String,
    #[pyo3(get)]
    backend: &'static str,
    #[pyo3(get)]
    execution_provider: &'static str,
    #[pyo3(get)]
    fallback_reason: Option<String>,
}

#[pymethods]
impl PyDetector {
    #[new]
    #[pyo3(signature = (model_path, device = "auto"))]
    fn new(py: Python<'_>, model_path: PathBuf, device: &str) -> PyResult<Self> {
        let path = model_path.to_string_lossy().into_owned();
        let loaded = py
            .detach(|| detect::Detector::load(&path, device))
            .map_err(|e| runtime(&e))?;
        Ok(Self {
            device: loaded.device().to_owned(),
            backend: loaded.backend(),
            execution_provider: loaded.execution_provider(),
            fallback_reason: loaded.fallback_reason().map(str::to_owned),
            inner: Mutex::new(loaded),
        })
    }

    /// Detections in an RGBA frame, `classes` only when given.
    #[pyo3(signature = (rgba, width, height, score_threshold = detect::SCORE_FLOOR, classes = None))]
    fn detect(
        &self,
        py: Python<'_>,
        rgba: PyBackedBytes,
        width: u32,
        height: u32,
        score_threshold: f32,
        classes: Option<Vec<i64>>,
    ) -> PyResult<Vec<Row>> {
        let found = py
            .detach(|| {
                lock(&self.inner).detect(&rgba, width, height, score_threshold, classes.as_deref())
            })
            .map_err(|e| runtime(&e))?;
        Ok(found
            .into_iter()
            .map(|d| (d.x1, d.y1, d.x2, d.y2, d.score, d.class_id))
            .collect())
    }
}

#[cfg(any(target_os = "linux", target_os = "windows"))]
mod text {
    use super::*;
    use kataglyphis_py_bridge::text::{
        self as area, CancelToken, GenerationOptions, Generator, TextError,
    };

    fn failure(error: &TextError) -> PyErr {
        let genai = area::take_genai_failure().unwrap_or_default();
        TextFailure::new_err((area::error_kind(error), error.to_string(), genai))
    }

    /// Whether the chain GenAI loads in this process.
    #[pyfunction]
    pub(super) fn genai_available(py: Python<'_>) -> bool {
        py.detach(area::available)
    }

    /// The providers GenAI has a route to.
    #[pyfunction]
    pub(super) fn genai_providers() -> Vec<&'static str> {
        area::PROVIDERS.to_vec()
    }

    /// One model directory; `start` a generation, then `pull` until the result.
    #[pyclass(name = "TextGenerator", module = "orchestrant._oxidant", frozen)]
    pub(super) struct PyTextGenerator {
        inner: Mutex<Generator>,
        cancel: CancelToken,
    }

    #[pymethods]
    impl PyTextGenerator {
        #[new]
        #[pyo3(signature = (model_dir, provider = "cpu"))]
        fn new(py: Python<'_>, model_dir: PathBuf, provider: &str) -> PyResult<Self> {
            let generator = py
                .detach(|| Generator::load(&model_dir, provider))
                .map_err(|e| failure(&e))?;
            Ok(Self {
                cancel: generator.cancel_token(),
                inner: Mutex::new(generator),
            })
        }

        /// Starts a generation over `(role, content)` turns; unset options keep `kataglyphis_text`'s defaults.
        #[pyo3(signature = (messages, *, max_new_tokens = None, temperature = None, top_p = None, top_k = None,
                            seed = None, json_schema = None, stop = None))]
        #[allow(clippy::too_many_arguments)]
        fn start(
            &self,
            py: Python<'_>,
            messages: Vec<(String, String)>,
            max_new_tokens: Option<u32>,
            temperature: Option<f64>,
            top_p: Option<f64>,
            top_k: Option<u32>,
            seed: Option<u32>,
            json_schema: Option<String>,
            stop: Option<Vec<String>>,
        ) -> PyResult<()> {
            let defaults = GenerationOptions::default();
            let options = GenerationOptions {
                max_new_tokens: max_new_tokens.unwrap_or(defaults.max_new_tokens),
                temperature: temperature.unwrap_or(defaults.temperature),
                top_p: top_p.unwrap_or(defaults.top_p),
                top_k: top_k.unwrap_or(defaults.top_k),
                seed: seed.or(defaults.seed),
                json_schema: json_schema.or(defaults.json_schema),
                stop: stop.unwrap_or(defaults.stop),
                ..defaults
            };
            py.detach(|| lock(&self.inner).start(&messages, &options))
                .map_err(|e| failure(&e))
        }

        /// The answer's next text and, on the last pull, the result as a dict; `None` before then.
        fn pull<'py>(&self, py: Python<'py>) -> PyResult<(String, Option<Bound<'py, PyDict>>)> {
            let pulled = py
                .detach(|| lock(&self.inner).pull())
                .map_err(|e| failure(&e))?;
            let Some(result) = pulled.done else {
                return Ok((pulled.text, None));
            };
            let done = PyDict::new(py);
            done.set_item("text", result.text)?;
            done.set_item("tokens", result.tokens)?;
            done.set_item("finish_reason", area::finish_name(result.finish_reason))?;
            done.set_item("prompt_tokens", result.prompt_tokens)?;
            done.set_item("completion_tokens", result.completion_tokens)?;
            done.set_item("time_to_first_token_ms", result.time_to_first_token_ms)?;
            done.set_item("decode_tokens_per_second", result.decode_tokens_per_second)?;
            done.set_item("thinking_chars", result.thinking_chars)?;
            Ok((pulled.text, Some(done)))
        }

        /// Ends the running generation at its next pull; safe from any thread, even while it pulls.
        fn cancel(&self) {
            self.cancel.cancel();
        }
    }
}

#[cfg(any(target_os = "linux", target_os = "windows", target_os = "macos"))]
mod board {
    use std::time::Duration;

    use super::*;
    use kataglyphis_py_bridge::esp32::{list_devices, Board, Field};

    fn field<'py>(py: Python<'py>, value: Field) -> PyResult<Bound<'py, PyAny>> {
        Ok(match value {
            Field::Text(text) => text.into_pyobject(py)?.into_any(),
            Field::Unsigned(n) => n.into_pyobject(py)?.into_any(),
            Field::Signed(n) => n.into_pyobject(py)?.into_any(),
            Field::Flag(flag) => flag.into_pyobject(py)?.to_owned().into_any(),
        })
    }

    /// USB serial ports as dicts, Espressif boards first.
    #[pyfunction]
    pub(super) fn esp32_ports(py: Python<'_>) -> PyResult<Vec<Bound<'_, PyDict>>> {
        let ports = py.detach(list_devices).map_err(|e| runtime(&e))?;
        ports
            .into_iter()
            .map(|port| {
                let row = PyDict::new(py);
                row.set_item("path", port.path)?;
                row.set_item("serial_number", port.serial_number)?;
                row.set_item("product", port.product)?;
                row.set_item("manufacturer", port.manufacturer)?;
                row.set_item("vendor_id", port.vendor_id)?;
                row.set_item("product_id", port.product_id)?;
                row.set_item("espressif", port.espressif)?;
                Ok(row)
            })
            .collect()
    }

    /// The ESP32-S3-EYE on one serial port; `close` (or dropping it) stops the link.
    #[pyclass(name = "Esp32Board", module = "orchestrant._oxidant", frozen)]
    pub(super) struct PyBoard {
        inner: Mutex<Option<Board>>,
    }

    impl PyBoard {
        fn with<T>(&self, action: impl FnOnce(&Board) -> anyhow::Result<T>) -> PyResult<T> {
            let guard = lock(&self.inner);
            let board = guard
                .as_ref()
                .ok_or_else(|| PyValueError::new_err("the ESP32 link is closed"))?;
            action(board).map_err(|e| runtime(&e))
        }
    }

    #[pymethods]
    impl PyBoard {
        #[new]
        fn new(py: Python<'_>, path: String) -> PyResult<Self> {
            let board = py.detach(|| Board::open(&path)).map_err(|e| runtime(&e))?;
            Ok(Self {
                inner: Mutex::new(Some(board)),
            })
        }

        #[getter]
        fn connected(&self) -> bool {
            lock(&self.inner).as_ref().is_some_and(Board::connected)
        }

        /// The next event as a dict with its `kind`, waiting up to `timeout` seconds; `None` when none came.
        #[pyo3(signature = (timeout = 0.0))]
        fn next_event<'py>(
            &self,
            py: Python<'py>,
            timeout: f64,
        ) -> PyResult<Option<Bound<'py, PyDict>>> {
            let wait = Duration::try_from_secs_f64(timeout.max(0.0))
                .map_err(|e| PyValueError::new_err(e.to_string()))?;
            let event = py.detach(|| self.with(|board| Ok(board.next_event(wait))))?;
            let Some(event) = event else { return Ok(None) };
            let row = PyDict::new(py);
            row.set_item("kind", event.kind)?;
            for (name, value) in event.fields {
                row.set_item(name, field(py, value)?)?;
            }
            Ok(Some(row))
        }

        #[pyo3(signature = (red, green, blue, blink_ms = 0))]
        fn set_led(&self, red: u8, green: u8, blue: u8, blink_ms: u16) -> PyResult<()> {
            self.with(|board| board.set_led(red, green, blue, blink_ms))
        }

        /// Returns the id the `pong` event will carry.
        fn ping(&self) -> PyResult<u32> {
            self.with(Board::ping)
        }

        fn set_telemetry_period(&self, ms: u16) -> PyResult<()> {
            self.with(|board| board.set_telemetry_period(ms))
        }

        fn notify_detection(&self, count: u16, score: f32) -> PyResult<()> {
            self.with(|board| {
                board.notify_detection(count, score);
                Ok(())
            })
        }

        fn close(&self, py: Python<'_>) {
            let board = lock(&self.inner).take();
            py.detach(move || drop(board));
        }
    }
}

#[pymodule(gil_used = false)]
fn _oxidant(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add("__version__", kataglyphis_py_bridge::VERSION)?;
    m.add_function(wrap_pyfunction!(devices, m)?)?;
    m.add_function(wrap_pyfunction!(detector_labels, m)?)?;
    m.add_class::<PyDetector>()?;
    m.add("TextFailure", m.py().get_type::<TextFailure>())?;
    #[cfg(any(target_os = "linux", target_os = "windows"))]
    {
        m.add_function(wrap_pyfunction!(text::genai_available, m)?)?;
        m.add_function(wrap_pyfunction!(text::genai_providers, m)?)?;
        m.add_class::<text::PyTextGenerator>()?;
    }
    #[cfg(any(target_os = "linux", target_os = "windows", target_os = "macos"))]
    {
        m.add_function(wrap_pyfunction!(board::esp32_ports, m)?)?;
        m.add_class::<board::PyBoard>()?;
    }
    Ok(())
}
