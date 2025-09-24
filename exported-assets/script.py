# Let's start by creating the complete project structure and files
import os

# Create project directory structure
project_structure = {
    'spam_call_detection_mcp': {
        'data': {
            'raw': {},
            'processed': {},
            'datasets': {}
        },
        'src': {
            'mcp_server': {},
            'agents': {},
            'ml_models': {},
            'dashboard': {},
            'data_processing': {},
            'utils': {}
        },
        'config': {},
        'notebooks': {},
        'tests': {},
        'docs': {},
        'requirements': {}
    }
}

def create_directory_structure(structure, base_path=""):
    for name, content in structure.items():
        path = os.path.join(base_path, name) if base_path else name
        if isinstance(content, dict):
            print(f"📁 {path}/")
            create_directory_structure(content, path)
        else:
            print(f"📄 {path}")

print("📦 Complete Spam Call Detection MCP Project Structure:")
print("=" * 60)
create_directory_structure(project_structure)