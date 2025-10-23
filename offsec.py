#!/usr/bin/env python3
"""
OffSec Automation - Comprehensive project and knowledge management for offensive security
"""

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.markdown import Markdown
import os
from pathlib import Path

console = Console()


@click.group()
def cli():
    """OffSec Automation - Your offensive security development companion"""
    pass


@cli.group()
def project():
    """Manage offensive security projects"""
    pass


@cli.group()
def kb():
    """Knowledge base management and search"""
    pass


@cli.group()
def snippet():
    """Code snippet manager"""
    pass


@cli.group()
def note():
    """Research notes and technical documentation"""
    pass


# ============================================================================
# PROJECT COMMANDS
# ============================================================================

@project.command()
@click.argument('name')
@click.option('--type', '-t', type=click.Choice(['exploit', 'malware', 'redteam', 'research', 'tool']),
              default='exploit', help='Project type')
@click.option('--path', '-p', default=None, help='Project path (default: current directory)')
def new(name, type, path):
    """Create a new offensive security project"""
    from modules.project_manager import create_project

    console.print(f"\n[bold green]Creating new {type} project:[/bold green] {name}")

    project_path = create_project(name, type, path)

    console.print(f"\n[bold green][OK][/bold green] Project created at: {project_path}")
    console.print("\n[dim]Next steps:[/dim]")
    console.print(f"  cd {project_path}")
    console.print(f"  cat README.md")


@project.command()
@click.argument('project_path', default='.')
def status(project_path):
    """Show project status and statistics"""
    from modules.project_manager import get_project_status

    status_data = get_project_status(project_path)

    table = Table(title=f"Project Status: {status_data['name']}")
    table.add_column("Property", style="cyan")
    table.add_column("Value", style="green")

    for key, value in status_data.items():
        table.add_row(key, str(value))

    console.print(table)


@project.command()
def list():
    """List all projects"""
    from modules.project_manager import list_projects

    projects = list_projects()

    table = Table(title="All Projects")
    table.add_column("Name", style="cyan")
    table.add_column("Type", style="magenta")
    table.add_column("Path", style="dim")
    table.add_column("Last Modified", style="yellow")

    for proj in projects:
        table.add_row(proj['name'], proj['type'], proj['path'], proj['modified'])

    console.print(table)


# ============================================================================
# KNOWLEDGE BASE COMMANDS
# ============================================================================

@kb.command()
@click.argument('query')
@click.option('--limit', '-l', default=10, help='Number of results')
def search(query, limit):
    """Search the knowledge base"""
    from modules.kb_manager import search_kb

    console.print(f"\n[bold cyan]Searching KB for:[/bold cyan] {query}\n")

    results = search_kb(query, limit)

    if not results:
        console.print("[yellow]No results found[/yellow]")
        return

    for i, result in enumerate(results, 1):
        console.print(f"\n[bold green]{i}. {result['title']}[/bold green]")
        console.print(f"   [dim]{result['path']}[/dim]")
        console.print(f"   Score: {result['score']:.2f}")
        if result.get('excerpt'):
            console.print(f"   {result['excerpt'][:200]}...")


@kb.command()
def index():
    """Rebuild knowledge base index"""
    from modules.kb_manager import rebuild_index

    console.print("\n[bold cyan]Rebuilding KB index...[/bold cyan]")

    with console.status("[bold green]Indexing files..."):
        stats = rebuild_index()

    console.print(f"\n[bold green][OK][/bold green] Indexed {stats['files']} files")
    console.print(f"  - PDFs: {stats['pdfs']}")
    console.print(f"  - Notes: {stats['notes']}")
    console.print(f"  - Code: {stats['code']}")


@kb.command()
@click.argument('topic')
def topics(topic):
    """Browse KB by topic"""
    from modules.kb_manager import get_by_topic

    results = get_by_topic(topic)

    console.print(f"\n[bold cyan]Topic:[/bold cyan] {topic}\n")

    for item in results:
        console.print(f"• {item['title']}")
        console.print(f"  [dim]{item['path']}[/dim]\n")


# ============================================================================
# SNIPPET COMMANDS
# ============================================================================

@snippet.command()
@click.argument('name')
@click.option('--language', '-l', default='c', help='Programming language')
@click.option('--tags', '-t', default='', help='Comma-separated tags')
def add(name, language, tags):
    """Add a new code snippet"""
    from modules.snippet_manager import add_snippet

    # Open editor for snippet content
    import tempfile
    import subprocess

    with tempfile.NamedTemporaryFile(mode='w', suffix=f'.{language}', delete=False) as f:
        temp_path = f.name

    subprocess.call([os.environ.get('EDITOR', 'notepad'), temp_path])

    with open(temp_path, 'r') as f:
        code = f.read()

    os.unlink(temp_path)

    tag_list = [t.strip() for t in tags.split(',') if t.strip()]

    snippet_id = add_snippet(name, code, language, tag_list)

    console.print(f"\n[bold green][OK][/bold green] Snippet saved: {name} (ID: {snippet_id})")


