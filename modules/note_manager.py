"""Research note management"""

import yaml
from pathlib import Path
from datetime import datetime
from . import config_manager


def get_notes_dir():
    """Get the notes directory"""
    config = config_manager.load_config()
    notes_dir = Path(config['notes_dir'])
    notes_dir.mkdir(parents=True, exist_ok=True)
    return notes_dir


def create_note(title, tags=None, project=None):
    """Create a new research note"""
    notes_dir = get_notes_dir()

    # Create filename from title
    safe_title = "".join(c if c.isalnum() or c in (' ', '-', '_') else '' for c in title)
    safe_title = safe_title.replace(' ', '_')
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{timestamp}_{safe_title}.md"

    note_path = notes_dir / filename

    # Create note content
    content = f"""# {title}

**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M')}
**Tags:** {', '.join(tags) if tags else 'none'}
**Project:** {project if project else 'none'}

---

## Overview


## Technical Details


## Code/Commands
```bash
# Commands here
```

```c
// Code snippets here
```

## Findings


## TODO
- [ ]

## References
-

## Notes

"""

    with open(note_path, 'w', encoding='utf-8') as f:
        f.write(content)

    # Create metadata file
    metadata = {
        'title': title,
        'created': datetime.now().isoformat(),
        'modified': datetime.now().isoformat(),
        'tags': tags or [],
        'project': project,
        'file': str(note_path)
    }

    metadata_path = note_path.with_suffix('.meta.yaml')
    with open(metadata_path, 'w') as f:
        yaml.safe_dump(metadata, f, default_flow_style=False)

    return str(note_path)


def list_notes():
    """List all notes with metadata"""
    notes_dir = get_notes_dir()
    notes = []

    for md_file in notes_dir.glob("*.md"):
        # Skip if it's a meta file
        if '.meta' in md_file.name:
            continue

        # Try to load metadata
        meta_file = md_file.with_suffix('.meta.yaml')
        if meta_file.exists():
            with open(meta_file, 'r') as f:
                metadata = yaml.safe_load(f)
        else:
            # Extract metadata from file
            metadata = extract_metadata_from_note(md_file)

        notes.append({
            'title': metadata.get('title', md_file.stem),
            'path': str(md_file),
            'date': metadata.get('created', 'unknown'),
            'tags': metadata.get('tags', []),
            'project': metadata.get('project')
        })

    # Sort by date (newest first)
    notes.sort(key=lambda x: x['date'], reverse=True)
    return notes


def search_notes(query):
    """Search notes by content, title, or tags"""
    notes_dir = get_notes_dir()
    results = []
    query_lower = query.lower()

    for md_file in notes_dir.glob("*.md"):
        if '.meta' in md_file.name:
            continue

        # Load metadata
        meta_file = md_file.with_suffix('.meta.yaml')
        if meta_file.exists():
            with open(meta_file, 'r') as f:
                metadata = yaml.safe_load(f)
        else:
            metadata = extract_metadata_from_note(md_file)

        # Check title
        if query_lower in metadata.get('title', '').lower():
            with open(md_file, 'r', encoding='utf-8') as f:
                content = f.read()

            results.append({
                'title': metadata.get('title', md_file.stem),
                'path': str(md_file),
                'date': metadata.get('created', 'unknown'),
                'tags': metadata.get('tags', []),
                'excerpt': content[:300] + '...' if len(content) > 300 else content
            })
            continue

        # Check tags
        if any(query_lower in tag.lower() for tag in metadata.get('tags', [])):
            with open(md_file, 'r', encoding='utf-8') as f:
                content = f.read()

            results.append({
                'title': metadata.get('title', md_file.stem),
                'path': str(md_file),
                'date': metadata.get('created', 'unknown'),
                'tags': metadata.get('tags', []),
                'excerpt': content[:300] + '...' if len(content) > 300 else content
            })
            continue

        # Check content
        with open(md_file, 'r', encoding='utf-8') as f:
            content = f.read()

        if query_lower in content.lower():
            # Find context around match
            idx = content.lower().find(query_lower)
            start = max(0, idx - 150)
            end = min(len(content), idx + 150)
            excerpt = content[start:end]
            if start > 0:
                excerpt = '...' + excerpt
            if end < len(content):
                excerpt = excerpt + '...'

            results.append({
                'title': metadata.get('title', md_file.stem),
                'path': str(md_file),
                'date': metadata.get('created', 'unknown'),
                'tags': metadata.get('tags', []),
                'excerpt': excerpt
            })

    return results


def extract_metadata_from_note(note_path):
    """Extract metadata from note content"""
    metadata = {
        'title': note_path.stem,
        'tags': [],
        'project': None
    }

    try:
        with open(note_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        for line in lines[:20]:  # Check first 20 lines
            if line.startswith('# '):
                metadata['title'] = line[2:].strip()
            elif line.startswith('**Tags:**'):
                tags_str = line.replace('**Tags:**', '').strip()
                if tags_str and tags_str != 'none':
                    metadata['tags'] = [t.strip() for t in tags_str.split(',')]
            elif line.startswith('**Project:**'):
                project = line.replace('**Project:**', '').strip()
                if project and project != 'none':
                    metadata['project'] = project
            elif line.startswith('**Date:**'):
                date_str = line.replace('**Date:**', '').strip()
                try:
                    metadata['created'] = datetime.strptime(
                        date_str, '%Y-%m-%d %H:%M'
                    ).isoformat()
                except:
                    pass

    except Exception as e:
        pass

    return metadata


def get_notes_by_project(project):
    """Get all notes for a specific project"""
    notes_dir = get_notes_dir()
    notes = []

    for md_file in notes_dir.glob("*.md"):
        if '.meta' in md_file.name:
            continue

        meta_file = md_file.with_suffix('.meta.yaml')
        if meta_file.exists():
            with open(meta_file, 'r') as f:
                metadata = yaml.safe_load(f)

            if metadata.get('project') == project:
                notes.append({
                    'title': metadata.get('title', md_file.stem),
                    'path': str(md_file),
                    'date': metadata.get('created', 'unknown'),
                    'tags': metadata.get('tags', [])
                })

    return notes


def get_notes_by_tag(tag):
    """Get all notes with a specific tag"""
    notes_dir = get_notes_dir()
    notes = []

    for md_file in notes_dir.glob("*.md"):
        if '.meta' in md_file.name:
            continue

        meta_file = md_file.with_suffix('.meta.yaml')
        if meta_file.exists():
            with open(meta_file, 'r') as f:
                metadata = yaml.safe_load(f)

            if tag in metadata.get('tags', []):
                notes.append({
                    'title': metadata.get('title', md_file.stem),
                    'path': str(md_file),
                    'date': metadata.get('created', 'unknown'),
                    'tags': metadata.get('tags', [])
                })

    return notes


def update_note_metadata(note_path, title=None, tags=None, project=None):
    """Update note metadata"""
    note_path = Path(note_path)
    meta_file = note_path.with_suffix('.meta.yaml')

    if meta_file.exists():
        with open(meta_file, 'r') as f:
            metadata = yaml.safe_load(f)
    else:
        metadata = extract_metadata_from_note(note_path)

    if title is not None:
        metadata['title'] = title
    if tags is not None:
        metadata['tags'] = tags
    if project is not None:
        metadata['project'] = project

    metadata['modified'] = datetime.now().isoformat()

    with open(meta_file, 'w') as f:
        yaml.safe_dump(metadata, f, default_flow_style=False)

    return True