//! The language models OxidANT's `llm.lock` names: which this machine runs, and fetching one.

use std::sync::atomic::{AtomicBool, Ordering};

use super::*;
use kataglyphis_py_bridge::models::{self as area, DownloadError};

fn failure(error: &DownloadError) -> PyErr {
    ModelFailure::new_err((error.kind(), error.to_string()))
}

/// The directory names of the models this target runs, in the lock's order.
#[pyfunction]
pub(super) fn language_models() -> Vec<String> {
    area::catalog()
        .iter()
        .filter_map(|model| model.name().map(str::to_owned))
        .collect()
}

/// The model's directory under `root`, or `None` while it is not there whole.
#[pyfunction]
pub(super) fn installed_model(name: &str, root: PathBuf) -> PyResult<Option<PathBuf>> {
    let model = area::find(name).map_err(|e| failure(&e))?;
    Ok(area::installed(&model, &root))
}

/// The download's size as its server names it; `None` when it names none.
#[pyfunction]
pub(super) fn model_bytes(py: Python<'_>, name: &str) -> PyResult<Option<u64>> {
    py.detach(|| area::remote_size(&area::find(name)?.url))
        .map_err(|e| failure(&e))
}

/// Fetches, checks and unpacks a model under `root`; `progress(bytes, total)` ends the download by returning False.
#[pyfunction]
pub(super) fn fetch_model(
    py: Python<'_>,
    name: &str,
    root: PathBuf,
    progress: Py<PyAny>,
) -> PyResult<PathBuf> {
    let model = area::find(name).map_err(|e| failure(&e))?;
    let cancel = AtomicBool::new(false);
    let mut raised = None;
    let fetched = py.detach(|| {
        area::fetch(&model, &root, &cancel, &mut |bytes, total| {
            let go_on = Python::attach(|py| progress.call1(py, (bytes, total))?.extract::<bool>(py));
            if !matches!(go_on, Ok(true)) {
                cancel.store(true, Ordering::SeqCst);
            }
            raised = raised.take().or(go_on.err());
        })
    });
    if let Some(error) = raised {
        return Err(error);
    }
    fetched.map_err(|e| failure(&e))
}
