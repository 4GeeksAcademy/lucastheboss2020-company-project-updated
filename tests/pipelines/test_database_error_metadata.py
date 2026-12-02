from services.database import database_error_metadata


def test_database_diagnostics_never_include_raw_error_or_query():
    error = RuntimeError("can't adapt type 'dict'; confidential-token-and-customer-query")
    result = database_error_metadata(error)
    assert result == {"driver_type": "RuntimeError", "sqlstate": None, "adapter_type": "dict"}
    assert "confidential" not in str(result)
    quoted = RuntimeError("invalid input value: can't adapt type 'private_customer_value'")
    assert database_error_metadata(quoted)["adapter_type"] is None
