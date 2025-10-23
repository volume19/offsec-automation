"""Configuration management"""

import yaml
from pathlib import Path
import os

CONFIG_FILE = Path.home() / '.offsec' / 'config.yaml'

DEFAULT_CONFIG = {
    'projects_dir': str(Path.home() / 'offsec-projects'),
    'kb_dir': r'C:\KB',
    'notes_dir': str(Path.home() / 'offsec-notes'),
    'snippets_db': str(Path.home() / '.offsec' / 'snippets.yaml'),
    'index_dir': str(Path.home() / '.offsec' / 'index'),
    'editor': os.environ.get('EDITOR', 'notepad'),
    'default_project_type': 'exploit',
    'auto_git_init': True,
    'kb_auto_index': True,
}


def load_config():
    """Load configuration"""
    if not CONFIG_FILE.exists():
        return DEFAULT_CONFIG.copy()

    with open(CONFIG_FILE, 'r') as f:
        user_config = yaml.safe_load(f) or {}

    config = DEFAULT_CONFIG.copy()
    config.update(user_config)
    return config


def save_config(config):
    """Save configuration"""
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(CONFIG_FILE, 'w') as f:
        yaml.safe_dump(config, f, default_flow_style=False)


def get(key, default=None):
    """Get a config value"""
    config = load_config()
    return config.get(key, default)


def set(key, value):
    """Set a config value"""
    config = load_config()
    config[key] = value
    save_config(config)
