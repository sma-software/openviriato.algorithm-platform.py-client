import unittest
from unittest import mock

import py_client.algorithm_interface_test.test_helper.SessionMockFactory as SessionMockFactory
from py_client.algorithm_interface import algorithm_interface_factory
from py_client.algorithm_interface.algorithm_interface import AlgorithmInterface
from py_client.algorithm_interface_test.test_helper.SessionMockTestBase import get_api_url, SessionMockTestBase


class TestEndTrainSimulationForecast(unittest.TestCase):
    class DeleteEndTrainSimulationForecastMockSession(SessionMockTestBase):
        def delete(self, request, json):
            self.__last_body = json
            self.__last_request = request

            return SessionMockFactory.create_response_mock("", 200)

    interface_to_viriato: AlgorithmInterface

    @mock.patch("requests.Session", side_effect=DeleteEndTrainSimulationForecastMockSession)
    def setUp(self, mocked_get_obj):
        self.interface_to_viriato = algorithm_interface_factory.create(get_api_url())

    @mock.patch("requests.Session", side_effect=DeleteEndTrainSimulationForecastMockSession)
    def test_end_train_simulation_forecast_request(self, mocked_get_obj):
        self.interface_to_viriato.end_train_simulation_forecast()

        session_obj = self.interface_to_viriato._AlgorithmInterface__communication_layer.currentSession
        self.assertEqual(session_obj._DeleteEndTrainSimulationForecastMockSession__last_request, get_api_url() + "/services/trains/simulations/forecast")

    @mock.patch("requests.Session", side_effect=DeleteEndTrainSimulationForecastMockSession)
    def test_end_train_simulation_forecast_response(self, mocked_get_obj):
        response = self.interface_to_viriato.end_train_simulation_forecast()

        self.assertIsNone(response)

    @mock.patch("requests.Session", side_effect=DeleteEndTrainSimulationForecastMockSession)
    def tearDown(self, mocked_get_obj) -> None:
        self.interface_to_viriato.__exit__(None, None, None)
