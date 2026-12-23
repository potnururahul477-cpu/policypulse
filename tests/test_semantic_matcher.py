import numpy as np

from modules.semantic_matcher import semantic_similarity


class FakeModel:
    """
    Fake embedding model for testing without
    downloading the actual AI model.
    """

    def encode(
        self,
        sentences,
        convert_to_numpy=True,
        normalize_embeddings=True
    ):
        return np.array([
            [1.0, 0.0, 0.0],
            [1.0, 0.0, 0.0]
        ])


def test_identical_semantic_vectors():

    score = semantic_similarity(
        "Attendance requirements",
        "Attendance requirements",
        model=FakeModel()
    )

    assert score == 100.0


def test_semantic_similarity_empty_text():

    score = semantic_similarity(
        "",
        "Students must pay examination fees",
        model=FakeModel()
    )

    assert score == 0.0


def test_semantic_similarity_returns_valid_range():

    score = semantic_similarity(
        "Students must pay examination fees",
        "Payment of examination charges is compulsory",
        model=FakeModel()
    )

    assert 0 <= score <= 100