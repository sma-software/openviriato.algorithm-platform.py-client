import unittest
from datetime import datetime
from unittest import mock

import py_client.algorithm_interface_test.test_helper.SessionMockFactory as SessionMockFactory
from py_client.aidm import AlgorithmTrainSimulationForecastArguments
from py_client.algorithm_interface import algorithm_interface_factory
from py_client.algorithm_interface.algorithm_interface import AlgorithmInterface
from py_client.algorithm_interface_test.test_helper.SessionMockTestBase import get_api_url, SessionMockTestBase


class TestStartTrainSimulationForecast(unittest.TestCase):
    class PutStartTrainSimulationForecastMockSession(SessionMockTestBase):
        def put(self, request, json):
            self.__last_body = json
            self.__last_request = request

            return SessionMockFactory.create_response_mock("", 200)

    interface_to_viriato: AlgorithmInterface

    @mock.patch("requests.Session", side_effect=PutStartTrainSimulationForecastMockSession)
    def setUp(self, mocked_get_obj):
        self.interface_to_viriato = algorithm_interface_factory.create(get_api_url())

    @mock.patch("requests.Session", side_effect=PutStartTrainSimulationForecastMockSession)
    def test_start_train_simulation_forecast_request(self, mocked_get_obj):
        algorithm_train_simulation_forecast_arguments = AlgorithmTrainSimulationForecastArguments(
            algorithm_train_ids=[1303, 1307],
            to_time=datetime(2003, 5, 5, 8, 0),
            perimeter_restricted_to_node_ids=[1213, 225],
            ignore_timetable_conflicts=False,
            deactivate_deadlock_prevention=True,
        )

        self.interface_to_viriato.start_train_simulation_forecast(algorithm_train_simulation_forecast_arguments=algorithm_train_simulation_forecast_arguments)

        session_obj = self.interface_to_viriato._AlgorithmInterface__communication_layer.currentSession
        request_body = session_obj._PutStartTrainSimulationForecastMockSession__last_body
        self.assertEqual(session_obj._PutStartTrainSimulationForecastMockSession__last_request, get_api_url() + "/services/trains/simulations/forecast")
        self.assertEqual(request_body["algorithmTrainIds"], [1303, 1307])
        self.assertEqual(request_body["toTime"], "2003-05-05T08:00:00")
        self.assertEqual(request_body["perimeterRestrictedToNodeIds"], [1213, 225])
        self.assertFalse(request_body["ignoreTimetableConflicts"])
        self.assertTrue(request_body["deactivateDeadlockPrevention"])

    @mock.patch("requests.Session", side_effect=PutStartTrainSimulationForecastMockSession)
    def test_start_train_simulation_forecast_without_optional_arguments(self, mocked_get_obj):
        algorithm_train_simulation_forecast_arguments = AlgorithmTrainSimulationForecastArguments(
            algorithm_train_ids=[1303],
            to_time=None,
            perimeter_restricted_to_node_ids=None,
            ignore_timetable_conflicts=None,
            deactivate_deadlock_prevention=None,
        )

        self.interface_to_viriato.start_train_simulation_forecast(algorithm_train_simulation_forecast_arguments=algorithm_train_simulation_forecast_arguments)

        session_obj = self.interface_to_viriato._AlgorithmInterface__communication_layer.currentSession
        request_body = session_obj._PutStartTrainSimulationForecastMockSession__last_body
        self.assertEqual(request_body["algorithmTrainIds"], [1303])
        self.assertIsNone(request_body["toTime"])
        self.assertIsNone(request_body["perimeterRestrictedToNodeIds"])
        self.assertIsNone(request_body["ignoreTimetableConflicts"])
        self.assertIsNone(request_body["deactivateDeadlockPrevention"])

    @mock.patch("requests.Session", side_effect=PutStartTrainSimulationForecastMockSession)
    def test_start_train_simulation_forecast_response(self, mocked_get_obj):
        algorithm_train_simulation_forecast_arguments = AlgorithmTrainSimulationForecastArguments(
            algorithm_train_ids=[1303],
            to_time=None,
            perimeter_restricted_to_node_ids=None,
            ignore_timetable_conflicts=None,
            deactivate_deadlock_prevention=None,
        )

        response = self.interface_to_viriato.start_train_simulation_forecast(
            algorithm_train_simulation_forecast_arguments=algorithm_train_simulation_forecast_arguments
        )

        self.assertIsNone(response)

    @mock.patch("requests.Session", side_effect=PutStartTrainSimulationForecastMockSession)
    def tearDown(self, mocked_get_obj) -> None:
        self.interface_to_viriato.__exit__(None, None, None)
