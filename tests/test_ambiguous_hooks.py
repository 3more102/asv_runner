import pytest

from asv_runner.benchmarks.track import TrackBenchmark


class ValidBenchmark:
    def SETUP(self):
        self.value = 5

    def track_value(self):
        return self.value


class DuplicateSetup(ValidBenchmark):
    def setup(self):
        self.value = 8


class DuplicateTeardown(ValidBenchmark):
    def teardown(self):
        pass

    def TearDown(self):
        pass


def make_benchmark(instance):
    return TrackBenchmark(
        "track_value", instance.track_value, [instance.track_value, instance]
    )


@pytest.mark.parametrize(
    "cls,hook",
    [(DuplicateSetup, "setup"), (DuplicateTeardown, "teardown")],
)
def test_duplicate_case_insensitive_hooks_report_class(cls, hook):
    with pytest.raises(
        ValueError, match=f"{cls.__name__} contains multiple {hook} functions"
    ):
        make_benchmark(cls())


def test_single_case_insensitive_hook_is_callable():
    benchmark = make_benchmark(ValidBenchmark())
    assert not benchmark.do_setup()
    assert benchmark.do_run() == 5
    benchmark.do_teardown()
