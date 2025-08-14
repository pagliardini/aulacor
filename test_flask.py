#!/usr/bin/env python
import sys
import subprocess

# Intentar ejecutar Flask usando pip show para verificar la instalación
try:
    result = subprocess.run([sys.executable, '-m', 'pip', 'show', 'flask'], 
                          capture_output=True, text=True)
    print("Flask installation status:")
    print(result.stdout)
    if result.stderr:
        print("Errors:", result.stderr)
    
    # Intentar importar flask
    import flask
    print(f"Flask version: {flask.__version__}")
    print("Flask imported successfully!")
    
except ImportError as e:
    print(f"Error importing Flask: {e}")
except subprocess.CalledProcessError as e:
    print(f"Error checking Flask installation: {e}")
