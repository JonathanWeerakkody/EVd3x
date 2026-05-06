from evd3x.table_registry import load_table_specs


def test_registry_has_17_tables():
    specs = load_table_specs()
    assert len(specs) == 17
    assert "genes" in specs
    assert "ev_evidence" in specs
    assert specs["string_interactions"].parquet_file == "string_interactions.parquet"


def test_required_column_contracts():
    specs = load_table_specs()
    assert "Gene_ID" in specs["genes"].column_names
    assert "Molecule_Standard_ID" in specs["ev_evidence"].column_names
    assert "combined_score" in specs["string_interactions"].column_names
