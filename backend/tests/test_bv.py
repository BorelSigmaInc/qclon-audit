from app.core.bv import run_bv


def test_bv_recovers_secret():
    result = run_bv(secret="1011", shots=512)
    assert result.success is True
    assert result.measured == "1011"
