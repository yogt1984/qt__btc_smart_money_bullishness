#!/usr/bin/env python3
"""
Test script to verify project structure and imports
Run this before installing dependencies to check basic structure
"""
import sys
from pathlib import Path

def test_imports():
    """Test that all modules can be imported (structure check)"""
    errors = []
    
    # Test config
    try:
        import config
        print("✓ config.py imports OK")
    except Exception as e:
        errors.append(f"config.py: {e}")
    
    # Test data fetcher (may fail on ccxt import, that's OK)
    try:
        from src.data.fetcher import DataFetcher
        print("✓ DataFetcher class found")
    except ImportError as e:
        if 'ccxt' in str(e):
            print("⚠ DataFetcher found (ccxt not installed - expected)")
        else:
            errors.append(f"DataFetcher: {e}")
    except Exception as e:
        errors.append(f"DataFetcher: {e}")
    
    # Test feature engineering
    try:
        from src.features.engineering import FeatureEngineer
        print("✓ FeatureEngineer class found")
    except Exception as e:
        errors.append(f"FeatureEngineer: {e}")
    
    # Test model trainer
    try:
        from src.model.trainer import ModelTrainer
        print("✓ ModelTrainer class found")
    except Exception as e:
        errors.append(f"ModelTrainer: {e}")
    
    # Test backtest engine
    try:
        from src.backtest.engine import BacktestEngine
        print("✓ BacktestEngine class found")
    except Exception as e:
        errors.append(f"BacktestEngine: {e}")
    
    # Test continuous indicator
    try:
        from src.indicator.continuous import ContinuousIndicator
        print("✓ ContinuousIndicator class found")
    except Exception as e:
        errors.append(f"ContinuousIndicator: {e}")
    
    if errors:
        print("\n❌ Errors found:")
        for error in errors:
            print(f"  - {error}")
        return False
    else:
        print("\n✅ All structure checks passed!")
        return True

def test_file_structure():
    """Test that all expected files exist"""
    required_files = [
        'config.py',
        'main.py',
        'Makefile',
        'requirements.txt',
        'README.md',
        'src/__init__.py',
        'src/data/__init__.py',
        'src/data/fetcher.py',
        'src/features/__init__.py',
        'src/features/engineering.py',
        'src/model/__init__.py',
        'src/model/trainer.py',
        'src/backtest/__init__.py',
        'src/backtest/engine.py',
        'src/indicator/__init__.py',
        'src/indicator/continuous.py',
    ]
    
    missing = []
    for file_path in required_files:
        if not Path(file_path).exists():
            missing.append(file_path)
        else:
            print(f"✓ {file_path}")
    
    if missing:
        print(f"\n❌ Missing files: {missing}")
        return False
    else:
        print("\n✅ All required files present!")
        return True

if __name__ == "__main__":
    print("Testing project structure...\n")
    
    print("=" * 50)
    print("File Structure Test")
    print("=" * 50)
    structure_ok = test_file_structure()
    
    print("\n" + "=" * 50)
    print("Import Structure Test")
    print("=" * 50)
    imports_ok = test_imports()
    
    if structure_ok and imports_ok:
        print("\n✅ All tests passed! Ready to install dependencies.")
        sys.exit(0)
    else:
        print("\n⚠ Some checks failed. Review errors above.")
        sys.exit(1)