@snippet.command()
@click.argument('query')
def find(query):
    """Find code snippets"""
    from modules.snippet_manager import search_snippets

    results = search_snippets(query)

    console.print(f"\n[bold cyan]Snippets matching:[/bold cyan] {query}\n")

    for snip in results:
        console.print(Panel(
            f"[bold]{snip['name']}[/bold]\n"
            f"[dim]Language: {snip['language']} | Tags: {', '.join(snip['tags'])}[/dim]\n\n"
            f"```{snip['language']}\n{snip['code'][:300]}...\n```",
            title=f"ID: {snip['id']}"
        ))


@snippet.command()
@click.argument('snippet_id')
def show(snippet_id):
    """Show full snippet"""
    from modules.snippet_manager import get_snippet

    snip = get_snippet(snippet_id)

    if not snip:
        console.print("[red]Snippet not found[/red]")
        return

    console.print(Panel(
        f"[bold]{snip['name']}[/bold]\n"
        f"[dim]Language: {snip['language']} | Tags: {', '.join(snip['tags'])}[/dim]\n\n"
        f"```{snip['language']}\n{snip['code']}\n```",
        title=f"Snippet: {snippet_id}"
    ))


@snippet.command()
def list():
    """List all snippets"""
    from modules.snippet_manager import list_snippets

    snippets = list_snippets()

    table = Table(title="Code Snippets")
    table.add_column("ID", style="cyan")
    table.add_column("Name", style="green")
    table.add_column("Language", style="magenta")
    table.add_column("Tags", style="yellow")

    for snip in snippets:
        table.add_row(
            snip['id'],
            snip['name'],
            snip['language'],
            ', '.join(snip['tags'])
        )

    console.print(table)


# ============================================================================
# NOTE COMMANDS
# ============================================================================

@note.command()
@click.argument('title')
@click.option('--tags', '-t', default='', help='Comma-separated tags')
@click.option('--project', '-p', default=None, help='Associate with project')
def new(title, tags, project):
    """Create a new research note"""
    from modules.note_manager import create_note

    tag_list = [t.strip() for t in tags.split(',') if t.strip()]

    note_path = create_note(title, tag_list, project)

    # Open in editor
    import subprocess
    subprocess.call([os.environ.get('EDITOR', 'notepad'), note_path])

    console.print(f"\n[bold green][OK][/bold green] Note created: {note_path}")


@note.command()
@click.argument('query')
def search(query):
    """Search research notes"""
    from modules.note_manager import search_notes

    results = search_notes(query)

    console.print(f"\n[bold cyan]Notes matching:[/bold cyan] {query}\n")

    for note in results:
        console.print(f"\n[bold green]{note['title']}[/bold green]")
        console.print(f"[dim]{note['path']} | {note['date']}[/dim]")
        console.print(f"Tags: {', '.join(note['tags'])}")
        if note.get('excerpt'):
            console.print(f"\n{note['excerpt'][:200]}...")


@note.command()
def list():
    """List all notes"""
    from modules.note_manager import list_notes

    notes = list_notes()

    table = Table(title="Research Notes")
    table.add_column("Title", style="cyan")
    table.add_column("Date", style="yellow")
    table.add_column("Tags", style="magenta")
    table.add_column("Project", style="green")

    for note in notes:
        table.add_row(
            note['title'],
            note['date'],
            ', '.join(note['tags']),
            note.get('project', '-')
        )

    console.print(table)


# ============================================================================
# MAIN CLI
# ============================================================================

@cli.command()
def init():
    """Initialize OffSec Automation"""
    from modules.init_manager import initialize

    console.print("\n[bold cyan]Initializing OffSec Automation...[/bold cyan]\n")

    config = initialize()

    console.print(Panel(
        f"[bold green]Initialization complete![/bold green]\n\n"
        f"Configuration saved to: {config['config_path']}\n"
        f"Projects directory: {config['projects_dir']}\n"
        f"Knowledge base: {config['kb_dir']}\n"
        f"Notes directory: {config['notes_dir']}\n"
        f"Snippets database: {config['snippets_db']}",
        title="OffSec Automation Ready"
    ))


@cli.command()
def config():
    """Show current configuration"""
    from modules.config_manager import load_config

    cfg = load_config()

    table = Table(title="Configuration")
    table.add_column("Setting", style="cyan")
    table.add_column("Value", style="green")

    for key, value in cfg.items():
        table.add_row(key, str(value))

    console.print(table)


if __name__ == '__main__':
    cli()
