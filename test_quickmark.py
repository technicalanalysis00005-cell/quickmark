#!/usr/bin/env python3
"""Tests for quickmark CLI tool."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = str(Path(__file__).parent / "quickmark")


def run(args="", check=True):
    """Run quickmark with given arguments."""
    cmd = [sys.executable, SCRIPT] + (args.split() if args else [])
    result = subprocess.run(cmd, capture_output=True, text=True)
    if check and result.returncode != 0:
        print(f"FAIL: quickmark {args}")
        print(f"  stdout: {result.stdout}")
        print(f"  stderr: {result.stderr}")
    return result


def test_save_and_list():
    """Test saving a bookmark and listing it."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Save a bookmark
        r = run(f"save testdir {tmpdir}", check=False)
        assert r.returncode == 0, f"Save failed: {r.stderr}"
        assert "Saved: testdir" in r.stdout, f"Unexpected output: {r.stdout}"

        # List bookmarks
        r = run("list", check=False)
        assert r.returncode == 0
        assert "testdir" in r.stdout

        # Show bookmark
        r = run("show testdir", check=False)
        assert r.returncode == 0
        assert tmpdir in r.stdout

        # Go to bookmark
        r = run(f"go testdir", check=False)
        assert r.returncode == 0
        assert tmpdir in r.stdout

        # Cleanup
        run("remove testdir", check=False)

    print("✓ test_save_and_list passed")


def test_remove():
    """Test removing a bookmark."""
    with tempfile.TemporaryDirectory() as tmpdir:
        run(f"save removeme {tmpdir}", check=False)
        r = run("remove removeme", check=False)
        assert r.returncode == 0
        assert "Removed: removeme" in r.stdout

        r = run("go removeme", check=False)
        assert r.returncode == 1

    print("✓ test_remove passed")


def test_search():
    """Test searching bookmarks."""
    with tempfile.TemporaryDirectory() as tmpdir1, \
         tempfile.TemporaryDirectory() as tmpdir2:
        run(f"save alpha-test {tmpdir1}", check=False)
        run(f"save beta-test {tmpdir2}", check=False)

        r = run("search alpha", check=False)
        assert r.returncode == 0
        assert "alpha-test" in r.stdout
        assert "beta-test" not in r.stdout

        # Cleanup
        run("remove alpha-test", check=False)
        run("remove beta-test", check=False)

    print("✓ test_search passed")


def test_export_import():
    """Test export and import."""
    with tempfile.TemporaryDirectory() as tmpdir, \
         tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        export_file = f.name

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            run(f"save export-test {tmpdir}", check=False)

            # Export
            r = run(f"export {export_file}", check=False)
            assert r.returncode == 0
            assert "Exported" in r.stdout

            # Remove and re-import
            run("remove export-test", check=False)
            r = run(f"import {export_file}", check=False)
            assert r.returncode == 0

            # Verify it's back
            r = run("show export-test", check=False)
            assert r.returncode == 0
            assert tmpdir in r.stdout

            # Cleanup
            run("remove export-test", check=False)
    finally:
        os.unlink(export_file)

    print("✓ test_export_import passed")


def test_nonexistent_path():
    """Test saving a non-existent path."""
    r = run("save bad /nonexistent/path/that/does/not/exist", check=False)
    assert r.returncode == 1
    assert "does not exist" in r.stderr

    print("✓ test_nonexistent_path passed")


def test_fuzzy_match():
    """Test fuzzy matching on go."""
    with tempfile.TemporaryDirectory() as tmpdir:
        run(f"save myproject {tmpdir}", check=False)

        # Exact match
        r = run("go myproject", check=False)
        assert r.returncode == 0
        assert tmpdir in r.stdout

        # Fuzzy match
        r = run("go project", check=False)
        assert r.returncode == 0
        assert tmpdir in r.stdout

        # Cleanup
        run("remove myproject", check=False)

    print("✓ test_fuzzy_match passed")


def test_help():
    """Test help output."""
    r = run("help", check=False)
    assert r.returncode == 0
    assert "quickmark" in r.stdout.lower() or "bookmark" in r.stdout.lower()

    print("✓ test_help passed")


if __name__ == "__main__":
    tests = [
        test_save_and_list,
        test_remove,
        test_search,
        test_export_import,
        test_nonexistent_path,
        test_fuzzy_match,
        test_help,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"✗ {test.__name__}: {e}")
            failed += 1
        except Exception as e:
            print(f"✗ {test.__name__}: unexpected error: {e}")
            failed += 1

    print(f"\nResults: {passed} passed, {failed} failed")
    sys.exit(0 if failed == 0 else 1)
