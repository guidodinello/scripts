//! Fuzzy matching in plain Rust, with nothing about Python in it.
//!
//! `utils/string_fuzzy_matcher.py` is the reference: both must give the same
//! results in the same order.

/// Returns the `num_results` words closest to `target`, each with its distance
/// from it, closest first. Words at the same distance keep their order.
///
/// ```
/// use fuzzy_string_matcher::find_most_similar_words;
///
/// let words = vec!["world".to_string(), "help".to_string(), "hello".to_string()];
/// let closest = find_most_similar_words("helo", words, 2);
///
/// assert_eq!(closest, [("help".to_string(), 1), ("hello".to_string(), 1)]);
/// ```
pub fn find_most_similar_words(
    target: &str,
    words: Vec<String>,
    num_results: usize,
) -> Vec<(String, usize)> {
    let mut scored: Vec<(String, usize)> = words
        .into_iter()
        .map(|word| {
            let distance = damerau_levenshtein(target, &word);
            (word, distance)
        })
        .collect();

    scored.sort_by_key(|&(_, distance)| distance);
    scored.truncate(num_results);
    scored
}

/// Counts the edits that turn `word1` into `word2`: inserting, deleting or
/// replacing a character, or swapping two neighbouring ones.
fn damerau_levenshtein(word1: &str, word2: &str) -> usize {
    let chars1: Vec<char> = word1.chars().collect();
    let chars2: Vec<char> = word2.chars().collect();

    // matrix[i][j] is the distance between the first i characters of `word1`
    // and the first j characters of `word2`.
    let mut matrix = vec![vec![0; chars2.len() + 1]; chars1.len() + 1];

    for (i, row) in matrix.iter_mut().enumerate() {
        row[0] = i;
    }
    for (j, cell) in matrix[0].iter_mut().enumerate() {
        *cell = j;
    }

    for (i, &char1) in chars1.iter().enumerate() {
        for (j, &char2) in chars2.iter().enumerate() {
            let cost = if char1 == char2 { 0 } else { 1 };

            matrix[i + 1][j + 1] = (matrix[i][j + 1] + 1) // deletion
                .min(matrix[i + 1][j] + 1) // insertion
                .min(matrix[i][j] + cost); // substitution

            if i > 0 && j > 0 && char1 == chars2[j - 1] && char2 == chars1[i - 1] {
                // swap
                matrix[i + 1][j + 1] = matrix[i + 1][j + 1].min(matrix[i - 1][j - 1] + cost);
            }
        }
    }

    matrix[chars1.len()][chars2.len()]
}

#[cfg(test)]
mod tests {
    use super::*;

    fn owned(words: &[&str]) -> Vec<String> {
        words.iter().map(|word| word.to_string()).collect()
    }

    #[test]
    fn equal_words_need_no_edits() {
        assert_eq!(damerau_levenshtein("cat", "cat"), 0);
    }

    #[test]
    fn against_an_empty_word_every_character_is_an_edit() {
        assert_eq!(damerau_levenshtein("", ""), 0);
        assert_eq!(damerau_levenshtein("", "cat"), 3);
        assert_eq!(damerau_levenshtein("cat", ""), 3);
    }

    #[test]
    fn inserting_deleting_or_replacing_a_character_is_one_edit() {
        assert_eq!(damerau_levenshtein("cat", "cart"), 1);
        assert_eq!(damerau_levenshtein("cart", "cat"), 1);
        assert_eq!(damerau_levenshtein("cat", "cut"), 1);
    }

    #[test]
    fn swapping_two_neighbours_is_one_edit() {
        assert_eq!(damerau_levenshtein("cat", "cta"), 1);
        assert_eq!(damerau_levenshtein("ab", "ba"), 1);
    }

    #[test]
    fn characters_are_counted_not_bytes() {
        assert_eq!(damerau_levenshtein("café", "cafe"), 1);
        assert_eq!(damerau_levenshtein("a🙂b", "ab"), 1);
        // One code point against two: "e" and a combining accent.
        assert_eq!(damerau_levenshtein("é", "e\u{301}"), 2);
    }

    #[test]
    fn closest_words_come_first_and_ties_keep_their_order() {
        let found = find_most_similar_words("cat", owned(&["dog", "cut", "cat", "cot"]), 4);

        let words: Vec<&str> = found.iter().map(|(word, _)| word.as_str()).collect();
        assert_eq!(words, ["cat", "cut", "cot", "dog"]);
    }

    #[test]
    fn no_more_than_num_results_come_back() {
        assert_eq!(find_most_similar_words("a", owned(&["a", "b"]), 1).len(), 1);
        assert_eq!(find_most_similar_words("a", owned(&["a", "b"]), 5).len(), 2);
        assert!(find_most_similar_words("a", owned(&["a", "b"]), 0).is_empty());
    }
}
