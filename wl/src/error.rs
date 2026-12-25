use std::fmt;
use std::path::Path;

#[derive(Debug)]
pub struct Error {
    message: String,
    /// The finish a `wait` ended on when it ended in needs-action; the CLI prints it and exits 1.
    finish: Option<serde_json::Value>,
}

pub type Result<T> = std::result::Result<T, Error>;

impl Error {
    pub fn new(message: impl Into<String>) -> Self {
        Self {
            message: message.into(),
            finish: None,
        }
    }
    pub fn io(path: &Path, error: std::io::Error) -> Self {
        Self::new(format!("{}: {error}", path.display()))
    }
    pub fn needs_action(message: impl Into<String>, finish: serde_json::Value) -> Self {
        Self {
            message: message.into(),
            finish: Some(finish),
        }
    }
    pub fn finish(&self) -> Option<&serde_json::Value> {
        self.finish.as_ref()
    }
}

impl fmt::Display for Error {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(&self.message)
    }
}

impl<E: std::error::Error> From<E> for Error {
    fn from(error: E) -> Self {
        Self::new(error.to_string())
    }
}
