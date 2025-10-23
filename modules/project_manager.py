"""Project management for offensive security development"""

from pathlib import Path
import os
import yaml
from datetime import datetime
from . import config_manager


PROJECT_TEMPLATES = {
    'exploit': {
        'dirs': ['src', 'payloads', 'research', 'docs', 'tests'],
        'files': {
            'README.md': """# {name} - Exploit Development

## Overview
{description}

## Target
- **Platform:**
- **Version:**
- **Vulnerability:**

## Development Status
- [ ] Research phase
- [ ] Proof of concept
- [ ] Exploitation
- [ ] Weaponization
- [ ] Testing

## Build & Run
```bash
# Compilation
make

# Usage
./exploit <target>
```

## Technical Notes
{notes}

## References
-
""",
            'Makefile': """CC=gcc
CFLAGS=-Wall -Wextra -O2
TARGET={name}

all: $(TARGET)

$(TARGET): src/*.c
\t$(CC) $(CFLAGS) -o $(TARGET) src/*.c

clean:
\trm -f $(TARGET)
""",
            '.gitignore': """*.o
*.exe
*.dll
*.so
a.out
/build/
/dist/
*.log
""",
            'project.yaml': """name: {name}
type: exploit
created: {date}
status: active
tags: []
target:
  platform: ""
  version: ""
  vulnerability: ""
""",
        }
    },
    'malware': {
        'dirs': ['src', 'modules', 'payloads', 'c2', 'obfuscation', 'tests', 'docs'],
        'files': {
            'README.md': """# {name} - Malware Development

## Overview
{description}

## Capabilities
- [ ] Command & Control
- [ ] Persistence
- [ ] Evasion
- [ ] Lateral Movement
- [ ] Exfiltration

## Architecture
```
[Describe architecture here]
```

## Build
```bash
make
```

## OPSEC Considerations
-

## References
-
""",
            'Makefile': """CC=gcc
CFLAGS=-Wall -O2
TARGET={name}

all: $(TARGET)

$(TARGET): src/*.c
\t$(CC) $(CFLAGS) -o $(TARGET) src/*.c

clean:
\trm -f $(TARGET) *.o
""",
            '.gitignore': """*.o
*.exe
*.dll
/build/
/dist/
*.log
/c2/logs/
""",
            'project.yaml': """name: {name}
type: malware
created: {date}
status: active
tags: []
capabilities: []
opsec_level: high
""",
        }
    },
    'redteam': {
        'dirs': ['tools', 'payloads', 'infrastructure', 'reports', 'recon', 'docs'],
        'files': {
            'README.md': """# {name} - Red Team Operation

## Mission
{description}

## Objectives
- [ ] Initial Access
- [ ] Privilege Escalation
- [ ] Lateral Movement
- [ ] Data Exfiltration
- [ ] Persistence

## Infrastructure
- C2 Servers:
- Redirectors:
- Phishing Infrastructure:

## Timeline
- Start Date:
- End Date:

## Rules of Engagement
-

## Team
-

## Notes
{notes}
""",
            '.gitignore': """*.log
/infrastructure/private/
/reports/draft/
credentials.txt
""",
            'project.yaml': """name: {name}
type: redteam
created: {date}
status: active
tags: []
objectives: []
timeline:
  start: ""
  end: ""
""",
        }
    },
    'research': {
        'dirs': ['notes', 'code', 'findings', 'docs', 'references'],
        'files': {
            'README.md': """# {name} - Security Research

## Research Question
{description}

## Methodology
1.

## Findings
-

## Technical Details
{notes}

## References
-
""",
            '.gitignore': """*.log
/notes/private/
""",
            'project.yaml': """name: {name}
type: research
created: {date}
status: active
tags: []
focus_area: ""
""",
        }
    },
    'tool': {
        'dirs': ['src', 'tests', 'docs', 'examples'],
        'files': {
            'README.md': """# {name}

## Description
{description}

## Features
-

## Installation
```bash
# Build
make

# Install
make install
```

## Usage
```bash
{name} [options]
```

## Examples
```bash
# Example 1
{name} --example
```

## Development
{notes}
""",
            'Makefile': """CC=gcc
CFLAGS=-Wall -Wextra -O2
TARGET={name}

all: $(TARGET)

$(TARGET): src/*.c
\t$(CC) $(CFLAGS) -o $(TARGET) src/*.c

install: $(TARGET)
\tcp $(TARGET) /usr/local/bin/

clean:
\trm -f $(TARGET) *.o
""",
            '.gitignore': """*.o
*.exe
/build/
/dist/
*.log
""",
            'project.yaml': """name: {name}
type: tool
created: {date}
status: active
tags: []
language: c
""",
        }
    }
}


def create_project(name, project_type='exploit', base_path=None):
    """Create a new project from template"""
    config = config_manager.load_config()

    if base_path is None:
        base_path = config['projects_dir']

    project_path = Path(base_path) / name
    project_path.mkdir(parents=True, exist_ok=True)

    # Get template
    template = PROJECT_TEMPLATES.get(project_type, PROJECT_TEMPLATES['exploit'])

    # Create directories
    for dir_name in template['dirs']:
        (project_path / dir_name).mkdir(exist_ok=True)

    # Create files from templates
    context = {
        'name': name,
        'description': f'A new {project_type} project',
        'date': datetime.now().isoformat(),
        'notes': '',
    }

    for file_name, content in template['files'].items():
        file_path = project_path / file_name
        with open(file_path, 'w') as f:
            f.write(content.format(**context))

    # Initialize git if configured
    if config.get('auto_git_init', True):
        import subprocess
        subprocess.run(['git', 'init'], cwd=project_path, capture_output=True)

    return str(project_path)


def get_project_status(project_path):
    """Get project status and statistics"""
    project_path = Path(project_path)

    # Load project config
    config_file = project_path / 'project.yaml'
    if config_file.exists():
        with open(config_file, 'r') as f:
            project_config = yaml.safe_load(f)
    else:
        project_config = {}

    # Get file statistics
    file_count = sum(1 for _ in project_path.rglob('*') if _.is_file())
    code_files = list(project_path.rglob('*.c')) + list(project_path.rglob('*.cpp')) + \
                 list(project_path.rglob('*.py')) + list(project_path.rglob('*.go'))

    return {
        'name': project_config.get('name', project_path.name),
        'type': project_config.get('type', 'unknown'),
        'status': project_config.get('status', 'active'),
        'created': project_config.get('created', 'unknown'),
        'files': file_count,
        'code_files': len(code_files),
        'path': str(project_path),
    }


def list_projects():
    """List all projects"""
    config = config_manager.load_config()
    projects_dir = Path(config['projects_dir'])

    if not projects_dir.exists():
        return []

    projects = []
    for project_path in projects_dir.iterdir():
        if project_path.is_dir():
            config_file = project_path / 'project.yaml'
            if config_file.exists():
                with open(config_file, 'r') as f:
                    project_config = yaml.safe_load(f)

                projects.append({
                    'name': project_config.get('name', project_path.name),
                    'type': project_config.get('type', 'unknown'),
                    'path': str(project_path),
                    'modified': datetime.fromtimestamp(
                        project_path.stat().st_mtime
                    ).strftime('%Y-%m-%d'),
                })

    return projects
