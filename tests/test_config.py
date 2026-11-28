"""Unit tests for the ``.mdlintrc`` config loader, isolated from the CLI."""

import json
import os
import sys

import pytest

from mdlint.config import ConfigError, load_enabled_rule_ids

needs_unix_perms = pytest.mark.skipif(
    sys.platform == "win32" or os.geteuid() == 0,
    reason="permission bits are not enforceable on Windows or as root",
)


def test_missing_file_returns_none(tmp_path):
    assert load_enabled_rule_ids(tmp_path / "nope.mdlintrc") is None


def test_object_without_enabled_key_returns_none(tmp_path):
    config = tmp_path / ".mdlintrc"
    config.write_text(json.dumps({}))

    assert load_enabled_rule_ids(config) is None


def test_enabled_key_returns_its_list(tmp_path):
    config = tmp_path / ".mdlintrc"
    config.write_text(json.dumps({"enabled": ["MDS01", "MDT02"]}))

    assert load_enabled_rule_ids(config) == ["MDS01", "MDT02"]


def test_empty_enabled_list_is_returned_as_is(tmp_path):
    config = tmp_path / ".mdlintrc"
    config.write_text(json.dumps({"enabled": []}))

    assert load_enabled_rule_ids(config) == []


def test_invalid_json_raises_config_error_naming_the_path(tmp_path):
    config = tmp_path / ".mdlintrc"
    config.write_text("{not json")

    with pytest.raises(ConfigError, match=str(config)):
        load_enabled_rule_ids(config)


def test_utf8_bom_raises_config_error(tmp_path):
    # A leading UTF-8 BOM (common from Windows editors and PowerShell's
    # default Out-File/Set-Content encoding) decodes fine under
    # encoding="utf-8" but leaves a literal U+FEFF character at the start of
    # the text, which json.loads rejects as invalid JSON rather than
    # stripping silently.
    config = tmp_path / ".mdlintrc"
    config.write_bytes(b'\xef\xbb\xbf{"enabled": ["MDS01"]}')

    with pytest.raises(ConfigError, match=str(config)):
        load_enabled_rule_ids(config)


def test_empty_file_raises_config_error(tmp_path):
    config = tmp_path / ".mdlintrc"
    config.write_text("")

    with pytest.raises(ConfigError, match=str(config)):
        load_enabled_rule_ids(config)


def test_non_object_json_raises_config_error(tmp_path):
    config = tmp_path / ".mdlintrc"
    config.write_text(json.dumps(["MDS01"]))

    with pytest.raises(ConfigError, match="expected a JSON object"):
        load_enabled_rule_ids(config)


def test_enabled_as_non_list_raises_config_error(tmp_path):
    config = tmp_path / ".mdlintrc"
    config.write_text(json.dumps({"enabled": "MDS01"}))

    with pytest.raises(ConfigError, match='"enabled" must be a list of rule id strings'):
        load_enabled_rule_ids(config)


def test_enabled_key_explicitly_null_returns_none(tmp_path):
    # "enabled": null is a different on-disk shape from the key being
    # absent entirely, but dict.get("enabled") returns None for both, so
    # they must behave identically (run every registered rule) rather than
    # the explicit null being mistaken for "enable zero rules".
    config = tmp_path / ".mdlintrc"
    config.write_text(json.dumps({"enabled": None}))

    assert load_enabled_rule_ids(config) is None


def test_enabled_list_with_non_string_item_raises_config_error(tmp_path):
    config = tmp_path / ".mdlintrc"
    config.write_text(json.dumps({"enabled": ["MDS01", 2]}))

    with pytest.raises(ConfigError, match='"enabled" must be a list of rule id strings'):
        load_enabled_rule_ids(config)


def test_enabled_list_with_empty_string_item_passes_the_type_check(tmp_path):
    # "" is still a str, so it satisfies load_enabled_rule_ids's own type
    # check and is returned as-is; it's cli.py's _resolve_rules that must
    # later reject it as an unknown rule id (see test_cli.py).
    config = tmp_path / ".mdlintrc"
    config.write_text(json.dumps({"enabled": ["MDS01", ""]}))

    assert load_enabled_rule_ids(config) == ["MDS01", ""]


def test_invalid_utf8_raises_config_error(tmp_path):
    config = tmp_path / ".mdlintrc"
    config.write_bytes(b"\xff\xfe\x00\x00bad")

    with pytest.raises(ConfigError, match=str(config)):
        load_enabled_rule_ids(config)


def test_directory_path_raises_config_error(tmp_path):
    config_dir = tmp_path / ".mdlintrc"
    config_dir.mkdir()

    with pytest.raises(ConfigError, match=str(config_dir)):
        load_enabled_rule_ids(config_dir)


@needs_unix_perms
def test_unreadable_file_raises_config_error(tmp_path):
    # Permission-denied is a distinct OSError path from "is a directory" and
    # "bad UTF-8" (both already covered above), but load_enabled_rule_ids
    # catches OSError generically, so all three must surface the same way:
    # a ConfigError naming the path, not an uncaught PermissionError.
    config = tmp_path / ".mdlintrc"
    config.write_text(json.dumps({"enabled": ["MDS01"]}))
    config.chmod(0o000)

    try:
        with pytest.raises(ConfigError, match=str(config)):
            load_enabled_rule_ids(config)
    finally:
        config.chmod(0o644)
