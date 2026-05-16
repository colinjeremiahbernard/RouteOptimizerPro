"""Quick installation status check"""
import sys

def check_package(package_name, import_name=None):
    """Check if a package is installed"""
    if import_name is None:
        import_name = package_name
    try:
        __import__(import_name)
        return True
    except ImportError:
        return False

packages = [
    ('ortools', 'ortools'),
    ('scikit-learn', 'sklearn'),
    ('folium', 'folium'),
    ('scipy', 'scipy'),
    ('geopy', 'geopy'),
    ('shapely', 'shapely'),
    ('googlemaps', 'googlemaps'),
    ('pytest', 'pytest')
]

print("Quick Package Check")
print("=" * 40)

installed = 0
missing = 0

for pkg_name, import_name in packages:
    if check_package(pkg_name, import_name):
        print(f"[OK] {pkg_name}")
        installed += 1
    else:
        print(f"[--] {pkg_name}")
        missing += 1

print("=" * 40)
print(f"Installed: {installed}/{len(packages)}")
print(f"Missing: {missing}/{len(packages)}")

if missing == 0:
    print("\n[SUCCESS] All packages installed!")
    sys.exit(0)
else:
    print(f"\n[INFO] {missing} packages still installing...")
    sys.exit(1)

# Made with Bob
