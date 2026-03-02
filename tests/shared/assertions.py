def assert_result_shape(result: dict) -> None:
    assert isinstance(result, dict)
    for key in ["summary", "metrics", "limits_applied", "warnings", "errors"]:
        assert key in result
