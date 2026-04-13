from __future__ import annotations

import argparse
import io
import sys
from typing import Any

from prettytable import HRuleStyle, PrettyTable, TableStyle, from_csv
from prettytable.colortable import ColorTable, Theme, Themes

FIELD_NAMES = ["City name", "Area", "Population", "Annual Rainfall"]
ROWS = [
    ["Adelaide", 1295, 1158259, 600.5],
    ["Brisbane", 5905, 1857594, 1146.4],
    ["Darwin", 112, 120900, 1714.7],
    ["Hobart", 1357, 205556, 619.5],
    ["Melbourne", 1566, 3806092, 646.9],
    ["Perth", 5386, 1554769, 869.4],
    ["Sydney", 2058, 4336374, 1214.8],
]

STYLE_NAMES = {s.name.lower(): s for s in TableStyle}

OUTPUT_FORMATS = ("text", "html", "csv", "json", "latex", "mediawiki")


def _coerce_value(value: str) -> int | float | str:
    """Attempt to coerce a string value to int or float."""
    stripped = value.strip()
    try:
        return int(stripped)
    except ValueError:
        pass
    try:
        return float(stripped)
    except ValueError:
        pass
    return stripped


def _read_csv_input(
    fp: io.TextIOBase | io.StringIO,
    delimiter: str = ",",
    coerce_types: bool = True,
) -> PrettyTable:
    """Read CSV data from a file-like object and return a PrettyTable.

    Arguments:
        fp: file-like object containing CSV data
        delimiter: column delimiter character
        coerce_types: if True, attempt to convert string values to int/float
    """
    table = from_csv(fp, delimiter=delimiter)
    if coerce_types:
        new_rows: list[list[Any]] = []
        for row in table._rows:
            new_rows.append([_coerce_value(str(v)) for v in row])
        table._rows = new_rows
    return table


def _apply_table_options(
    table: PrettyTable,
    style: str | None = None,
    sortby: str | None = None,
    reversesort: bool = False,
    align: str | None = None,
    no_header: bool = False,
    border: bool = True,
    hrules: str | None = None,
    float_format: str | None = None,
    int_format: str | None = None,
    padding_width: int | None = None,
    fields: list[str] | None = None,
) -> None:
    """Apply formatting options to a PrettyTable instance.

    Arguments:
        table: the PrettyTable to configure
        style: preset style name (e.g. 'markdown', 'double_border')
        sortby: field name to sort by
        reversesort: sort in descending order
        align: alignment for all columns ('l', 'c', or 'r')
        no_header: suppress the header row
        border: show border
        hrules: horizontal rule style ('all', 'frame', 'header', 'none')
        float_format: format string for float values
        int_format: format string for integer values
        padding_width: padding width for all columns
        fields: list of field names to include
    """
    if style and style in STYLE_NAMES:
        table.set_style(STYLE_NAMES[style])
    if sortby:
        table.sortby = sortby
    if reversesort:
        table.reversesort = True
    if align:
        table.align = align
    if no_header:
        table.header = False
    if not border:
        table.border = False
    if hrules:
        hrule_map = {
            "all": HRuleStyle.ALL,
            "frame": HRuleStyle.FRAME,
            "header": HRuleStyle.HEADER,
            "none": HRuleStyle.NONE,
        }
        if hrules.lower() in hrule_map:
            table.hrules = hrule_map[hrules.lower()]
    if float_format is not None:
        table.float_format = float_format
    if int_format is not None:
        table.int_format = int_format
    if padding_width is not None:
        table.padding_width = padding_width
    if fields:
        table.fields = fields


