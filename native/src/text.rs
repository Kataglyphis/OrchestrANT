//! The chain GenAI and OpenAI-compatible servers: one answer at a time, or an agent's run over either.

use pyo3::exceptions::PyTypeError;

use super::*;
use kataglyphis_py_bridge::text::{
    self as area, CancelToken, Endpoint, GenerationOptions, GenerationResult, Generator, TextError,
};

fn failure(error: &TextError) -> PyErr {
    let genai = area::take_genai_failure().unwrap_or_default();
    TextFailure::new_err((area::error_kind(error), error.to_string(), genai))
}

/// The options Python names; one that is `None` or left out keeps `kataglyphis_text`'s default.
pub(super) fn generation(options: Option<&Bound<'_, PyDict>>) -> PyResult<GenerationOptions> {
    let mut set = GenerationOptions::default();
    for (name, value) in options.into_iter().flatten() {
        if value.is_none() {
            continue;
        }
        let name: String = name.extract()?;
        match name.as_str() {
            "max_new_tokens" => set.max_new_tokens = value.extract()?,
            "temperature" => set.temperature = value.extract()?,
            "top_p" => set.top_p = value.extract()?,
            "top_k" => set.top_k = value.extract()?,
            "seed" => set.seed = value.extract()?,
            "json_schema" => set.json_schema = value.extract()?,
            "stop" => set.stop = value.extract()?,
            "enable_thinking" => set.enable_thinking = value.extract()?,
            _ => return Err(PyTypeError::new_err(format!("no option is named {name}"))),
        }
    }
    Ok(set)
}

fn told<'py>(py: Python<'py>, result: GenerationResult) -> PyResult<Bound<'py, PyDict>> {
    let done = PyDict::new(py);
    done.set_item("text", result.text)?;
    done.set_item("tokens", result.tokens)?;
    done.set_item("finish_reason", area::finish_name(result.finish_reason))?;
    done.set_item("prompt_tokens", result.prompt_tokens)?;
    done.set_item("completion_tokens", result.completion_tokens)?;
    done.set_item("time_to_first_token_ms", result.time_to_first_token_ms)?;
    done.set_item("decode_tokens_per_second", result.decode_tokens_per_second)?;
    done.set_item("thinking_chars", result.thinking_chars)?;
    done.set_item("thinking", result.thinking)?;
    Ok(done)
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
    #[pyo3(signature = (messages, **options))]
    fn start(
        &self,
        py: Python<'_>,
        messages: Vec<(String, String)>,
        options: Option<&Bound<'_, PyDict>>,
    ) -> PyResult<()> {
        let options = generation(options)?;
        py.detach(|| lock(&self.inner).start(&messages, &options))
            .map_err(|e| failure(&e))
    }

    /// The answer's next text and, on the last pull, the result as a dict; `None` before then.
    fn pull<'py>(&self, py: Python<'py>) -> PyResult<(String, Option<Bound<'py, PyDict>>)> {
        let pulled = py
            .detach(|| lock(&self.inner).pull())
            .map_err(|e| failure(&e))?;
        let done = pulled.done.map(|result| told(py, result)).transpose()?;
        Ok((pulled.text, done))
    }

    /// Ends the running generation at its next pull; safe from any thread, even while it pulls.
    fn cancel(&self) {
        self.cancel.cancel();
    }

    /// An agent's run to its end; see `agent::run`.
    #[pyo3(signature = (messages, tools, call_tool, on_event, control, **options))]
    fn run_agent(
        &self,
        py: Python<'_>,
        messages: Vec<(String, String)>,
        tools: Vec<agent::Tool>,
        call_tool: Py<PyAny>,
        on_event: Py<PyAny>,
        control: &agent::PyAgentControl,
        options: Option<&Bound<'_, PyDict>>,
    ) -> PyResult<()> {
        let run = agent::Run::new(messages, tools, call_tool, on_event, control, options)?;
        py.detach(|| run.over(lock(&self.inner).backend()))
    }
}

/// A server with OpenAI's chat API; `base_url` ends before its `/v1`.
#[pyclass(name = "TextEndpoint", module = "orchestrant._oxidant", frozen)]
pub(super) struct PyTextEndpoint {
    inner: Mutex<Endpoint>,
    cancel: CancelToken,
}

#[pymethods]
impl PyTextEndpoint {
    #[new]
    #[pyo3(signature = (base_url, model = None, api_key = None))]
    fn new(base_url: &str, model: Option<String>, api_key: Option<String>) -> Self {
        Self {
            inner: Mutex::new(area::endpoint(base_url, model, api_key)),
            cancel: CancelToken::default(),
        }
    }

    /// The whole answer as a dict, each piece through `on_text` as it comes; an exception there ends the run.
    #[pyo3(signature = (messages, on_text, **options))]
    fn generate<'py>(
        &self,
        py: Python<'py>,
        messages: Vec<(String, String)>,
        on_text: Py<PyAny>,
        options: Option<&Bound<'py, PyDict>>,
    ) -> PyResult<Bound<'py, PyDict>> {
        let options = generation(options)?;
        let mut raised = None;
        let answered = py.detach(|| {
            let mut write = |piece: &str| {
                if raised.is_none() {
                    raised = Python::attach(|py| on_text.call1(py, (piece,)).err());
                    if raised.is_some() {
                        self.cancel.cancel();
                    }
                }
            };
            let mut server = lock(&self.inner);
            area::generate(&mut *server, &messages, &options, &self.cancel, &mut write)
        });
        if let Some(error) = raised {
            return Err(error);
        }
        told(py, answered.map_err(|e| failure(&e))?)
    }

    /// Ends the running answer at its next piece; safe from any thread.
    fn cancel(&self) {
        self.cancel.cancel();
    }

    /// An agent's run to its end; see `agent::run`.
    #[pyo3(signature = (messages, tools, call_tool, on_event, control, **options))]
    fn run_agent(
        &self,
        py: Python<'_>,
        messages: Vec<(String, String)>,
        tools: Vec<agent::Tool>,
        call_tool: Py<PyAny>,
        on_event: Py<PyAny>,
        control: &agent::PyAgentControl,
        options: Option<&Bound<'_, PyDict>>,
    ) -> PyResult<()> {
        let run = agent::Run::new(messages, tools, call_tool, on_event, control, options)?;
        py.detach(|| run.over(&mut *lock(&self.inner)))
    }
}
