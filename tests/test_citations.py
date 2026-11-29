import pytest

from src.services.rag_engine import Block, Evidence, Source, validate
from src.utils.validators import UserError


@pytest.mark.parametrize(
    ("source_id", "quote", "prose"),
    [
        ("S99", "visits", "Visits"),
        ("S1", "invented quotation", "Visits"),
        ("S1", "", "Visits"),
        ("S1", "visits", "See [Page 99]"),
        ("S1", "visits", "See page 99"),
        ("S1", "visits", "See [S55]"),
    ],
)
def test_fabricated_evidence_fails_closed(workspace, source_id, quote, prose):
    source = Source("S1", workspace.chunks[1])
    with pytest.raises(UserError):
        validate(
            Block(markdown=prose, evidence=[Evidence(source_id=source_id, quote=quote)]), {"S1": source}
        )
