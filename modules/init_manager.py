"""Initialization and setup"""

from pathlib import Path
from . import config_manager


def initialize():
    """Initialize the OffSec Automation system"""
    config = config_manager.load_config()

    # Create directories
    Path(config['projects_dir']).mkdir(parents=True, exist_ok=True)
    Path(config['notes_dir']).mkdir(parents=True, exist_ok=True)
    Path(config['index_dir']).mkdir(parents=True, exist_ok=True)
    Path(config['snippets_db']).parent.mkdir(parents=True, exist_ok=True)

    # Initialize snippet database if doesn't exist
    if not Path(config['snippets_db']).exists():
        import yaml
        with open(config['snippets_db'], 'w') as f:
            yaml.safe_dump({'snippets': []}, f)

    # Save config
    config_manager.save_config(config)

    return {
        'config_path': str(config_manager.CONFIG_FILE),
        'projects_dir': config['projects_dir'],
        'kb_dir': config['kb_dir'],
        'notes_dir': config['notes_dir'],
        'snippets_db': config['snippets_db'],
    }
