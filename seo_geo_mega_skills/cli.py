"""CLI entry point: seo-geo-audit."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

from seo_geo_mega_skills import __version__
from seo_geo_mega_skills.audit import render_markdown, run_audit
from seo_geo_mega_skills.catalog import list_skills
from seo_geo_mega_skills.conflict import compute_conflict_score
from seo_geo_mega_skills.integrations import collect_integrations
from seo_geo_mega_skills.pdf import render_pdf
from seo_geo_mega_skills.decision import (
    MODELS,
    THRESHOLDS,
    decide_verdict,
    get_supported_models,
    resolve_model,
)

TEXT_EXTENSIONS = {".md", ".txt", ".py", ".js", ".ts", ".json", ".yml", ".yaml", ".html", ".css", ".sh", ".toml", ".cfg", ".ini", ".rst"}
IGNORED_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", ".idea", ".vscode"}


def _write(path: str, content: str) -> None:
    p = Path(path)
    if p.parent and str(p.parent) not in ("", "."):
        p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def _write_bytes(path: str, content: bytes) -> None:
    p = Path(path)
    if p.parent and str(p.parent) not in ("", "."):
        p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(content)


def _collect_repo_files(root: str) -> tuple[set[str], dict[str, str]]:
    root_path = Path(root)
    files: set[str] = set()
    contents: dict[str, str] = {}
    if not root_path.exists():
        return files, contents
    for dirpath, dirnames, filenames in os.walk(root_path):
        dirnames[:] = [d for d in dirnames if d not in IGNORED_DIRS]
        for name in filenames:
            full = Path(dirpath) / name
            rel = full.relative_to(root_path).as_posix()
            files.add(rel)
            if full.suffix.lower() in TEXT_EXTENSIONS:
                try:
                    if full.stat().st_size <= 300_000:
                        contents[rel] = full.read_text(encoding="utf-8", errors="ignore")
                except OSError:
                    pass
    return files, contents


def cmd_list_models(args: argparse.Namespace) -> int:
    supported = get_supported_models()
    if args.model:
        canonical = resolve_model(args.model)
        if canonical not in MODELS:
            print(f"❌ Modelo no soportado: {args.model}", file=sys.stderr)
            return 1
        meta = MODELS[canonical]
        print(f"{canonical}\ttier={meta['tier']}\tfamily={meta['family']}\ttoken_limit={meta['token_limit']}")
        return 0

    icons = {
        "western_flagship": "🥇",
        "western_premium": "🥈",
        "chinese": "🥉",
        "open_source": "💎",
        "rag_specialized": "🎯",
    }
    print(f"📊 Modelos soportados ({len(supported['all'])}):")
    for tier, names in supported["by_tier"].items():
        thr = THRESHOLDS[tier]
        print(f"  {icons.get(tier, '•')} {tier} (adoptar <= {thr['adopt_max']}, descartar >= {thr['discard_min']}): {', '.join(names)}")
    print("  ℹ️  Alias: deepseek-v4.1-flash-free, deepseek-v4.1, deepseek, claude-3.5-sonnet, gemini-1.5, llama3...")
    return 0


def cmd_list_skills(args: argparse.Namespace) -> int:
    skills = list_skills(source=args.source, search=args.search)
    if args.json:
        print(json.dumps(skills, ensure_ascii=False, indent=2))
        return 0
    if not skills:
        print("ℹ️  No hay skills fusionadas. Corré: python3 scripts/sync_upstreams.py")
        return 0
    grouped: dict[str, list[dict[str, str]]] = {}
    for item in skills:
        grouped.setdefault(item["source"], []).append(item)
    print(f"🧬 Skills fusionadas ({len(skills)}) desde {len(grouped)} repos upstream:")
    for source, items in grouped.items():
        print(f"\n  ▸ {source} ({len(items)}) — {items[0]['repo']} @ {items[0]['sha'][:10]}")
        for item in items:
            print(f"    - {item['name']}  ({item['path']})")
    return 0


def cmd_verdict(args: argparse.Namespace) -> int:
    try:
        result = decide_verdict(
            conflict_score=args.score,
            model_name=args.model,
            overlapping_files_count=args.overlap_count,
            cjk_files_count=args.cjk_files,
        )
    except ValueError as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 1
    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        _write(args.output, payload + "\n")
        print(f"✅ veredicto guardado en {args.output}: {result['verdict']} ({result['action']})")
    else:
        print(payload)
    return 0


def cmd_analyze_conflict(args: argparse.Namespace) -> int:
    hub_files: set[str] = set()
    sat_files: set[str] = set()
    sat_content: dict[str, str] = {}

    if args.hub_repo:
        hub_files, _ = _collect_repo_files(args.hub_repo)
    if args.sat_repo:
        sat_files, sat_content = _collect_repo_files(args.sat_repo)

    if args.hub_files:
        hub_files |= {line.strip() for line in Path(args.hub_files).read_text(encoding="utf-8").splitlines() if line.strip()}
    if args.sat_files:
        sat_files |= {line.strip() for line in Path(args.sat_files).read_text(encoding="utf-8").splitlines() if line.strip()}

    if not hub_files or not sat_files:
        print("⚠️  Falta --hub-repo/--sat-repo o listas de archivos; se analizará con lo disponible.", file=sys.stderr)

    analysis = compute_conflict_score(hub_files, sat_files, sat_content)
    verdict = decide_verdict(
        conflict_score=analysis["conflict_score"],
        model_name=args.model,
        overlapping_files_count=analysis["overlap_count"],
        cjk_files_count=analysis["cjk_files_count"],
    )
    payload: dict[str, Any] = {
        "hub_repo": args.hub_repo,
        "sat_repo": args.sat_repo,
        "sat_sha": args.sat_sha,
        **analysis,
        "model": verdict["model_name"],
        "model_tier": verdict["model_tier"],
        "verdict": verdict["verdict"],
        "action": verdict["action"],
        "reason": verdict["reason"],
    }
    out = json.dumps(payload, ensure_ascii=False, indent=2)
    if args.output:
        _write(args.output, out + "\n")
    print(f"✅ {'reporte guardado en ' + args.output if args.output else 'análisis de conflicto'}")
    print(f"   Conflict score: {analysis['conflict_score']}/100")
    print(f"   Risk level: {analysis['risk_level']}")
    print(f"   Archivos overlap: {analysis['overlap_count']}")
    print(f"   🈲 Archivos con CJK: {analysis['cjk_files_count']} (total chars CJK: {analysis['total_cjk_chars']})")
    print(f"   Veredicto: {verdict['verdict']} ({verdict['action']})")
    if not args.output:
        print(out)
    return 0


def cmd_audit(args: argparse.Namespace) -> int:
    try:
        report = run_audit(args.url, model=args.model, timeout=args.timeout, check_links=not args.no_links)
    except Exception as exc:  # noqa: BLE001
        print(f"❌ Error en auditoría: {exc}", file=sys.stderr)
        return 2

    gsc_site = args.gsc_site or os.environ.get("GSC_SITE_URL")
    ga4_property = args.ga4_property or os.environ.get("GA4_PROPERTY_ID")
    credentials = args.google_credentials or os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    gsc_token = args.gsc_token or os.environ.get("GSC_ACCESS_TOKEN")
    ga4_token = args.ga4_token or os.environ.get("GA4_ACCESS_TOKEN")
    if gsc_site or ga4_property:
        report["integrations"] = collect_integrations(
            gsc_site=gsc_site,
            ga4_property=ga4_property,
            credentials=credentials,
            gsc_token=gsc_token,
            ga4_token=ga4_token,
            days=args.integration_days,
        )
        report["data_source"] = "live-http+integrations"

    md = render_markdown(report)
    js = json.dumps(report, ensure_ascii=False, indent=2)

    # Default outputs next to cwd when only --output is given.
    out = args.output
    md_path = args.md
    json_path = args.json
    pdf_path = args.pdf
    auto_pdf = False
    if out:
        if out.lower().endswith(".json"):
            json_path = json_path or out
        elif out.lower().endswith(".md"):
            md_path = md_path or out
        elif out.lower().endswith(".pdf"):
            pdf_path = pdf_path or out
        else:
            base = Path(out)
            md_path = md_path or str(base / "report.md" if base.suffix == "" else base.with_suffix(".md"))
            json_path = json_path or str(base / "report.json" if base.suffix == "" else base.with_suffix(".json"))
            auto_pdf = True
    if auto_pdf and not pdf_path:
        pdf_path = args.pdf or (str(Path(out) / "report.pdf") if Path(out).suffix == "" else str(Path(out).with_suffix(".pdf")))

    if md_path:
        _write(md_path, md)
    if json_path:
        _write(json_path, js + "\n")
    if pdf_path:
        _write_bytes(pdf_path, render_pdf(report))

    s = report["scores"]
    print(f"🔍 Auditoría SEO+GEO de {report['target']} con modelo {report['model']} ({report['model_tier']})")
    print(f"📊 SEO: {s['seo']}/100 | GEO: {s['geo']}/100 | Global: {s['overall']}/100 | Veredicto: {report['verdict']}")
    print(f"   Checks: ✅ {report['counts']['total_pass']}  ⚠️ {report['counts']['total_warn']}  ❌ {report['counts']['total_fail']}")
    if report.get("integrations"):
        for key in ("gsc", "ga4"):
            block = report["integrations"].get(key)
            if block:
                state = "ok" if block.get("ok") else f"error: {block.get('error')}"
                print(f"   📈 {key.upper()}: {state}")
    if md_path:
        print(f"📄 Markdown: {md_path}")
    if json_path:
        print(f"🧾 JSON: {json_path}")
    if pdf_path:
        print(f"📕 PDF: {pdf_path}")
    if not md_path and not json_path and not pdf_path:
        print()
        print(md)
    return 0


def cmd_export_pdf(args: argparse.Namespace) -> int:
    src = Path(args.input)
    if not src.exists():
        print(f"❌ No existe el archivo: {src}", file=sys.stderr)
        return 1
    try:
        report = json.loads(src.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"❌ JSON inválido: {exc}", file=sys.stderr)
        return 1
    if not isinstance(report, dict) or "scores" not in report:
        print("❌ El JSON no parece un reporte de auditoría (falta 'scores').", file=sys.stderr)
        return 1
    output = args.output or str(src.with_suffix(".pdf"))
    _write_bytes(output, render_pdf(report))
    print(f"📕 PDF generado en {output}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="seo-geo-audit", description="Auditoría SEO + GEO model-agnostic (12+ modelos LLM)")
    p.add_argument("--version", action="version", version=f"seo-geo-mega-skills {__version__}")
    sub = p.add_subparsers(dest="command")

    lm = sub.add_parser("list-models", help="Listar modelos soportados y tiers")
    lm.add_argument("--model", help="Consultar un modelo puntual (incluye alias)")
    lm.set_defaults(func=cmd_list_models)

    ls = sub.add_parser("list-skills", help="Listar skills fusionadas desde los 4 repos upstream")
    ls.add_argument("--source", help="Filtrar por repo upstream (claude-seo, marketingskills, ...)")
    ls.add_argument("--search", help="Filtrar por texto en nombre o descripción")
    ls.add_argument("--json", action="store_true", help="Salida JSON")
    ls.set_defaults(func=cmd_list_skills)

    v = sub.add_parser("verdict", help="Generar veredicto adoptar/adaptar/descartar")
    v.add_argument("--score", type=float, required=True, help="Conflict score 0-100")
    v.add_argument("--model", default="deepseek-v4.1-flash")
    v.add_argument("--overlap-count", type=int, default=0)
    v.add_argument("--cjk-files", type=int, default=0)
    v.add_argument("--output", help="Archivo JSON de salida")
    v.set_defaults(func=cmd_verdict)

    c = sub.add_parser("analyze-conflict", help="Analizar conflicto hub vs satélite (con detección CJK)")
    c.add_argument("--hub-repo", help="Directorio local del repo hub")
    c.add_argument("--sat-repo", help="Directorio local del repo satélite")
    c.add_argument("--hub-files", help="Archivo con lista de archivos del hub (uno por línea)")
    c.add_argument("--sat-files", help="Archivo con lista de archivos del satélite (uno por línea)")
    c.add_argument("--sat-sha", default="unknown")
    c.add_argument("--model", default="deepseek-v4.1-flash")
    c.add_argument("--output", help="Archivo JSON de salida")
    c.set_defaults(func=cmd_analyze_conflict)

    a = sub.add_parser("audit", help="Auditar un sitio (SEO + GEO en vivo)")
    a.add_argument("url", help="URL a auditar")
    a.add_argument("--model", default="deepseek-v4.1-flash", help="Modelo LLM que etiqueta la auditoría")
    a.add_argument("--output", help="Ruta de salida (.md/.json o directorio)")
    a.add_argument("--md", help="Ruta del reporte Markdown")
    a.add_argument("--json", help="Ruta del reporte JSON")
    a.add_argument("--timeout", type=float, default=15.0)
    a.add_argument("--no-links", action="store_true", help="No verificar links internos ni URLs del sitemap")
    a.add_argument("--data-source", default="live-http", help="Fuente de datos (informativo; live-http por defecto)")
    a.add_argument("--pdf", help="Ruta del reporte PDF (se autogenera con --output directorio)")
    a.add_argument("--gsc-site", help="URL de propiedad en Search Console (o GSC_SITE_URL)")
    a.add_argument("--ga4-property", help="ID de propiedad GA4 (o GA4_PROPERTY_ID)")
    a.add_argument("--google-credentials", help="JSON de service account de Google (o GOOGLE_APPLICATION_CREDENTIALS)")
    a.add_argument("--gsc-token", help="Access token de Search Console (o GSC_ACCESS_TOKEN)")
    a.add_argument("--ga4-token", help="Access token de GA4 (o GA4_ACCESS_TOKEN)")
    a.add_argument("--integration-days", type=int, default=28, help="Días hacia atrás para GSC/GA4 (default 28)")
    a.set_defaults(func=cmd_audit)

    ep = sub.add_parser("export-pdf", help="Convertir un reporte JSON en PDF con gráficos")
    ep.add_argument("input", help="Ruta del reporte JSON")
    ep.add_argument("-o", "--output", help="Ruta del PDF de salida")
    ep.set_defaults(func=cmd_export_pdf)
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "command", None):
        parser.print_help()
        return 0
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
