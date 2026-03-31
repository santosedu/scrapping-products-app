import pytest
from scraper.amazon_scraper import AmazonScraper
from unittest.mock import MagicMock


class TestAmazonRelevance:
    """Testes de regressão para BUG-03: Amazon scraper relevância de resultados."""

    def setup_method(self):
        self.scraper = AmazonScraper(MagicMock())

    def test_extract_search_terms_basic(self):
        terms = self.scraper._extract_search_terms("RTX 4090")
        assert "rtx" in terms
        assert "4090" in terms

    def test_extract_search_terms_removes_stop_words(self):
        terms = self.scraper._extract_search_terms("Placa de Video RTX 4090")
        assert "rtx" in terms
        assert "4090" in terms
        assert "de" not in terms

    def test_extract_search_terms_empty_string(self):
        terms = self.scraper._extract_search_terms("")
        assert terms == []

    def test_extract_search_terms_single_char_filtered(self):
        terms = self.scraper._extract_search_terms("iPhone 15")
        assert "iphone" in terms
        assert "15" in terms

    def test_calculate_relevance_exact_match(self):
        terms = ["rtx", "4090"]
        score = self.scraper._calculate_relevance("Placa RTX 4090 24GB", terms)
        assert score == 1.0

    def test_calculate_relevance_partial_match(self):
        terms = ["rtx", "4090"]
        score = self.scraper._calculate_relevance("Placa RTX 5060 24GB", terms)
        assert score == 0.5

    def test_calculate_relevance_no_match(self):
        terms = ["rtx", "4090"]
        score = self.scraper._calculate_relevance("Notebook Acer Nitro", terms)
        assert score == 0.0

    def test_calculate_relevance_empty_terms(self):
        score = self.scraper._calculate_relevance("Any product", [])
        assert score == 0.5

    def test_calculate_relevance_case_insensitive(self):
        terms = ["rtx", "4090"]
        score = self.scraper._calculate_relevance("rtx 4090 asus", terms)
        assert score == 1.0

    def test_relevance_priority_order(self):
        """BUG-03: Garante que produto mais relevante tem score maior."""
        terms = ["rtx", "4090"]
        score_exact = self.scraper._calculate_relevance("RTX 4090 24GB", terms)
        score_partial = self.scraper._calculate_relevance("RTX 5060 8GB", terms)
        assert score_exact > score_partial
