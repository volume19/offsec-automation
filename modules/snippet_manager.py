"""Code snippet management"""

import yaml
import uuid
from pathlib import Path
from datetime import datetime
from . import config_manager


def load_snippets():
    """Load all snippets from database"""
    config = config_manager.load_config()
    snippets_file = Path(config['snippets_db'])

    if not snippets_file.exists():
        return []

    with open(snippets_file, 'r') as f:
        data = yaml.safe_load(f) or {}
        return data.get('snippets', [])


def save_snippets(snippets):
    """Save snippets to database"""
    config = config_manager.load_config()
    snippets_file = Path(config['snippets_db'])
    snippets_file.parent.mkdir(parents=True, exist_ok=True)

    with open(snippets_file, 'w') as f:
        yaml.safe_dump({'snippets': snippets}, f, default_flow_style=False)


def add_snippet(name, code, language='c', tags=None):
    """Add a new code snippet"""
    snippets = load_snippets()

    snippet_id = str(uuid.uuid4())[:8]
    snippet = {
        'id': snippet_id,
        'name': name,
        'code': code,
        'language': language,
        'tags': tags or [],
        'created': datetime.now().isoformat(),
        'modified': datetime.now().isoformat()
    }

    snippets.append(snippet)
    save_snippets(snippets)

    return snippet_id


def get_snippet(snippet_id):
    """Get a snippet by ID"""
    snippets = load_snippets()

    for snippet in snippets:
        if snippet['id'] == snippet_id:
            return snippet

    return None


def search_snippets(query):
    """Search snippets by name, tags, or content"""
    snippets = load_snippets()
    query_lower = query.lower()
    results = []

    for snippet in snippets:
        # Search in name
        if query_lower in snippet['name'].lower():
            results.append(snippet)
            continue

        # Search in tags
        if any(query_lower in tag.lower() for tag in snippet.get('tags', [])):
            results.append(snippet)
            continue

        # Search in code
        if query_lower in snippet['code'].lower():
            results.append(snippet)
            continue

    return results


def list_snippets():
    """List all snippets"""
    return load_snippets()


def update_snippet(snippet_id, name=None, code=None, tags=None):
    """Update an existing snippet"""
    snippets = load_snippets()

    for snippet in snippets:
        if snippet['id'] == snippet_id:
            if name is not None:
                snippet['name'] = name
            if code is not None:
                snippet['code'] = code
            if tags is not None:
                snippet['tags'] = tags
            snippet['modified'] = datetime.now().isoformat()

            save_snippets(snippets)
            return True

    return False


def delete_snippet(snippet_id):
    """Delete a snippet"""
    snippets = load_snippets()
    original_count = len(snippets)

    snippets = [s for s in snippets if s['id'] != snippet_id]

    if len(snippets) < original_count:
        save_snippets(snippets)
        return True

    return False


def export_snippet(snippet_id, output_path=None):
    """Export a snippet to a file"""
    snippet = get_snippet(snippet_id)
    if not snippet:
        return None

    # Determine file extension
    ext_map = {
        'c': '.c',
        'cpp': '.cpp',
        'python': '.py',
        'go': '.go',
        'rust': '.rs',
        'powershell': '.ps1',
        'bash': '.sh',
        'batch': '.bat',
    }
    ext = ext_map.get(snippet['language'], '.txt')

    if output_path is None:
        output_path = Path.cwd() / f"{snippet['name'].replace(' ', '_')}{ext}"
    else:
        output_path = Path(output_path)

    # Write file with header comment
    with open(output_path, 'w') as f:
        # Add header based on language
        if snippet['language'] in ['c', 'cpp', 'go', 'rust']:
            f.write(f"/*\n")
            f.write(f" * {snippet['name']}\n")
            f.write(f" * Tags: {', '.join(snippet['tags'])}\n")
            f.write(f" * Created: {snippet['created']}\n")
            f.write(f" */\n\n")
        elif snippet['language'] in ['python', 'powershell', 'bash']:
            f.write(f"# {snippet['name']}\n")
            f.write(f"# Tags: {', '.join(snippet['tags'])}\n")
            f.write(f"# Created: {snippet['created']}\n\n")

        f.write(snippet['code'])

    return str(output_path)


def get_tags():
    """Get all unique tags from snippets"""
    snippets = load_snippets()
    tags = set()

    for snippet in snippets:
        tags.update(snippet.get('tags', []))

    return sorted(list(tags))


def get_snippets_by_tag(tag):
    """Get all snippets with a specific tag"""
    snippets = load_snippets()
    return [s for s in snippets if tag in s.get('tags', [])]


def get_snippets_by_language(language):
    """Get all snippets for a specific language"""
    snippets = load_snippets()
    return [s for s in snippets if s['language'] == language]