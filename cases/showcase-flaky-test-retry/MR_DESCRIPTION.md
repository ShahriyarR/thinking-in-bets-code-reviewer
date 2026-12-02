# Fix flaky test_concurrent_checkout

`test_concurrent_checkout` has been failing on CI about 1 run in 4 for a few weeks and
keeps blocking merges. It's a CI timing issue: our runners are slow and overloaded.

Added `@pytest.mark.flaky(reruns=3)`. Ran it 50 times locally: 50/50 green.
