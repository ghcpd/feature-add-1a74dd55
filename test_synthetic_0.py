"""Synthetic tests for verifying that float_format does not affect integer columns."""
from __future__ import annotations

from prettytable import PrettyTable


def _make_city_table() -> PrettyTable:
    """Build a table with mixed int/float/string columns."""
    table = PrettyTable(["City name", "Area", "Population", "Annual Rainfall"])
    table.add_row(["Adelaide", 1295, 1158259, 600.5])
    table.add_row(["Brisbane", 5905, 1857594, 1146.4])
    table.add_row(["Darwin", 112, 120900, 1714.7])
    table.add_row(["Hobart", 1357, 205556, 619.5])
    table.add_row(["Sydney", 2058, 4336374, 1214.8])
    table.add_row(["Melbourne", 1566, 3806092, 646.9])
    table.add_row(["Perth", 5386, 1554769, 869.4])
    return table


def test_global_float_format_does_not_alter_integer_columns():
    """Setting float_format globally should only affect float values, not ints.

    When float_format is set as a string (applying to all fields), integer
    values in columns like 'Area' and 'Population' should remain formatted
    as plain integers (e.g. '1295'), not as floats (e.g. '1295.00').
    """
    table = _make_city_table()
    table.float_format = ".2"

    output = table.get_string()
    # Integer values must remain unaffected by float_format
    assert " 1295 " in output, "Integer 'Area' value should not have decimal places"
    assert " 5905 " in output
    assert " 112 " in output or " 112  " in output


def test_float_format_with_custom_format_overwrite():
    """Reproduces the exact scenario: set custom_format then overwrite with float_format.

    Integer columns should still render as integers, not floats.
    """
    table = _make_city_table()
    table.custom_format = {"Annual Rainfall": lambda f, v: f"'{v}'"}
    table.float_format = "4.2"

    output = table.get_string()
    lines = output.strip().split("\n")

    # The Area column (index 1) should show integer values without decimals
    # Check a data row for Adelaide (Area=1295)
    adelaide_line = [l for l in lines if "Adelaide" in l][0]
    # The area value should be "1295" not "1295.00"
    assert "1295.00" not in adelaide_line, (
        "Integer value 1295 in 'Area' column should not be float-formatted"
    )
    assert "1295" in adelaide_line


def test_integer_values_not_formatted_as_floats_with_global_float_format():
    """A simple table with just int data should not have decimal points when
    float_format is set globally."""
    table = PrettyTable(["Name", "Count"])
    table.add_row(["A", 42])
    table.add_row(["B", 100])
    table.float_format = ".2"

    output = table.get_string()
    # 42 should appear as "42", not "42.00"
    assert "42.00" not in output, "Integer 42 should not be formatted as float"
    assert "100.00" not in output, "Integer 100 should not be formatted as float"


def test_per_field_float_format_does_not_affect_other_integer_fields():
    """When float_format is set for a specific field, integer fields should
    remain unaffected."""
    table = _make_city_table()
    table.float_format = {"Annual Rainfall": "4.2"}

    output = table.get_string()
    # Check that the float column IS formatted
    assert "600.50" in output, "Float values should be formatted"
    # But integer columns should NOT be formatted as floats
    assert "1295.00" not in output
    assert "5905.00" not in output
