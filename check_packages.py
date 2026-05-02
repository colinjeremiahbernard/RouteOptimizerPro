"""
Simple package verification script (Windows compatible)
"""
import sys

def check_imports():
    """Check if all required packages can be imported"""
    
    packages = {
        'fastapi': 'FastAPI',
        'uvicorn': 'Uvicorn',
        'pydantic': 'Pydantic',
        'ortools': 'OR-Tools',
        'sklearn': 'scikit-learn',
        'streamlit': 'Streamlit',
        'folium': 'Folium',
        'requests': 'Requests',
        'numpy': 'NumPy',
        'scipy': 'SciPy',
        'pandas': 'Pandas',
        'geopy': 'Geopy',
        'shapely': 'Shapely',
        'googlemaps': 'Google Maps',
        'plotly': 'Plotly',
        'pytest': 'Pytest'
    }
    
    print("Checking installed packages...\n")
    
    installed = []
    missing = []
    
    for module, name in packages.items():
        try:
            __import__(module)
            print(f"[OK] {name:20} - Installed")
            installed.append(name)
        except ImportError:
            print(f"[MISSING] {name:20} - Not installed")
            missing.append(name)
    
    print("\n" + "="*50)
    print(f"\nInstalled: {len(installed)}/{len(packages)}")
    
    if missing:
        print(f"Missing: {len(missing)}")
        print("\nMissing packages:")
        for pkg in missing:
            print(f"  - {pkg}")
        print("\nTo install missing packages, run:")
        print("  pip install -r requirements.txt")
        return 1
    else:
        print("\nAll packages installed successfully!")
        print("\nYou can now run:")
        print("  python main.py")
        print("  streamlit run dashboard.py")
        return 0

if __name__ == "__main__":
    sys.exit(check_imports())
