from services.database import database_error_metadata, connection_arguments


def test_business_pooler_disables_psycopg3_preparation_without_changing_other_drivers():
    from sqlalchemy.engine import make_url
    assert connection_arguments("postgresql+psycopg://staff@localhost/business") == {"prepare_threshold": None}
    assert connection_arguments("postgresql+psycopg2://staff@localhost/business") == {}
    assert connection_arguments("sqlite://") == {}
    default = "postgresql://staff@localhost/business"
    expected = {"prepare_threshold": None} if make_url(default).get_dialect().driver == "psycopg" else {}
    assert connection_arguments(default) == expected


def test_database_diagnostics_never_include_raw_error_or_query():
    error = RuntimeError("can't adapt type 'dict'; confidential-token-and-customer-query")
    result = database_error_metadata(error)
    assert result == {"driver_type": "RuntimeError", "sqlstate": None, "adapter_type": "dict"}
    assert "confidential" not in str(result)
    quoted = RuntimeError("invalid input value: can't adapt type 'private_customer_value'")
    assert database_error_metadata(quoted)["adapter_type"] is None
