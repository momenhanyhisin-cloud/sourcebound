"""Command-line entry point.

Exit codes (documented, tested):
  0  all executed checks passed
  1  at least one violation, or a blocking placeholder
  2  bad input: missing file, malformed pack, unreadable artifact
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from . import dual, ledger as ledger_mod, linter, measure as measure_mod, numeric as numeric_mod, placeholder, receipt, textutil
from . import rules_builtin as rb

EXIT_OK = 0
EXIT_VIOLATION = 1
EXIT_INPUT = 2


def _read(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def _fail(message: str) -> int:
    print(f"sourcebound: {message}", file=sys.stderr)
    return EXIT_INPUT


def cmd_init(args) -> int:
    if not Path(args.baseline).exists():
        return _fail(f"baseline not found: {args.baseline}")
    for src in args.source or []:
        if not Path(src).exists():
            return _fail(f"source not found: {src}")
    try:
        data = ledger_mod.build(args.baseline, args.source or [])
    except dual.InputError as exc:
        return _fail(str(exc))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    cov = ledger_mod.coverage(data)
    print(f"ledger: {cov['total']} claims -> {out}")
    print(f"  status: {cov['by_status']}")
    print(f"  verified only against the baseline: {cov['baseline_only']}")
    return EXIT_OK


def _context(args) -> rb.Context:
    text = _read(args.text) if not args.text.endswith(".pdf") else dual.extract(args.text)
    led = ledger_mod.load(args.ledger) if args.ledger else None
    layout = json.loads(_read(args.layout)) if args.layout else None
    reg = placeholder.load_registry(args.placeholders) if args.placeholders else []
    intent = _read(args.intent_text) if getattr(args, "intent_text", None) else ""
    return rb.Context(
        text=text,
        path=args.text,
        ledger=led,
        config={},
        layout=layout,
        placeholders=reg,
        intent_text=intent,
    )


def _run_lint(args) -> tuple[linter.Report, rb.Context] | int:
    try:
        pack = linter.load_pack(args.rules)
    except linter.PackError as exc:
        return _fail(str(exc))
    except FileNotFoundError as exc:
        return _fail(f"rule pack not found: {exc.filename}")
    ctx = _context(args)
    ctx.config = pack
    return linter.run(ctx, pack), ctx


def _emit(report: linter.Report, args) -> None:
    print(linter.render_markdown(report, title=f"Fidelity lint -- {args.text}"))
    if getattr(args, "json", None):
        Path(args.json).write_text(json.dumps(report.as_dict(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"JSON report -> {args.json}")
    if getattr(args, "md", None):
        Path(args.md).write_text(linter.render_markdown(report), encoding="utf-8")
        print(f"Markdown report -> {args.md}")


def cmd_lint(args) -> int:
    result = _run_lint(args)
    if isinstance(result, int):
        return result
    report, _ = result
    _emit(report, args)
    return report.exit_code()


def cmd_verify(args) -> int:
    try:
        diff = dual.compare_files(args.left, args.right)
    except dual.InputError as exc:
        return _fail(str(exc))
    print(dual.render(diff))
    if args.geometry:
        for path in (args.left, args.right):
            try:
                print(f"{path}: {dual.page_geometry(path)}")
            except dual.InputError as exc:
                return _fail(str(exc))
    return EXIT_OK if diff.identical else EXIT_VIOLATION


def cmd_release(args) -> int:
    result = _run_lint(args)
    if isinstance(result, int):
        return result
    report, ctx = result
    _emit(report, args)
    text = ctx.text
    reg = ctx.placeholders
    allowed, blockers = placeholder.release_gate(reg, text)
    print(placeholder.render_pending(blockers))
    if report.ok and allowed:
        print("RELEASE OK")
        return EXIT_OK
    print("RELEASE BLOCKED")
    return EXIT_VIOLATION


def cmd_measure(args) -> int:
    try:
        spec = measure_mod.measure_pdf(args.pdf, format_name=args.format_name, whitespace_dpi=args.dpi)
    except measure_mod.MeasureError as exc:
        return _fail(str(exc))
    print(f"layout spec -> {measure_mod.write(spec, args.out)}")
    for entry in spec["font_sizes_pt"]:
        print(f"  {entry['pt']:>6}pt  {entry['chars']:>5} chars")
    print(f"  whitespace {spec['whitespace_ratio']:.3f}")
    for entry in spec["colours_by_usage"]:
        print(f"  {entry['colour']}  {entry['share']:.1%} of text")
    return EXIT_OK


def cmd_receipt(args) -> int:
    try:
        led = ledger_mod.load(args.ledger)
        lint_data = json.loads(_read(args.lint_report)) if args.lint_report else {}
    except (OSError, ValueError) as exc:
        return _fail(str(exc))
    reg = placeholder.load_registry(args.placeholders) if args.placeholders else []
    pending = placeholder.unresolved(reg, _read(args.text)) if (reg and args.text) else []
    artifacts = [(p, receipt.digest(p)) for p in args.artifact or []]
    html_text = receipt.build(
        ledger=led,
        lint=lint_data,
        placeholders=pending,
        dual=json.loads(_read(args.dual)) if args.dual else None,
        artifacts=artifacts,
        disclosure=args.disclosure,
    )
    print(f"receipt -> {receipt.write(html_text, args.out)}")
    return EXIT_OK




def cmd_ledger_check(args) -> int:
    try:
        data = ledger_mod.load(args.ledger)
    except (OSError, ValueError) as exc:
        return _fail(str(exc))
    result = ledger_mod.check_spans(data, root=args.root)
    out = {
        "ledger": args.ledger,
        "root": args.root or ".",
        **result,
    }
    if args.json:
        Path(args.json).write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"ledger check: {result['checked']} span(s) checked, "
          f"{len(result['issues'])} issue(s)")
    for issue in result["issues"][:20]:
        print(f"  [{issue['kind']}] {issue['id']}: {issue['detail']}")
    if len(result["issues"]) > 20:
        print(f"  ... and {len(result['issues']) - 20} more")
    if result["ok"]:
        print("SPANS OK")
        return EXIT_OK
    print("SPANS DRIFTED")
    return EXIT_VIOLATION


def cmd_numeric(args) -> int:
    try:
        report = numeric_mod.audit_files(args.text, args.records, strict=args.strict)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        return _fail(str(exc))
    print(numeric_mod.render(report))
    if args.json:
        Path(args.json).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return EXIT_OK if report["ok"] else EXIT_VIOLATION


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="sourcebound",
        description="Compile source materials into verifiable deliverables and block drift.",
    )
    p.add_argument("--version", action="version", version=f"sourcebound {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--text", required=True, help="deliverable text or PDF")
    common.add_argument("--ledger", required=True, help="claim ledger JSON")
    common.add_argument("--rules", required=True, help="rule pack JSON")
    common.add_argument("--layout", help="layout spec JSON")
    common.add_argument("--placeholders", help="placeholder registry JSON")
    common.add_argument("--intent-text", dest="intent_text", help="user request text, for R18")

    i = sub.add_parser("init", help="build a claim ledger from an approved baseline")
    i.add_argument("--baseline", required=True)
    i.add_argument("--source", action="append")
    i.add_argument("--out", required=True)
    i.set_defaults(func=cmd_init)

    for name, func, help_text in (
        ("lint", cmd_lint, "run the rule pack against a deliverable"),
        ("release", cmd_release, "lint + placeholder gate; non-zero while a gap is open"),
    ):
        sp = sub.add_parser(name, parents=[common], help=help_text)
        sp.add_argument("--json")
        sp.add_argument("--md")
        sp.set_defaults(func=func)

    v = sub.add_parser("verify", help="dual-layout token consistency")
    v.add_argument("--left", required=True)
    v.add_argument("--right", required=True)
    v.add_argument("--geometry", action="store_true", help="also report PDF page geometry")
    v.set_defaults(func=cmd_verify)

    m = sub.add_parser("measure", help="measure a layout spec from a rendered PDF")
    m.add_argument("--pdf", required=True)
    m.add_argument("--format", dest="format_name", required=True)
    m.add_argument("--out", required=True)
    m.add_argument("--dpi", type=int, default=40)
    m.set_defaults(func=cmd_measure)

    lg = sub.add_parser("ledger", help="ledger maintenance commands")
    lsub = lg.add_subparsers(dest="ledger_cmd", required=True)
    lc = lsub.add_parser("check", help="re-read every recorded span and report drift")
    lc.add_argument("--ledger", required=True)
    lc.add_argument("--root", help="directory for relative source paths (default: cwd)")
    lc.add_argument("--json", help="write machine-readable result JSON")
    lc.set_defaults(func=cmd_ledger_check)

    n = sub.add_parser("numeric", help="audit numeric provenance records P-N1–P-N6")
    n.add_argument("--text", required=True, help="deliverable text (UTF-8)")
    n.add_argument("--records", required=True, help="numeric provenance records JSON")
    n.add_argument("--strict", action="store_true", help="require every number in the text to be claimed or allowed")
    n.add_argument("--json", help="write machine-readable result JSON")
    n.set_defaults(func=cmd_numeric)

    r = sub.add_parser("receipt", help="write an HTML provenance receipt")
    r.add_argument("--ledger", required=True)
    r.add_argument("--lint-report")
    r.add_argument("--placeholders")
    r.add_argument("--text", help="deliverable text, used to resolve placeholders")
    r.add_argument("--dual", help="dual-layout result JSON")
    r.add_argument("--artifact", action="append")
    r.add_argument("--disclosure")
    r.add_argument("--out", required=True)
    r.set_defaults(func=cmd_receipt)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (OSError, ValueError, KeyError) as exc:
        return _fail(f"{type(exc).__name__}: {exc}")


if __name__ == "__main__":
    raise SystemExit(main())
