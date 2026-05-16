"""
Verification script to check if all dependencies are installed correctly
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
    
    all_installed = True
    for module, name in packages.items():
        try:
            __import__(module)
            print(f"[OK] {name:20} - Installed")
        except ImportError as e:
            print(f"[MISSING] {name:20} - Missing")
            all_installed = False
    
    print("\n" + "="*50)
    
    if all_installed:
        print("[SUCCESS] All packages installed successfully!")
        print("\nYou can now run:")
        print("  python main.py")
        print("  streamlit run dashboard.py")
        return 0
    else:
        print("[WARNING] Some packages are missing.")
        print("\nPlease run:")
        print("  pip install -r requirements.txt")
        return 1

if __name__ == "__main__":
    sys.exit(check_imports())