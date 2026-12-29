//! OxidANT's agent loop over Python's tools, and the detection history one of them reads.

use super::*;
use kataglyphis_py_bridge::agent::{
    self as area, AgentControl, AgentOptions, ToolCall, ToolRegistry, ToolSpec,
};
use kataglyphis_py_bridge::history::History;
use kataglyphis_py_bridge::text::{CancelToken, TextBackend};

/// A tool as Python sees it: name, description, the arguments' JSON Schema, and whether it needs the user's approval.
pub(super) type Tool = (String, String, String, bool);

/// The tools every app of the family offers its agent; the last one changes something.
#[pyfunction]
pub(super) fn agent_tools() -> Vec<Tool> {
    let mut tools = area::read_tools();
    tools.push(area::clear_detection_history_tool());
    tools
        .into_iter()
        .map(|t| (t.name, t.description, t.parameters, t.acts))
        .collect()
}

/// The answers to one run, from any thread: approve or deny a call by its id, or end the run.
#[pyclass(name = "AgentControl", module = "orchestrant._oxidant", frozen)]
pub(super) struct PyAgentControl(AgentControl);

#[pymethods]
impl PyAgentControl {
    #[new]
    fn new() -> Self {
        Self(AgentControl::default())
    }

    fn approve(&self, call_id: &str) {
        self.0.approve(call_id);
    }

    #[pyo3(signature = (call_id, reason = None))]
    fn deny(&self, call_id: &str, reason: Option<String>) {
        self.0.deny(call_id, reason);
    }

    fn cancel(&self) {
        self.0.cancel();
    }
}

/// Python's tools: `call_tool(name, arguments_json)` returns JSON text, and what it raises is what the model reads.
struct PythonTools {
    offered: Vec<ToolSpec>,
    call_tool: Py<PyAny>,
}

impl ToolRegistry for PythonTools {
    fn tools(&self) -> Vec<ToolSpec> {
        self.offered.clone()
    }

    fn call(&mut self, call: &ToolCall, _: u64, _: &CancelToken) -> Result<String, String> {
        Python::attach(|py| {
            self.call_tool
                .call1(py, (&call.name, &call.arguments))
                .and_then(|answer| answer.extract::<String>(py))
                .map_err(|error| error.value(py).to_string())
        })
    }
}

/// One run, ready to start on the caller's thread.
pub(super) struct Run {
    messages: Vec<(String, String)>,
    tools: PythonTools,
    on_event: Py<PyAny>,
    control: AgentControl,
    options: AgentOptions,
}

impl Run {
    pub(super) fn new(
        messages: Vec<(String, String)>,
        tools: Vec<Tool>,
        call_tool: Py<PyAny>,
        on_event: Py<PyAny>,
        control: &PyAgentControl,
        options: Option<&Bound<'_, PyDict>>,
    ) -> PyResult<Self> {
        let offered = tools
            .into_iter()
            .map(|(name, description, parameters, acts)| ToolSpec {
                name,
                description,
                parameters,
                acts,
            })
            .collect();
        Ok(Self {
            messages,
            tools: PythonTools { offered, call_tool },
            on_event,
            control: control.0.clone(),
            options: AgentOptions {
                generation: text::generation(options)?,
                budget_knob: Some("max_new_tokens"),
                ..AgentOptions::default()
            },
        })
    }

    /// Runs over `backend`, each event as JSON text through `on_event`; an exception there ends the run and is raised.
    pub(super) fn over(mut self, backend: &mut dyn TextBackend) -> PyResult<()> {
        let mut raised = None;
        let (on_event, control) = (&self.on_event, &self.control);
        area::run(
            backend,
            &self.messages,
            self.options,
            &mut self.tools,
            control,
            &mut |event| {
                if raised.is_none() {
                    let told = area::event_json(event);
                    raised = Python::attach(|py| on_event.call1(py, (told,)).err());
                    if raised.is_some() {
                        control.cancel();
                    }
                }
            },
        );
        raised.map_or(Ok(()), Err)
    }
}

/// What the camera saw in the last hour, for the `detection_history` tool.
#[pyclass(name = "DetectionHistory", module = "orchestrant._oxidant", frozen)]
pub(super) struct PyDetectionHistory(History);

#[pymethods]
impl PyDetectionHistory {
    #[new]
    fn new(backend: &str, execution_provider: &str) -> Self {
        Self(History::new(backend, execution_provider))
    }

    /// One frame's detections, as `Detector.detect` returns them; an empty list counts the frame.
    fn record(&self, frame_sequence: u64, rows: Vec<Row>) {
        let found: Vec<_> = rows
            .into_iter()
            .map(|(x1, y1, x2, y2, score, class_id)| detect::Detection {
                x1,
                y1,
                x2,
                y2,
                score,
                class_id,
            })
            .collect();
        self.0.record(frame_sequence, &found);
    }

    fn clear(&self) {
        self.0.clear();
    }

    /// The tool's JSON answer to its JSON arguments; wrong ones are a ValueError in the model's words.
    fn answer(&self, arguments: &str) -> PyResult<String> {
        self.0.answer(arguments).map_err(PyValueError::new_err)
    }
}
