"""Typer CLI for kpihx-banner: render the LinkedIn banner variants."""

from __future__ import annotations

from pathlib import Path

import resvg_py
import typer
from PIL import Image, ImageDraw, ImageFont
from rich.console import Console
from rich.table import Table

from .config import LOGOS_DIR, OUTPUTS_DIR
from .kit import MILESTONES, H, W, find_logo
from .variants import VARIANTS

app = typer.Typer(add_completion=False, help="Render KπX LinkedIn banner variants.")
console = Console()

CONTACT_SHEET_NAME = "00_planche"
SHEET_TILE = (1188, 297)
SHEET_LABEL_H = 44
SHEET_GAP = 18
SHEET_BG = "#F3F5F8"
SHEET_INK = "#13263A"


def _wanted(name: str, selectors: list[str]) -> bool:
    """A variant is selected when no selector is given, or by number or by name."""
    if not selectors:
        return True
    num, label = name.split("_", 1)
    return any(s.lstrip("0") == num.lstrip("0") or s.lower() in label for s in selectors)


def _missing_logos() -> list[str]:
    return [m["id"] for m in MILESTONES if m["kind"] != "ghost" and not find_logo(m["id"])]


def _contact_sheet(names: list[str], out_dir: Path) -> None:
    tw, th = SHEET_TILE
    lab, gap = SHEET_LABEL_H, SHEET_GAP
    rows = (len(names) + 1) // 2
    sheet = Image.new("RGB", (2 * tw + 3 * gap, rows * (th + lab) + (rows + 1) * gap), SHEET_BG)
    d = ImageDraw.Draw(sheet)
    try:
        ft = ImageFont.truetype("DejaVuSans-Bold.ttf", 26)
    except OSError:
        ft = ImageFont.load_default()
    for i, n in enumerate(names):
        x = gap + (i % 2) * (tw + gap)
        y = gap + (i // 2) * (th + lab + gap)
        num, label = n.split("_", 1)
        d.text((x + 4, y + 6), f"{int(num)} · {label.capitalize()}", font=ft, fill=SHEET_INK)
        sheet.paste(Image.open(out_dir / f"{n}.png").resize((tw, th), Image.Resampling.LANCZOS), (x, y + lab))
    sheet.save(out_dir / f"{CONTACT_SHEET_NAME}.png")


def render(selectors: list[str], out_dir: Path, keep_svg: bool) -> list[str]:
    """Render the selected variants, return the names actually produced."""
    out_dir.mkdir(parents=True, exist_ok=True)
    missing = _missing_logos()
    if missing:
        console.print(
            f"[yellow]logos absents dans {LOGOS_DIR.name}/ : {', '.join(missing)} "
            f"(leurs emplacements restent vides)[/yellow]"
        )
    done: list[str] = []
    for name, fn in VARIANTS:
        if not _wanted(name, selectors):
            continue
        svg = fn()
        if keep_svg:
            (out_dir / f"{name}.svg").write_text(svg, encoding="utf-8")
        for scale, suffix in ((1, ""), (2, "@2x")):
            (out_dir / f"{name}{suffix}.png").write_bytes(
                bytes(resvg_py.svg_to_bytes(svg_string=svg, width=W * scale, height=H * scale))
            )
        done.append(name)
        console.print(f"[green]✓[/green] {name}")
    if len(done) > 1:
        _contact_sheet(done, out_dir)
        console.print(f"[green]✓[/green] {CONTACT_SHEET_NAME}")
    return done


@app.callback(invoke_without_command=True)
def default(ctx: typer.Context) -> None:
    """Sans sous-commande, on rend toutes les variantes."""
    if ctx.invoked_subcommand is None:
        ctx.invoke(banners)


@app.command()
def banners(
    selectors: list[str] = typer.Argument(None, help="Numéros (6) ou noms (expedition). Vide = toutes."),
    out: Path = typer.Option(OUTPUTS_DIR, "--out", "-o", help="Répertoire de sortie."),
    svg: bool = typer.Option(False, "--svg", help="Conserver aussi le SVG éditable."),
) -> None:
    """Rendu les bannières LinkedIn (PNG 1584x396 et @2x 3168x792)."""
    done = render(list(selectors or []), out, svg)
    if not done:
        console.print("[red]aucune variante sélectionnée[/red]")
        raise typer.Exit(code=1)
    console.print(f"[bold]{len(done)}[/bold] variante(s) → [cyan]{out}[/cyan]")


@app.command()
def logos() -> None:
    """Liste les logos de jalons présents et manquants."""
    table = Table(title="assets/inputs/logos", title_style="bold")
    table.add_column("id")
    table.add_column("année")
    table.add_column("statut")
    for m in MILESTONES:
        if m["kind"] == "ghost":
            continue
        path = find_logo(m["id"])
        state = f"[green]{path.name}[/green]" if path else "[yellow]manquant[/yellow]"
        table.add_row(m["id"], str(m.get("year", "")), state)
    console.print(table)


def main() -> None:
    app()