def _build_parser() -> argparse.ArgumentParser:
    """Build and return the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="prettytable",
        description="Format CSV data as pretty-printed tables.",
    )
    parser.add_argument(
        "file",
        nargs="?",
        type=argparse.FileType("r"),
        default=None,
        help="CSV file to read (reads from stdin if omitted)",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="show a demo table with sample city data",
    )
    parser.add_argument(
        "-s", "--style",
        choices=list(STYLE_NAMES.keys()),
        default=None,
        help="table style preset",
    )
    parser.add_argument(
        "-o", "--output-format",
        choices=OUTPUT_FORMATS,
        default="text",
        help="output format (default: text)",
    )
    parser.add_argument(
        "--sort-by",
        default=None,
        metavar="FIELD",
        help="field name to sort by",
    )
    parser.add_argument(
        "--reverse",
        action="store_true",
        help="sort in descending order",
    )
    parser.add_argument(
        "-a", "--align",
        choices=["l", "c", "r"],
        default=None,
        help="horizontal alignment for all columns",
    )
    parser.add_argument(
        "--no-header",
        action="store_true",
        help="suppress the header row",
    )
    parser.add_argument(
        "--no-border",
        action="store_true",
        help="disable table border",
    )
    parser.add_argument(
        "--hrules",
        choices=["all", "frame", "header", "none"],
        default=None,
        help="horizontal rules style",
    )
    parser.add_argument(
        "--float-format",
        default=None,
        metavar="FMT",
        help="format string for float values (e.g. '.2')",
    )
    parser.add_argument(
        "--int-format",
        default=None,
        metavar="FMT",
        help="format string for integer values (e.g. '05')",
    )
    parser.add_argument(
        "--padding",
        type=int,
        default=None,
        metavar="N",
        help="padding width for columns",
    )
    parser.add_argument(
        "-d", "--delimiter",
        default=",",
        help="CSV delimiter character (default: ',')",
    )
    parser.add_argument(
        "--no-coerce",
        action="store_true",
        help="do not coerce CSV string values to numeric types",
    )
    parser.add_argument(
        "--fields",
        nargs="+",
        default=None,
        metavar="FIELD",
        help="only display these fields",
    )
    parser.add_argument(
        "--summary",
        choices=["sum", "avg", "min", "max", "count"],
        default=None,
        help="add a summary row with the given aggregate function",
    )
    parser.add_argument(
        "--summary-label",
        default="Summary",
        metavar="LABEL",
        help="label for the summary row (default: 'Summary')",
    )
    return parser


def _run_demo() -> None:
    """Run the built-in demo showing all styles and themes."""
    table = PrettyTable()
    table.field_names = FIELD_NAMES
    for row in ROWS:
        if row[0] == "Hobart":
            table.add_row(row, divider=True)
        else:
            table.add_row(row)

    for style in TableStyle:
        print("PrettyTable style:", style.name)
        print()
        table.set_style(style)
        print(table)
        print()

    color_table = ColorTable()
    color_table.field_names = FIELD_NAMES
    for row in ROWS:
        if row[0] == "Hobart":
            color_table.add_row(row, divider=True)
        else:
            color_table.add_row(row)

    for name, theme in vars(Themes).items():
        if isinstance(theme, Theme):
            print("ColorTable theme:", name)
            print()
            color_table.theme = theme
            print(color_table)
            print()


def main(argv: list[str] | None = None) -> int:
    """Main entry point for the prettytable CLI.

    Arguments:
        argv: command-line arguments (defaults to sys.argv[1:])

    Returns:
        exit code (0 for success, 1 for error)
    """
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.demo:
        _run_demo()
        return 0

    # Determine input source
    if args.file is not None:
        fp = args.file
    elif not sys.stdin.isatty():
        fp = sys.stdin
    else:
        parser.print_help()
        return 1

    try:
        table = _read_csv_input(
            fp,
            delimiter=args.delimiter,
            coerce_types=not args.no_coerce,
        )
    except Exception as exc:
        print(f"Error reading input: {exc}", file=sys.stderr)
        return 1
    finally:
        if args.file is not None:
            args.file.close()

    _apply_table_options(
        table,
        style=args.style,
        sortby=args.sort_by,
        reversesort=args.reverse,
        align=args.align,
        no_header=args.no_header,
        border=not args.no_border,
        hrules=args.hrules,
        float_format=args.float_format,
        int_format=args.int_format,
        padding_width=args.padding,
        fields=args.fields,
    )

    if args.summary:
        table.add_summary_row(
            label=args.summary_label,
            aggregate=args.summary,
        )

    output = table.get_formatted_string(args.output_format)
    print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
