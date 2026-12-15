from pathlib import Path

from bat_mcp.crate import load_all


def test_reads_name_and_description(folder: Path) -> None:
    [analysis] = load_all(folder)
    assert (analysis.name, analysis.title, analysis.description) == (
        "moss_survey",
        "Moss survey",
        "Counts mosses.",
    )


def test_lists_inputs_in_order_and_leaves_outputs_out(folder: Path) -> None:
    [analysis] = load_all(folder)
    assert [i.name for i in analysis.inputs] == [
        "area_wkt",
        "year",
        "with_map",
        "habitat",
    ]


def test_input_is_required_unless_the_file_says_otherwise(folder: Path) -> None:
    [analysis] = load_all(folder)
    assert {i.name: i.required for i in analysis.inputs} == {
        "area_wkt": True,
        "year": True,
        "with_map": False,
        "habitat": True,
    }


def test_missing_description_is_kept_as_missing(folder: Path) -> None:
    [analysis] = load_all(folder)
    assert [i.name for i in analysis.inputs if i.description is None] == ["habitat"]
