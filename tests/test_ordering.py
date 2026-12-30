import pytest

from f16.simulation import DynamicsModel, Integrator


class TestIntegrator:
    def test_lt(self) -> None:
        assert Integrator.EULER < Integrator.RK45

        with pytest.raises(AssertionError):
            assert Integrator.RK45 < Integrator.EULER

    def test_lte(self) -> None:
        assert Integrator.EULER <= Integrator.EULER
        assert Integrator.EULER <= Integrator.RK45

        with pytest.raises(AssertionError):
            assert Integrator.RK45 <= Integrator.EULER

    def test_gt(self) -> None:
        assert Integrator.RK45 > Integrator.EULER

        with pytest.raises(AssertionError):
            assert Integrator.EULER > Integrator.RK45

    def test_gte(self) -> None:
        assert Integrator.RK45 >= Integrator.RK45
        assert Integrator.RK45 >= Integrator.EULER

        with pytest.raises(AssertionError):
            assert Integrator.EULER >= Integrator.RK45

    def test_eq(self) -> None:
        assert Integrator.EULER == Integrator.EULER
        assert Integrator.RK45 == Integrator.RK45

        with pytest.raises(AssertionError):
            assert Integrator.EULER == Integrator.RK45

    def test_ne(self) -> None:
        assert Integrator.EULER != Integrator.RK45

        with pytest.raises(AssertionError):
            assert Integrator.EULER != Integrator.EULER


class TestDynamics:
    def test_lt(self) -> None:
        assert DynamicsModel.STEVENS < DynamicsModel.MORELLI

        with pytest.raises(AssertionError):
            assert DynamicsModel.STEVENS < DynamicsModel.STEVENS

        with pytest.raises(AssertionError):
            assert DynamicsModel.MORELLI < DynamicsModel.STEVENS

    def test_lte(self) -> None:
        assert DynamicsModel.STEVENS <= DynamicsModel.MORELLI
        assert DynamicsModel.STEVENS <= DynamicsModel.STEVENS

        with pytest.raises(AssertionError):
            assert DynamicsModel.MORELLI <= DynamicsModel.STEVENS

    def test_gt(self) -> None:
        assert DynamicsModel.MORELLI > DynamicsModel.STEVENS

        with pytest.raises(AssertionError):
            assert DynamicsModel.STEVENS > DynamicsModel.STEVENS

        with pytest.raises(AssertionError):
            assert DynamicsModel.STEVENS > DynamicsModel.MORELLI

    def test_gte(self) -> None:
        assert DynamicsModel.MORELLI >= DynamicsModel.MORELLI
        assert DynamicsModel.MORELLI >= DynamicsModel.STEVENS

        with pytest.raises(AssertionError):
            assert DynamicsModel.STEVENS >= DynamicsModel.MORELLI

    def test_eq(self) -> None:
        assert DynamicsModel.STEVENS == DynamicsModel.STEVENS
        assert DynamicsModel.MORELLI == DynamicsModel.MORELLI

        with pytest.raises(AssertionError):
            assert DynamicsModel.MORELLI == DynamicsModel.STEVENS

    def test_ne(self) -> None:
        assert DynamicsModel.STEVENS != DynamicsModel.MORELLI

        with pytest.raises(AssertionError):
            assert DynamicsModel.MORELLI != DynamicsModel.MORELLI
