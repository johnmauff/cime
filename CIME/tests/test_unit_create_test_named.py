"""Unit tests for the test-list lookup of tests named on the command line."""

from CIME.scripts.create_test import named_tests_list_data

NAMED = "SMS_Ln9.mpasa120_mpasa120.QPC4.derecho_gnu.cam-outfrq_analy_ic_cam4"
OTHER = "SMS_Ln2.ne3pg3_ne3pg3_mg37.FPHYStest.derecho_gnu.cam-outfrq_zm_derecho"


def _reader(entries, calls=None):
    def get_tests(**kwargs):
        if calls is not None:
            calls.append(kwargs)
        return entries

    return get_tests


def test_named_test_gets_its_wallclock():
    entry = {"name": NAMED, "options": {"wallclock": "00:20:00"}}
    other = {"name": OTHER, "options": {"wallclock": "00:10:00"}}

    found = named_tests_list_data(
        [NAMED], "derecho", "gnu", get_tests=_reader([entry, other])
    )

    assert found == {NAMED: entry}


def test_lookup_uses_machine_compiler_testlist_and_driver():
    calls = []

    named_tests_list_data(
        [NAMED],
        "derecho",
        "gnu",
        xml_testlist="/some/testlist.xml",
        driver="nuopc",
        get_tests=_reader([], calls),
    )

    assert calls == [
        dict(
            xml_machine="derecho",
            xml_compiler="gnu",
            xml_testlist="/some/testlist.xml",
            machine="derecho",
            compiler="gnu",
            driver="nuopc",
        )
    ]


def test_test_not_in_list_gets_nothing():
    found = named_tests_list_data(
        [NAMED], "derecho", "gnu", get_tests=_reader([{"name": OTHER, "options": {}}])
    )

    assert found == {}


def test_first_entry_wins_for_duplicate_names():
    first = {"name": NAMED, "options": {"wallclock": "00:20:00"}}
    second = {"name": NAMED, "options": {"wallclock": "01:00:00"}}

    found = named_tests_list_data(
        [NAMED], "derecho", "gnu", get_tests=_reader([first, second])
    )

    assert found[NAMED] is first


def test_reader_failure_returns_empty():
    def broken(**kwargs):
        raise RuntimeError("no test list")

    assert named_tests_list_data([NAMED], "derecho", "gnu", get_tests=broken) == {}
