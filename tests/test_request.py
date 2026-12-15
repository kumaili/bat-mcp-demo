from pathlib import Path

import pytest

from bat_mcp.crate import Analysis, Input, load_all
from bat_mcp.request import InputError, prepare

JENA = "POLYGON ((11.5 50.9, 11.7 50.9, 11.7 51.0, 11.5 51.0, 11.5 50.9))"
GOOD = {"area_wkt": JENA, "year": 2024, "habitat": "wall"}


@pytest.fixture
def moss(folder: Path) -> Analysis:
    return load_all(folder)[0]


def problems(moss: Analysis, **changes: object) -> str:
    with pytest.raises(InputError) as caught:
        prepare(moss, {**GOOD, **changes})
    return str(caught.value)


def test_good_inputs_become_the_fields_the_platform_expects(moss: Analysis) -> None:
    fields = prepare(moss, {**GOOD, "with_map": True})["fields"]
    assert fields == {
        "dry_run": "true",
        "param-area_wkt": JENA,
        "param-year": "2024",
        "param-habitat": "wall",
        "param-with_map": "true",
    }


def test_result_says_nothing_was_sent(moss: Analysis) -> None:
    assert prepare(moss, GOOD)["sent"] is False


def test_result_names_the_inputs_it_could_not_check(moss: Analysis) -> None:
    assert list(prepare(moss, GOOD)["not_checked"]) == ["habitat"]


def test_missing_required_input_is_refused(moss: Analysis) -> None:
    with pytest.raises(InputError, match="year: missing"):
        prepare(moss, {k: v for k, v in GOOD.items() if k != "year"})


def test_unknown_input_is_refused(moss: Analysis) -> None:
    assert "colour: this analysis has no such input" in problems(moss, colour="green")


def test_wrong_kind_is_refused(moss: Analysis) -> None:
    assert "year: must be a whole number" in problems(moss, year="last year")


def test_true_is_not_accepted_as_a_number(moss: Analysis) -> None:
    assert "year: must be a whole number" in problems(moss, year=True)


def test_empty_text_is_refused(moss: Analysis) -> None:
    assert "habitat: must not be empty" in problems(moss, habitat="  ")


def test_text_that_is_not_an_area_is_refused(moss: Analysis) -> None:
    assert "area_wkt: not a valid polygon" in problems(moss, area_wkt="near Jena")


def test_swapped_coordinates_are_caught(moss: Analysis) -> None:
    swapped = "POLYGON ((50.9 11.5, 50.9 11.7, 51.0 11.7, 51.0 11.5, 50.9 11.5))"
    assert "outside Europe" in problems(moss, area_wkt=swapped)


def test_all_problems_are_reported_together(moss: Analysis) -> None:
    text = problems(moss, year="x", area_wkt="y")
    assert "year:" in text and "area_wkt:" in text


def birds() -> Analysis:
    years = tuple(
        Input(name=n, kind="Integer", description=None, required=True)
        for n in ("min_year", "max_year")
    )
    return Analysis(
        name="birds", title="Birds", description="Counts birds.", inputs=years
    )


def test_years_the_wrong_way_round_are_refused() -> None:
    with pytest.raises(InputError, match="min_year: later than max_year"):
        prepare(birds(), {"min_year": 2025, "max_year": 2015})


def test_a_single_year_is_allowed() -> None:
    assert prepare(birds(), {"min_year": 2020, "max_year": 2020})["sent"] is False
