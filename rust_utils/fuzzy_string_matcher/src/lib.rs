//! The `fuzzy_string_matcher` Python module. The matching lives in `matcher.rs`;
//! this file only turns its results into Python objects.

mod matcher;

pub use matcher::find_most_similar_words;

/// Fuzzy string matching with the Damerau-Levenshtein distance.
#[pyo3::pymodule]
mod fuzzy_string_matcher {
    use pyo3::prelude::*;
    use pyo3::types::PyIterator;

    /// A word and its distance from the target word. It unpacks like a tuple:
    /// `word, distance = result`.
    #[pyclass(frozen, get_all)]
    struct WordDistance {
        word: String,
        distance: usize,
    }

    #[pymethods]
    impl WordDistance {
        fn __iter__<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyIterator>> {
            (&self.word, self.distance).into_pyobject(py)?.try_iter()
        }
    }

    /// Return the `num_results` words of `word_list` closest to `obj_word`,
    /// closest first. Words at the same distance keep their order.
    #[pyfunction]
    #[pyo3(signature = (obj_word, word_list, num_results = 10))]
    fn find_most_similar_words(
        obj_word: &str,
        word_list: Vec<String>,
        num_results: usize,
    ) -> Vec<WordDistance> {
        crate::matcher::find_most_similar_words(obj_word, word_list, num_results)
            .into_iter()
            .map(|(word, distance)| WordDistance { word, distance })
            .collect()
    }
}
