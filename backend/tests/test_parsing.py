import pytest 
import sympy as sp

from app.parsing import ParseError, safe_parse



def test_basic_arithmetic():
    assert safe_parse("2+3*4") == 14

    def test_caret_means_power():
        assert safe_parse("2^3") == 8

        def test_implicit_multiplication():
            x = sp.Symbol("x")
            assert safe_parse("2x") == 2 * x

            def test_functions_and_constants():
                assert safe_parse("sin(pi/2)") == 1


                def test_functions_and_constants():
                    assert safe_parse("sin(pi/2)") == 1

                    @pytest.mark.parametrize(
                        "bad",
                        [
                            "__import__('os')",
                            "open('f')",
                            "lambda: 1",
                            "a" * 500,
                            "unknownfunc(3)",
                            "2 +",
                            "",
                        ],
                    )
                    def test_rejects_bad_input(bad):
                        with pytest.raises(ParseError):
                            safe_parse(bad)