"""Checks that the test setup protects the real database and settings."""

import os

import config


def test_database_path_is_not_inside_the_project():
    db_path = config.get_db_path()
    assert config.PROJECT_ROOT not in db_path.parents


def test_url_variables_are_cleared_for_every_test():
    assert "ECODUSK_CORE_API_URL" not in os.environ
    assert "ECOOPS_CORE_API_URL" not in os.environ