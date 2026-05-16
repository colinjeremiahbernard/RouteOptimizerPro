"""
Final Check Script - Verify RouteOptimizer Pro is ready for submission
"""
import sys
import importlib.util

def check_import(module_name, package_name=None):
    """Check if a module can be imported"""
    try:
        if package_name:
            __import__(package_name)
        else:
            __import__(module_name)
        return True, "✓"
    except ImportError:
        return False, "✗"

def main():
    print("=" * 60)
    print("RouteOptimizer Pro - Final Submission Check")
    print("=" * 60)
    print()
    
    # Check core dependencies
    print("Checking Core Dependencies:")
    print("-" * 60)
    
    checks = [
        ("FastAPI", "fastapi"),
        ("Uvicorn", "uvicorn"),
        ("Pydantic", "pydantic"),
        ("Streamlit", "streamlit"),
        ("Requests", "requests"),
        ("NumPy", "numpy"),
        ("Pandas", "pandas"),
        ("Plotly", "plotly"),
    ]
    
    all_passed = True
    for name, module in checks:
        success, symbol = check_import(module)
        status = "OK" if success else "MISSING"
        print(f"  {symbol} {name:20} - {status}")
        if not success:
            all_passed = False
    
    print()
    print("Checking Optional Dependencies:")
    print("-" * 60)
    
    optional_checks = [
        ("OR-Tools", "ortools"),
        ("scikit-learn", "sklearn"),
        ("Folium", "folium"),
        ("SciPy", "scipy"),
        ("Geopy", "geopy"),
        ("Shapely", "shapely"),
        ("Google Maps", "googlemaps"),
        ("Pytest", "pytest"),
    ]
    
    for name, module in optional_checks:
        success, symbol = check_import(module)
        status = "OK" if success else "MISSING"
        print(f"  {symbol} {name:20} - {status}")
    
    print()
    print("Checking Project Files:")
    print("-" * 60)
    
    import os
    required_files = [
        "main.py",
        "dashboard.py",
        "route_optimizer.py",
        "models.py",
        "config.py",
        "requirements.txt",
        "README.md",
        "QUICKSTART.md",
        ".gitignore",
    ]
    
    for file in required_files:
        exists = os.path.exists(file)
        symbol = "✓" if exists else "✗"
        status = "OK" if exists else "MISSING"
        print(f"  {symbol} {file:30} - {status}")
        if not exists:
            all_passed = False
    
    print()
    print("Checking for PowerPoint References:")
    print("-" * 60)
    
    # Check if POWERPOINT_DEMO_GUIDE.md was removed
    ppt_file_exists = os.path.exists("POWERPOINT_DEMO_GUIDE.md")
    if ppt_file_exists:
        print("  ✗ POWERPOINT_DEMO_GUIDE.md still exists - SHOULD BE DELETED")
        all_passed = False
    else:
        print("  ✓ POWERPOINT_DEMO_GUIDE.md removed - OK")
    
    print()
    print("=" * 60)
    if all_passed:
        print("✓ ALL CORE CHECKS PASSED - Ready for submission!")
    else:
        print("✗ Some checks failed - Review issues above")
    print("=" * 60)
    print()
    
    print("Next Steps:")
    print("  1. If packages are missing, run: pip install -r requirements.txt")
    print("  2. Test the API: python main.py")
    print("  3. Test the dashboard: streamlit run dashboard.py")
    print("  4. Commit and push to GitHub")
    print()
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())

# Made with Bob
