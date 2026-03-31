from scraper.utils import parse_price, build_price_from_parts

def test_parse_price_clean():
    assert parse_price("1000") == 1000.0
    assert parse_price("R$ 2.450,90") == 2450.90
    assert parse_price("R$34,90") == 34.90
    assert parse_price("3.500") == 3500.0
    assert parse_price("  1.99") == 1.99
    assert parse_price("invalid") == 0.0

def test_build_price_from_parts_clean():
    assert build_price_from_parts("2.399,", "90") == 2399.90
    assert build_price_from_parts("3.597", "00") == 3597.0
    assert build_price_from_parts("199", "50") == 199.50
    assert build_price_from_parts("invalid", "invalid") == 0.0
