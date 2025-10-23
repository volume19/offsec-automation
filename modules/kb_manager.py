"""Knowledge base management and search"""

import os
import json
from pathlib import Path
from whoosh.index import create_in, open_dir, exists_in
from whoosh.fields import Schema, TEXT, ID, KEYWORD, DATETIME
from whoosh.qparser import QueryParser
from whoosh import query
from datetime import datetime
from . import config_manager


def get_index_dir():
    """Get the index directory"""
    config = config_manager.load_config()
    index_dir = Path(config['index_dir'])
    index_dir.mkdir(parents=True, exist_ok=True)
    return index_dir


def get_schema():
    """Define the search schema"""
    return Schema(
        path=ID(stored=True, unique=True),
        title=TEXT(stored=True),
        content=TEXT,
        type=KEYWORD(stored=True),
        modified=DATETIME(stored=True),
        tags=KEYWORD(stored=True, commas=True),
        source=TEXT(stored=True)
    )


def rebuild_index():
    """Rebuild the knowledge base index"""
    config = config_manager.load_config()
    kb_dir = Path(config['kb_dir'])
    index_dir = get_index_dir()

    # Create new index
    schema = get_schema()
    ix = create_in(str(index_dir), schema)
    writer = ix.writer()

    stats = {
        'files': 0,
        'pdfs': 0,
        'notes': 0,
        'code': 0,
        'errors': 0
    }

    # Index extracted PDF texts
    extracted_dir = kb_dir / "ModernEvasion" / "extracted"
    if extracted_dir.exists():
        for txt_file in extracted_dir.glob("*.txt"):
            if txt_file.name == "INDEX.md":
                continue

            try:
                with open(txt_file, 'r', encoding='utf-8') as f:
                    content = f.read()

                # Parse header to get metadata
                lines = content.split('\n')
                title = txt_file.stem.replace('_', ' ')

                for line in lines[:10]:  # Check first 10 lines for metadata
                    if line.startswith('# Title:'):
                        title = line.replace('# Title:', '').strip()
                        break

                writer.add_document(
                    path=str(txt_file),
                    title=title,
                    content=content,
                    type='pdf',
                    modified=datetime.fromtimestamp(txt_file.stat().st_mtime),
                    tags='pdf,extracted,knowledge',
                    source=f"Extracted from PDF: {txt_file.stem}"
                )
                stats['pdfs'] += 1
                stats['files'] += 1

            except Exception as e:
                print(f"Error indexing {txt_file}: {e}")
                stats['errors'] += 1

    # Index markdown notes
    for md_file in kb_dir.rglob("*.md"):
        try:
            with open(md_file, 'r', encoding='utf-8') as f:
                content = f.read()

            title = md_file.stem.replace('_', ' ')
            # Try to extract title from first # header
            for line in content.split('\n'):
                if line.startswith('# '):
                    title = line[2:].strip()
                    break

            writer.add_document(
                path=str(md_file),
                title=title,
                content=content,
                type='note',
                modified=datetime.fromtimestamp(md_file.stat().st_mtime),
                tags='note,markdown',
                source=str(md_file.parent.name)
            )
            stats['notes'] += 1
            stats['files'] += 1

        except Exception as e:
            print(f"Error indexing {md_file}: {e}")
            stats['errors'] += 1

    # Index code files
    code_extensions = ['.c', '.cpp', '.py', '.go', '.rs', '.ps1', '.sh', '.bat']
    for ext in code_extensions:
        for code_file in kb_dir.rglob(f"*{ext}"):
            try:
                with open(code_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()

                writer.add_document(
                    path=str(code_file),
                    title=code_file.name,
                    content=content,
                    type='code',
                    modified=datetime.fromtimestamp(code_file.stat().st_mtime),
                    tags=f'code,{ext[1:]}',
                    source=str(code_file.parent.name)
                )
                stats['code'] += 1
                stats['files'] += 1

            except Exception as e:
                print(f"Error indexing {code_file}: {e}")
                stats['errors'] += 1

    writer.commit()
    return stats


def search_kb(query_str, limit=10):
    """Search the knowledge base"""
    index_dir = get_index_dir()

    if not exists_in(str(index_dir)):
        # No index exists, create one
        rebuild_index()

    ix = open_dir(str(index_dir))
    results = []

    with ix.searcher() as searcher:
        # Parse query
        parser = QueryParser("content", ix.schema)
        q = parser.parse(query_str)

        # Search
        search_results = searcher.search(q, limit=limit)

        for hit in search_results:
            # Extract excerpt
            excerpt = ""
            if hit.highlights("content"):
                excerpt = hit.highlights("content")

            results.append({
                'path': hit['path'],
                'title': hit['title'],
                'type': hit['type'],
                'score': hit.score,
                'excerpt': excerpt,
                'source': hit.get('source', ''),
                'modified': hit['modified'].strftime('%Y-%m-%d %H:%M')
            })

    return results


def get_by_topic(topic):
    """Get KB items by topic/tag"""
    index_dir = get_index_dir()

    if not exists_in(str(index_dir)):
        rebuild_index()

    ix = open_dir(str(index_dir))
    results = []

    with ix.searcher() as searcher:
        # Search by tag
        q = query.Term("tags", topic.lower())
        search_results = searcher.search(q, limit=50)

        for hit in search_results:
            results.append({
                'path': hit['path'],
                'title': hit['title'],
                'type': hit['type'],
                'source': hit.get('source', '')
            })

    return results


def get_recent_files(limit=10):
    """Get recently modified files from KB"""
    index_dir = get_index_dir()

    if not exists_in(str(index_dir)):
        rebuild_index()

    ix = open_dir(str(index_dir))
    results = []

    with ix.searcher() as searcher:
        # Get all documents sorted by modification date
        q = query.Every()
        search_results = searcher.search(q, limit=limit, sortedby="modified", reverse=True)

        for hit in search_results:
            results.append({
                'path': hit['path'],
                'title': hit['title'],
                'type': hit['type'],
                'modified': hit['modified'].strftime('%Y-%m-%d %H:%M')
            })

    return results